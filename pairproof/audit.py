"""Check an inferred pair against two public Crossref records. Read only."""
import argparse, re
from urllib.parse import quote
from pairproof import HERE, match, index, read, fragment
from collect import SOURCE, targets, net, time, json, doi

def fetch(d):
    if not re.fullmatch(r'10\.\d{4,9}/\S+',d):raise ValueError('Invalid DOI')
    req=net.Request(SOURCE+'/'+quote(d,safe='/'),headers={'User-Agent':'PairProof/1.0 (public metadata audit; https://github.com/Quackan)'})
    with net.urlopen(req,timeout=20) as stream:obj=json.load(stream)['message']
    if doi(obj)!=d:raise ValueError('Unexpected response DOI')
    return obj

def action(p,j,left,right):
    a=targets(left,'is-preprint-of');b=targets(right,'has-preprint')
    result=dict(preprint=p,journal=j,forward=j in a,reverse=p in b)
    if left.get('type')!='posted-content' or right.get('type')!='journal-article':
        status='hold for record type review'
    elif set(a)-{j}:
        status='hold for conflicting link review'
    elif j in a and p in b:
        status='both present, no action'
    elif j in a or p in b:
        status='one side present, check indexing and deposits before action'
    elif b:
        status='other preprints present, compare versions before action'
    else:
        status='both absent, review this proposed fragment with the preprint registrant'
        result['preview']=fragment(j)
    return dict(result,status=status)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('preprint')
    ap.add_argument('--catalog',default=HERE/'catalog.json',type=type(HERE))
    args=ap.parse_args()
    p=args.preprint.lower()
    j=index(match(read(args.catalog)))['isPreprintOf'].get(p)
    if not j:ap.error('No automatic match for this preprint')
    left=fetch(p)
    time.sleep(1)
    print(json.dumps(action(p,j,left,fetch(j)),indent=2))

