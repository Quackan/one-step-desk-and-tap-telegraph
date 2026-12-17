"""Cross-family bibliographic pair classification. Leave surnames out, never feed signature identifiers into the model."""
import collections,itertools,sys,json,math,hashlib
from pathlib import Path
import numpy as np,cv2 as cv
from score import NAMES
from data import get
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
def groupfold(name):
    return int(hashlib.sha256(name.encode()).hexdigest(),16)%5
def features(d):
    group=collections.defaultdict(list)
    for k,v in d.items():
        group[v['block']].append(k)
    for members in group.values():
        summary={}
        for i in members:
            a=d[i]
            name=a['first']+a['middle']
            if len(name)>=2:summary.setdefault(name,[]).append(i)
        for name,ids in summary.items():
            records={i:d[i] for i in ids}
            co={i:set(a['co']) for i,a in records.items()}
            org={i:set(a['org']) for i,a in records.items()}
            words={i:set(a['title']) for i,a in records.items()}
            counts=collections.Counter(c for cs in co.values() for c in cs)
            orgcount=collections.Counter(c for cs in org.values() for c in cs)
            def friends(i):return {j for j in ids if i!=j and (co[i]&co[j] or org[i]&org[j])}
            links={i:friends(i) for i in ids}
            for i,j in itertools.combinations(ids,2):
                a,b=d[i],d[j]
                overlap=co[i]&co[j]
                shared=links[i]&links[j]
                union=links[i]|links[j]
                yield i,j,[len(name),len(ids),a['middle']==b['middle'],bool(org[i]&org[j]),bool(org[i] and org[j]),len(overlap),len(co[i]|co[j]),len(words[i]&words[j]),max(len(words[i]),len(words[j])),int(a['venue']==b['venue'] and bool(a['venue'])),abs(int(a['year'])-int(b['year'])),min([counts[k] for k in overlap] or [0]),min([orgcount[k] for k in org[i]&org[j]] or [0]),len(shared),len(union),len(shared)/max(1,len(union)),min(len(links[i]),len(links[j])),max(len(links[i]),len(links[j]))]
def train(x,y):
    if len(set(y.tolist()))<2:raise ValueError('Need positive and negative examples')
    cv.setRNGSeed(114)
    m=cv.ml.RTrees_create(); m.setMaxDepth(12);m.setMinSampleCount(12)
    m.setTermCriteria((cv.TERM_CRITERIA_MAX_ITER,36,0))
    m.train(x,cv.ml.ROW_SAMPLE,y);return m
def stats(t,p,tot):
    tp=int(np.sum(t&p));fp=int(p.sum())-tp;fn=int(tot)-tp
    return dict(tp=tp,fp=fp,fn=fn,f1=round(2*tp/max(1,2*tp+fp+fn),6))
def run(root):
    all_data=json.loads((root/'author-input.json').read_bytes())
    d={k:v for k,v in all_data.items() if v['last'] in NAMES}
    labels={k:i for i,v in json.loads(get(root,'clusters').read_bytes()).items() for k in v['signature_ids']}
    keys=[];feats=[]
    for i,j,x in features(d):
        assert d[i]['last']==d[j]['last']
        keys.append((i,j));feats.append(x)
    x=np.float32(feats)
    y=np.int32([int(labels[i]==labels[j]) for i,j in keys])
    names=np.array([d[i]['last'] for i,j in keys])
    folds=np.array([groupfold(n) for n in names])
    pred=np.zeros(len(y),np.int32)
    for f in sorted(set(folds)):
        keep=folds!=f
        model=train(x[keep],y[keep])
        pred[~keep]=model.predict(x[~keep])[1].ravel().astype(np.int32)
    report={}
    for n in ['all']+NAMES:
        indices=np.arange(len(names)) if n=='all' else np.flatnonzero(names==n)
        same=collections.Counter(labels[i] for i,v in d.items() if n=='all' or v['last']==n)
        total=sum(k*(k-1)//2 for k in same.values())
        report[n]=stats(y[indices],pred[indices],total)
        print(n,report[n])
    Path('pair-results.json').write_text(json.dumps(report,indent=1)+'\n')
    train(x,y).save(str(root/'matches.xml'))
if __name__=='__main__':run(Path(sys.argv[1]))

