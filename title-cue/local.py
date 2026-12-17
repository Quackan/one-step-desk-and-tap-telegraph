"""Independent out-of-fold predictions from a journal's own catalogue."""
from pathlib import Path
import hashlib,json,math,sys,statistics
from collections import Counter
from get_data import ISSNS
from cue import clean,signal,features,intake
from measure import records
def fit_local(rows):
    n=Counter(r[2] for r in rows)
    c=[Counter(),Counter()]
    for j,title,y in rows:c[y].update(features(title))
    weights={}
    for k in sorted(set(c[0])|set(c[1])):
        neg,pos=c[0][k],c[1][k]
        if pos+neg<3:continue
        raw=math.log((pos+4*n[1]/len(rows))*n[0]/((neg+4*n[0]/len(rows))*n[1]))
        if abs(raw)>=.15:weights[k]=round(max(-1.8,min(1.8,raw)),6)
    return weights
def fold(t):
    return int(hashlib.sha256(t.encode()).hexdigest(),16)%5
def run(rows):
    table={};models={}
    for issn in ISSNS:
        group=[r for r in rows if r[0]==issn]
        counts=Counter(tp=0,fp=0,tn=0,fn=0);cuts=[]
        for i in range(5):
            test=[r for r in group if fold(r[1])==i]
            cal=[r for r in group if fold(r[1])==(i+1)%5 and not r[2]]
            train=[r for r in group if fold(r[1]) not in (i,(i+1)%5)]
            assert not set(train)&set(test) and not set(cal)&set(test)
            w=fit_local(train)
            ref=sorted(signal(t,w)[0] for _,t,_ in cal)
            cut=ref[math.ceil(.95*len(ref))-1];cuts.append(cut)
            preds=[signal(t,w)[0]>cut for _,t,_ in test]
            for p,(_,_,y) in zip(preds,test):counts[('t' if p==bool(y) else 'f')+('p' if p else 'n')]+=1
        table[issn]=dict(counts)
        # Final downloadable model retains one fixed calibration partition.
        w=fit_local([r for r in group if fold(r[1])!=0])
        ref=sorted(signal(t,w)[0] for _,t,y in group if fold(t)==0 and not y)
        models[issn]=dict(weights=w,cut=ref[math.ceil(.95*len(ref))-1])
    return dict(by_issn=table,pooled={k:sum(c[k] for c in table.values())for k in ('tn','fp','fn','tp')}),models
if __name__=='__main__':
    if sys.argv[1]=='fit':
        table,models=run(records(Path(sys.argv[2])))
        print(table)
        Path('local-scores.json').write_text(json.dumps(table,indent=1)+'\n')
        Path('profiles.json').write_text(json.dumps(models,sort_keys=True)+'\n')
    else:
        if sys.argv[1] not in ISSNS:sys.exit('Supply a listed ISSN. No default domain is assumed.')
        print(json.dumps(intake(sys.stdin.read(),json.loads(Path(__file__).with_name('profiles.json').read_text())[sys.argv[1]]),indent=2))

