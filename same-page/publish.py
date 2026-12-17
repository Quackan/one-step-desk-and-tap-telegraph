"""Same Page. Two language editions, one work ID and one set of computed claims."""
from pathlib import Path
from datetime import date
from collections import Counter
import argparse, csv, hashlib, html, io, json, re, zipfile

ROOT=Path(__file__).resolve().parent
PIN="b70182d0d0508e9abbb79306ce5c0cec34869000f8220175ac83d11dbe845401"
def check(test,why):
    if not test: raise ValueError(why)

def compute(zip_path):
    buf=Path(zip_path).read_bytes()
    check(hashlib.sha256(buf).hexdigest()==PIN,"wrong source archive")
    totals={2011:Counter(),2012:Counter()}
    dates=set()
    with zipfile.ZipFile(io.BytesIO(buf)) as z:
        lines=csv.DictReader(io.StringIO(z.read("day.csv").decode()))
        for row in lines:
            day=date.fromisoformat(row["dteday"])
            check(day not in dates and day.year in totals,"duplicate or unexpected day")
            dates.add(day)
            fields={k:int(row[k]) for k in ("casual","registered","cnt")}
            check(min(fields.values())>=0 and fields["casual"]+fields["registered"]==fields["cnt"],"daily mismatch")
            totals[day.year].update(fields)
    check(len(dates)==731,"missing days")
    return {"years":[[y,totals[y]["registered"],totals[y]["casual"]] for y in totals],"days":len(dates),"archive_sha256":PIN}

def facts(data):
    (y1,r,c),(y2,u,v)=data["years"]
    check((y1,y2)==(2011,2012) and data["days"]==731 and data["archive_sha256"]==PIN,"coverage")
    delta=u+v-r-c
    check(min(r,c,u,v)>=0 and delta>0 and u-r>v-c>=0,"direction or dominant group changed")
    return dict(y1=y1,y2=y2,a=r+c,b=u+v,delta=delta,part=u-r,share=round(100*(u-r)/delta,1),days=data["days"])

def validate(doc):
    check(doc["original"]=="vi" and set(doc["editions"])=={"en","vi"},"missing edition")
    check(doc["source"]=="https://doi.org/10.24432/C5W894","source changed")
    keys=set("label title subtitle lead figure reg cas method limit methodName limitName sourceName edition notice".split())
    for edition in doc["editions"].values():
        check(set(edition)==keys,"section alignment")
        for k,v in edition.items():
            check(v.strip() and not re.search(r"\d",re.sub(r"\{\w+\}","",v)),"empty or hard-coded number")
            required={"lead":["y1","y2","a","b","delta","part","share"],"method":["days"]}.get(k,[])
            check(re.findall(r"\{(\w+)\}",v)==required,"quantity or order changed")

STYLE="""body{margin:auto;padding:4vh 6%;max-width:750px;background:#faf7ef;color:#182e35;font:18px/1.6 system-ui}
nav,footer{display:flex;gap:1em;flex-wrap:wrap;align-items:center;justify-content:space-between;font-size:.85em;border-top:2px solid;padding-top:1em}
a{color:#07665f}h1,h2,.lead{font-family:Georgia,serif;line-height:1.15}h1{font-size:clamp(2.3em,7vw,4em);letter-spacing:-.04em;margin:.7em 0 .3em}
.lead{font-size:1.55em;line-height:1.4}small{color:#495f66}figure{margin:2em 0;padding:1.2em;background:#eeeadd;border-radius:10px}
.bar{display:flex;height:1em;margin:.4em 0 1em}i{background:#08756a}i+i{background:#d67836}
table{font-size:.9em;width:100%;border-collapse:collapse}td,th{text-align:right;padding:.4em;border-bottom:1px solid #b1b9b1}td:first-child{text-align:left}th:nth-child(2){color:#065e56}th:nth-child(3){color:#904010}
footer{margin:2em 0}code{overflow-wrap:anywhere;font-size:12px}"""

def publish(doc,data):
    validate(doc)
    f=facts(data)
    result={}
    work=doc["work"]
    meta={"@context":"https://schema.org","@type":"ScholarlyArticle","@id":work,"version":doc["version"],
          "name":doc["editions"]["vi"]["title"],"inLanguage":"vi","author":{"@type":"Person","name":doc["author"]},
          "citation":doc["source"],"workTranslation":[{"@id":work+"#en","@type":"ScholarlyArticle",
          "name":doc["editions"]["en"]["title"],"inLanguage":"en","translationOfWork":{"@id":work}}]}
    result["work.jsonld"]=json.dumps(meta,indent=2,ensure_ascii=False)+"\n"
    for lang,edition in doc["editions"].items():
        def num(value):
            s=f"{value:,}"
            return s.translate(str.maketrans(",.",".,")) if lang=="vi" else s
        values={k:str(v) if k.startswith("y") else num(v) for k,v in f.items()}
        t={k:html.escape(txt.format_map(values)) for k,txt in edition.items()}
        alt="en" if lang=="vi" else "vi"
        switch=html.escape(doc["editions"][alt]["label"])
        page=f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{t['title']}</title>
<meta name="DC.identifier" content="{html.escape(work)}"><link rel="alternate" hreflang="{alt}" href="{alt}.html">
<style>{STYLE}</style></head><body><nav><b>QUACKAN　 /　 01</b><span>{t['edition']}</span>
<a lang="{alt}" hreflang="{alt}" href="{alt}.html">{switch} →</a></nav>
<main><h1>{t['title']}</h1><p>{t['subtitle']}</p><p class="lead">{t['lead']}</p><figure>
<strong>{t['figure']}</strong>"""
        for year,reg,cas in data["years"]:
            page+=f'<div aria-hidden="true">{year}<div class="bar"><i style="width:{100*reg/f["b"]:.4f}%"></i><i style="width:{100*cas/f["b"]:.4f}%"></i></div></div>'
        page+=f'<table><tr><th></th><th>{t["reg"]}</th><th>{t["cas"]}</th></tr>'
        for year,reg,cas in data["years"]:
            page+=f'<tr><td>{year}</td><td>{num(reg)}</td><td>{num(cas)}</td></tr>'
        page+=f"""</table></figure><h2>{t['methodName']}</h2><p>{t['method']}</p><h2>{t['limitName']}</h2><p>{t['limit']}</p>
<small>{t['sourceName']} · H. Fanaee-T (2013), <a href="{doc['source']}">Bike Sharing</a>, UCI, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.</small>
</main><footer><div>{t['notice']}</div><a href="work.jsonld">JSON-LD</a><code>{html.escape(work)}</code></footer></body></html>
"""
        result[lang+".html"]=page
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--archive")
    args=p.parse_args()
    doc=json.loads((ROOT/"article.json").read_bytes())
    file=ROOT/"counts.json"
    data=json.loads(file.read_bytes())
    if args.archive:
        check(compute(args.archive)==data,"source does not reproduce the recorded counts")
    for key,text in publish(doc,data).items():
        (ROOT/key).write_bytes(text.encode())
    print("Published",doc["work"],facts(data))
