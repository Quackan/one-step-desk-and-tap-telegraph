"""Optional local enrichment. Do not publish personal contact information."""
import json,urllib.parse
from fetch import get
from cite import load,save

def creators(authors):
    for a in authors:
        if a.get('nameType')!='Organizational' and a.get('familyName'):
            yield {'family':a['familyName'],'given':a.get('givenName') or ''}
        elif a.get('name'):
            yield {'literal':a['name']}

def enrich(records):
    for i in range(0,len(records),50):
        chunk=records[i:i+50]
        query=urllib.parse.urlencode({'ids':','.join(x['DOI'] for x in chunk),
                'page[size]':len(chunk),'fields[dois]':'creators,version'})
        data=get('https://api.datacite.org/dois?'+query)['data']
        by_id={r['id'].lower():r['attributes'] for r in data}
        for ref in chunk:
            a=by_id.get(ref['DOI'],{})
            if a.get('version')!=ref['version']:continue
            names=list(creators(a.get('creators') or []))
            if names:ref['author']=names
    return records

if __name__=='__main__':
    lib=enrich(load('software.csl.json'))
    save('credited.csl.json',lib)
    print('Credited',sum('author' in r for r in lib),'of',len(lib))
