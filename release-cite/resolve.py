"""Check the registered Handle URL for each candidate release. No repository crawling."""
import http.client,json,time,datetime,urllib.parse,re
from pathlib import Path

def candidate(row):
    version,state,url,kind,collection,child,year,title=row
    return (kind=='Software' and not collection and child and state=='findable'
            and str(url).startswith('https://') and title and year and version
            and re.search('[0-9]',version) and not version.lower().strip() in {'0','n/a','unknown'})

def check(doi,connection):
    path='/api/handles/'+urllib.parse.quote(doi,safe='/')+'?type=URL'
    connection.request('GET',path,headers={'User-Agent':'ReleaseCite/1.0 (scholarly DOI audit)'})
    r=connection.getresponse()
    body=r.read()
    if r.status in [403,429,503]:raise SystemExit('Stop on HTTP '+str(r.status))
    if r.status!=200:return 'HTTP '+str(r.status)
    record=json.loads(body)
    if record.get('responseCode')!=1 or record['handle'].lower()!=doi:return 'Unconfirmed'
    return next((v['data']['value'] for v in record.get('values',[]) if v['type']=='URL'),'Missing URL')

def run(stop=None):
    data=json.loads(Path('metadata.json').read_text())
    target=Path('handles.ndjson')
    done={json.loads(line)[0] for line in target.read_text().splitlines()} if target.exists() else set()
    c=http.client.HTTPSConnection('doi.org',timeout=9)
    failures=0
    with target.open('a',encoding='ascii') as f:
        for key,row in sorted(data.items()):
            if key in done or not candidate(row):continue
            if stop and time.time()>=stop:break
            time.sleep(1.1)
            try:result=check(key,c)
            except (ValueError,OSError,http.client.HTTPException):
                c.close()
                result='Network error'
            failures=0 if result.startswith('https://') else failures+1
            print(json.dumps([key,result,datetime.datetime.now(datetime.timezone.utc).isoformat()]),file=f,flush=True)
            if failures>=4:break
    c.close()
if __name__=='__main__':
    import sys
    run(datetime.datetime.fromisoformat(sys.argv[1]).timestamp() if len(sys.argv)>1 else None)
