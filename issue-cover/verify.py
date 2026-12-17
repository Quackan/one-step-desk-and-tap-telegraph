"""Audit all modeled years, including every zero-, one- and two-payer loss set."""
from cover import cost, plan, read, replay, settle, unique
import itertools as it
import json
import sys
import urllib.request

URL = "https://api.crossref.org/journals/2475-9066/works?filter=from-pub-date:{y}-01-01,until-pub-date:{y}-12-31,type:journal-article&rows=0"


def check(cond, label):
    if not cond:
        raise AssertionError(label)


def must_fail(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("Bad input slipped through")


def audit(p):
    rows = replay(p)
    audited = []
    cases = 0
    for row in rows:
        calls = row["calls"]
        k = p["missing_sponsors"]
        check(row["author_fee"] == 0 and calls, "fee or missing proposal")
        check(all(0 <= v <= p["sponsor_caps_cents"][s] for s, v in calls.items()), "cap")
        for size in range(k+1):
            for lost in it.combinations(calls, size):
                r = settle(row, {s: v for s, v in calls.items() if s not in lost})
                check(r["closing"] >= row["protected_reserve"], "reserve")
                cases += 1
        c = row["call_ceiling"]
        less = sorted(min(c-1, v) for v in p["sponsor_caps_cents"].values())
        check(sum(less[:len(less)-k]) < row["needed"], "nonminimal ceiling")
        audited.append({key: v for key, v in row.items() if key != "calls"})
    check(len(rows) == 3 and cases == 1056, "coverage")
    first = rows[0]
    must_fail(lambda: settle(first, {"unknown": 1}))
    must_fail(lambda: settle(first, {"small-1": -1}))
    must_fail(lambda: settle(first, {"small-1": 25001}))
    must_fail(lambda: unique([("A", 1), ("A", 1)]))
    must_fail(lambda: cost(p, 4.5))
    check(settle(first, {})["decision"] == "HOLD", "unpaid promises")
    check(plan(p, 401, 2000000)["call_ceiling"] == 0, "excess opening funds")
    check(plan(dict(p, missing_sponsors=26), 401, 0)["proposal"] == "HOLD", "everyone leaves")
    third = replay(p, extra_losses=1)[0]["simulated"]
    check(third["decision"] == "HOLD", "third loss")
    stress = {name: plan(dict(p, **delta), n, 0)["gap"] for name, n, delta in [
        ("cold_start_550", 550, {}), ("double_labour", 401, dict(per_article_cents=4100)),
        ("price_shock_50pct", 401, dict(shock_percent=50))]}
    check(min(stress.values()) > 0, "stress should fail")
    naive = replay(dict(p, missing_sponsors=0), extra_losses=2)[0]["simulated"]
    check(naive["decision"] == "HOLD", "naive baseline")
    return dict(units="US cents", loss_sets_checked=cases, simulation=audited,
                unprotected_plan_losing_two=naive, third_loss=third,
                extra_funds_needed_in_failed_plans=stress)


if __name__ == "__main__":
    config = read("example.json")
    print(json.dumps(audit(config), indent=2))
    if "--live" in sys.argv:
        for year, frozen in zip(range(2023, 2026), config["volumes"]):
            req = urllib.request.Request(URL.format(y=year), headers={"User-Agent": "IssueCover/1.0"})
            with urllib.request.urlopen(req, timeout=25) as r:
                live = json.load(r)["message"]["total-results"]
            print(year, "snapshot", frozen, "live", live, "difference", live-frozen)

