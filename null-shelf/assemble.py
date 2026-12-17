"""Use reviewed DOI keys. Never silently remap by search position."""
from cohort import cohort
from registry import *
choices={s.split()[0]:s.split()[1] for s in Path('choices.txt').read_text().splitlines()}
rows=[]
with open('screen.csv','w',encoding='utf8',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['doi','year','assignment'])
    for doi,parent,year,date,kind,title in cohort():
        writer.writerow([doi,year,choices.get(doi,'outside selection')])
        if doi not in choices:continue
        row=json.loads(Path('checked-'+doi.split('.')[-1]+'.json').read_text(encoding='utf8'))
        if row['doi']!=doi or row['title']!=title or row['field']!=choices[doi]:
            raise ValueError('review changed record '+doi)
        rows.append(row)
if len(rows)!=len(choices):raise RuntimeError('missing DOI, check updated upstream results')
validate(rows)
with open('registry.jsonl','w',encoding='utf8') as f:
    for row in rows:print(json.dumps(row,ensure_ascii=False),file=f)
build(rows)
