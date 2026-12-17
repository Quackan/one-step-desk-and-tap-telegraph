"""PairProof • Quackan. Python 3.10+, offline. No registry write operations."""
from pathlib import Path
from collections import defaultdict
import argparse, json, math, re, unicodedata, xml.etree.ElementTree as ET

HERE=Path(__file__).resolve().parent
NS='https://www.crossref.org/relations.xsd'
MIN_SCORE=.72
MIN_TITLE=.70
MARGIN=.08

def split_words(s):
    s=unicodedata.normalize('NFKD',s.casefold())
    s=''.join(c if c.isalnum() else ' ' for c in s if not unicodedata.combining(c))
    return s.split()

def features(row):
    words=split_words(row['title'])
    s=" ".join(words)
    return (set(words),{s[i:i+3] for i in range(len(s)-2)},set(row['families']),row['year'])

def dice(a,b):
    return 2*len(a&b)/max(1,len(a)+len(b))

def similarity(left,right):
    u,grams,a,y=left
    v,other,b,z=right
    overlap=len(a&b)
    if not overlap or min(len(u),len(v))<3:return None
    if y and z and not -1 <= z-y <= 10:return None
    token_sim=len(u&v)/math.sqrt(len(u)*len(v))
    title=.65*token_sim+.35*dice(grams,other)
    people=dice(a,b)
    return (.75*title+.25*people,title,people,overlap)

def acronyms(title):
    if title.isupper():return set()
    return set(re.findall(r'\b[A-Z][A-Z0-9]{2,}\b',title))

def match(catalog,guard=True):
    """No DOI, known links, labels or positions are used as matching features."""
    left,right=catalog['preprints'],catalog['articles']
    idx=[features(r) for r in right]
    by_name=defaultdict(set)
    for k,(_,_,families,_) in enumerate(idx):
        for name in families:by_name[name].add(k)
    out=[]
    for rec in left:
        f=features(rec)
        candidates=set().union(*(by_name[n] for n in f[2]))
        scored=[]
        for k in candidates:
            score=similarity(f,idx[k])
            if score is not None:scored.append((score,k))
        scored.sort(key=lambda x:x[0][0],reverse=True)
        p=rec['doi']
        if not scored:
            out.append(dict(preprint=p,decision='review',reason='no author and date candidate'))
            continue
        (s,t,a,n),j=scored[0]
        gap=s-(scored[1][0][0] if len(scored)>1 else 0)
        if s<MIN_SCORE or t<MIN_TITLE or (n==1 and a<.5 and t<.96):
            reason='insufficient agreement'
        elif gap<MARGIN:
            reason='near tie'
        else:
            x,y=acronyms(rec['title']),acronyms(right[j]['title'])
            # One side expanding an abbreviation is common. A substitution merits review.
            reason='changed technical terms' if guard and x-y and y-x else 'clear match'
        out.append(dict(preprint=p,decision='link' if reason=='clear match' else 'review',
            reason=reason,candidate=right[j]['doi'],score=round(s,5),title=round(t,5),
            authors=round(a,5),shared=n,margin=round(gap,5)))
    return out

def index(decisions):
    forward,reverse={},defaultdict(list)
    for row in decisions:
        if row['decision']!='link':continue
        p,j=row['preprint'],row['candidate']
        if p in forward or p==j:raise ValueError("Conflicting preprint identifier")
        forward[p]=j
        reverse[j].append(p)
    return {"isPreprintOf":forward,"hasPreprint":{k:sorted(v) for k,v in reverse.items()}}

def verify(g):
    f,r=g['isPreprintOf'],g['hasPreprint']
    assert len(f)==sum(map(len,r.values()))
    assert set(f.items())=={(p,j) for j,ids in r.items() for p in ids}
    return len(f)

def fragment(j):
    root=ET.Element('program',{'xmlns':NS})
    item=ET.SubElement(root,'related_item')
    rel=ET.SubElement(item,'intra_work_relation',{'relationship-type':'isPreprintOf','identifier-type':'doi'})
    rel.text=j
    ET.indent(root)
    return ET.tostring(root,encoding='unicode')

def read(path):return json.loads(path.read_text(encoding="utf8"))
def save(path,obj):path.write_text(json.dumps(obj,indent=1,ensure_ascii=False,sort_keys=True)+'\n',encoding="utf8")
def main():
    ap=argparse.ArgumentParser(description='Match preprints and journal articles offline.')
    ap.add_argument('--catalog',type=Path,default=HERE/'catalog.json')
    ap.add_argument('--out',type=Path,default=Path('out'))
    ap.add_argument('--lookup',help='Read either direction by DOI')
    ap.add_argument('--preview',help='Print relation XML for a linked preprint DOI. No upload.')
    args=ap.parse_args()
    rows=match(read(args.catalog))
    g=index(rows)
    count=verify(g)
    if args.lookup:
        d=args.lookup.strip().lower().removeprefix("https://doi.org/")
        print(json.dumps({k:v[d] for k,v in g.items() if d in v},indent=2))
    elif args.preview:
        j=g['isPreprintOf'].get(args.preview.lower())
        if not j:ap.error("Not an automatic link. Review first.")
        print(fragment(j))
    else:
        args.out.mkdir(exist_ok=True,parents=True)
        save(args.out/'decisions.json',rows)
        save(args.out/'registry.json',g)
        print(count,'reciprocal pairs,',len(rows)-count,'for review')
if __name__=='__main__':main()
