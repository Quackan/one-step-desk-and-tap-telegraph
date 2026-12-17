from window import build,statement,date
day=date(2026,12,18)
rows=[dict(member='Test Member '+i,journal='Example Review',issn='0000-0000',site='https://journal.example',role='Editor',until='2026-12-31',**{'from':'2026-01-01'}) for i in 'AB']
pins={r['member']:'https://'+i+'.example/service.txt' for r,i in zip(rows,'ab')}
texts={pins[r['member']]:statement(r) for r in rows}
page,states=build(rows,pins,day,texts.__getitem__)
assert page.count('<article>')==2
open('sample.html','w',encoding='utf8').write(page)
def dead(url):raise OSError()
for change in ({'role':'Chair'},{'until':'2026-12-25'},{'member':'Unknown'},{'from':'2025-01-01'}):
    assert build([rows[0],rows[1]|change],pins,day,texts.__getitem__)[0] is None
for read in [dead,lambda u:'Withdrawn' if 'b.example' in u else texts[u],lambda u:texts[pins['Test Member A']]]:
    assert build(rows,pins,day,read)[0] is None
assert build(rows,pins,date(2027,1,1),texts.__getitem__)[0] is None
assert build(rows,{},day,texts.__getitem__)[0] is None
for board,keys in [(rows*2,pins),(rows,dict.fromkeys(pins,'https://a.example/service.txt')),(rows[:1]+[rows[1]|{'issn':'0000-0011'}],pins)]:
    try:build(board,keys,day,texts.__getitem__)
    except ValueError:continue
    raise AssertionError()
print('Two fictional sources accepted. All 12 negative scenarios withheld.')
