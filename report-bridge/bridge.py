"""Report Bridge · offline two-way peer review audit and citation exporter."""
import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring

HERE = Path(__file__).resolve().parent


def normalize(text):
    text = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:)", "", text.strip().lower())
    # Conservative subset for this cohort. Refer other identifiers to an editor.
    if not re.fullmatch(r"10\.\d{4,9}/[a-z0-9._()/;:-]+", text):
        raise ValueError("Check identifier: " + repr(text))
    return text


def read_rows(stream):
    papers, reports, seen = {}, {}, set()
    for row in csv.DictReader(stream):
        doi = normalize(row['doi'])
        if doi in seen:
            raise ValueError("Duplicate DOI after normalization: " + doi)
        seen.add(doi)
        links = set(map(normalize, row['links'].split()))
        if row['record'] == 'paper':
            papers[doi] = (row['kind'], links)
        elif row['record'] == 'report':
            reports[doi] = (row['kind'], links)
        else:
            raise ValueError("Expected paper or report")
    if not papers:
        raise ValueError("No denominator")
    return papers, reports


def inspect(papers, reports):
    claims = defaultdict(set)
    for paper, (_, refs) in papers.items():
        for ref in refs:
            claims[ref].add(paper)
    index = {p: [] for p in papers}
    tasks = []
    for p,(issn,links) in sorted(papers.items()):
        if not links:
            tasks.append([p, '', 'no listed review', 'check open review policy and editorial records'])
        for d in sorted(links):
            if len(claims[d]) != 1:
                problem = 'shared report', 'check versions and competing claims'
            elif d not in reports:
                problem = 'missing record', 'retry DOI lookup before any new registration'
            elif reports[d][0] != 'peer-review':
                problem = 'wrong type', 'verify record type with the registrant'
            elif reports[d][1] != {p}:
                problem = 'reverse link differs', 'check exact article DOI and revision'
            else:
                index[p].append(d)
                continue
            tasks.append([p,d,*problem])
    for d in sorted(set(reports)-set(claims)):
        for p in sorted(reports[d][1] & set(papers)):
            tasks.append([p,d,'reverse only','check source index for missing forward link'])
    metrics = {}
    for key in ['all'] + sorted({s for s,_ in papers.values()}):
        group = [p for p in index if key == 'all' or papers[p][0] == key]
        counts = Counter(len(index[p]) for p in group)
        covered = len(group) - counts[0]
        metrics[key] = dict(papers=len(group), covered=covered, uncovered=counts[0],
                            percent=round(covered*100/len(group), 3),
                            meets_20_percent=covered*5 >= len(group),
                            reports=sum(map(lambda p:len(index[p]),group)))
    return index,tasks,metrics


def relation(article):
    # Partial deposit for a publisher after manual review. Never include a guessed DOI.
    parent = Element('program',xmlns='http://www.crossref.org/relations.xsd')
    related = SubElement(parent,'related_item')
    SubElement(related,'inter_work_relation',{'relationship-type':'isReviewOf',
               'identifier-type':'doi'}).text = normalize(article)
    return tostring(parent,encoding='unicode')


def export(source, out):
    with source.open(encoding='utf-8-sig', newline='') as f:
        papers,reports = read_rows(f)
    index, tasks, metrics = inspect(papers,reports)
    out.mkdir(exist_ok=True,parents=True)
    with (out/'queue.csv').open('w',encoding='utf8',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['article','report','reason','next_step'])
        w.writerows(tasks)
    with (out/'citations.csv').open('w',encoding='utf8',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['journal','article','report','citation'])
        for p,ds in sorted(index.items()):
            for d in ds:
                w.writerow([papers[p][0],p,d,'Peer review of https://doi.org/'+p+'. https://doi.org/'+d])
    (out/'coverage.json').write_text(json.dumps(metrics,indent=2)+'\n',encoding='utf8')
    template = (HERE/'viewer.txt').read_text(encoding='utf8')
    data = [[p,papers[p][0],ds] for p,ds in sorted(index.items())]
    payload = json.dumps(data,separators=(',',':')).replace('<',r'\u003c')
    (out/'index.html').write_text(template.replace('/*CORPUS*/',payload),encoding='utf8')
    return metrics


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source',nargs='?',type=Path,default=HERE/'snapshot.csv')
    ap.add_argument('--out',type=Path,default=Path('audit'))
    ap.add_argument('--fragment',help='Print a partial XML relation after a manual DOI check')
    args = ap.parse_args()
    if args.fragment:
        print(relation(args.fragment))
    else:
        print(json.dumps(export(args.source,args.out),indent=2))

