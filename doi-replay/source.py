"""Recompute a credited input directly from Crossref."""
import json,subprocess,sys
from urllib.parse import quote
from pathlib import Path
from replay import verify,normalize,digest
from collect import features

file,pin,query=sys.argv[1:]
receipt=verify(json.loads(Path(file).read_text()),pin)(query)
if not receipt['included']:sys.exit('No training credit in this release')
doi=normalize(query)
url='https://api.crossref.org/works/'+quote(doi,safe='/')
row=json.loads(subprocess.check_output(['curl','-fsSL','--max-time','25',url]))['message']
label=receipt['journal_issn']
if normalize(row['DOI'])!=doi or label not in row['ISSN'] or digest([label,features(row['title'][0])])!=receipt['input_sha256']:
    sys.exit('Record differs. Check for a metadata revision or incorrect attribution.')
print('Live source matches',receipt['doi'])
