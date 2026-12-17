"""Review Relay. Create private shortlists. No mail, network or persistent state."""
import argparse
import csv
from collections import Counter, deque
from datetime import date
import json
from pathlib import Path
import re


def prepare(rows, on):
    """One row per pair with independent review by an editor. Fail closed."""
    allowed, limits, seen, held = {}, {}, set(), Counter()
    for row in rows:
        p, r = row["paper"], row["reviewer"]
        if not all(re.fullmatch(r"[A-Za-z0-9_-]{1,64}", x) for x in (p, r)):
            raise ValueError("Use opaque reviewer and paper codes")
        if (p,r) in seen:
            raise ValueError("Resolve duplicate or conflicting decision first")
        seen.add((p,r))
        cap = int(row["remaining_slots"])
        if cap < 0 or limits.setdefault(r, cap) != cap:
            raise ValueError("Inconsistent workload limit")
        allowed.setdefault(p, set())
        checks = [
            (row["bid"] == "YES", "no explicit yes"),
            (row["qualified"] == "YES" and bool(row["expertise_ref"].strip()), "expertise pending"),
            (row["independent"] == "YES" and bool(row["coi_ref"].strip()), "COI pending"),
            (row["withdrawn"] == "NO", "withdrawal or unknown"),
            (cap > 0, "no capacity"),
            (bool(row["valid_until"]) and bool(row["verified_on"]) and
             date.fromisoformat(row["verified_on"]) <= on <= date.fromisoformat(row["valid_until"]),
             "outside validity window")]
        reason = next((key for passed, key in checks if not passed), None)
        if reason:
            held[reason] += 1
        else:
            allowed[p].add(r)
    return allowed, limits, dict(held)


def match(allowed, limits, method="relay"):
    """Two rounds. Keep prior seats filled while rerouting tentative reviewers."""
    papers = list(allowed)
    if method != "greedy":
        papers.sort(key=lambda p: (len(allowed[p]), p))
    chosen = {p: set() for p in papers}
    busy = {r: set() for r in limits}

    def augment(root):
        queue = deque([root])
        previous = {root: None}
        via = {}
        while queue:
            p = queue.popleft()
            for r in sorted(allowed[p] - chosen[p], key=lambda x: (len(busy[x]), x)):
                if r in via:
                    continue
                via[r] = p
                if len(busy[r]) < limits[r]:
                    # Flip the whole path only after finding a free slot.
                    while r is not None:
                        paper = via[r]
                        old = previous[paper]
                        if old is not None:
                            chosen[paper].remove(old)
                            busy[old].remove(paper)
                        chosen[paper].add(r)
                        busy[r].add(paper)
                        r = old
                    return True
                if method == "relay":
                    for alt in sorted(busy[r]):
                        if alt not in previous:
                            previous[alt] = r
                            queue.append(alt)
        return False

    if method not in {"relay", "greedy", "scarce"}:
        raise ValueError("Unknown method")
    for seats in (1, 2):
        for p in papers:
            if len(chosen[p]) == seats - 1:
                augment(p)
    return chosen


def report(chosen):
    hist = Counter(map(len, chosen.values()))
    loads = Counter(r for group in chosen.values() for r in group)
    return dict(papers=len(chosen), two=hist[2], one=hist[1], zero=hist[0],
                seats=sum(loads.values()), distinct_reviewers=len(loads),
                max_load=max(loads.values(), default=0))


def shortlist(rows, on):
    eligible, limits, held = prepare(rows, on)
    chosen = match(eligible, limits)
    return dict(as_of=on.isoformat(), screened_out=held, totals=report(chosen),
                papers=[dict(paper=p, shortlist=sorted(chosen[p]), vacancies=2-len(chosen[p]),
                             action="EDITOR CHECK" if len(chosen[p]) == 2 else "RECRUIT")
                        for p in sorted(chosen)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--on", type=date.fromisoformat, default=date.today())
    args = parser.parse_args()
    with Path(args.file).open(encoding="utf-8-sig", newline="") as f:
        print(json.dumps(shortlist(csv.DictReader(f), args.on), indent=2))

