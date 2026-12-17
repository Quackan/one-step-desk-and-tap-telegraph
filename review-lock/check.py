from gate import Record,Gate
from pathlib import Path
import json,time
rows=json.loads(Path('pairs.json').read_text())
pairs={(d,p) for d,p,a in rows if a}
positive=sorted(pairs)
now=[1800000000]
gate=Gate(':memory:',lambda:now[0])
box={}
def mock(address,ticket,code):
    assert address.endswith('.invalid')
    box[ticket]=code

def run():
    durations=[]
    for i,(d,p) in enumerate(positive):
        other=positive[(i+1)%len(positive)][1]
        assert p!=other
        email=f'case{i}@demo.invalid'
        r=Record(p,email,d,now[0])
        def issue():return gate.start('A',p,email,r,pairs,mock)
        begin=time.perf_counter()
        t=issue()
        assert gate.finish('A',t,box[t],p)
        durations.append(1000*(time.perf_counter()-begin))
        assert not gate.finish('A',t,box[t],p)
        assert not gate.start('A',p,'other@demo.invalid',r,pairs,mock)
        assert not gate.start('A',other,email,r,pairs,mock)
        t=issue()
        assert not gate.finish('A',t,box[t],other)
        t=issue()
        assert not gate.finish('B',t,box[t],p)
        t=issue()
        assert not gate.finish('A',t,'wrong',p)
        t=issue()
        now[0]+=180
        assert not gate.finish('A',t,box[t],p)
        assert not gate.start('A',p,email,Record(p,email,d,now[0]-31*86400),pairs,mock)
    negative=0
    for d,p,verified in rows:
        if verified:continue
        negative+=1
        r=Record(p,'nobody@demo.invalid',d,now[0])
        assert not gate.start('A',p,r.address,r,pairs,mock)
    assert len(box)==5*len(positive) and not gate.db.execute('SELECT COUNT(*) FROM pending').fetchone()[0]
    print('Matched',len(positive),'negative cases blocked',len(positive)*8,
          'unverified pairs withheld',negative,'p95 ms, mock callbacks only',round(sorted(durations)[int(.95*len(durations))],3))
if __name__=='__main__':run()
