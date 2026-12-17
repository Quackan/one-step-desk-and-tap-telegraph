from harvest import PHRASES
import json,re
from pathlib import Path

def records():
    return [json.loads(line) for line in Path('candidates.jsonl').read_text(encoding='utf8').splitlines()]

def cohort():
    groups=set()
    titles=set()
    for r in sorted(records(),key=lambda r:(r[3],r[0])):
        doi,parent,year,date,kind,title=r
        if not 2018<=year<=2025 or str(year)!=date[:4]:continue
        if not any(p in title.lower() for p in PHRASES):continue
        key=re.sub('[^a-z0-9]','',title.lower())
        if parent in groups or key in titles:continue
        groups.add(parent)
        titles.add(key)
        yield r
if __name__=='__main__':
    for i,r in enumerate(cohort()):
        print(i,r[2]%100,r[4][:2],r[5][:95])
