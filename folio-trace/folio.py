"""Folio Trace. Byte-level change receipts and optional page localization.
Python 3.10+. The archive and notice logic use only the standard library.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from datetime import datetime, timezone
from itertools import zip_longest
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
MAX_BYTES = 32_000_000
GRID = (12, 16)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def read(path):
    return json.loads(Path(path).read_bytes())


def dump(path, data):
    Path(path).write_bytes((json.dumps(data, indent=2) + "\n").encode())


def key(doi):
    return doi.strip().lower().removeprefix("https://doi.org/")


def read_pdf(path):
    with Path(path).open("rb") as handle:
        data = handle.read(MAX_BYTES + 1)
    if not data.startswith(b"%PDF-") or len(data) > MAX_BYTES:
        raise ValueError("Expected a PDF of at most 32 MB")
    return data


def compare(doi, before, after, reviews=()):
    """A publisher notice is bound to an ordered pair, never to a DOI alone."""
    event = dict(doi=key(doi), before=digest(before), after=digest(after))
    if not event["doi"]:
        raise ValueError("Missing work identifier")
    if event["before"] == event["after"]:
        return {**event, "state": "unchanged", "links": []}
    links = set()
    for item in reviews:
        address = item["notice"]
        parsed = urlsplit(address)
        if not (parsed.scheme == "https" and parsed.netloc):
            raise ValueError("Only HTTPS notices are supported")
        if (key(item["doi"]) == event["doi"] and item["before"] == event["before"]
                and item["after"] == event["after"]):
            links.add(address)
    return {
        **event, "change_id": digest(encode(event)),
        "state": "linked" if links else "review_required", "links": sorted(links)
    }


def watch(archive, doi, pdf, reviews=()):
    """An exclusive-create capture journal for a single local writer per DOI."""
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    raw = read_pdf(pdf)
    sha = digest(raw)
    work = key(doi)
    if not work:
        raise ValueError("Missing work identifier")
    dest = Path(archive) / digest(work.encode())
    dest.mkdir(parents=True, exist_ok=True)
    records = sorted(dest.glob("*.json"))
    parent = None
    prev = None
    for n, path in enumerate(records, 1):
        row = read(path)
        if (path.stem != f"{n:08}" or row["previous"] != parent or row["doi"] != work
                or row["number"] != n or len(row["sha256"]) != 64
                or any(c not in "0123456789abcdef" for c in row["sha256"])):
            raise ValueError("Broken archive chain")
        prev = read_pdf(dest / (row["sha256"] + ".pdf"))
        if digest(prev) != row["sha256"]:
            raise ValueError("Archive bytes changed")
        parent = digest(encode(row))
    # Re-evaluate a prior linkage on demand with the compare subcommand.
    notice = compare(work, prev, raw, reviews) if prev else {"state": "baseline"}
    if notice["state"] == "unchanged":
        return {"head": parent, "notice": notice}
    pdf_copy = dest / (sha + ".pdf")
    if pdf_copy.exists():
        if read_pdf(pdf_copy) != raw:
            raise ValueError("Stored object differs")
    else:
        with pdf_copy.open("xb") as f:
            f.write(raw)
    n = len(records) + 1
    row = dict(number=n, captured_utc=now, doi=work, sha256=sha, previous=parent, notice=notice)
    with (dest / f"{n:08}.json").open("xb") as f:
        f.write(encode(row))
        f.flush()
        os.fsync(f.fileno())
    return {"head": digest(encode(row)), "notice": notice}


def render(page):
    """Compare all RGB pixels including plots, labels, paths and photographs."""
    import pymupdf
    if not 0 < page.rect.width * page.rect.height <= 6_000_000:
        raise ValueError("Page outside rendering budget")
    pixels = page.get_pixmap(dpi=96, colorspace=pymupdf.csRGB, alpha=False, annots=True)
    return pixels.width, pixels.height, pixels.samples


def tiles(a, b):
    cols, rows = GRID
    if a[:2] != b[:2]:
        return ["1" * cols] * rows
    w, h, original = a
    current = b[2]
    old, new = memoryview(original), memoryview(current)
    def different(i, j):
        left, right = i*w//cols, (i+1)*w//cols
        for line in range(j*h//rows, (j+1)*h//rows):
            lo, hi = (line*w+left)*3, (line*w+right)*3
            if old[lo:hi] != new[lo:hi]:
                return "1"
        return "0"
    return ["".join(different(i, j) for i in range(cols)) for j in range(rows)]


def caption_hits(page, labels):
    # Exact block prefixes avoid most passing mentions in running text.
    blocks = [row[4].strip() for row in page.get_text("blocks") if row[6] == 0]
    return {label for label in labels if any(block.startswith(label) for block in blocks)}


def page_delta(before, after, labels=()):
    import pymupdf
    changes = []
    with pymupdf.open(stream=before, filetype="pdf") as a, pymupdf.open(
            stream=after, filetype="pdf") as b:
        if max(len(a), len(b)) > 250:
            raise ValueError("Page limit exceeded")
        for number, (x, y) in enumerate(zip_longest(a, b), 1):
            if x is None or y is None:
                changes.append({"page": number, "length_change": "added" if x is None else "removed"})
                continue
            tx, ty = (" ".join(p.get_text().split()) for p in (x, y))
            grid = tiles(render(x), render(y))
            visible = any("1" in r for r in grid)
            if tx != ty or visible:
                markers = caption_hits(x, labels) & caption_hits(y, labels) if labels else set()
                changes.append(dict(page=number, text=tx != ty, visual=visible,
                                    common_captions=sorted(markers),
                                    tiles=grid if visible else []))
        return dict(pages=[len(a), len(b)], changed=changes)


def fetch(url, expected, folder):
    # Only the six public URLs from the accompanying reviewed manifest.
    path = folder / (expected + ".pdf")
    if not path.exists():
        req = Request(url, headers={"User-Agent": "FolioTrace/1.0 (https://github.com/Quackan)"})
        with urlopen(req, timeout=45) as res:
            raw = res.read(MAX_BYTES + 1)
        if digest(raw) != expected:
            raise ValueError("Source bytes differ from the frozen pin. Review before using.")
        with path.open("xb") as f:
            f.write(raw)
    raw = read_pdf(path)
    if digest(raw) != expected:
        raise ValueError("Cached file differs from the pin")
    return raw


def replay(folder, output, byte_only=False):
    folder.mkdir(exist_ok=True, parents=True)
    results = []
    failed = False
    for sample in read(ROOT / "editions.json"):
        link = sample["review"]
        try:
            before, after = [fetch(url, link[name], folder) for url, name in
                             zip(sample["versions"], ("before", "after"), strict=True)]
            baseline = compare(sample["doi"], before, after)
            reviewed = compare(sample["doi"], before, after, [link])
            if (baseline["state"] != "review_required" or reviewed["state"] != "linked"
                    or baseline["change_id"] != reviewed["change_id"]):
                raise ValueError("Control mismatch")
            result = dict(key=sample["key"], withheld=baseline["state"], notice=reviewed)
            if not byte_only:
                result["delta"] = page_delta(before, after, sample["labels"])
                observed = {p["page"]: p["common_captions"] for p in result["delta"]["changed"]
                            if p.get("visual") and p.get("common_captions")}
                result["located"] = sorted(observed)
                expected = {n: [label] for n, label in
                            zip(sample["expected_pages"], sample["labels"], strict=True)}
                if observed != expected:
                    failed = True
            print(sample["publisher"], reviewed["state"], result.get("located", "byte check only"))
        except Exception as err:
            failed = True
            result = dict(key=sample["key"], error=str(err))
            print(sample["publisher"], "INCOMPLETE", err)
        results.append(result)
    dump(output, results)
    if failed:
        raise SystemExit("Incomplete replay. Inspect the output.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_subparsers(dest="action", required=True)
    demo = options.add_parser("replay")
    demo.add_argument("--cache", type=Path, default=Path("downloads"))
    demo.add_argument("--out", default="replay.json")
    demo.add_argument("--bytes-only", action="store_true")
    for cmd in ["watch", "compare"]:
        sub = options.add_parser(cmd)
        sub.add_argument("doi")
        if cmd == "watch":
            sub.add_argument("--archive", default="archive")
        else:
            sub.add_argument("before")
            sub.add_argument("--pages", action="store_true")
        sub.add_argument("current")
        sub.add_argument("--reviews", help="JSON array of reviewed DOI, before, after and notice records")
    args = parser.parse_args()
    if args.action == "replay":
        return replay(args.cache, args.out, args.bytes_only)
    reviews = read(args.reviews) if args.reviews else []
    if args.action == "watch":
        result = watch(args.archive, args.doi, args.current, reviews)
    else:
        a, b = read_pdf(args.before), read_pdf(args.current)
        result = compare(args.doi, a, b, reviews)
        if args.pages:
            result["delta"] = page_delta(a, b)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

