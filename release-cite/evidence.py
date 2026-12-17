"""Create compact evidence and check the run's denominator independently."""
import json,collections,sys
from pathlib import Path
from cite import load

def verify():
    papers=load('cohort.json')
    registry=load('metadata.json')
    traces=[json.loads(s) for s in Path('handles.ndjson').read_text().splitlines()]
    urls={i:(url,date) for i,url,date in traces}
    library={a['DOI']:a for a in load('software.csl.json')}
    audit=load('audit.json')
    assert len(urls)==len(traces)
    assert len(papers)==len(audit)==len(set(r[0] for r in audit))
    assert {r[0]:r[1] for r in audit}==papers
    counts=collections.Counter()
    out=[]
    for paper,ids,status in audit:
        assert status!='not yet checked', 'Resolver still running'
        counts[status]+=1
        doi=ids[0] if len(ids)==1 else ''
        version,state,url,kind,parent,child,year,title=registry.get(doi,[None]*8)
        resolved,checked=urls.get(doi,[None,None])
        if status=='ready':
            assert doi in library and library[doi]['version']==version and version
            assert library[doi]['title']==title and library[doi]['issued']['date-parts']==[[year]]
            assert child and not parent and kind=='Software' and state=='findable'
            assert url==resolved and url.startswith('https://') and checked
        out.append([paper,doi,status,version,checked,resolved])
    assert set(library)=={r[1] for r in out if r[2]=='ready'}
    assert counts==load('summary.json')['status']
    print('checked',len(out),'papers and',len(urls),'resolutions')
    return out

if __name__=='__main__':
    if '--check' in sys.argv:
        records=[json.loads(line) for line in Path('evidence.ndjson').read_text().splitlines()]
        assert {p:[d] for p,d,*_ in records}==load('cohort.json')
        assert len(records)==len(load('cohort.json'))
        assert collections.Counter(r[2] for r in records)==load('summary.json')['status']
        assert all(v and t and u.startswith('https://') for p,d,s,v,t,u in records if s=='ready')
        print('Frozen evidence matches cohort and summary')
    else:
        rows=verify()
        Path('evidence.ndjson').write_text(''.join(json.dumps(row)+'\n' for row in rows))
