"""Register Lens: local journal index, four years of activity and coverage diagnostics."""
import json, csv, re, sys, unicodedata
from collections import defaultdict,Counter
from pathlib import Path

def key(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',s.casefold()) if c.isalnum())

def valid(pid):
    return bool(re.fullmatch(r'\d{4}-\d{3}[\dX]',pid)) and sum((10 if c=='X' else int(c))*(8-i) for i,c in enumerate(pid.replace('-','')))%11==0

def build(register,sources):
    byid=defaultdict(dict)
    for rec in sources:
        for issn in rec[2]:
            byid[issn][rec[0]]=rec
    attached={}
    reasons={}
    for co,pid in register:
        hits=byid[pid]
        k=co,pid
        if not valid(pid): reasons[k]='invalid'
        elif not hits: reasons[k]='absent'
        elif len(hits)>1: reasons[k]='ambiguous'
        else:
            rec=next(iter(hits.values()))
            if rec[3]!='journal' or rec[4]<=0: reasons[k]='no journal activity'
            else: attached[k]=rec
    used=Counter(r[0] for r in attached.values())
    for k,r in list(attached.items()):
        if used[r[0]]>1:
            reasons[k]='shared source'
            del attached[k]
    return attached,reasons

def report(register,sources,query='',country=''):
    linked,missing=build(register,sources)
    print('Country   Roster   Linked    Recall   Gap    Status')
    successes=0
    for co in sorted({c for c,p in register}):
        total=sum(c==co for c,p in register)
        n=sum(c==co for c,p in linked)
        ok=10*n>=9*total
        successes+=ok
        print(f'{co:8}{total:8}{n:9}{n/total:10.1%}{total-n:6}    {"within 10%" if ok else "below"}')
    print('Linked',len(linked),'of',len(register),'| within 10%',successes,'| gaps',dict(Counter(missing.values())))
    with open('ledger.csv','w',encoding='utf8',newline='') as f:
        w=csv.writer(f)
        w.writerow(['collection','issn','status','openalex','2022','2023','2024','2025'])
        for (co,pid) in sorted(register):
            r=linked.get((co,pid))
            w.writerow([co,pid,missing.get((co,pid),'linked')]+([r[0]]+r[5] if r else ['']*5))
    if query or country:
        print('Collection | ISSN | OpenAlex | title | annual work counts 2022 to 2025')
        for (co,pid),r in sorted(linked.items()):
            if country and co!=country.upper(): continue
            if key(query) in key(' '.join([r[0],r[1],*r[2]])):
                print(co,pid,'https://openalex.org/'+r[0],r[1],r[5],sep=' | ')

if __name__=='__main__':
    register=[tuple(s.split()) for s in Path('roster.txt').read_text().splitlines()]
    assert len(register)==len(set(register))
    sources=json.loads(Path('sources.json').read_text(encoding='utf8'))
    assert len({s[0] for s in sources})==len(sources)
    report(register,sources,*sys.argv[1:])
