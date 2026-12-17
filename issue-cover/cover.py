"""Issue Cover. Offline journal funding gate. Amounts are integer cents."""
import argparse
import json
from pathlib import Path


def amount(n):
    if type(n) is not int or n < 0:
        raise ValueError("Expected a nonnegative integer")
    return n


def unique(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError("Duplicate identifier: " + k)
        out[k] = v
    return out


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique)


def up(a, b):
    return (a + b - 1) // b


def safe_total(calls, k):
    # Worst case: k largest independent payers missing.
    return sum(sorted(calls.values(), reverse=True)[k:])


def cost(p, n):
    base = amount(p["annual_fixed_cents"]) + amount(p["per_article_cents"]) * amount(n)
    bill = up(base * (100 + amount(p["shock_percent"])), 100)
    floor = up(bill * amount(p["reserve_months"]), 12)
    return bill, floor


def plan(p, n, bank):
    k = amount(p["missing_sponsors"])
    caps = p["sponsor_caps_cents"]
    if not all(name.strip() for name in caps):
        raise ValueError("Empty sponsor")
    top = max((amount(c) for c in caps.values()), default=0)
    bill, floor = cost(p, n)
    need = max(0, bill + floor - amount(bank))

    def calls(level):
        return {s: min(v, level) for s, v in caps.items()}

    lo, hi = 0, top
    while lo < hi:
        mid = (lo + hi) // 2
        if safe_total(calls(mid), k) >= need:
            hi = mid
        else:
            lo = mid + 1
    ask = calls(lo)
    secured = safe_total(ask, k)
    gap = max(0, need - secured)
    return dict(articles=n, author_fee=0, opening=bank, stressed_cost=bill,
                protected_reserve=floor, needed=need, gap=gap,
                call_ceiling=None if gap else lo, calls={} if gap else ask,
                after_losses=secured, proposal="HOLD" if gap else "CONDITIONAL")


def settle(row, paid):
    """Only verified net receipts from the treasurer count. Never move money."""
    if row["gap"]:
        raise ValueError("No funded plan")
    for sponsor, cash in paid.items():
        if sponsor not in row["calls"] or amount(cash) > row["calls"][sponsor]:
            raise ValueError("Check receipt for " + sponsor)
    closing = row["opening"] + sum(paid.values()) - row["stressed_cost"]
    gap = max(0, row["protected_reserve"] - closing)
    return dict(decision="HOLD" if gap else "COVERED", cash_gap=gap,
                closing=None if gap else closing)


def replay(p, extra_losses=0):
    bank = p["opening_cents"]
    rows = []
    for n in p["volumes"]:
        row = plan(p, n, bank)
        rows.append(row)
        if row["gap"]:
            break
        calls = row["calls"]
        lost = sorted(calls, key=calls.get, reverse=True)[:p["missing_sponsors"] + amount(extra_losses)]
        receipt = settle(row, {s: c for s, c in calls.items() if s not in lost})
        row["simulated"] = receipt
        if receipt["decision"] == "HOLD":
            break
        bank = receipt["closing"]
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("config", nargs="?", default="example.json")
    ap.add_argument("--paid", help="JSON map of NET receipts for first volume only")
    ap.add_argument("--extra-losses", type=int, default=0, help="stress replay only")
    args = ap.parse_args()
    p = read(args.config)
    if args.paid:
        if args.extra_losses:
            ap.error("use --extra-losses only in simulations")
        row = plan(p, p["volumes"][0], p["opening_cents"])
        if not row["gap"]:
            row["cash_check"] = settle(row, read(args.paid))
        print(json.dumps(row, indent=2))
    else:
        print(json.dumps({"simulation_only": replay(p, args.extra_losses)}, indent=2))

