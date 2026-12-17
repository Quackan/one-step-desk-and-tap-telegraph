from copy import deepcopy
from pathlib import Path
import json, sys
import cabinet as c

def hold(label,fn):
    try:
        fn()
    except (ValueError,OSError) as e:
        print("HOLD",label,str(e)[:65])
        return
    raise AssertionError(label)

folder=Path(__file__).resolve().parent
xml=c.lf(folder/"references.xml")
raw=c.lf(folder/"archive.json")
pin=sys.argv[1]
bundle=json.loads(raw)
def offline(url):
    raise OSError("source offline")
c.ur.build_opener=lambda *args: (_ for _ in ()).throw(AssertionError("network access"))
expected=c.lf(folder/"read.html")
restored=c.verify(xml,raw,pin)
assert restored==expected
events=[z for e in bundle["items"] for z in c.inspect(e["url"],e["source"])]
assert all(z[1].encode() in restored for z in events)
print("RESTORED",len(c.links(xml)),"of",len(bundle["items"]),"links,",len(events),"events without network")
hold("offline at publication",lambda:c.collect(xml,offline))
hold("unapproved host",lambda:c.links(xml.replace(b"earthquake.usgs.gov",b"example.com",1)))
hold("untagged link",lambda:c.links(xml.replace(b"USGS catalog",b"https://example.com",1)))
hold("wrong pin",lambda:c.verify(xml,raw,"1"*64))
hold("changed citation",lambda:c.verify(xml+b" ",raw,pin))
def recheck(doc):
    raw2=c.encode(doc)
    c.verify(xml,raw2,c.sha(raw2))
damaged=deepcopy(bundle)
damaged["items"][0]["source"]+=" "
hold("corrupt body with recomputed outer pin",lambda:recheck(damaged))
missing=deepcopy(bundle)
missing["items"].pop()
hold("missing month with recomputed pin",lambda:recheck(missing))
wrong=deepcopy(bundle)
wrong["items"][0]["source"]=wrong["items"][1]["source"]
wrong["items"][0]["sha256"]=wrong["items"][1]["sha256"]
hold("substituted response",lambda:recheck(wrong))
print("PASS 8 negative tests")
