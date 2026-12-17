"""Partition one or more initial/surname blocks. Inputs contain public bibliographic fields only."""
import collections,json,sys,itertools
def classify(a,b):
    # A complete, different first name is stronger counterevidence than a shared lab.
    g,h=a['first']+a['middle'],b['first']+b['middle']
    exact=g==h and len(g)>=2
    if not exact and len(a['first'])>1 and len(b['first'])>1 and a['first']!=b['first']:return None
    if not exact and a['middle'] and b['middle'] and a['middle'][0]!=b['middle'][0]:return None
    team=len(a['co']&b['co'])
    org=bool(a['org']&b['org'])
    common=len(a['title']&b['title'])
    venue=a['venue'] and a['venue']==b['venue']
    if exact:
        if team:return 'collaborator'
        if org:return 'institution'
        if common>=2 or (common and venue):return 'topic'
        if not a['org'] or not b['org']:
            if venue or common or len(g)>=6:return 'sparse'
    if team>=2 or (team and (org or venue or common)):return 'initials with evidence'
    if a['first']==b['first'] and len(a['first'])>=3 and org and (venue or common):return 'middle variant'
    return None
def weave(entries):
    groups=collections.defaultdict(list);parent={};edges=[]
    for k,v in entries.items():
        groups[v['block']].append(k)
        parent[k]=k
    def root(k):
        while parent[k]!=k:
            parent[k]=parent[parent[k]];k=parent[k]
        return k
    features={k:dict(v,co=set(v['co']),title=set(v['title']),org=set(v['org'])) for k,v in entries.items()}
    for block,keys in groups.items():
        for i,j in itertools.combinations(sorted(keys),2):
            if root(i)==root(j):continue
            reason=classify(features[i],features[j])
            if reason:
                parent[root(j)]=root(i)
                edges.append([i,j,reason])
    return {'group':{x:root(x) for x in entries},'links':edges}
if __name__=='__main__':
    print(json.dumps(weave(json.load(sys.stdin)),indent=1))
