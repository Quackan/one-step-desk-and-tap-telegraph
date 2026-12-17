"""Prepare compact public benchmark features. Never index affiliation or name IDs as author labels."""
from pathlib import Path
import hashlib,urllib.request,sys,json,ijson,re,unicodedata,collections
ROOT='https://ai2-s2-research-public.s3.amazonaws.com/s2and-release/kisti/'
DIGESTS={'signatures':'3c795304a3e6dfe2f09cf11a44e4f5613e72912fe50c64897162856ce9e63a1e',
'clusters':'a456e19a62fe4c8e998e69cf96d625d52196075e2f5841c54108bd44d8f02518',
'papers':'b3cfc34a4c5f16f90b2f56058f52e775214fd5083bb9af35a9bc5117760bebbe'}
def get(root,part):
    f=root/('kisti_'+part+'.json')
    if not f.exists():urllib.request.urlretrieve(ROOT+f.name,f)
    h=hashlib.sha256()
    with f.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1048576),b''):h.update(chunk)
    assert h.hexdigest()==DIGESTS[part]
    return f
def norm(s):
    return re.sub('[^a-z]','',unicodedata.normalize('NFKD',s or '').lower())
def build(root):
    sig=json.loads(get(root,'signatures').read_bytes())
    bypaper=collections.defaultdict(list)
    for key,v in sig.items():bypaper[str(v['paper_id'])].append(key)
    records={}
    with get(root,'papers').open('rb') as src:
        for pid,p in ijson.kvitems(src,''):
            if pid not in bypaper:continue
            for key in bypaper[pid]:
                a=sig[key]['author_info']
                others=[norm(r['author_name']) for r in p['authors'] if r['position']!=a['position']]
                records[key]=dict(block=a['given_block'],first=norm(a['first']),middle=norm(a['middle']),last=norm(a['last']),org=a['affiliations'] or [],co=sorted(set(others)-{''}),venue=norm(p.get('venue') or p.get('journal_name')),year=p.get('year'),title=sorted(set(re.findall('[a-z]{4,}',(p.get('title') or '').lower()))-set('with from analysis using system based data approach model'.split())))
    print(len(records),'signatures joined to papers')
    assert len(records)==len(sig)
    (root/'author-input.json').write_text(json.dumps(records),encoding='utf-8')
if __name__=='__main__':build(Path(sys.argv[1]))

