"""Build or extend a local registry. No accounts or credentials required."""
from pathlib import Path
from urllib.parse import urlsplit
import json,re,sys,subprocess,csv
from datetime import datetime,timezone
from collections import Counter
from resolve import verify
from harvest import PHRASES
FIELDS=dict(A='Astronomy',E='Ecology',G='Earth and environment',H='Human behavior')
def validate(rows):
    seen=set()
    groups=set()
    titles=set()
    for r in rows:
        pid=r['doi']
        if not re.fullmatch(r'10\.5281/zenodo\.\d+',pid):raise ValueError('provider')
        key=re.sub('[^a-z0-9]','',r['title'].lower())
        if pid in seen or r['parent'] in groups or key in titles:raise ValueError('duplicate')
        if r['field'] not in FIELDS:raise ValueError('field')
        if not any(s in r['title'].lower() for s in PHRASES):raise ValueError('no candidate phrase')
        if urlsplit(r['url']).hostname!='zenodo.org':raise ValueError('host')
        seen.add(pid)
        groups.add(r['parent'])
        titles.add(key)

def intake(doi,field,topic):
    url=verify(doi)
    record=json.loads(subprocess.check_output(['curl','-fsS','--max-time','20',
                      'https://api.datacite.org/dois/'+doi]))['data']
    if record['id'].lower()!=doi:raise ValueError('wrong record')
    a=record['attributes']
    rel=a.get('relatedIdentifiers') or []
    if any(v['relationType']=='HasVersion' for v in rel):raise ValueError('use a version DOI')
    parent=next((t['relatedIdentifier'] for t in rel if t['relationType']=='IsVersionOf' and
                 t['relatedIdentifier'].lower().startswith('10.5281/zenodo.')),doi)
    return dict(doi=doi,parent=parent,year=a['publicationYear'],registered=a['registered'][:10],
                kind=a['types']['resourceTypeGeneral'],title=a['titles'][0]['title'],
                field=field,topic=topic,url=url,checked=datetime.now(timezone.utc).isoformat())

def report(rows):
    counts=Counter((r['field'],r['year']>=2022) for r in rows if 2018<=r['year']<=2025 and
                   str(r['year'])==r['registered'][:4])
    return {k:[counts[k,False],counts[k,True]] for k in FIELDS}

def build(rows):
    validate(rows)
    import html
    output=[]
    for r in sorted(rows,key=lambda r:r['registered'],reverse=True):
        field=FIELDS[r['field']]
        output.append('<article data-field="'+r['field']+'"><small>'+field+' · '+
                      html.escape(r['kind'])+' · '+str(int(r['year']))+'</small><h2>'+
                      html.escape(r['topic'])+'</h2><p>'+html.escape(r['title'])+
                      '</p><a href="https://doi.org/'+r['doi']+'">'+r['doi']+'</a></article>')
    template=Path('template.html').read_text(encoding='utf8')
    Path('index.html').write_text(template.replace('<!--cards-->','\n'.join(output)),encoding='utf8')
    print(len(rows),'records. Counts for 2018–21 then 2022–25:',report(rows))

def read(path):
    return [json.loads(l) for l in Path(path).read_text(encoding='utf8').splitlines() if l.strip()]
if __name__=='__main__':
    rows=read('registry.jsonl')
    extras=Path('local.jsonl')
    if extras.exists(): rows+=read(extras)
    if len(sys.argv)>1:
        if len(sys.argv)!=5 or sys.argv[1]!='add':sys.exit('add DOI FIELD "Short subject"')
        item=intake(*sys.argv[2:])
        validate(rows+[item])
        print(json.dumps(item,ensure_ascii=False,indent=2))
        if input('Reviewed title, source, field and distinct finding? Type add to include locally: ')=='add':
            with extras.open('a',encoding='utf8') as f:print(json.dumps(item),file=f)
            rows.append(item)
    build(rows)
