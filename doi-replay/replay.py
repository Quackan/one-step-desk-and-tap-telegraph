"""Replay a bag-of-words model before releasing any DOI credit."""
import hashlib,json,math,re,sys
from collections import Counter
from urllib.parse import quote
from pathlib import Path

def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def normalize(s):
    return re.sub(r'^(?:https?://(?:dx\.)?doi.org/|doi:\s*)','',s.strip().lower())

def train(rows):
    docs,counts=Counter(),{}
    consumed={}
    for doi,(label,words) in sorted(rows.items()):
        if normalize(doi)!=doi or not re.fullmatch(r'10\.\d{4,9}/\S+',doi) or not words:
            raise ValueError('bad DOI or empty features')
        if any(type(w)!=int or not 0<=w<4096 for w in words):raise ValueError('invalid feature')
        docs[label]+=1
        counts.setdefault(label,Counter()).update(words)
        consumed[doi]=[label,words]
    if not docs:raise ValueError('empty run')
    return dict(recipe='title-nb-4096-v1',labels=dict(docs),counts={j:{str(k):v for k,v in c.items()} for j,c in counts.items()},consumed=consumed)

def predict(model,words):
    def score(j):
        c=model['counts'][j]
        return math.log(model['labels'][j])+sum(math.log(c.get(str(w),0)+1) for w in words)-len(words)*math.log(sum(c.values())+4096)
    return max(sorted(model['labels']),key=score)

def verify(package,pin):
    if digest(package)!=pin:raise ValueError('release mismatch')
    rebuilt=train(package['consumed'])
    if digest(rebuilt)!=pin:raise ValueError('training mismatch')
    def query(raw):
        doi=normalize(raw)
        if not re.fullmatch(r'10\.\d{4,9}/\S+',doi):raise ValueError('invalid query')
        r=rebuilt['consumed'].get(doi)
        receipt=dict(model=pin,doi='https://doi.org/'+quote(doi,safe='/'),included=r is not None)
        if r:
            label,words=r
            receipt.update(credit='Title features used in model training',input_sha256=digest(r),
                journal_issn=label,document_increment=1,token_increments=len(words))
        return receipt
    return query

if __name__=='__main__':
    model,pin,doi=sys.argv[1:]
    print(json.dumps(verify(json.loads(Path(model).read_text()),pin)(doi),indent=2))
