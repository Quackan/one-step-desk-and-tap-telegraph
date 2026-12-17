"""Public Crossref bibliographic metadata. No abstracts or full text."""
from pathlib import Path
import re,json,time,subprocess,hashlib
journals=['0004-637X','0021-9002','0022-1120','0002-9947']
URL='https://api.crossref.org/journals/{}/works?filter=from-pub-date:2015-01-01,until-pub-date:2024-12-31,type:journal-article&rows=500&select=DOI,title&sort=published&order=asc'
def features(title):
    return sorted(int.from_bytes(hashlib.sha256(w.encode()).digest()[:2],'big')%4096 for w in re.findall('[a-z]{3,}',title.lower()))
if __name__=='__main__':
    out={}
    for j in journals:
        p=Path(j+'.json')
        if not p.exists():
            time.sleep(1.5)
            p.write_bytes(subprocess.check_output(['curl','-fsSL','--max-time','45','--retry','2',URL.format(j)]))
        for row in json.loads(p.read_bytes())['message']['items']:
            title=(row.get('title') or [''])[0]
            words=features(title)
            if words:out[row['DOI'].lower()]=[j,words]
        print(j,len(out),flush=True)
    Path('features.json').write_text(json.dumps(out,sort_keys=True,separators=(',',':')))
