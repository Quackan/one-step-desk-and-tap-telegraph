"""Leave one entire journal out. No paper-level data are written to reports."""
import csv,json,re,hashlib,sys
from pathlib import Path
from collections import Counter,defaultdict
from get_data import ISSNS
from cue import clean,fit,signal
def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def records(path):
    blocked=set();known=set()
    with (path/'watch.csv').open(encoding='utf-8-sig') as src:
        for r in csv.DictReader(src):
            doi=r['OriginalPaperDOI'].lower().strip()
            blocked.add(doi);blocked.add(r['RetractionDOI'].lower().strip())
            if r['RetractionNature']=='Retraction' and 'Paper Mill' in r['Reason'].split(';'):known.add(doi)
    seen=Counter()
    rows=[]
    for issn,j in ISSNS.items():
        data=json.loads((path/(issn+'.json')).read_bytes())['message']['items']
        for r in data:
            doi=r['DOI'].lower()
            if not r.get('title') or r.get('update-to') or r['container-title'][0]!=j:continue
            t=clean(r['title'][0])
            if not doi.startswith('10.1155/2022/'):continue
            if doi in known:
                y=1
                t=re.sub(r'^(?:retracted|retraction)\s+','',t)
            elif doi not in blocked:y=0
            else:continue
            if len(t.split())<4 or re.search(r'\b(retracted|retraction|correction|corrigendum|erratum|withdrawn|notice|editorial|concern)\b',t):continue
            seen[t]+=1
            rows.append((issn,t,y))
    return [r for r in rows if seen[r[1]]==1]
def evaluate(rows):
    report={}
    for j in ISSNS:
        train=[r for r in rows if r[0]!=j]; test=[r for r in rows if r[0]==j]
        assert not {r[1] for r in train}&{r[1] for r in test}
        model=fit(train)
        pred=[int(signal(t,model['weights'])[0]>model['cut'])for _,t,_ in test]
        report[j]={name:sum(int(y==a and b==guess) for (_,_,y),guess in zip(test,pred)) for a,b,name in [(0,0,'tn'),(0,1,'fp'),(1,0,'fn'),(1,1,'tp')]}
    total={k:sum(row[k] for row in report.values()) for k in ('tp','tn','fp','fn')}
    return dict(by_held_out_issn=report,pooled=total)
if __name__=='__main__':
    path=Path(sys.argv[1]);rows=records(path);out=evaluate(rows)
    print(len(rows),out)
    out['source_hashes']={file:sha(path/file) for file in ['watch.csv']+[j+'.json' for j in ISSNS]}
    out['title_and_label_digest']=hashlib.sha256(json.dumps(sorted(rows)).encode()).hexdigest()
    Path('validation.json').write_text(json.dumps(out,indent=1)+'\n')
    Path('model.json').write_text(json.dumps(fit(rows),indent=1)+'\n')

