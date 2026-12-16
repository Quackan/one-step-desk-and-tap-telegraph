"""Optional independent live comparison of the frozen public DOI lists with Crossref."""
import json
import sys
import time
import urllib.request
from urllib.parse import quote
from pathlib import Path


def query(identifier):
    time.sleep(1.5)
    req = urllib.request.Request(
        "https://api.crossref.org/works/" + quote(identifier, safe="/"),
        headers={"User-Agent": "ReferenceBell/1.0 (https://github.com/Quackan)"})
    with urllib.request.urlopen(req, timeout=20) as response:
        value = json.load(response)["message"]
    if value["DOI"].lower() != identifier.lower():
        raise ValueError("Crossref returned another record")
    return value


def compare(snapshot):
    bad, unknown, same = [], [], []
    for item in snapshot["notices"] + snapshot["articles"]:
        identifier = item["DOI"]
        try:
            live = query(identifier)
            if "update-to" in item:
                correct = all(any(edge.get("type") == "retraction" and
                                  edge.get("DOI","").lower() == target.lower()
                                  for edge in live.get("update-to", []))
                              for target in item["checked_targets"])
            else:
                refs = live.get("reference", [])
                dois = [ref["DOI"] for ref in refs if ref.get("DOI")]
                correct = len(refs) == item["reference_count"] and dois == item["dois"]
            (same if correct else bad).append(identifier)
            print("MATCH" if correct else "CHANGED", identifier, flush=True)
        except (OSError, ValueError, KeyError) as exc:
            print("UNAVAILABLE", identifier, exc, flush=True)
            unknown.append(identifier)
    print(len(same), "matched,", len(bad), "changed,", len(unknown), "unavailable")
    return 1 if bad or unknown else 0


if __name__ == "__main__":
    sys.exit(compare(json.loads(Path("demo.json").read_text(encoding="utf-8"))))

