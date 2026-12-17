"""Rebuild the public sample from Crossref. Network access only in this module."""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
from html import unescape
import re, json, hashlib, unicodedata, time
import urllib.request as net
from urllib.parse import urlencode

BASE=Path(__file__).resolve().parent
SOURCE="https://api.crossref.org/works"
PREFIXES=['10.1364','10.36227','10.5194']
def get(q,rows,sort=False):
    params=dict(filter=q,rows=rows,select="DOI,title,author,relation,published,type")
    if sort:params.update(sort="published",order="desc")
    address=SOURCE+"?"+urlencode(params,safe=':,/')
    req=net.Request(address,headers={"User-Agent":"PairProof/1.0 (public metadata validation; https://github.com/Quackan)"})
    for retry in range(3):
        time.sleep(1+2*retry)
        try:
            with net.urlopen(req,timeout=38) as r:return json.load(r)['message']['items']
        except Exception as e:
            if retry==2 or getattr(e,'code',0) in (400,401,403,404):raise

def letters(text):
    return ''.join(c for c in unicodedata.normalize("NFKD",text.casefold()) if c.isalnum())
def family_key(name):
    return hashlib.sha256(letters(name).encode('utf-8')).hexdigest()[:16]
def doi(r):return r['DOI'].strip().lower()
def record(r):
    title=(r.get('title') or [""])[0]
    return dict(doi=doi(r),title=" ".join(unescape(re.sub(r"<[^>]+>"," ",title)).split()),
        families=[family_key(a['family']) for a in r.get('author',[]) if letters(a.get('family') or '')],
        year=(r.get('published',{}).get('date-parts') or [[None]])[0][0])
def targets(r,kind):
    return sorted(set(x['id'].strip().lower() for x in r.get('relation',{}).get(kind,[]) if x.get('id-type')=='doi'))
def exclude_overlap(left,right,truth,skipped):
    dev=json.loads((BASE/'catalog.json').read_text(encoding='utf8'))
    ids={x['doi'] for group in dev.values() for x in group}
    for p,t in list(truth.items()):
        if p in ids or t['journal'] in ids:
            del truth[p],left[p]
            skipped['overlapping_development_pair']+=1
    keep={x['journal'] for x in truth.values()}
    for j in list(right):
        if j not in keep:del right[j]

def main(validation=False):
    cutoff,nrows=("2025-09-30",100) if validation else ("2026-09-30",200)
    pairs={}; skipped=Counter(); articles={}; stats={}
    for pre in PREFIXES:
        q="type:posted-content,prefix:"+pre+",relation.type:is-preprint-of,until-pub-date:"+cutoff
        rows=get(q,nrows,True)
        print(pre,len(rows),flush=True)
        stats[pre]=len(rows)
        for r in rows:
            ids=targets(r,"is-preprint-of")
            if len(ids)!=1:skipped['not_one_target']+=1;continue
            if doi(r) in pairs:skipped['repeat_source']+=1;continue
            pairs[doi(r)]=(record(r),ids[0])
    pool=sorted(set(x[1] for x in pairs.values()))
    cache=BASE.parent/'doi-cache';cache.mkdir(exist_ok=True)
    for i in range(0,len(pool),35):
        group=pool[i:i+35]
        file=cache/(hashlib.sha256(repr(group).encode()).hexdigest()+'.json')
        if not file.exists():
            rows=get(','.join('doi:'+d for d in group),len(group))
            data=[(record(x),x['type'],targets(x,'has-preprint')) for x in rows if doi(x) in group]
            file.write_text(json.dumps(data),encoding='utf8')
        for rec,kind,refs in json.loads(file.read_text(encoding='utf8')):
            articles[rec['doi']]=(rec,kind,refs)
        print('Retrieved',len(articles),'of',len(pool),flush=True)
    left={};right={};truth={}
    for p,(rec,j) in pairs.items():
        if j not in articles:skipped['unresolved_target']+=1;continue
        article,kind,refs=articles[j]
        if kind!='journal-article':skipped['other_target_type']+=1;continue
        if not rec['title'] or not article['title']:skipped['missing_title']+=1;continue
        left[p]=rec;right[j]=article
        truth[p]={"journal":j,"reciprocal":p in refs}
    if validation:exclude_overlap(left,right,truth,skipped)
    info=dict(api=SOURCE,cutoff=cutoff,queried=datetime.now(timezone.utc).isoformat(timespec='seconds'),
              byPrefix=stats,excluded=dict(skipped),nPreprints=len(left),nArticles=len(right))
    def save(name,content):
        (BASE/(("validation-" if validation else "")+name)).write_text(json.dumps(content,ensure_ascii=False,sort_keys=True,indent=1)+'\n',encoding='utf8')
    save('catalog.json',dict(preprints=list(map(left.get,sorted(left))),articles=list(map(right.get,sorted(right)))))
    save('holdout.json',dict(info=info,known=truth))
    print(info,flush=True)
if __name__=="__main__":
    import sys
    main("--validation" in sys.argv)
