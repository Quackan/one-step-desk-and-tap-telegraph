import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import json,math,hashlib,sys,urllib.request
from pathlib import Path
from collections import Counter
import numpy as np,pyarrow.parquet as pq
from receipt import signals,score
ROOT='https://huggingface.co/datasets/Sem-Detect/ML_Conferences-Peer-Reviews/resolve/18b74b551670bff6b04e57570232a1694997863b/reviews/'
DIGESTS={'iclr_2021':'47bd2c5c60f91555d5aa8d76ef5d5cc5fbd904436555cbba92671d2e3fc4e4c8','iclr_2022':'02f48b16f148df410818d844bc35fa745817832642630d9565784a6298ac4969','neurips_2021':'d73220971cb3f661e442fe33bf7f44822f7dcb7aab42222cff17baf78d1032ba','neurips_2022':'88a22328903f59b411538e6ad7dfe5f4755ca19c2b39ae5f76b7dd96accff501'}
def load(root):
    for corpus,digest in DIGESTS.items():
        f=root/(corpus+'-00000-of-00001.parquet')
        if not f.exists():urllib.request.urlretrieve(ROOT+f.name,f)
        assert hashlib.sha256(f.read_bytes()).hexdigest()==digest
        for b in pq.ParquetFile(f).iter_batches(256,columns=['submission_id','class','split','clean_review','author'],use_threads=False):
            for r in b.to_pylist():
                group=corpus+':'+str(r['submission_id'])
                split='test' if r['split']=='test' else ('cal' if int(hashlib.sha256(group.encode()).hexdigest(),16)%4==0 else 'fit')
                text=r['clean_review'] or ''
                yield split,group,corpus,hashlib.sha256(' '.join(text.split()).encode()).hexdigest(),signals(text),r['class'],r['author']
def fit(rows):
    x=np.array([r[4] for r in rows]);y=np.array([r[5]!='human' for r in rows],float)
    mean=x.mean(0);sd=x.std(0).clip(.001)
    z=np.column_stack([np.ones(len(x)),((x-mean)/sd).clip(-4,4)])
    weights=np.zeros(z.shape[1])
    for _ in range(14):
        p=1/(1+np.exp(-(z@weights).clip(-35,35)))
        h=z.T@(z*(p*(1-p))[:,None])+np.eye(len(weights))*2
        weights-=np.linalg.solve(h,z.T@(p-y)+2*weights)
    # A constant intercept cancels from the percentile rule.
    return dict(id='rr-1',weights=weights[1:].tolist(),center=mean.tolist(),sd=sd.tolist())
def run(root):
    data=list(load(root))
    hold={r[1] for r in data if r[0]=='test'}
    bad={r[3] for r in data if r[0]=='test'}
    train=[r for r in data if r[0]!='test' and r[1] not in hold and r[3] not in bad and r[4] is not None]
    fitrows=[r for r in train if r[0]=='fit']
    cal=[r for r in train if r[0]=='cal' and r[5]=='human']
    m=fit(fitrows)
    ref=sorted(score(r[4],m) for r in cal)
    m['cut']=ref[math.ceil(.985*len(ref))-1]
    Path('model.json').write_text(json.dumps(m,indent=1)+'\n')
    test=[r for r in data if r[0]=='test']
    predictions=['abstain' if r[4] is None else 'query' if score(r[4],m)>=m['cut'] else 'pass' for r in test]
    counts={}
    for pred,r in zip(predictions,test):
        for k in (r[5],r[5]+' / '+r[2],r[5]+' / '+r[6]):
            counts.setdefault(k,Counter())[pred]+=1
    a=dict(source=ROOT,rows=len(data),fit=len(fitrows),calibration_human=len(cal),test=len(test),test_submissions=len(hold),cut=m['cut'],counts=counts)
    print({k:a[k] for k in a if k!='counts'});print({k:v for k,v in counts.items() if '/' not in k})
    Path('report.json').write_text(json.dumps(a,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':run(Path(sys.argv[1]) if len(sys.argv)>1 else Path('.'))

