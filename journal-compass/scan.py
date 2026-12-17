"""Offline editorial triage. No requests to submitted URLs."""
import json, sys, re, unicodedata as ud
from urllib.parse import urlsplit
from datetime import datetime, timezone

def host(url):
    try:
        if any(c.isspace() or ord(c)<32 or c=='\\' for c in url):
            return None
        u=urlsplit(url)
        if u.scheme not in ('http','https') or u.username is not None or u.port not in (None,80,443):
            return None
        h=u.hostname.lower().removesuffix('.')
        if not h.isascii() or '.' not in h or len(h)>253:
            return None
        if all(re.fullmatch('[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?',x) for x in h.split('.')):
            return h
    except (ValueError,AttributeError,TypeError):
        pass
    return None

def tokens(title):
    title=re.sub(r'\s*\([^)]+\)\s*$','',title)
    s=''.join(c for c in ud.normalize('NFKD',title.casefold()) if not ud.combining(c))
    return set(re.findall(r'[^\W_]+',s))-set('journal the of and or here international for de'.split())

def identity(book,item):
    if item.get('issn'):
        hits=[r for r in book if item['issn'] in r.get('issns',[])]
        if len(hits)!=1:
            return None,'missing or ambiguous ISSN in roster'
        if tokens(item.get('title','')) and not tokens(item['title']) & tokens(hits[0]['title']):
            return None,'title and ISSN conflict'
        return hits[0],'ISSN'
    a=tokens(item.get('title',''))
    if not a:
        return None,'no distinctive title'
    scores=[]
    for r in book:
        b=tokens(r['title'])
        if a==b:
            score=1
        elif (a<b or (b<a and len(b)>=2)) and sum(map(len,a&b))>=7:
            score=.8
        else:
            score=len(a&b)/len(a|b)
        scores.append((score,r))
    scores.sort(key=lambda p:-p[0])
    if not scores or scores[0][0]<.75 or (len(scores)>1 and scores[0][0]-scores[1][0]<.10):
        return None,'weak or ambiguous title'
    return scores[0][1],'title similarity %.2f'%scores[0][0]

FIELDS=('interest','misleading','editorial','opacity','solicitation')
def rubric(evidence):
    details={}
    for k in FIELDS:
        e=evidence.get(k,{})
        if e.get('finding') in ('yes','no') and all(str(e.get(x) or '').strip() for x in ('source','reason')):
            details[k]={x:e[x] for x in ('finding','source','reason')}
        else:
            details[k]={'finding':'unknown','reason':'needs sourced finding with rationale'}
    interest,*rest=[details[k]['finding'] for k in FIELDS]
    if interest=='yes' and 'yes' in rest:
        result='pattern supported for editorial review'
    elif interest=='no' or all(s=='no' for s in rest):
        result='pattern not established on submitted evidence'
    else:
        result='insufficient evidence'
    return {'assessment':result,'criteria':details}

def check(book,item):
    r,why=identity(book,item)
    h=host(item.get('url',''))
    trusted={host(x) for x in r['urls']} - {None} if r else set()
    if not h or not trusted:
        verdict='manual review'
    elif h in trusted:
        verdict='listed host only'
    else:
        verdict='possible clone: verify migration with publisher before submitting'
    return dict(verdict=verdict,observed_host=h,reference_hosts=sorted(trusted),
                reference=r.get('id') if r else None,match_basis=why,
                source=r.get('source') if r else None,consensus=rubric(item.get('evidence',{})))

if __name__=='__main__':
    data=json.load(sys.stdin)
    for i,x in enumerate(data['inbox']):
        print(json.dumps(dict(index=i,checked=datetime.now(timezone.utc).isoformat(),
                              received=x.get('received'),**check(data['roster'],x))))
