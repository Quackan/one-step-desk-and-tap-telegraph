"""An offline, auditable English rewrite screen. Only letter tokens inform the score."""
import argparse,collections,csv,hashlib,io,json,math,pathlib,re,sys
from fetch import RANGES,FRESH
ROOT=pathlib.Path(__file__).resolve().parent
END=re.compile(rb'\t([01])\t(arxiv|wikipedia)\t(spinbot|spinnerchief)\r?\n')
def words(text):
    return re.findall('[a-z]{2,}',text.lower())
def rows(path):
    # A quoted TSV cell can contain embedded newlines. Discard the two edge fragments.
    raw=path.read_bytes()
    start=None
    for m in END.finditer(raw):
        if start is not None:
            s=raw[start:m.start()].decode('utf8')
            text=next(csv.reader(io.StringIO(s),delimiter='\t'))[0] if s else ''
            tokens=words(text)
            if len(tokens)>=60:
                yield (int(m[1]),m[2].decode(),m[3].decode(),tokens)
        start=m.end()
def features(tokens):
    return set(tokens)|{a+' '+b for a,b in zip(tokens,tokens[1:])}
def learn(examples):
    n=[0,0]
    counts=[collections.Counter(),collections.Counter()]
    for y,t in examples:
        n[y]+=1
        counts[y].update(features(t))
    weights={}
    for key in sorted(counts[0].keys()|counts[1].keys()):
        a,b=counts[0][key],counts[1][key]
        if a+b<28:continue
        odds=math.log((b+3)/(n[1]-b+3))-math.log((a+3)/(n[0]-a+3))
        noise=math.sqrt(1/(a+3)+1/(b+3))
        if abs(odds)>0.45 and abs(odds)>4*noise:
            weights[key]=round(max(-3,min(3,odds)),4)
    return weights
def score(tokens,w):
    hits={k:w[k] for k in features(tokens) if k in w}
    return round(math.fsum(hits.values())/math.sqrt(len(tokens)),6),hits
def cutoff(scores):
    s=sorted(scores)
    return s[math.ceil(.99*len(s))-1]
def rates(points,threshold):
    a=[s for y,s in points if not y]; b=[s for y,s in points if y]
    fp=sum(s>threshold for s in a);tp=sum(s>threshold for s in b)
    assert len(a) and len(b)
    return dict(original=len(a),rewritten=len(b),TP=tp,FP=fp,TN=len(a)-fp,FN=len(b)-tp,
        FPR=round(fp/len(a),5),FNR=round(1-tp/len(b),5),recall=round(tp/len(b),5))
def digest(t):
    return hashlib.sha256(' '.join(t).encode()).hexdigest()
def benchmark(d):
    checks={s.split()[1]:s.split()[0] for s in (ROOT/'checksums.txt').read_text().splitlines()}
    seen=set(); train=[];cal=[];test=collections.defaultdict(list)
    for split,k,size in RANGES:
        path=d/(split+str(k)+'.part')
        if hashlib.sha256(path.read_bytes()).hexdigest()!=checks[path.name]:
            raise ValueError('Wrong bytes in '+path.name)
        for y,corpus,method,t in rows(path):
            key=digest(t)
            if key in seen:continue
            seen.add(key)
            if split=='train':
                assert corpus=='wikipedia' and method=='spinbot'
                if int(key[:8],16)%5==0:
                    if not y:cal.append(t)
                else: train.append((y,t))
            else:
                assert corpus=='arxiv'
                test[method].append((y,t))
    w=learn(train)
    # Hold out one fifth of the arXiv originals using a text-only hash.
    # No arXiv label is used to learn the word weights.
    development=sorted(score(t,w)[0] for t in cal)
    pilot=development[math.ceil(.95*len(cal))-1]
    target=[]
    for m,records in test.items():
        retained=[]
        for y,t in records:
            if int(digest(t)[:8],16)%5==0:
                if not y:target.append(score(t,w)[0])
            else:retained.append((y,t))
        test[m]=retained
    threshold=cutoff(target)
    result={'train':len(train),'wiki_calibration_originals':len(cal),'features':len(w),'cutoff':threshold,
            'arxiv_calibration_originals':len(target),'wiki_pilot_threshold':pilot}
    for m,rows_ in test.items():
        vals=[(y,score(t,w)[0]) for y,t in rows_]
        result[m]=rates(vals,threshold)
        result[m+'_wiki_pilot']=rates(vals,pilot)
    fresh=collections.defaultdict(list)
    for split,k,size in FRESH:
        path=d/(split+str(k)+'.part')
        if hashlib.sha256(path.read_bytes()).hexdigest()!=checks[path.name]:
            raise ValueError('Wrong bytes in '+path.name)
        for y,corpus,method,t in rows(path):
            key=digest(t)
            if corpus!='arxiv' or key in seen:continue
            seen.add(key)
            fresh[method].append((y,score(t,w)[0]))
    result['fresh']={m:rates(v,threshold) for m,v in fresh.items()}
    print(json.dumps(result['fresh'],indent=2))
    (ROOT/'weights.json').write_text(json.dumps(dict(threshold=threshold,weights=w),sort_keys=True,indent=1)+'\n',encoding='utf8')
    (ROOT/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n',encoding='utf8')
def review(text):
    m=json.loads((ROOT/'weights.json').read_text())
    t=words(text)
    if len(t)<60:return {'status':'abstain','reason':'fewer than 60 English word tokens'}
    s,h=score(t,m['weights'])
    if not h:return {'status':'abstain','reason':'no matched evidence'}
    return dict(status='check source' if s>m['threshold'] else 'no flag',score=s,
        cutoff=m['threshold'],tokens=len(t),matched_phrases=len(h),
        rewrite_cues=sorted([k for k in h if h[k]>0],key=lambda k:(-h[k],k))[:6],
        original_cues=sorted([k for k in h if h[k]<0],key=lambda k:(h[k],k))[:6],
        next_step='Compare with a cited source and ask about edits. This is not an authorship or misconduct finding.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--benchmark',type=pathlib.Path)
    args=p.parse_args()
    if args.benchmark:benchmark(args.benchmark)
    else:print(json.dumps(review(sys.stdin.read()),indent=2))

