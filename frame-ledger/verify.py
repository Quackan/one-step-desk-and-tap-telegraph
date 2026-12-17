"""Retrospective capture-to-figure audit. Reads local evidence, writes no image."""
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[key]='1'
import sys, json, hashlib
from pathlib import Path
from xml.etree import ElementTree
import numpy as np
import cv2 as cv
import exifread,rawpy
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
PHOTO='ISS045-E-155026'
RAW='iss045e155026.NEF'
DOI='10.3390/jimaging5050054'
FIG='jimaging-05-00054-g002'
PMC='https://pmc-oa-opendata.s3.amazonaws.com/PMC8320940.1/'
NASA='https://eol.jsc.nasa.gov/SearchPhotos/photo.pl?mission=ISS045&roll=E&frame=155026'

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def require(ok,message):
    if not ok: raise ValueError(message)

def metadata(d):
    page=(d/'calgary.html').read_text(encoding='utf8',errors='replace')
    for field in [PHOTO,RAW,'2015.11.28','07:07:18 GMT','NIKON D4']:
        require(field in page,'NASA record lacks '+field)
    with (d/RAW).open('rb') as f:
        tags=exifread.process_file(f,details=False)
    model=str(tags.get('Image Model')).strip()
    dt=str(tags.get('EXIF DateTimeOriginal')).strip()
    require(model=='NIKON D4' and dt=='2015:11:28 07:07:18','capture metadata mismatch')
    tree=ElementTree.parse(d/'article.xml')
    require(tree.findtext('.//article-id[@pub-id-type="doi"]')==DOI,'wrong article')
    node=tree.find(".//fig[@id='jimaging-05-00054-f002']")
    require(node is not None and node.findtext('label')=='Figure 2','wrong panel')
    require(PHOTO in ''.join(node.find('caption').itertext()),'wrong photo identifier')
    require(any(FIG in v for g in node.iter('graphic') for v in g.attrib.values()),'wrong graphic')
    return dict(camera=model,capture=dt,archive_id=PHOTO,article=DOI,figure=2)

def extract(path):
    with rawpy.imread(str(path)) as raw:
        a=raw.raw_image_visible
        h,w=a.shape
        v=a[:h-h%4,:w-w%4].astype(np.float32)
        black=float(np.mean(raw.black_level_per_channel))
        block=v.reshape(h//4,4,w//4,4).mean(axis=(1,3))
        signal=np.sqrt(np.maximum(block-black,0))
        scale=max(float(np.percentile(signal,99.9)),1)
        return np.clip(signal*245/scale,0,255).astype(np.uint8),(w,h)

def features(plane):
    detector=cv.SIFT_create(nfeatures=2400,contrastThreshold=.018)
    points,desc=detector.detectAndCompute(plane,None)
    require(desc is not None and len(desc)>10,'not enough features')
    return np.float32([p.pt for p in points]),desc

def audit(source,panel):
    cv.setRNGSeed(29)
    xy,f=features(source)
    uv,g=features(panel)
    match=cv.BFMatcher(cv.NORM_L2)
    good=[m for m,n in match.knnMatch(f,g,k=2) if m.distance<.74*n.distance]
    good=sorted(good,key=lambda m:m.distance)
    # A detector may attach multiple orientations to one point.
    used1,used2=set(),set()
    pairs=[]
    for m in good:
        x,y=xy[m.queryIdx],uv[m.trainIdx]
        a,b=tuple(map(round,x)),tuple(map(round,y))
        if a in used1 or b in used2: continue
        used1.add(a)
        used2.add(b)
        pairs.append([x,y])
    if len(pairs)<12:
        return dict(pairs=len(pairs),passed=False)
    a,b=np.float32(pairs).transpose(1,0,2)
    perm=np.random.default_rng(37).permutation(len(a))
    train,test=np.split(perm,[2*len(a)//3])
    mat,_=cv.estimateAffine2D(a[train],b[train],method=cv.RANSAC,ransacReprojThreshold=3.0)
    if mat is None: return dict(pairs=len(a),passed=False)
    errors=np.linalg.norm(a@mat[:,:2].T+mat[:,2]-b,axis=1)
    ok=errors<=3
    cells={(int(3*x/panel.shape[1]),int(3*y/panel.shape[0])) for x,y in b[ok]}
    hits=int(ok[test].sum())
    return dict(pairs=len(a),fitting=len(train),fit_inliers=int(ok[train].sum()),
                held_out=len(test),held_out_inliers=hits,
                grid_cells=len(cells),affine=mat.round(6).tolist(),
                passed=bool(ok[train].sum()>=12 and hits>=8 and hits>=.6*len(test) and len(cells)>=4))

def verify(d,locks):
    for file,expected in locks.items():
        require(sha(d/file)==expected,'digest changed: '+file)
    identity=metadata(d)
    source,dimensions=extract(d/RAW)
    panel=cv.imread(str(d/'fig2.jpg'),cv.IMREAD_GRAYSCALE)
    require(panel is not None,'unreadable figure')
    return dict(identity=identity,raw_dimensions=dimensions,panel_dimensions=list(panel.shape[::-1]),
                geometry=audit(source,panel))

if __name__=='__main__':
    root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
    locks=json.loads(Path(__file__).with_name('locks.json').read_text())
    result=verify(root,locks)
    print(json.dumps(result,indent=2))
    if not result['geometry']['passed']: sys.exit(1)
