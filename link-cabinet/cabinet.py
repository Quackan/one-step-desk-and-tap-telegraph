"""Link Cabinet. Freeze a publisher's approved data links before releasing an issue."""
import argparse
import hashlib
import html
import json
import re
import urllib.parse as up
import urllib.request as ur
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
BASE = "https://earthquake.usgs.gov/fdsnws/event/1/query?"
XLINK = "{http://www.w3.org/1999/xlink}href"
PATTERN = re.compile(r"format=geojson&starttime=\d{4}-\d\d-\d\d&endtime=\d{4}-\d\d-\d\d&minmagnitude=\d(?:\.\d)?&eventtype=earthquake&catalog=us")

def sha(data):
    return hashlib.sha256(data).hexdigest()

def require(ok,msg):
    if not ok:
        raise ValueError(msg)

def links(xml):
    root=ET.fromstring(xml)
    records=[]
    for ref in root.findall(".//ref-list/ref"):
        rid=ref.attrib.get("id","")
        require(re.fullmatch("[A-Za-z][A-Za-z0-9_-]*",rid),"Missing or unsafe reference ID")
        # Require structured web addresses. Ambiguous or untagged links block release.
        found=[]
        for node in ref.iter():
            if node.tag=="ext-link":
                url=node.attrib.get(XLINK,"")
                require(not list(node),"Nested link formatting needs review")
                if re.search(r"https?://",node.text or "",re.I):
                    require(node.text.strip()==url,"Visible URL differs from target")
                found.append(url)
            else:
                require(not re.search(r"https?://|www\.",node.text or "",re.I),"Untagged URL")
                require(not any(v.lower().startswith(("http:","https:")) for v in node.attrib.values()),"Unsupported link attribute")
            require(not re.search(r"https?://|www\.",node.tail or "",re.I),"Untagged tail URL")
        for idx,url in enumerate(found,1):
            require(url.startswith(BASE) and PATTERN.fullmatch(url[len(BASE):]),"Source needs editorial approval")
            records.append((rid+"-"+str(idx),url))
    require(records and len(set(k for k,u in records))==len(records),"No links or duplicate reference keys")
    return records

class Direct(ur.HTTPRedirectHandler):
    def redirect_request(self,*args):
        raise ValueError("Redirect requires editorial review")

def retrieve(url):
    req=ur.Request(url,headers={"User-Agent":"LinkCabinet/1.0 public journal preservation demo"})
    with ur.build_opener(Direct).open(req,timeout=20) as r:
        require(r.status==200,"Unsuccessful response")
        buf=r.read(2000001)
    require(0<len(buf)<=2000000,"Empty or oversized response")
    return buf.decode("utf-8")

def inspect(url,body):
    doc=json.loads(body)
    info=doc["metadata"]
    require(doc["type"]=="FeatureCollection" and info["url"]==url,"Unrelated capture")
    require(info["status"]==200 and info["count"]==len(doc["features"]),"Wrong record count")
    rows=[]
    for entry in doc["features"]:
        prop=entry["properties"]
        require(prop["net"]=="us" and prop["type"]=="earthquake","Unexpected contributor")
        when=datetime.fromtimestamp(prop["time"]/1000,timezone.utc).isoformat()
        rows.append((when,entry["id"],str(prop["mag"]),prop.get("place") or ""))
    return rows

def collect(xml,read=retrieve):
    records=links(xml)
    cache={}
    items=[]
    for key,url in records:
        if url not in cache:
            text=read(url)
            inspect(url,text)
            cache[url]=(text,datetime.now(timezone.utc).isoformat())
        text,stamp=cache[url]
        items.append({"id":key,"url":url,"captured":stamp,"sha256":sha(text.encode()),"source":text})
    return {"version":1,"xml":sha(xml),"items":items}

def page(bundle):
    esc=html.escape
    parts=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Link Cabinet · Reading copy</title>',
        "<style>body{max-width:850px;margin:3em auto;padding:0 5%;font:17px/1.6 system-ui;color:#112f38;background:#fffdf6}h1,h2{font-family:Georgia,serif}h1{font-size:2.6em;margin:.25em 0}section{border-top:2px solid;margin-top:2em}small{color:#48626b}a{color:#006052}code,pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px}li{margin:.45em 0}nav a{display:inline-block;margin:4px;padding:6px 12px;background:#d5ece1;border-radius:4px}</style>",
        "<header id='top'><small>LINK CABINET　 /　 OFFLINE EDITION</small><h1>Earthquakes in the USGS catalog</h1><p>Sources courtesy of the U.S. Geological Survey. Each reference opens a local reading copy with UTC event time, identifier, magnitude and location. Only the live query link requires a connection.</p></header><nav>"]
    parts.extend(f'<a href="#{e["id"]}">{e["id"]}</a>' for e in bundle["items"])
    parts.append("</nav>")
    for item in bundle["items"]:
        rows=inspect(item["url"],item["source"])
        params=up.parse_qs(up.urlparse(item["url"]).query)
        month=esc(params["starttime"][0][:7])
        title=f'{item["id"]}　 /　 {month}　 ·　 {len(rows)} events'
        parts.append(f'<section id="{item["id"]}"><h2>{title}</h2><small>Captured {esc(item["captured"])}　 ·　 <a href="{esc(item["url"])}">Live query</a></small>')
        parts.append("<ol>"+''.join("<li>"+esc(" · ".join(r))+"</li>" for r in rows)+"</ol>" if rows else "<p>The catalog returned zero events for this query.</p>")
        parts.append(f'<details><summary>Original response and SHA-256</summary><code>{item["sha256"]}</code><pre>{esc(item["source"])}</pre></details><a href="#top">All references</a></section>')
    return ("\n".join(parts)+"\n</html>\n").encode()

def encode(bundle):
    return (json.dumps(bundle,ensure_ascii=True,sort_keys=True,indent=1)+"\n").encode()

def verify(xml,raw,pin):
    require(sha(raw)==pin,"External receipt mismatch")
    doc=json.loads(raw)
    require(doc["version"]==1 and doc["xml"]==sha(xml),"Reference list changed")
    require(links(xml)==[(e["id"],e["url"]) for e in doc["items"]],"Missing or reordered capture")
    for e in doc["items"]:
        require(sha(e["source"].encode())==e["sha256"],"Changed content "+e["id"])
        inspect(e["url"],e["source"])
    return page(doc)

def lf(p):
    return p.read_bytes().replace(b"\r\n",b"\n")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("action",choices=["publish","check","restore"])
    parser.add_argument("folder",type=Path)
    parser.add_argument("--pin")
    a=parser.parse_args()
    xml=lf(a.folder/"references.xml")
    bundle=a.folder/"archive.json"
    reader=a.folder/"read.html"
    if a.action=="publish":
        require(not bundle.exists() and not reader.exists(),"Choose a fresh release directory")
        raw=encode(collect(xml))
        pin=sha(raw)
        output=verify(xml,raw,pin)
        bundle.write_bytes(raw)
        reader.write_bytes(output)
        print("Store with the journal:",pin)
    else:
        raw=lf(bundle)
        output=verify(xml,raw,a.pin)
        if a.action=="restore":
            with (a.folder/"restored.html").open("xb") as f:
                f.write(output)
        else:
            require(lf(reader)==output,"Reading copy changed")
        print("PASS",len(links(xml)),"local references")

