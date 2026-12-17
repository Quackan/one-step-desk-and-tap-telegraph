"""Read-only Crossref collection. No publishing credentials needed."""
from pathlib import Path
from urllib.request import Request, urlopen
from hashlib import sha256
import json
import time
import csv
import argparse

ROOT = 'https://api.crossref.org/'
JOURNALS = ('2542-4653', '2590-1990')
CACHE = Path('cache')


def fetch(endpoint):
    name = CACHE / (sha256(endpoint.encode()).hexdigest() + '.json')
    if not name.exists():
        for attempt in range(3):
            time.sleep(1.2 * (2**attempt))
            try:
                with urlopen(Request(ROOT+endpoint, headers={'User-Agent':'ReportBridge/1.0'}),timeout=40) as f:
                    data = json.load(f)['message']
                name.write_text(json.dumps(data), encoding='utf8')
                break
            except OSError:
                if attempt == 2:
                    raise
    data = json.loads(name.read_bytes())
    if data['total-results'] != len(data['items']):
        raise RuntimeError('Incomplete page. Narrow the cohort or use a cursor.')
    return data['items']


def links(record, direction):
    return sorted({v['id'].lower() for v in record.get('relation',{}).get(direction,[])
                   if v.get('id-type') == 'doi'})


def collect(path):
    CACHE.mkdir(exist_ok=True)
    papers = {}
    for issn in JOURNALS:
        query = ('journals/'+issn+'/works?filter=type:journal-article,from-pub-date:2025-01-01,'
                 'until-pub-date:2025-12-31&rows=1000&select=DOI,relation,published')
        for item in fetch(query):
            doi = item['DOI'].lower()
            if doi in papers:
                raise ValueError('Duplicate item')
            papers[doi] = (issn,links(item, 'has-review'))
    requested = sorted({v for _, vs in papers.values() for v in vs})
    reviews = {}
    for i in range(0,len(requested),40):
        chunk = requested[i:i+40]
        route = 'works?filter='+','.join('doi:'+d for d in chunk)
        for rec in fetch(route+'&rows=40&select=DOI,type,relation,published'):
            reviews[rec['DOI'].lower()] = (rec['type'],links(rec, 'is-review-of'))
        print('Fetched', len(reviews), 'of', len(requested), flush=True)
    rows = [['record','kind','doi','links']]
    for key,(issn,rs) in sorted(papers.items()):
        rows.append(['paper',issn,key,' '.join(rs)])
    for key,(typ,ps) in sorted(reviews.items()):
        rows.append(['report',typ,key,' '.join(ps)])
    with path.open('x',encoding='utf8',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('output',type=Path,help='new CSV path, e.g. fresh.csv')
    collect(ap.parse_args().output)

