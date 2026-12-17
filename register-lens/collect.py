"""Rebuild a compact source snapshot from public metadata. No accounts."""
import subprocess,json,time,csv,re
from pathlib import Path
from urllib.parse import urlsplit, urlencode
from datetime import datetime, timezone

CAT='https://www.scielo.org/download-csv-journals-page-scielo-org/'
HOSTS="""www.scielo.org.ar www.scielo.org.bo www.scielo.br www.scielo.cl www.scielo.org.co www.scielo.sa.cr scielo.sld.cu scielo.senescyt.gob.ec www.scielo.org.mx scielo.iics.una.py www.scielo.org.pe www.scielo.pt www.scielo.org.za scielo.isciii.es www.scielo.edu.uy ve.scielo.org scielo.do scielo.pa""".split()
CODES=dict(zip(HOSTS,'AR BO BR CL CO CR CU EC MX PY PE PT ZA ES UY VE DO PA'.split(),strict=True))
def get(url):
    return subprocess.check_output(['curl','-fsSL','--proto','=https','--max-time','25','--max-filesize','5000000',url])
def roster(path):
    rows={}
    with open(path,encoding='utf-8-sig') as f:
        for x in csv.DictReader(f):
            h=urlsplit(x['scielo_url']).hostname
            if h not in CODES:
                continue
            pid=re.search(r'pid=([^&]+)',x['scielo_url'])[1]
            rows.setdefault((CODES[h],pid),x['journals'])
    return rows
def collect():
    source=Path('collections.csv')
    if not source.exists():
        source.write_bytes(get(CAT))
    index=roster(source)
    Path('roster.txt').write_text(''.join(c+' '+p+'\n' for c,p in sorted(index)),encoding='ascii')
    ids=sorted({p for c,p in index if re.fullmatch(r'\d{4}-\d{3}[\dX]',p)})
    print(len(index),len(ids),flush=True)
    for n in range(0,len(ids),45):
        part=Path('part%04d.json'%n)
        if part.exists(): continue
        query=urlencode({'filter':'issn:'+'|'.join(ids[n:n+45]),'per_page':100,
                         'select':'id,display_name,issn,works_count,counts_by_year,type'})
        time.sleep(1)
        response=json.loads(get('https://api.openalex.org/sources?'+query))
        assert len(response['results'])==response['meta']['count']
        result=[]
        for x in response['results']:
            byyear={str(y['year']):y['works_count'] for y in x['counts_by_year'] if 2022<=y['year']<=2025}
            result.append([x['id'].split('/')[-1],x['display_name'],x['issn'],x['type'],x['works_count'],
                           [byyear.get(str(y),0) for y in range(2022,2026)]])
        part.write_text(json.dumps(result,ensure_ascii=False),encoding='utf8')
        print(datetime.now(timezone.utc).isoformat(),n,len(result),flush=True)
    combined={}
    for n in range(0,len(ids),45):
        for x in json.loads(Path('part%04d.json'%n).read_text(encoding='utf8')):
            combined[x[0]]=x
    Path('sources.json').write_text('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False) for x in combined.values())+'\n]',encoding='utf8')
if __name__=='__main__': collect()
