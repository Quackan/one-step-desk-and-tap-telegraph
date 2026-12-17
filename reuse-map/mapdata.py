"""Local open citation index. Python 3.10+, curl for initial download."""
import csv,hashlib,json,re,sqlite3,subprocess,sys
from pathlib import Path

REV='22a84173eb3c694af0347d438939e63a924f52b9'
ROOT='https://raw.githubusercontent.com/ICPSR/mica-data-descriptor/'+REV+'/data_transform/ICPSR_'
def source(part):
    f=Path(part+'.csv')
    if not f.exists():
        subprocess.run(['curl','-fsSL','--max-time','100',ROOT+part+'.csv','-o',str(f)],check=True)
    data=f.read_bytes()
    blob=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    if blob!={'PAPERS':'2525fc83749ac01daf1d03085b563069a8a032ca','STUDIES':'a3b66e54f1c51c2060f49c7bc4c08809ab41e7da'}[part]:
        raise ValueError('Unexpected input. Check against pinned repository.')
    with f.open(encoding='utf8',newline='') as stream:
        yield from csv.DictReader(stream)

def key(s):
    s=s.strip()
    if not re.fullmatch('[0-9]+',s) or int(s)==0:raise ValueError('invalid study')
    return int(s)

def build(db):
    lookup={}
    for r in source('STUDIES'):
        k=key(r['STUDY'])
        doi=r['DOI'].strip().lower()
        check=re.fullmatch(r'10\.3886/icpsr([0-9]+)(?:\.v[0-9]+)?',doi)
        if check and int(check[1])==k:
            if k in lookup and lookup[k]!=doi:raise ValueError('ambiguous DOI')
            lookup[k]=doi
    db.executescript('''
    CREATE TABLE IF NOT EXISTS links(ref INTEGER,study INTEGER,catalog_doi TEXT,
        PRIMARY KEY(ref,study));
    CREATE TABLE IF NOT EXISTS evidence(ref INTEGER,study INTEGER,source_row INTEGER,paper_doi TEXT);
    CREATE INDEX IF NOT EXISTS by_study ON links(study);
    CREATE INDEX IF NOT EXISTS by_ref ON evidence(ref,study);
    DELETE FROM evidence;
    DELETE FROM links;''')
    for i,r in enumerate(source('PAPERS'),1):
        if r['RIS_TYPE']!='JOUR':continue
        ref=key(r['REF_ID'])
        doi=r['DOI'].strip().lower()
        for n in r['STUDY_NUMS'].split(';'):
            k=key(n)
            db.execute('INSERT OR IGNORE INTO links VALUES(?,?,?)',(ref,k,lookup.get(k)))
            db.execute('INSERT INTO evidence VALUES(?,?,?,?)',(ref,k,i,doi or None))
    db.commit()

def export(db):
    cursor=db.execute('''SELECT l.ref,l.study,l.catalog_doi,group_concat(distinct e.paper_doi),
    group_concat(distinct e.source_row) FROM links l JOIN evidence e USING(ref,study)
    WHERE catalog_doi IS NOT NULL GROUP BY l.ref,l.study ORDER BY l.ref,l.study''')
    for ref,k,doi,papers,rows in cursor:
        yield dict(source='ICPSR:'+str(ref),relation='data-related publication',
            target='ICPSR-study:'+str(k),catalog_doi=doi,
            paper_metadata=papers,revision=REV,source_rows=rows)

if __name__=='__main__':
    db=sqlite3.connect('reuse.sqlite')
    if len(sys.argv)==1:
        build(db)
        with open('links.ndjson','w',encoding='utf8') as f:
            for r in export(db):print(json.dumps(r),file=f)
    else:
        for r in db.execute('SELECT * FROM links WHERE study=? ORDER BY ref',(key(sys.argv[1]),)):print(*r)
