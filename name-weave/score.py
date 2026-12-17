from pathlib import Path
import json,sys,collections,itertools
from weave import weave
from data import get
NAMES='chen wang zhang li liu kim lee park gupta kumar singh'.split()
def evaluate(d,labels,pred):
    tp=fp=fn=0
    choose=lambda n:n*(n-1)//2
    same=lambda ns:sum(choose(n) for n in collections.Counter(ns).values())
    tp=same((pred[i],labels[i]) for i in d)
    fp=same(pred[i] for i in d)-tp
    fn=same(labels[i] for i in d)-tp
    return dict(records=len(d),blocks=len({d[k]['block'] for k in d}),true_pairs=tp,wrong_links=fp,missed_links=fn,precision=round(tp/max(1,tp+fp),5),recall=round(tp/max(1,tp+fn),5),f1=round(2*tp/max(1,2*tp+fp+fn),5))
def run(root):
    all_records=json.loads((root/'author-input.json').read_bytes())
    data={k:v for k,v in all_records.items() if v['last'] in NAMES}
    base={k:(v['block'],v['first']+v['middle'] if len(v['first']+v['middle'])>1 else k)for k,v in data.items()}
    pred=weave(data)
    labels={key:k for k,v in json.loads(get(root,'clusters').read_bytes()).items() for key in v['signature_ids']}
    scores={}
    for name in ['all']+NAMES:
        d={k:v for k,v in data.items() if name=='all' or v['last']==name}
        scores[name]={n:evaluate(d,labels,assignment) for n,assignment in [('plain',base),('weave',pred['group'])]}
        print(name,scores[name]['plain']['f1'],scores[name]['weave']['f1'])
    print(scores['all'])
    Path('results.json').write_text(json.dumps(scores,indent=1)+'\n')
if __name__=='__main__':run(Path(sys.argv[1]))

