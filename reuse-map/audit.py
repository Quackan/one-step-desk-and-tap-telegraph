"""Check emitted edges against raw source pairs by a second parsing path."""
import csv,json,sqlite3,re
from mapdata import key

db=sqlite3.connect('reuse.sqlite')
truth=set()
direct=set()
rows=0
with open('PAPERS.csv',encoding='utf8',newline='') as f:
    for r in csv.DictReader(f):
        if r['RIS_TYPE']!='JOUR':continue
        rows+=1
        for study in re.findall('[0-9]+',r['STUDY_NUMS']):
            pair=int(r['REF_ID']),int(study)
            truth.add(pair)
            if study==str(int(study)):direct.add(pair)
with open('STUDIES.csv',encoding='utf8',newline='') as f:
    catalog={(int(r['STUDY']),r['DOI'].lower()) for r in csv.DictReader(f)}
seen=set()
with open('links.ndjson',encoding='utf8') as f:
    for line in f:
        edge=json.loads(line)
        pair=int(edge['source'].split(':')[1]),int(edge['target'].split(':')[1])
        assert pair in truth and pair not in seen
        assert (pair[1],edge['catalog_doi']) in catalog
        assert edge['source_rows']
        seen.add(pair)
assert truth==set(db.execute('SELECT ref,study FROM links'))
assert seen==set(db.execute('SELECT ref,study FROM links WHERE catalog_doi IS NOT NULL'))
def result(t,s):
    return dict(total=len(t),mapped=len(s),pct=round(100*len(s)/len(t),2))
summary={'journal_rows':rows,'distinct_pairs':result(truth,seen),'padded_only_rescued':len(seen-direct),
         'fully_mapped_publications':result({p for p,k in truth},{p for p,k in truth}-{p for p,k in truth-seen}),
         'unresolved':len(truth-seen),'out_of_sample_pairs':len(seen-truth)}
assert key(' 00014 ')==14
for bad in ['0','14.2','14x','-14','']:
    try:key(bad)
    except ValueError:continue
    raise AssertionError()
print(summary)
with open('metrics.json','w') as f:json.dump(summary,f,indent=2)
