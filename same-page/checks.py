from copy import deepcopy
from html.parser import HTMLParser
import json
from publish import ROOT, publish, facts

doc=json.loads((ROOT/'article.json').read_bytes())
data=json.loads((ROOT/'counts.json').read_bytes())
actual=publish(doc,data)
graph=json.loads(actual["work.jsonld"])
assert graph["@id"]==graph["workTranslation"][0]["translationOfWork"]["@id"]
assert facts(data)["share"]==84.4
class Reader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.anchors=[];self.numbers=[];self.headers=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="a": self.anchors.append(a.get("href"))
        if tag=="meta" and a.get("name")=="DC.identifier":self.headers.append(a["content"])
    def handle_data(self,v):
        self.numbers.append(v)

for lang,alt in [("vi","en"),("en","vi")]:
    page=actual[lang+".html"]
    parser=Reader()
    parser.feed(page)
    assert parser.headers==[doc["work"]]
    assert alt+".html" in parser.anchors and doc["source"] in parser.anchors
    text=" ".join(parser.numbers)
    for n in ("1,243,103","2,049,576","806,473","680,960","84.4%","731","2011","2012"):
        assert (n.translate(str.maketrans(",.",".,")) if lang=="vi" else n) in text
    assert (ROOT/(lang+".html")).read_text(encoding="utf8")==page
    print(lang,"PASS eight quantities, shared ID, source, reciprocal link and deterministic output")

for k in range(7):
    d,v=deepcopy(doc),deepcopy(data)
    en=d["editions"]["en"]
    if k==0: del d["editions"]["vi"]
    if k==1: del en["limit"]
    if k==2: en["lead"]=en["lead"].replace("{share}","89")
    if k==3: en["lead"]=en["lead"].replace("{a}","{b}")
    if k==4: d["source"]="wrong work"
    if k==5: v["years"][1][1]=10
    if k==6: v["days"]=730
    try:publish(d,v)
    except ValueError as e: print("HOLD",k+1,str(e))
    else:raise AssertionError(k)
print("PASS 7 faults held")
