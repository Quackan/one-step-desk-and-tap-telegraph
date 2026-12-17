"""Read-only cross-check of two public role descriptions. No consent inferred."""
import html,re,subprocess
from pathlib import Path
from window import check,date

def get(file,url):
    p=Path(file)
    if p.exists():return p.read_text(encoding='utf8')
    return subprocess.check_output(['curl','-fsSL','--max-time','30',url]).decode('utf8')
board=get('board.html','https://joss.theoj.org/about').split('<h1>Editorial Board')[1].split('id="editors_emeritus"')[0]
members=re.findall(r'\(@([\w-]+)\)',board)
assert len(set(members))==len(members)==board.count('editor-avatar')
def unexpected(url):raise AssertionError('Untrusted lookup')
for handle in members:
    row={'member':handle,'journal':'Journal of Open Source Software','issn':'2475-9066','site':'https://joss.theoj.org','role':'Editor','from':'2026-01-01','until':'2026-12-31'}
    assert check(row,{},date(2026,12,18),unexpected)=='missing independent source'
print(len(members),'active roster entries. Zero auto-approved from publisher claims alone.')
for handle,file,url in [('atrisovic','ana.html','https://anatrisovic.com/bio.html'),('mstimberg','marcel.html','https://marcel.stimberg.info/research.html')]:
    assert handle in members and re.search(r'href="https://' + re.escape(url.split('/')[2]) + r'/?">[^<]*\(@' + handle + r'\)',board)
    body=' '.join(html.unescape(re.sub('<[^>]+>',' ',get(file,url))).split())
    assert re.search(r'I am an editor for (?:the Journal of Open-Source Software \()?JOSS\b',body)
    print(handle,url,'self-description found. Undated, manual review only.')

