import json,random
from pathlib import Path
from replay import train,verify,digest,predict
from copy import deepcopy

def save(name,x):
    Path(name+'.json').write_text(json.dumps(x,indent=2))
def reject(model,pin):
    try:verify(model,pin)
    except ValueError:return
    raise AssertionError('accepted tamper')

data=json.loads(Path('features.json').read_text())
ids=sorted(data)
random.Random(3601).shuffle(ids)
report={}
for side in range(2):
    chosen=set(ids[side::2])
    model=train({d:data[d] for d in chosen})
    pin=digest(model)
    name='fold'+str(side)
    save(name,model)
    audit=verify(json.loads(Path(name+'.json').read_text()),pin)
    metrics=dict(tp=0,tn=0,fp=0,fn=0)
    right=0
    for d,(label,words) in data.items():
        actual=d in chosen
        r=audit('https://doi.org/'+d.upper())
        metrics[('t' if r['included']==actual else 'f')+('p' if r['included'] else 'n')]+=1
        if actual:
            assert r['input_sha256']==digest(data[d]) and r['token_increments']==len(words)
        else:
            assert 'credit' not in r
            right+=predict(model,words)==label
    # A modified release and an internally inconsistent re-pinned release.
    corrupt=deepcopy(model)
    victim=sorted(chosen)[0]
    del corrupt['consumed'][victim]
    reject(corrupt,pin)
    reject(corrupt,digest(corrupt))
    fake=deepcopy(model)
    fake['consumed'][sorted(set(ids)-chosen)[0]]=data[sorted(set(ids)-chosen)[0]]
    reject(fake,digest(fake))
    reject(model,'0'*64)
    report[name]=dict(pin=pin,example=victim,membership=metrics,heldout_correct=right,
        heldout_total=len(ids)-len(chosen),tamper_rejected=4)
    print(report[name])
save('results',report)
