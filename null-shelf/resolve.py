"""Independently verify routing without visiting deposition targets."""
import json,subprocess,time,re
from pathlib import Path
from urllib.parse import urlsplit
from cohort import cohort
from datetime import datetime,timezone

def verify(doi):
    if not re.fullmatch(r'10\.5281/zenodo\.\d+',doi): raise ValueError('unexpected DOI')
    reply=json.loads(subprocess.check_output(['curl','-fsS','--max-time','14',
              'https://doi.org/api/handles/'+doi+'?type=URL']))
    if reply['responseCode']!=1 or reply['handle'].lower()!=doi:raise ValueError('handle mismatch')
    targets=[v['data']['value'] for v in reply['values'] if v['type']=='URL']
    if len(targets)!=1: raise ValueError('ambiguous routing')
    u=urlsplit(targets[0])
    if u.hostname!='zenodo.org' or u.path.strip('/') not in ['record/'+doi.split('.')[-1],'records/'+doi.split('.')[-1],'doi/'+doi]:
        raise ValueError('unexpected target')
    return targets[0]

if __name__=='__main__':
    catalog={r[0]:r for r in cohort()}
    for line in Path('choices.txt').read_text().splitlines():
        key,field,topic=line.split(' ',2)
        doi,parent,year,date,kind,title=catalog[key]
        path=Path('checked-'+doi.split('.')[-1]+'.json')
        if path.exists():continue
        time.sleep(.6)
        try:
            url=verify(doi)
        except Exception as e:
            print(key,str(e)[:100],flush=True)
            continue
        row=dict(doi=doi,parent=parent,year=year,registered=date,kind=kind,title=title,
                 field=field,topic=topic,url=url,checked=datetime.now(timezone.utc).isoformat())
        path.write_text(json.dumps(row,ensure_ascii=False),encoding='utf8')
        print(doi,flush=True)
