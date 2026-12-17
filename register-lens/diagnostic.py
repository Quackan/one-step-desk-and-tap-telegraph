"""Optional title divergence screen against the original SciELO CSV."""
from difflib import SequenceMatcher
from collect import roster
from lens import build,key
import json,hashlib
from pathlib import Path
f=Path('collections.csv')
if hashlib.sha256(f.read_bytes()).hexdigest()!='370c36d8642dcf4975ca814017ea4f794ecbf3742cc853096fcaa4257b6b2430':
    print('Warning: register differs from development snapshot')
r=roster(f)
linked,_=build(r,json.loads(Path('sources.json').read_text(encoding='utf8')))
review=[k for k,x in linked.items() if SequenceMatcher(None,key(r[k]),key(x[1])).ratio()<.8]
print(len(review),'title pairs need review out of',len(linked))
for k in sorted(review):
    print(*k,r[k],linked[k][1],sep=' | ')
