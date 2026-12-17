"""Public bid replay. All identity checks and workload assumptions are explicitly separated."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import random
import statistics
import time
import urllib.request
from relay import match, report

BASE = "https://raw.githubusercontent.com/PrefLib/PrefLib-Data/main/datasets/00037%20-%20aamas/00037-0000000"
DATA = [
 (2015,613,201,"bd62012300305b2a474590753d7357f8f9acde26152c87a091cad1c1bbd14ca0"),
 (2016,442,161,"e9f63821a2119b5c0e6e685a03ae5671a211a85a73a602a79e83b24e87a0f1ad"),
 (2021,526,667,"8549b841b2505ae8ee72a32d5563eb612c80e24185bc536d9a7ef83fb81672d7")]


def public_bids(i, directory):
    year, n, m, digest = DATA[i-1]
    path = directory / (str(i)+".cat")
    if path.exists():
        raw = path.read_bytes()
    else:
        with urllib.request.urlopen(BASE + str(i) + ".cat", timeout=45) as response:
            raw = response.read(3000000)
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Source changed. Inspect before updating the study.")
    if not path.exists():
        directory.mkdir(exist_ok=True, parents=True)
        path.write_bytes(raw)
    text = raw.decode("utf-8")
    if "# category name 1: yes" not in text.lower():
        raise ValueError("Check bid semantics")
    graph = {p: set() for p in range(1, n+1)}
    conflicts = set()
    r = 0
    for line in text.splitlines():
        if line.startswith("#") or not line.strip():
            continue
        copies, body = line.split(":", 1)
        parts = re.findall(r"\{[^}]*\}|\d+", body)
        groups = [set(map(int, re.findall(r"\d+", block))) for block in parts]
        if int(copies) != 1 or len(groups) != 4 or groups[0] & set.union(*groups[1:]):
            raise ValueError("Check profile")
        for p in groups[0]:
            graph[p].add(r)
        if year == 2021:
            conflicts.update((p, r) for p in groups[-1])
        r += 1
    if r != m:
        raise ValueError("Unexpected number of ballots")
    return graph, r, conflicts


def compare(graph, m, conflicts, cap):
    budget = {r: cap for r in range(m)}
    results = {}
    for method in ("greedy", "scarce", "relay"):
        chosen = match(graph, budget, method)
        for p, rs in chosen.items():
            if len(rs) > 2 or not rs.issubset(graph[p]) or any((p,r) in conflicts for r in rs):
                raise AssertionError("Disallowed pair")
        summary = report(chosen)
        if summary["max_load"] > cap:
            raise AssertionError("Overload")
        results[method] = summary
    return results


def run(directory):
    results = {}
    for i, (year, *_) in enumerate(DATA, start=1):
        graph, m, conflicts = public_bids(i, directory)
        bids = sum(map(len, graph.values()))
        # Sensitivity to manuscript order at two seats per reviewer.
        totals = []
        keys = list(graph)
        for seed in range(50):
            order = random.Random(seed).sample(keys, len(keys))
            permuted = {p:graph[p] for p in order}
            greedy = match(permuted, dict.fromkeys(range(m), 2), "greedy")
            totals.append(report(greedy)["two"])
        baseline = dict(minimum=min(totals), median=statistics.median(totals), maximum=max(totals))
        # Replay historical YES edges only. Never impute present consent.
        results[year] = dict(reviewers=m, papers=len(graph), yes=bids,
                             shuffled_greedy_two_seats=baseline,
                             explicit_conflicts=len(conflicts) if year==2021 else None,
                             by_capacity={cap: compare(graph, m, conflicts, cap)
                                          for cap in [1,2,3,4,5,6]})
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cache", type=Path, default=Path("cache"))
    args = ap.parse_args()
    start = time.perf_counter()
    print(json.dumps(run(args.cache), indent=2))
    import sys
    print("seconds including data access:", round(time.perf_counter()-start,3), file=sys.stderr)
    graph, m, _ = public_bids(3, args.cache)
    durations = []
    for _ in range(11):
        start = time.perf_counter()
        match(graph, dict.fromkeys(range(m), 2))
        durations.append(1000*(time.perf_counter()-start))
    print("2021 solver only, median ms of 11:", round(statistics.median(durations),2), file=sys.stderr)

