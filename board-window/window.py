"""Build an all-or-nothing roster from member-controlled statements."""
import html, json, re, subprocess, sys
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlsplit

fields=('member','journal','issn','site','role','from','until')
def statement(row):
    return 'I agree to serve as '+row['role']+' for '+row['journal']+' ('+row['issn']+', '+row['site']+') from '+row['from']+' through '+row['until']+'. Member: '+row['member']+'.'

def check(row,pins,today,read):
    if set(row)!=set(fields) or any(not isinstance(v,str) or not v.strip() or not v.isprintable() for v in row.values()):
        return 'invalid fields'
    url=pins.get(row['member'])
    if not url or not re.fullmatch(r'https://[A-Za-z0-9.-]+/[\w./-]+',url):
        return 'missing independent source'
    if urlsplit(url).hostname==urlsplit(row['site']).hostname:
        return 'publisher source'
    try:
        start,end=map(date.fromisoformat,(row['from'],row['until']))
        if not start<=today<=end or end-start>timedelta(days=366):
            return 'outside annual term'
        body=read(url)
        if body.strip()==statement(row):
            return 'current'
        return 'statement changed or withdrawn'
    except (ValueError,OSError,subprocess.SubprocessError):
        return 'unavailable'

def fetch(url):
    # Only use a locally maintained, manually inspected public URL list.
    return subprocess.check_output(['curl','--proto','=https','--fail','--silent','--show-error',
        '--max-time','10','--max-filesize','8192',url]).decode('utf8')

def build(rows,pins,today,read=fetch):
    if not rows or len({r['member'] for r in rows})!=len(rows) or len(set(pins.values()))!=len(pins):
        raise ValueError('Empty board, duplicate identity or reused evidence')
    if len({(r['journal'],r['issn'],r['site']) for r in rows})!=1:
        raise ValueError('Mixed publications')
    states=[check(r,pins,today,read) for r in rows]
    if any(s!='current' for s in states):
        return None,states
    out=['<!doctype html><meta charset="utf-8"><title>Editorial appointments</title>',
         '<style>body{max-width:42rem;margin:3rem auto;font:18px/1.6 system-ui;color:#143544}article{border-top:1px solid;padding:1rem 0}a{color:#065e61}</style>',
         '<h1>Editorial appointments</h1><p>Checked '+today.isoformat()+'. Open each source to verify it is still current.</p>']
    for row in rows:
        out.append('<article>'+html.escape(statement(row))+'<br><a href="'+html.escape(pins[row['member']])+'">Read the member’s own statement</a></article>')
    return '\n'.join(out),states

if __name__=='__main__':
    target=Path('appointments.html')
    target.write_text('Board unavailable pending verification.',encoding='utf8')
    rows,pins=[json.loads(Path(p).read_text(encoding='utf8')) for p in sys.argv[1:]]
    page,states=build(rows,pins,date.today())
    for row,state in zip(rows,states):print(row['member'],state)
    if page is None:sys.exit(1)
    target.write_text(page,encoding='utf8')

