"""Freeze the paper cohort and a limited set of public DataCite fields."""
from pathlib import Path
import json,subprocess,time,urllib.parse
CROSS='https://api.crossref.org/journals/2475-9066/works?rows=1000&select=DOI,relation,published&sort=published&order=desc'
def get(url):
    time.sleep(1.1)
    return json.loads(subprocess.check_output(['curl','-fsSL','--max-time','35','--retry','2',url]))
def cohort():
    path=Path('newjoss.json')
    data=json.loads(path.read_bytes()) if path.exists() else get(CROSS)
    out={}
    for x in data['message']['items']:
        paper=x['DOI'].lower()
        if paper in out:raise ValueError('duplicate paper')
        out[paper]=[r['id'].lower() for r in x.get('relation',{}).get('references',[]) if r.get('id-type')=='doi']
    return out
def harvest(papers):
    ids=sorted({i for lst in papers.values() for i in lst})
    records={}
    for n in range(0,len(ids),50):
        batch=ids[n:n+50]
        url='https://api.datacite.org/dois?'+urllib.parse.urlencode({'ids':','.join(batch),'page[size]':len(batch),
            'fields[dois]':'doi,version,state,url,types,titles,publicationYear,relatedIdentifiers'})
        r=get(url)
        if len(r['data'])!=r['meta']['total']:raise ValueError('incomplete page')
        for record in r['data']:
            a=record['attributes']
            k=record['id'].lower()
            if k not in batch or k!=a['doi'].lower():raise ValueError('unexpected response')
            rel={x.get('relationType') for x in a.get('relatedIdentifiers') or []}
            records[k]=[a.get('version'),a.get('state'),a.get('url'),a['types'].get('resourceTypeGeneral'),
                'HasVersion' in rel,'IsVersionOf' in rel,a.get('publicationYear'),(a.get('titles') or [{}])[0].get('title')]
        print(n,len(records),flush=True)
        Path('metadata.json').write_text(json.dumps(records),encoding='utf8')
if __name__=='__main__':
    p=Path('cohort.json')
    if not p.exists():p.write_text(json.dumps(cohort(),indent=1))
    harvest(json.loads(p.read_text()))
