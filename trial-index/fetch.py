"""Rebuild identifier-only inputs. Use a new directory for a live run."""
import json, subprocess, time, xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlencode

URL = 'https://clinicaltrials.gov/api/v2/studies?query.cond=Insomnia&filter.overallStatus=COMPLETED&fields=NCTId,ReferencesModule&pageSize=1000'
def get(url):
    return subprocess.check_output(['curl','-fsSL','--max-time','45','--retry','2',url])

def extract(data):
    pairs=[]
    for record in data['studies']:
        p=record['protocolSection']
        for r in p.get('referencesModule',{}).get('references',[]):
            if r['type']=='DERIVED':
                pairs.append([p['identificationModule']['nctId'],r.get('pmid','')])
    return pairs

if __name__=='__main__':
    path=Path('insomnia.json')
    pairs=extract(json.loads(path.read_bytes() if path.exists() else get(URL)))
    ids=sorted({p for _,p in pairs if p})
    records={}
    for i in range(0,len(ids),80):
        time.sleep(1)
        batch=ids[i:i+80]
        url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?'+urlencode(dict(db='pubmed',retmode='xml',id=','.join(batch)))
        for item in ET.fromstring(get(url)).findall('PubmedArticle/MedlineCitation'):
            pmid=item.findtext('PMID')
            if pmid in batch:
                records[pmid]=sorted({n.text for n in item.findall('Article/DataBankList/DataBank/AccessionNumberList/AccessionNumber') if (n.text or '').startswith('NCT')})
        print(i,len(records),flush=True)
    Path('records.json').write_text(json.dumps([pairs,records],separators=(',',':')),encoding='utf8')
