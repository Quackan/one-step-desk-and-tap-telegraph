"""Replay only frozen markup. Never follow links."""
import hashlib, html, json, random, re, sys
from pathlib import Path
from collections import Counter
from scan import check,host

raw=Path(sys.argv[1]).read_bytes()
digest=hashlib.sha256(raw).hexdigest()
if digest!='39b7a090dda0ed445cbbadf0b741292ba5f4e12a9c9c9a296a8cffdb1e0593ed':
    raise ValueError('archive has changed, review new markup and exclusions first')

def extract(cell):
    label=' '.join(html.unescape(re.sub('<[^>]+>','',cell)).split())
    urls=[html.unescape(x) for x in re.findall('<a [^>]*href="([^"]+)"',cell)]
    return label,urls

def proxy(h):
    return not h or any(h==p or h.endswith('.'+p) for p in
      ('worldcat.org','issn.org','beallslist.weebly.com','loc.gov','wikipedia.org','nlm.nih.gov','catalogue.bnf.fr'))

book=[]
cases=[]
controls=[]
count=Counter()
for row in re.findall('<tr.*?>(.*?)</tr>',raw.decode(),re.S):
    left,right=re.findall('<td.*?>(.*?)</td>',row,re.S)
    if 'Authentic Journal' in right:
        continue
    count['rows']+=1
    i=count['rows']
    title,urls=extract(right)
    refs=[u for u in urls if not proxy(host(u))]
    if title:
        book.append(dict(title=title,urls=refs,id=i))
    if title and refs:
        count['rows_with_reference']+=1
        controls.append((i,dict(title=title,url=refs[0])))
    label,links=extract(left)
    for u in links:
        count['all_links']+=1
        if title and refs:
            count['comparable']+=1
        cases.append((i,dict(title=label,url=u)))
rng=random.Random(19)
rng.shuffle(book)
rng.shuffle(cases)
for truth,x in cases:
    out=check(book,x)
    if out['verdict'].startswith('possible'):
        count['correct_alert' if truth==out['reference'] else 'wrong_alert']+=1
    elif out['verdict']=='manual review':
        count['manual']+=1
    else:
        count['listed']+=1
for truth,x in controls:
    out=check(book,x)
    count['control_'+out['verdict'].split()[0]]+=1
for key in ('wrong_alert','control_possible','listed'):
    count.setdefault(key,0)
print(json.dumps(dict(sha256=digest,counts=count),indent=2,sort_keys=True))
