"""Build a CSL-JSON cited-software library with an evidence and exception ledger."""
from pathlib import Path
import json,urllib.parse
from resolve import candidate

def assess(links,registry,handles):
    if len(links)!=1:return 'ambiguous or missing link'
    doi=links[0]
    if doi not in registry:return 'missing metadata'
    row=registry[doi]
    if row[4]:return 'concept or collection DOI'
    if row[3]!='Software':return 'resource type needs review'
    if not candidate(row):return 'unconfirmed release'
    if doi not in handles:return 'not yet checked'
    if handles[doi]!=row[2]:return 'resolver mismatch or error'
    return 'ready'

def make(papers,registry,handles):
    library={}
    evidence=[]
    for paper,links in papers.items():
        status=assess(links,registry,handles)
        evidence.append([paper,links,status])
        if status!='ready':continue
        doi=links[0]
        v,_,_,_,_,_,year,title=registry[doi]
        library[doi]={'id':doi,'type':'software','title':title,'version':v,'DOI':doi,
                      'URL':'https://doi.org/'+urllib.parse.quote(doi,safe='/'),
                      'issued':{'date-parts':[[int(year)]]}}
    return list(library.values()),evidence

def load(name):return json.loads(Path(name).read_bytes())
def save(name,obj):Path(name).write_text(json.dumps(obj,indent=1),encoding='utf8')
if __name__=='__main__':
    import collections
    papers=load('cohort.json')
    registry=load('metadata.json')
    handles={d:url for d,url,stamp in map(json.loads,Path('handles.ndjson').read_text().splitlines())}
    library,evidence=make(papers,registry,handles)
    save('software.csl.json',library)
    save('audit.json',evidence)
    summary=dict(collection_size=len(papers),unique_citations=len(library),status=collections.Counter(row[2] for row in evidence))
    save('summary.json',summary)
    print(summary)
