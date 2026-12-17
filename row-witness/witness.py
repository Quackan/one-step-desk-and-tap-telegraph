"""Row Witness. Verify a published reduction from hourly counts to monthly totals."""
import argparse
import csv
import hashlib
import io
import json
import re
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from zipfile import ZipFile, BadZipFile


def require(test, why):
    if not test:
        raise ValueError(why)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def lf(path):
    return path.read_bytes().replace(b"\r\n", b"\n")


def read_counts(data, spec, hourly):
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
    parts = spec["parts"] + [spec["total"]]
    needed = [spec["date"]] + parts + ([spec["slot"]] if hourly else [])
    header = reader.fieldnames or []
    require(len(header) == len(set(header)) and set(needed) <= set(header), "invalid header")
    seen = set()
    by_date = defaultdict(list)
    for n, row in enumerate(reader, start=1):
        require(None not in row and None not in row.values(), f"ragged input record {n}")
        d = row[spec["date"]]
        require(date.fromisoformat(d).isoformat() == d, "expected ISO calendar dates")
        slot = int(row[spec["slot"]]) if hourly else 0
        require(0 <= slot < 24 and (d, slot) not in seen, f"duplicate or invalid slot on {d}")
        seen.add((d, slot))
        values = [int(row[k]) for k in parts]
        require(min(values) >= 0 and sum(values[:-1]) == values[-1], f"bad count on {d}")
        # Record ordinals start at one after the header. This commits to all fields.
        by_date[d].append((n, values, digest(canonical(row))))
    return by_date


def add(records):
    return [sum(group) for group in zip(*(r[1] for r in records))]


def evidence(rows):
    ids = [r[0] for r in rows]
    spans = []
    for n in sorted(ids):
        if spans and n == spans[-1][1] + 1:
            spans[-1][1] = n
        else:
            spans.append([n, n])
    return {"records": len(ids), "ordinals": spans,
            "sha256": digest(canonical([[n, h] for n, _, h in rows]))}


def reduce_counts(hourly_bytes, daily_bytes, spec):
    hours = read_counts(hourly_bytes, spec, True)
    days = read_counts(daily_bytes, spec, False)
    start, stop = (date.fromisoformat(spec[k]) for k in ("from", "through"))
    require(0 <= (stop - start).days < 36525, "invalid coverage window")
    expected = {(start + timedelta(days=i)).isoformat() for i in range((stop-start).days+1)}
    require(hours.keys() == days.keys() == expected, "date coverage differs")
    by_month = defaultdict(list)
    for d in sorted(expected):
        require(add(hours[d]) == days[d][0][1], f"control mismatch on {d}")
        by_month[d[:7]].append(d)
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["month", "days", "reported_slots", "absent_slots"] + spec["parts"] + [spec["total"]])
    proofs = []
    for month, dates in sorted(by_month.items()):
        obs = [r for d in dates for r in hours[d]]
        control = [days[d][0] for d in dates]
        row = [month, len(dates), len(obs), 24 * len(dates)-len(obs)] + add(obs)
        writer.writerow(row)
        proofs.append({"month": month, "observations": evidence(obs), "control": evidence(control),
                       "row_sha256": digest(canonical(row))})
    return output.getvalue().encode(), proofs


def derive(archive, recipe, engine):
    spec = json.loads(recipe)
    require(digest(archive) == spec["archive_sha256"], "source archive differs from pin")
    cols = [spec["date"], spec["slot"], spec["total"]] + spec["parts"]
    require(spec["parts"] and len(set(cols)) == len(cols) and
            all(re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", k) for k in cols), "bad column mapping")
    require(not set(cols).intersection({"month", "days", "reported_slots", "absent_slots"}),
            "reserved column name")
    require(spec["control"] != spec["observations"], "control must be separate")
    with ZipFile(io.BytesIO(archive)) as z:
        def member(key):
            name = spec[key]
            require(z.namelist().count(name) == 1, "missing or ambiguous source member")
            require(z.getinfo(name).file_size <= 32_000_000, "member exceeds demo size limit")
            return z.read(name)
        hourly, daily = member("observations"), member("control")
    data, proofs = reduce_counts(hourly, daily, spec)
    steps = []
    def record(action, **fields):
        event = dict(action=action, previous=steps[-1]["id"] if steps else None, **fields)
        steps.append(dict(event, id=digest(canonical(event))))
    record("acquire", source=spec["source"], archive_sha256=digest(archive))
    record("select", members={spec["observations"]: digest(hourly), spec["control"]: digest(daily)})
    record("reconcile_and_sum", recipe_sha256=digest(recipe), engine_sha256=digest(engine),
           matched_days=sum(r["control"]["records"] for r in proofs),
           observed_slots=sum(r["observations"]["records"] for r in proofs),
           row_evidence_sha256=digest(canonical(proofs)))
    record("deposit", file="monthly.csv", sha256=digest(data), rows=len(proofs))
    sidecar = {"format": "row-witness/1", "steps": steps, "rows": proofs}
    return data, (json.dumps(sidecar, indent=2, sort_keys=True)+"\n").encode()


def make(archive, folder, engine):
    data, sidecar = derive(archive, lf(folder / "recipe.json"), engine)
    for name in ["monthly.csv", "provenance.json"]:
        require(not (folder / name).exists(), f"will not overwrite {name}")
    (folder / "monthly.csv").write_bytes(data)
    (folder / "provenance.json").write_bytes(sidecar)
    return digest(sidecar)


def verify(archive, folder, engine, receipt):
    require(re.fullmatch("[0-9a-f]{64}", receipt), "expected a SHA-256 receipt")
    saved = lf(folder / "provenance.json")
    require(digest(saved) == receipt, "provenance differs from external receipt")
    data, sidecar = derive(archive, lf(folder / "recipe.json"), engine)
    require(saved == sidecar, "source, recipe, engine or row evidence differs on replay")
    deposited = lf(folder / "monthly.csv")
    if data != deposited:
        for n, (a, b) in enumerate(zip(data.splitlines(), deposited.splitlines())):
            if a != b:
                label = a.split(b",")[0].decode() if n else "header"
                raise ValueError(f"monthly.csv differs at {label}")
        raise ValueError("monthly.csv has extra or missing records or separators")
    return json.loads(sidecar)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["build", "check"])
    p.add_argument("archive", type=Path)
    p.add_argument("--folder", type=Path, default=Path(__file__).resolve().parent)
    p.add_argument("--receipt", help="independently retained SHA-256 of provenance.json")
    p.add_argument("--month", help="also show source record ranges for YYYY-MM")
    args = p.parse_args()
    engine = lf(Path(__file__))
    archive = args.archive.read_bytes()
    if args.action == "build":
        require(not args.receipt and not args.month, "use receipt and month only with check")
        print("Retain outside the deposit:", make(archive, args.folder, engine))
        return
    require(bool(args.receipt), "check requires --receipt from outside the deposit")
    result = verify(archive, args.folder, engine, args.receipt)
    summary = result["steps"][2]
    print("PASS", summary["observed_slots"], "observations,", summary["matched_days"],
          "matched days,", len(result["rows"]), "monthly records")
    if args.month:
        rows = [r for r in result["rows"] if r["month"] == args.month]
        require(rows, "month outside deposit")
        print(json.dumps(rows[0], indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, BadZipFile, ValueError, TypeError, KeyError, csv.Error, RuntimeError) as exc:
        sys.exit(f"HOLD: {exc}")

