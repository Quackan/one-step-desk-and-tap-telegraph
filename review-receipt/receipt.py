"""Offline editor prompts. No review text is written to disk."""
import json,re,math,sys,hashlib
from pathlib import Path
def signals(text):
    lines=[l.strip() for l in text.splitlines() if not re.match(r'^\W*(recommendation|rating|confidence|decision|overall score)\b',l.strip(),re.I)]
    s=' '.join(lines)
    words=re.findall(r"[A-Za-z]+(?:'[a-z]+)?",s)
    n=len(words)
    if n<60:return None
    def rate(k):return math.log1p(100*k/n)
    bins=[rate(sum(len(w)==i for w in words)) for i in range(1,12)]
    punct=[rate(s.count(x)) for x in '?:;!(),-"/%*#$[]+=']
    markers=[r"\b(i|me|my|myself)\b",r"\b(we|our|ours)\b",r"\b(please|why|how|could|would)\b",r"\b(you|your)\b",r"\b(figure|table|sec|equation|line|page|eq)\b",r"\b\d+\b",r"\b(however|furthermore|moreover|additionally|overall)\b",r"\b\w+(?:tion|ity|ance|ment|ness)\b",r"\b\w+'\w+\b"]
    features=[rate(len(re.findall(p,s,re.I))) for p in markers]
    turns=[len(re.findall('[A-Za-z]+',t)) for t in re.split(r'[.!?]+\s+',s) if t.strip()]
    mean=sum(turns)/max(1,len(turns))
    return bins+punct+features+[rate(sum(x.isupper() for x in words)),rate(sum(x.istitle() for x in words)),len(set(x.lower() for x in words))/n,mean,math.sqrt(sum((x-mean)**2 for x in turns)/max(1,len(turns))),rate(sum(l.endswith(':') for l in lines)),rate(sum(l.startswith(('*','-','1.','2.')) for l in lines))]
def score(f,m):
    return round(sum(w*max(-4,min(4,(x-u)/v))for w,x,u,v in zip(m['weights'],f,m['center'],m['sd'])),6)
def check(text,declaration,model):
    if declaration not in ('none','editing','drafting','missing'):raise ValueError('Unknown declaration')
    f=signals(text)
    if declaration=='missing':action='Request the standard declaration.'
    elif declaration!='none':action='Check declared scope and manuscript-handling permission with journal policy.'
    elif f is None:action='Insufficient text for screening. Use ordinary editorial review.'
    elif score(f,model)>=model['cut']:action='Ask privately for a source location and an explanation. A second reader must verify.'
    else:action='Continue ordinary editorial review.'
    return dict(text_sha256=hashlib.sha256(text.encode()).hexdigest(),declaration=declaration,next_step=action,model_id=model['id'],note='No authorship finding. Record the reply before acting.')
if __name__=='__main__':
    if len(sys.argv)!=2:sys.exit('python receipt.py none|editing|drafting|missing < review.txt')
    m=json.loads(Path(__file__).with_name('model.json').read_text())
    print(json.dumps(check(sys.stdin.read(),sys.argv[1],m),indent=2))
