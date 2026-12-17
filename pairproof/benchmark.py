"""Evaluate after prediction. Known DOI pairs are never passed to the matcher."""
import hashlib, random
from collections import Counter
from pairproof import HERE, match, verify, index, read, save, split_words, fragment, NS
from xml.etree import ElementTree as ET

def summary(rows,truth):
    done=[r for r in rows if r["decision"]=="link"]
    tp=sum(truth[r["preprint"]]["journal"]==r["candidate"] for r in done)
    return dict(n=len(rows),linked=len(done),correct=tp,wrong=len(done)-tp,review=len(rows)-len(done),
        precision=round(tp/len(done),5) if done else None,recall=round(tp/len(rows),5) if rows else None)
def fold(d):return int(hashlib.sha256(d.encode()).hexdigest()[:8],16)%5
def evaluate(prefix='',guard=True):
    data=read(HERE/(prefix+'catalog.json'))
    for side in data.values():
        assert len(side)==len({r['doi'] for r in side})
        assert all(set(r)=={'title','families','year','doi'} for r in side)
    rows=match(data,guard)
    graph=index(rows)
    verify(graph)
    # Blind controls. Shuffle both sides and replace every DOI with a synthetic ID.
    rng=random.Random(148)
    shuffled={key:rng.sample(side,len(side)) for key,side in data.items()}
    codes={r["doi"]:f'blind-{k}' for k,r in enumerate(shuffled['preprints']+shuffled['articles'])}
    masked={key:[dict(r,doi=codes[r['doi']]) for r in side] for key,side in shuffled.items()}
    assert index(match(masked,guard))['isPreprintOf']=={codes[p]:codes[j] for p,j in graph['isPreprintOf'].items()}
    for p,j in graph["isPreprintOf"].items():
        rel=ET.fromstring(fragment(j)).find('.//{'+NS+'}intra_work_relation')
        assert rel.text==j and rel.attrib=={"identifier-type":"doi","relationship-type":"isPreprintOf"}
    # Known answers enter only here.
    truth=read(HERE/(prefix+'holdout.json'))['known']
    assert set(truth)=={p['doi'] for p in data['preprints']}
    articles={a['doi']:a for a in data['articles']}
    changed={p['doi'] for p in data['preprints'] if split_words(p['title'])!=split_words(articles[truth[p['doi']]['journal']]['title'])}
    absent=[]
    for k in range(5):
        left=[p for p in data['preprints'] if fold(truth[p["doi"]]["journal"])==k]
        right=[a for a in data['articles'] if fold(a["doi"])!=k]
        assert not {truth[p["doi"]]["journal"] for p in left}.intersection(a["doi"] for a in right)
        absent+=match(dict(preprints=left,articles=right),guard)
    assert len(absent)==len(rows) and {r['preprint'] for r in absent}==set(truth)
    # An identical competing deposit must never be resolved by order.
    twins=[dict(a,doi='twin-'+a['doi']) for a in data['articles']]
    ambiguous=match(dict(preprints=data['preprints'],articles=data['articles']+twins),guard)
    assert not index(ambiguous)['isPreprintOf']
    failures=[r["preprint"] for r in rows if r["decision"]=="link" and r["candidate"]!=truth[r["preprint"]]["journal"]]
    return dict(all=summary(rows,truth),
        split={prefix:summary([r for r in rows if r['preprint'].startswith(prefix+'/')],truth)
               for prefix in sorted({p.split('/')[0] for p in truth})},
        changedTitle=summary([r for r in rows if r['preprint'] in changed],truth),
        missingReverse=summary([r for r in rows if not truth[r['preprint']]['reciprocal']],truth),
        uniqueArticlesLinked=len(graph['hasPreprint']),multiPreprintArticles=sum(len(v)>1 for v in graph["hasPreprint"].values()),
        reasons=dict(Counter(r['reason'] for r in rows)),
        removedPartnerCases=len(absent),falseLinksWithPartnerRemoved=[r['preprint'] for r in absent if r["decision"]=='link'],
        exactTwinCases=len(ambiguous),exactTwinLinks=0,wrongDOIs=failures,orderAndDoiInvariant=True)
if __name__=='__main__':
    def ids(prefix):
        return {r["doi"] for side in read(HERE/(prefix+'catalog.json')).values() for r in side}
    assert ids('').isdisjoint(ids('validation-'))
    report=dict(original=evaluate(guard=False),development=evaluate(),validation=evaluate('validation-'))
    save(HERE/'metrics.json',report)
    print(report)

