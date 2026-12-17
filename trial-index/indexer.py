"""Generate reciprocal journal metadata from registry result references."""
import json, re
from pathlib import Path
from collections import defaultdict

def index(pairs, records):
    links=defaultdict(set)
    reverse=defaultdict(set)
    gaps=[]
    for n,p in pairs:
        if not re.fullmatch(r'NCT[0-9]{8}',n) or not re.fullmatch(r'[1-9][0-9]*',p) or p not in records:
            gaps.append([n,p])
            continue
        links[p].add(n)
        reverse[n].add(p)
    papers={p:dict(url='https://pubmed.ncbi.nlm.nih.gov/'+p+'/',trial_ids=sorted(ns),
                   accession_ids=records[p],added=sorted(ns-set(records[p]))) for p,ns in sorted(links.items())}
    trials={n:dict(url='https://clinicaltrials.gov/study/'+n,pmids=sorted(ps)) for n,ps in sorted(reverse.items())}
    edges={(p,n) for p,row in papers.items() for n in row['trial_ids']}
    assert edges=={(p,n) for n,row in trials.items() for p in row['pmids']}
    old=sum(n in records[p] for p,n in edges)
    total=len(edges)+len(gaps)
    stats=dict(input_rows=len(pairs),deduplicated_pairs_plus_unresolved=total,
               matched_pairs=len(edges),baseline_pairs=old,new_pairs=len(edges)-old,
               papers=len(papers),trials=len(trials),baseline_papers=sum(bool(set(r['trial_ids'])&set(r['accession_ids'])) for r in papers.values()),
               min_paper_coverage=round(len(papers)/max(1,len(papers)+len(gaps)),4))
    return dict(stats=stats,papers=papers,trials=trials,unresolved=gaps)

if __name__=='__main__':
    pairs,truth=json.loads(Path('records.json').read_text())
    # Model a journal export that preserved identifiers but dropped all trial fields.
    data=index(pairs,{p:[] for p in truth})
    expected={(p,n) for p,ns in truth.items() for n in ns}
    predicted={(p,n) for p,row in data['papers'].items() for n in row['trial_ids']}
    print('intersection, predicted, all accession pairs',len(expected&predicted),len(predicted),len(expected))
    print('complete records',sum(set(data['papers'][p]['trial_ids'])==set(ns) for p,ns in truth.items()))
    print(data['stats'])
    raw=json.dumps(data,indent=2)
    Path('index.json').write_text(raw)
    template=Path('viewer.html').read_text(encoding='utf8')
    Path('browse.html').write_text(template.replace('/*DATA*/null',raw.replace('<',r'\u003c')),encoding='utf8')
