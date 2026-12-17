from cite import assess,make
d='10.0000/demo'
url='https://example.org/release/2'
release=['v2','findable',url,'Software',False,True,2026,'Demo']
for i,v in [(0,None),(0,'unknown'),(1,'draft'),(2,'http://example.org'),(3,'Text'),(4,True),(5,False),(6,None),(7,None)]:
    row=release.copy()
    row[i]=v
    assert assess([d],{d:row},{d:url})!='ready'
for links in ([],[d,d],['missing']):
    assert assess(links,{d:release},{d:url})!='ready'
for lookup in ({},{d:'https://example.org/different'}):
    assert assess([d],{d:release},lookup)!='ready'
records,ledger=make({'paper1':[d],'paper2':[d],'paper3':[]},{d:release},{d:url})
assert len(records)==1 and records[0]['version']=='v2'
assert len(ledger)==3 and sum(x[2]=='ready' for x in ledger)==2
print('Passed release, resolver, ambiguity and deduplication checks.')
