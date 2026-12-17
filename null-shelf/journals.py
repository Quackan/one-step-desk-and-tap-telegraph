"""Sensitivity analysis only. This panel counts title hits, never validated nulls."""
from harvest import PHRASES,json,subprocess,Path,urlencode,time

def group(y,match):
    base=f'type:article,has_doi:true,primary_location.source.type:journal,from_publication_date:{y}-01-01,to_publication_date:{y+3}-12-31'
    if match:base+=',title.search:'+' OR '.join('"'+p+'"' for p in PHRASES)
    u='https://api.openalex.org/works?'+urlencode({'filter':base,'group_by':'primary_topic.field.id','per_page':100})
    time.sleep(.6)
    data=json.loads(subprocess.check_output(['curl','-fsSL','--max-time','30',u]))
    return {r['key_display_name']:r['count'] for r in data['group_by']}

if __name__=='__main__':
    results={}
    for y in (2018,2022):
        hits=group(y,True)
        total=group(y,False)
        for k,v in total.items():
            results.setdefault(k,{})[str(y)]=[hits.get(k,0),v]
    Path('journals.json').write_text(json.dumps(results,indent=2,sort_keys=True))
    for k in ['Agricultural and Biological Sciences','Physics and Astronomy','Environmental Science','Earth and Planetary Sciences','Psychology']:
        print(k,results[k])
