"""Local submission check for repeated image regions. No material leaves the machine."""
import argparse, json, math
from pathlib import Path
import cv2 as cv
import numpy as np

cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
def screen(raw):
    gray=cv.imdecode(np.frombuffer(raw,np.uint8),cv.IMREAD_GRAYSCALE)
    if gray is None or gray.size==0:raise ValueError('Unreadable image')
    h,w=gray.shape
    scale=min(1.,1150./max(w,h))
    img=cv.resize(gray,None,fx=scale,fy=scale,interpolation=cv.INTER_AREA) if scale<1 else gray
    pts,desc=cv.SIFT_create(nfeatures=1800,contrastThreshold=.028).detectAndCompute(img,None)
    result=dict(width=w,height=h,review=False,independent_pairs=0,links=[])
    if desc is None or len(pts)<6:return result
    # Ignore the self match and nearby orientations from the same structure.
    matches=cv.BFMatcher().knnMatch(desc,desc,k=min(7,len(desc)))
    pairs=set()
    distance=max(16, .025*min(img.shape))
    for i,row in enumerate(matches):
        far=[m for m in row if math.dist(pts[i].pt,pts[m.trainIdx].pt)>distance]
        if len(far)>=2 and far[0].distance<.64*far[1].distance:
            pairs.add(tuple(sorted((i,far[0].trainIdx))))
    if len(pairs)<3:return result
    # Test both directions. An arbitrary left/right order is unstable under rotation.
    oriented=sorted(pairs)+[(j,i) for i,j in sorted(pairs)]
    a,b=np.float32([[pts[i].pt,pts[j].pt] for i,j in oriented]).transpose(1,0,2).copy()
    M,keep=cv.estimateAffinePartial2D(a,b,method=cv.RANSAC,ransacReprojThreshold=3.0,maxIters=1500,confidence=.995)
    if M is None or not .45<=math.hypot(*M[0,:2])<=2.2:return result
    chosen=[]
    for k in np.flatnonzero(keep.ravel()):
        src,dst=a[k],b[k]
        if any(min(math.dist(x,y) for x in (src,dst) for y in pair)<6 for pair in chosen):continue
        chosen.append((src,dst))
    if not chosen:return result
    span=min(float(np.linalg.norm(np.ptp(np.array(chosen)[:,j,:],axis=0))) for j in range(2))
    result.update(independent_pairs=len(chosen),review=bool(len(chosen)>=5 and span>=18),
        links=np.rint(np.array(chosen)/scale).astype(int).tolist(),spread_px=round(span/scale,1))
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Inspect a local figure. Coordinates use the decoded, upright image in pixels.')
    parser.add_argument('figure',type=Path)
    args=parser.parse_args()
    print(json.dumps(screen(args.figure.read_bytes()),indent=2))

