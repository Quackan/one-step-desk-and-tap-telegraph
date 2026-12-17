"""Fetch independent byte ranges from the pinned public Wahle et al. dataset."""
import hashlib, urllib.request as url, sys, pathlib, concurrent.futures
ROOT='https://huggingface.co/datasets/jpwahle/machine-paraphrase-dataset/resolve/aaa5233659d544a4ebb1af4767d15b1b4f370c23/'
# Fixed byte offsets, decimal MB. Only complete rows are used.
RANGES=[('train',1,10),('train',130,10),('test',2,6),('test',28,6),('test',305,6),('test',330,6)]
FRESH=[('test',k,3) for k in (12,35,312,336)]
def get(job):
    split,offset,size=job
    first=offset*1000000
    end=first+size*1000000
    dest=pathlib.Path(sys.argv[1])/(split+str(offset)+'.part')
    dest.parent.mkdir(exist_ok=True,parents=True)
    if not dest.exists():
        req=url.Request(ROOT+split+'.tsv',headers={'Range':f'bytes={first}-{end-1}'})
        with url.urlopen(req,timeout=60) as r:
            if r.status!=206 or not r.headers.get('Content-Range','').startswith(f'bytes {first}-{end-1}/'):
                raise RuntimeError('Server did not return requested range')
            content=r.read(end-first+1)
            if len(content)!=end-first:raise ValueError('incomplete response')
            dest.write_bytes(content)
    return dest.name,hashlib.sha256(dest.read_bytes()).hexdigest()
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(2) as workers:
        for name,sha in workers.map(get,RANGES+FRESH):print(sha,name)

