"""Reproduce the second sample and pooled audit without refitting the algorithm."""
from pathlib import Path
import json,sys
from score import evaluate,NAMES
from weave import weave
from data import get
ADDITIONAL='huang zhou xu wu yang shin choi cho kang jung sharma patel agarwal jain mehta'.split()
def run(root):
    rows=json.loads((root/'author-input.json').read_bytes())
    gold={x:k for k,c in json.loads(get(root,'clusters').read_bytes()).items() for x in c['signature_ids']}
    report={}
    for label,names in [('initial',NAMES),('second',ADDITIONAL),('pooled',NAMES+ADDITIONAL)]:
        d={k:v for k,v in rows.items() if v['last'] in names}
        plain={k:(v['block'],v['first']+v['middle'] if len(v['first']+v['middle'])>1 else k)for k,v in d.items()}
        membership=weave(d)['group']
        scores={}
        for n in ['all']+names:
            part={k:v for k,v in d.items() if n=='all' or v['last']==n}
            scores[n]={algo:evaluate(part,gold,pred) for algo,pred in [('baseline',plain),('graph',membership)]} if part else None
        report[label]=scores
        print(label,scores['all'])
    Path('groups.json').write_text(json.dumps(report,indent=1)+'\n')
if __name__=='__main__':run(Path(sys.argv[1]))

