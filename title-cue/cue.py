"""Triage at intake. No author name, journal or source identifier is an input."""
import html,json,re,math,sys
from pathlib import Path
from collections import Counter
def clean(title):
    text=re.sub('<[^>]+>',' ',html.unescape(title))
    return ' '.join(re.findall('[a-z]+',text.lower()))
def features(s):
    words=s.split()
    return set(words)|{a+' '+b for a,b in zip(words,words[1:])}
def weight(train):
    counts=[Counter(),Counter()]
    journals={}
    for journal,title,y in train:
        fs=features(title)
        counts[y].update(fs)
        for f in fs:journals.setdefault(f,set()).add(journal)
    n=Counter(row[2] for row in train)
    out={}
    for f in sorted(journals):
        neg,pos=counts[0][f],counts[1][f]
        if neg+pos<10 or len(journals[f])<3:continue
        # Smooth with 12 pseudo-observations at pooled class proportions.
        r=math.log(((pos+12*n[1]/len(train))/n[1])/((neg+12*n[0]/len(train))/n[0]))
        if abs(r)>=.15:out[f]=round(max(-1.55,min(1.55,r)),6)
    return out
def signal(title,w):
    evidence=sorted(((f,w[f]) for f in features(title) if f in w),key=lambda t:(-t[1],t[0]))
    z=math.fsum(v for _,v in evidence)/math.sqrt(max(1,len(evidence)))
    return round(z,6),evidence
def fit(samples):
    w=weight(samples)
    ref=sorted(signal(title,w)[0] for j,title,y in samples if not y)
    return dict(weights=w,cut=ref[math.ceil(.95*len(ref))-1])
def intake(raw,model):
    title=clean(raw)
    if len(title.split())<4 or re.search(r'\b(retraction|retracted|withdrawn|erratum|corrigendum)\b',title):
        return dict(action='Not scorable. Use ordinary editorial checks.')
    z,ev=signal(title,model['weights'])
    return dict(action='Request a routine second reading' if z>model['cut'] else 'Ordinary editorial route',
        support=[[k,v] for k,v in ev if v>0][:4],counterevidence=[[k,v] for k,v in reversed(ev) if v<0][:4],
        caution='No conclusion about integrity or authorship. Do not reject on this signal.')
if __name__=='__main__':
    m=json.loads(Path(__file__).with_name('model.json').read_text())
    print(json.dumps(intake(sys.stdin.read(),m),indent=2))
