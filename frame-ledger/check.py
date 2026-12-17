"""Negative and positive checks on public evidence."""
from verify import RAW,verify,audit,extract,sha,require
from pathlib import Path
import cv2 as cv
import json,sys,exifread
d=Path(sys.argv[1] if len(sys.argv)>1 else '.')
locks=json.loads(Path(__file__).with_name('locks.json').read_text())
res=verify(d,locks)
require(res['geometry']['passed'],'expected a match')
# Check digest rejection before any image processing.
for f in ['article.xml','fig2.jpg',RAW]:
    try:
        verify(d,{**locks,f:'0'*64})
    except ValueError as e:
        require(str(e)=='digest changed: '+f,'unexpected failure')
    else:
        raise AssertionError(f)
src,_=extract(d/RAW)
adj=cv.imread(str(d/'adjacent.jpg'),cv.IMREAD_REDUCED_GRAYSCALE_4)
fig2=cv.imread(str(d/'fig2.jpg'),cv.IMREAD_GRAYSCALE)
fig3=cv.imread(str(d/'fig3.jpg'),cv.IMREAD_GRAYSCALE)
other=audit(src,fig3)
prior=audit(adj,fig2)
with (d/'adjacent.jpg').open('rb') as f:
    timestamp=str(exifread.process_file(f,details=False)['EXIF DateTimeOriginal'])
require(timestamp!=res['identity']['capture'],'expected different second')
require(not other['passed'] and not prior['passed'],'unexpected control match')
print(json.dumps(dict(positive=res,wrong_expected_hashes_rejected=3,
    same_camera_previous_exposure=dict(timestamp=timestamp,geometry=prior,sha256=sha(d/'adjacent.jpg')),
    wrong_figure=dict(geometry=other,sha256=sha(d/'fig3.jpg'))),indent=2))
