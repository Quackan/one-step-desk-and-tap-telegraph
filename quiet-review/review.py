"""Review conversational AI disclosure with a length-matched reference set. Python 3.10+."""
import os
for env in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[env]='1'
import argparse,bisect,collections,csv,hashlib,json,math,pathlib,re,sys,urllib.request
HERE=pathlib.Path(__file__).resolve().parent
SOURCE='https://huggingface.co/datasets/NicolaiSivesind/ChatGPT-Research-Abstracts/resolve/07857e2a97571ab553421ed645ef470bef6fa05c/research_abstracts-final.csv'
SHA='2f35d70de6d9f23c824dfef2d15917da0e17bfffc3a5e3e8d2c9f33ef0cf5fe2'
MARKERS='a an the and as by for from have has in into is it of on that this these their to with we our they its such which also while using based paper study present propose results findings demonstrate significant potential important insights impact further research analysis approach methods provides understanding challenges various overall however additionally moreover aim examined suggests showed shows'.split()
BANDS=['50-149','150-249','250-500']
def extract(text):
    # Use only the submitted abstract. No title, record length fields, affiliation or model metadata.
    s=' '.join(text.lower().split())
    tok=re.findall('[a-z]+',s); n=len(tok)
    if n<50 or n>500:return None
    counts=collections.Counter(tok)
    sentences=[q.strip() for q in re.split(r'[.!?] +',s) if q.strip()]
    lengths=[len(q.split()) for q in sentences]
    mean=sum(lengths)/len(lengths)
    starts=[q.split()[0] for q in sentences]
    out=[100*counts[k]/n for k in MARKERS]
    out+=[100*s.count(c)/n for c in [',',':','%','(', '-', '/', ';']]
    out+=[len(set(tok))/n,mean,math.sqrt(sum((m-mean)**2 for m in lengths)/len(lengths)),
          len(set(starts))/len(starts),sum(len(t)>=9 for t in tok)/n,
          sum(1 for t in tok if t.endswith('ing'))/n,
          sum(1 for t in tok if t.endswith('ed'))/n]
    return BANDS[int(n>=150)+int(n>=250)],out
def risk(v,m):
    z=[max(-4,min(4,(x-u)/s)) for x,u,s in zip(v,m['mu'],m['scale'])]
    return round(m['intercept']+math.fsum(w*x for w,x in zip(m['beta'],z)),6)
def decide(band,v,m):
    a=m['calibration'][band]
    rank=1+len(a)-bisect.bisect_left(a,risk(v,m))
    return rank/(len(a)+1)
def review(text,m):
    row=extract(text)
    if row is None:return dict(result='abstain',why='Requires 50 to 500 English letter tokens in a research abstract.')
    band,v=row
    p=decide(band,v,m)
    return {'result':'review disclosure' if p<=.01 else 'no flag','band':band,
            'reference_tail_fraction':round(p,6),'reference_count':len(m['calibration'][band]),
            'note':'The fraction ranks this style among reference abstracts. It is not an AI probability. Never reject, penalize or accuse based on this result.',
            'follow_up':'Ask every author the same question about drafting and editing. Check the statement with a second reader before any action.'}
def ci(k,n):
    z=1.96; p=k/n; d=1+z*z/n; mid=(p+z*z/(2*n))/d
    delta=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [round(max(0,mid-delta),5),round(min(1,mid+delta),5)]
def audit(records):
    fp=sum(y==0 and flag for y,flag in records)
    tp=sum(y==1 and flag for y,flag in records)
    a=sum(y==0 for y,_ in records); b=len(records)-a
    return dict(human=a,generated=b,FP=fp,TN=a-fp,TP=tp,FN=b-tp,
                human_flag_rate=round(fp/a,5),human_Wilson95=ci(fp,a),
                generated_recall=round(tp/b,5),recall_Wilson95=ci(tp,b))
def fetch(path):
    if not path.exists():
        with urllib.request.urlopen(SOURCE,timeout=120) as f:data=f.read()
        if hashlib.sha256(data).hexdigest()!=SHA:raise ValueError('source checksum failed')
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA:raise ValueError('input checksum failed')
def fit(path):
    import numpy as np
    fetch(path)
    splits=[[],[],[]]
    abstain=[[0,0] for _ in splits]
    groups=[set() for _ in splits]
    seen=set()
    with path.open(encoding='utf8',newline='') as f:
        for row in csv.DictReader(f):
            title=' '.join(row['title'].lower().split())
            ix=int(hashlib.sha256(title.encode()).hexdigest()[:8],16)%10
            part=0 if ix<6 else 1 if ix<8 else 2
            groups[part].add(title)
            for y,k in enumerate(['real_abstract','generated_abstract']):
                normalized=' '.join(row[k].lower().split())
                key=hashlib.sha256(normalized.encode()).digest()
                if key in seen:continue
                seen.add(key)
                v=extract(normalized)
                if v is None:abstain[part][y]+=1
                else:splits[part].append((y,*v))
    assert not any(groups[i]&groups[j] for i in range(3) for j in range(i))
    X=np.asarray([v for _,_,v in splits[0]])
    y=np.asarray([y for y,_,_ in splits[0]])
    mu=X.mean(axis=0); scale=X.std(axis=0).clip(.00001,None)
    x=np.column_stack([np.ones(len(y)),np.clip((X-mu)/scale,-4,4)])
    w=np.zeros(x.shape[1]);penalty=np.eye(len(w))*35;penalty[0,0]=0
    for _ in range(14):
        p=1/(1+np.exp(-np.clip(x@w,-40,40)))
        h=x.T@((p*(1-p))[:,None]*x)+penalty
        step=np.linalg.solve(h,x.T@(p-y)+penalty@w)
        w-=step
        if np.max(np.abs(step))<1e-8:break
    m=dict(mu=mu.tolist(),scale=scale.tolist(),intercept=float(w[0]),beta=w[1:].tolist())
    m['calibration']={b:sorted(risk(v,m) for y,band,v in splits[1] if not y and band==b) for b in BANDS}
    test=[(y,band,decide(band,v,m)<=.01) for y,band,v in splits[2]]
    r={'titles_per_split':list(map(len,groups)),'test_abstentions_human_generated':abstain[2],
       'calibration_size':{b:len(v) for b,v in m['calibration'].items()},
       'tested':audit([(y,f) for y,b,f in test]),
       'by_length':{q:audit([(y,f) for y,b,f in test if b==q]) for q in BANDS}}
    print(json.dumps(r,indent=2))
    for name,obj in [('model',m),('audit',r)]:
        (HERE/(name+'.json')).write_text(json.dumps(obj,sort_keys=True,indent=1)+'\n',encoding='utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--audit',type=pathlib.Path);a=p.parse_args()
    if a.audit:fit(a.audit)
    else:print(json.dumps(review(sys.stdin.read(),json.loads((HERE/'model.json').read_text())),indent=2))

