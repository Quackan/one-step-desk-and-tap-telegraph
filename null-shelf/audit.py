"""Repeat the growth screen for every rising OpenAlex group, requiring a literal title match."""
from harvest import *
from collections import Counter
import re,hashlib

def check():
    groups=json.loads(Path('journals.json').read_text())
    fields=[k for k,x in groups.items() if x['2018'][0]<x['2022'][0]]
    data={}
    for y in (2018,2022):
        base=f'type:article,has_doi:true,primary_location.source.type:journal,from_publication_date:{y}-01-01,to_publication_date:{y+3}-12-31'
        phrase=' OR '.join('"'+p+'"' for p in PHRASES)
        url='https://api.openalex.org/works?'+urlencode({'filter':base+',title.search:'+phrase,'group_by':'primary_topic.field.id','per_page':100})
        result=json.loads(subprocess.check_output(['curl','-fsSL','--max-time','25',url]))
        ids=[x['key'].split('/')[-1] for x in result['group_by'] if x['key_display_name'] in fields]
        if len(ids)!=len(fields):raise ValueError(ids)
        count=Counter()
        seen=set()
        for page in range(1,20):
            f=base+',primary_topic.field.id:'+'|'.join(ids)+',title.search:'+phrase
            u='https://api.openalex.org/works?'+urlencode({'filter':f,'select':'doi,title,primary_topic','page':page,'per_page':100})
            time.sleep(.65)
            response=json.loads(subprocess.check_output(['curl','-fsSL','--max-time','25',u]))
            for r in response['results']:
                t=(r['title'] or '').lower()
                if not any(re.search(r'\b'+p+r'\b',t) for p in PHRASES):continue
                key=r['doi'].lower()
                if key in seen:continue
                seen.add(key)
                k=r['primary_topic']['field']['display_name']
                count[k]+=1
                data[key]=[y,k]
            if page*100>=response['meta']['count']:break
        else:raise ValueError('page limit')
        print(y,count,flush=True)
    with open('checklist.jsonl','w',encoding='utf8') as f:
        for k,v in sorted(data.items()):print(json.dumps([k]+v),file=f)
if __name__=='__main__':check()
