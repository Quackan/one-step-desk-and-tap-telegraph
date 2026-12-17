"""Generate a single offline, dependency-free inspection page. No server or remote writes."""
from pairproof import HERE,read,match,index,fragment,verify
import json
def build(prefix):
    c=read(HERE/(prefix+'catalog.json'))
    rows=match(c);graph=index(rows);verify(graph)
    labels=read(HERE/(prefix+'holdout.json'))['known']
    titles={r['doi']:r['title'] for records in c.values() for r in records}
    return [dict(r,left=titles[r['preprint']],right=titles.get(r.get('candidate'),''),
        reverse=graph['hasPreprint'].get(r.get('candidate'),[]) if r['decision']=='link' else [],
        recorded=labels[r['preprint']]['journal'],reciprocal=labels[r['preprint']]['reciprocal'],
        xml=fragment(r['candidate']) if r['decision']=='link' else '') for r in rows]

if __name__=='__main__':
    data=json.dumps([build('validation-'),build('')],ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    template=(HERE/'desk.html').read_text(encoding='utf-8')
    (HERE/'PairProof.html').write_text(template.replace('/*DATA*/[]',data),encoding='utf-8')
    print('Open PairProof.html in a browser.')

