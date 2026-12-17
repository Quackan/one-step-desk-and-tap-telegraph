"""Read public DataCite records, with no keys or writes to external services."""
import json, subprocess, time
from pathlib import Path
from urllib.parse import urlencode
PHRASES=['no effect','no association','no significant difference','does not affect',
         'not associated with','null results','no evidence for','no evidence of',
         'no significant effect','no correlation','did not affect','did not improve',
         'does not improve','no difference','no significant association','no impact',
         'not significantly associated','null findings','not correlated with',
         'no significant correlation','no detectable effect','not significantly different']
def fetch():
    q='titles.title:('+' OR '.join('"'+p+'"' for p in PHRASES)+')'
    params={'query':q,'prefix':'10.5281','page[size]':100,'sort':'-created'}
    collected={}
    for page in range(1,61):
        params['page[number]']=page
        url='https://api.datacite.org/dois?'+urlencode(params)
        cache=Path('dc-%03d.json'%page)
        if cache.exists():
            records=json.loads(cache.read_text(encoding='utf8'))
        else:
            time.sleep(.65)
            result=json.loads(subprocess.check_output(['curl','-fsSL','--max-time','35','--max-filesize','8000000',url]))
            records=[]
            for x in result['data']:
                a=x['attributes']
                rel=a.get('relatedIdentifiers') or []
                if any(t.get('relationType')=='HasVersion' for t in rel):continue
                parent=next((t['relatedIdentifier'] for t in rel if t.get('relationType')=='IsVersionOf' and t['relatedIdentifier'].lower().startswith('10.5281/zenodo.')),x['id'])
                records.append([x['id'],parent,a['publicationYear'],(a['registered'] or '')[:10],a['types']['resourceTypeGeneral'],a['titles'][0]['title']])
            print(page,result['meta']['total'],len(records),flush=True)
            records=dict(rows=records,total=result['meta']['total'])
            cache.write_text(json.dumps(records,ensure_ascii=False),encoding='utf8')
        for row in records['rows']: collected[row[0]]=row
        if page*100>=records['total']:break
    else:raise RuntimeError('increase page limit after review')
    with open('candidates.jsonl','w',encoding='utf8') as f:
        for k,row in sorted(collected.items()):
            if row[3] and row[3]<'2026-12-18':print(json.dumps(row,ensure_ascii=False),file=f)
if __name__=='__main__': fetch()
