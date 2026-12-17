"""Build a paper-to-ESRF-instrument crosswalk. Offline unless a live check is requested."""
from pathlib import Path
import argparse, csv, hashlib, io, json, re, time
import urllib.request as ur
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent

def read(name):
    return json.loads((ROOT / name).read_bytes())

def fetch(url):
    req = ur.Request(url, headers={"User-Agent": "BeamIndex/1.0 (public metadata audit)"})
    with ur.urlopen(req,timeout=20) as r:
        return r.read()

def verify_sentence(pmc,n,code,expected):
    if not re.fullmatch(r"PMC\d+",pmc):
        raise ValueError("unexpected article identifier")
    root = ET.fromstring(fetch(f"https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{pmc}.1.xml"))
    p = (root.findall('.//body//p')+root.findall('.//ack//p'))[n]
    text = " ".join("".join(p.itertext()).replace("\u00ad","").split())
    return any(code in s and hashlib.sha256(s.encode()).hexdigest()==expected
               for s in re.split(r"(?<=[.?]) (?=[A-Z])",text))

def route(doi,code):
    if not re.fullmatch(r"10\.15151/esrf-instr-[a-z0-9]+",doi):
        return None
    reg = json.loads(fetch("https://api.datacite.org/dois/"+doi))["data"]["attributes"]
    hand = json.loads(fetch("https://doi.org/api/handles/"+doi))
    if (reg["doi"].lower()!=doi or reg["state"]!="findable" or
        reg["titles"][0]["title"].split()[0]!=code or reg["types"]["resourceTypeGeneral"]!="Instrument" or
        hand["responseCode"]!=1 or hand["handle"].lower()!=doi):
        return None
    return next((x["data"]["value"] for x in hand["values"]
                 if x["type"]=="URL" and x["data"]["value"]==reg["url"]),None)

def resolve(facility,code,registry,routes):
    if facility!="ESRF":
        return "", "check facility"
    exact = [row for row in registry if row[0]==code]
    if len(exact)!=1:
        return "", "ambiguous" if exact else "missing"
    _,doi,url,kind,state = exact[0]
    if kind!="Instrument" or state!="findable" or not url.startswith("https://doi.esrf.fr/"):
        return "", "invalid registration"
    if url!=routes.get(doi):
        return "", "handle mismatch"
    return doi,"resolved"

def run():
    p=argparse.ArgumentParser()
    p.add_argument("--live",action="store_true",help="recheck DOI Handles and DataCite")
    p.add_argument("--articles",action="store_true",help="recompute the evidence hashes from PMC")
    p.add_argument("--lookup", help="ESRF canonical code to check against the frozen register")
    args=p.parse_args()
    obs=read("observations.json")
    reg=read("registry.json")
    routes=read("routes.json")
    if args.lookup:
        print(resolve("ESRF",args.lookup,reg,routes))
        return
    if len({r[0] for r in obs})!=len(obs):
        raise ValueError("Each paper must contribute exactly one observation")
    if args.live:
        routes={}
        for code,doi,url,kind,state in reg:
            if code in {r[3] for r in obs}:
                routes[doi]=route(doi,code)
                time.sleep(.25)
    rows=[]
    for paper,pmc,n,code,sha in obs:
        if args.articles:
            if not verify_sentence(pmc,n,code,sha):
                raise ValueError("check source version "+pmc)
            time.sleep(.25)
        doi,status=resolve("ESRF",code,reg,routes)
        rows.append([paper,pmc,n,code,doi,status])
    # Protect against common false matches, including relocated beamlines.
    for fac,code in [("other","ID19"),("ESRF","ID18"),("ESRF","ID21"),("ESRF","ID15"),("ESRF","ID1")]:
        if resolve(fac,code,reg,routes)[0]:
            raise ValueError("unsafe match "+code)
    if resolve("ESRF","ID19",reg,{})[0]:
        raise ValueError("should not accept a missing handle")
    out=io.StringIO()
    writer=csv.writer(out,lineterminator="\n")
    writer.writerow(["paper_doi","pmcid","paragraph_0","instrument","instrument_doi","decision"])
    writer.writerows(rows)
    name="live" if args.live else "links"
    (ROOT/(name+".csv")).write_bytes(out.getvalue().encode())
    n=sum(bool(row[4]) for row in rows)
    print(f"{n}/{len(obs)} papers linked ({n/len(obs):.1%}), {len({r[4] for r in rows if r[4]})} distinct instrument DOIs")
    print("Six refusal checks passed. Review:", [r[3] for r in rows if not r[4]])
    print("Article evidence checked:",len(obs) if args.articles else "offline mode")

if __name__=="__main__":
    run()

