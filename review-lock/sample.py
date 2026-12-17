"""Freeze just article DOI, ORCID and depositor authentication flag."""
from pathlib import Path
import json,subprocess
from gate import orcid
data=[]
for issn in ('1932-6203','2045-2322'):
    file=Path(issn+'.json')
    url='https://api.crossref.org/journals/'+issn+'/works?rows=150&select=DOI,author&sort=published&order=desc'
    if not file.exists():file.write_bytes(subprocess.check_output(['curl','-fsSL',url]))
    for row in json.loads(file.read_bytes())['message']['items']:
        for a in row.get('author',[]):
            if a.get('ORCID'):
                data.append([row['DOI'],orcid(a['ORCID']),a.get('authenticated-orcid') is True])
Path('pairs.json').write_text('[\n'+',\n'.join(map(json.dumps,data))+'\n]')
