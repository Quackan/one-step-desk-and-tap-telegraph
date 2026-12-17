"""Replay the deposit and challenge its checks using disposable copies only."""
import csv
import io
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import witness as w


def must_hold(label, fn, expected):
    try:
        fn()
    except (FileNotFoundError, ValueError) as err:
        if expected not in str(err):
            raise
        print("HOLD", label, "-", expected)
    else:
        raise AssertionError(f"false pass: {label}")


def main(archive, pin):
    here = Path(__file__).resolve().parent
    code = w.lf(here/"witness.py")
    w.verify(archive, here, code, pin)
    spec = w.lf(here/"recipe.json")
    with TemporaryDirectory() as tmp:
        dest = Path(tmp)
        recipe, data, manifest = [dest / f for f in ("recipe.json", "monthly.csv", "provenance.json")]
        recipe.write_bytes(spec)
        w.require(w.make(archive, dest, code) == pin, "rebuild differs")
        def check():
            return w.verify(archive, dest, code, pin)
        check()
        raw, proof = data.read_bytes(), manifest.read_bytes()
        counts = list(csv.DictReader(io.StringIO(raw.decode())))
        w.require(len(counts) == 24 and sum(int(r["cnt"]) for r in counts) == 3292679,
                  "unexpected total")
        print("PASS supplied deposit and clean rebuild. Absent slots:",
              sum(int(r["absent_slots"]) for r in counts))
        must_hold("overwrite attempt", lambda: w.make(archive, dest, code), "will not overwrite")
        data.write_bytes(raw.replace(b"38189", b"38190"))
        must_hold("one rental added", check, "differs at 2011-01")
        data.write_bytes(b"\n".join(raw.splitlines()[:-1])+b"\n")
        must_hold("last month removed", check, "missing records")
        lines = raw.splitlines(keepends=True)
        lines[1], lines[2] = lines[2], lines[1]
        data.write_bytes(b"".join(lines))
        must_hold("swapped months", check, "differs at 2011-01")
        data.write_bytes(raw.replace(b"38189", b"38190"))
        altered = json.loads(proof)
        altered["steps"][-1]["sha256"] = w.digest(data.read_bytes())
        fake = (json.dumps(altered, indent=2, sort_keys=True)+"\n").encode()
        manifest.write_bytes(fake)
        must_hold("rewritten total and sidecar", check, "external receipt")
        must_hold("replacement sidecar even with its new pin",
                  lambda: w.verify(archive, dest, code, w.digest(fake)), "differs on replay")
        data.write_bytes(raw)
        manifest.write_bytes(proof)
        must_hold("different source", lambda: w.verify(archive+b"x", dest, code, pin),
                  "source archive differs")
        must_hold("different engine text", lambda: w.verify(archive, dest, code+b"# edit", pin),
                  "differs on replay")
        recipe.write_bytes(spec.replace(b"sum recorded", b"guess"))
        must_hold("different recipe", check, "differs on replay")
        recipe.write_bytes(spec)
        manifest.unlink()
        must_hold("missing sidecar", check, "provenance.json")
        manifest.write_bytes(proof)
        check()

    # Exercise the integrity checks inside the source pin as well.
    with ZipFile(io.BytesIO(archive)) as z:
        hours, days = z.read("hour.csv"), z.read("day.csv")
    source = json.loads(spec)
    def reconcile(rows, summaries=days):
        w.reduce_counts(rows, summaries, source)
    line = hours.splitlines(keepends=True)[1]
    must_hold("repeated observation", lambda: reconcile(hours+line), "duplicate")
    must_hold("broken parts", lambda: reconcile(hours.replace(b",3,13,16\r", b",3,13,17\r", 1)),
              "bad count")
    must_hold("balanced edit of parts and count",
              lambda: reconcile(hours.replace(b",3,13,16\r", b",4,13,17\r", 1)),
              "control mismatch")
    must_hold("missing control date",
              lambda: reconcile(hours, b"".join(days.splitlines(keepends=True)[:-1])),
              "date coverage")
    print("PASS all 14 intentional failures held. Changes were confined to memory or temporary files.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python challenge.py PATH_TO_BIKE_ZIP RECEIPT")
    main(Path(sys.argv[1]).read_bytes(), sys.argv[2])

