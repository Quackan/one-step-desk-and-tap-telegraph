from indexer import index
from fetch import extract
from pathlib import Path
import json
a,b='NCT12345678','NCT00000001'
data=index([[a,'1'],[b,'1'],[b,'1'],[b,'2'],[a,''],[a,'3'],['bad','1']],{'1':[a],'2':[]})
assert len(data['unresolved'])==3
assert data['papers']['1']['added']==[b]
assert data['trials'][b]['pmids']==['1','2']
assert data['stats']['matched_pairs']==3
refs=[dict(type=t,pmid=str(i)) for i,t in enumerate(['BACKGROUND','DERIVED','RESULT'])]
assert extract({'studies':[{'protocolSection':{'identificationModule':{'nctId':a},'referencesModule':{'references':refs}}}]})==[[a,'1']]
pairs,records=json.loads(Path('records.json').read_text())
out=json.loads(Path('index.json').read_text())
assert out==index(pairs,{p:[] for p in records})
for trial,pmid in pairs:
    if not pmid or pmid not in records: continue
    assert trial in out['papers'][pmid]['trial_ids']
    assert pmid in out['trials'][trial]['pmids']
    assert trial in records[pmid]
print('Passed. Example added link:',next((n,p) for n,p in pairs if p and n in out['papers'][p]['added']))
