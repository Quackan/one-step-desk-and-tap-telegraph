"""Offline regression, consent and exhaustive matching tests."""
import csv
from datetime import date
from itertools import combinations, product
import unittest
from relay import match, prepare, shortlist


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.on = date(2026, 12, 17)
        with open("roster.csv", encoding="utf-8", newline="") as f:
            self.rows = list(csv.DictReader(f))

    def test_example(self):
        d = shortlist(self.rows, self.on)
        self.assertEqual([x["shortlist"] for x in d["papers"]], [["R2","R3"],["R1","R4"],["R9"]])
        self.assertEqual(sum(d["screened_out"].values()), 5)
        self.assertEqual(d["totals"]["max_load"], 1)
        self.assertEqual(d["papers"][2]["action"], "RECRUIT")

    def test_hold_uncleared(self):
        for name, bad in [("bid", "MAYBE"), ("bid", ""), ("bid", "NO"), ("qualified", "NO"),
                          ("independent", "UNKNOWN"), ("independent", "NO"), ("coi_ref", " "),
                          ("expertise_ref", ""), ("withdrawn", "YES"), ("withdrawn", ""),
                          ("verified_on", "2026-12-18"), ("valid_until", "2026-12-16"),
                          ("valid_until", ""), ("remaining_slots", "0")]:
            with self.subTest(field=name, value=bad):
                row = {**self.rows[0], name: bad}
                graph, _, _ = prepare([row], self.on)
                self.assertEqual(graph["P1"], set())

    def test_inconsistency_stops_import(self):
        a = self.rows[0]
        for b in (dict(a, bid="NO"), dict(a, paper="P8", remaining_slots="2"),
                  dict(a, paper="P8", valid_until="yesterday"), dict(a, reviewer="r@email")):
            with self.assertRaises(ValueError):
                prepare([a,b], self.on)

    def test_swap(self):
        g = {0: {0,1}, 1: {0,2}, 2: {0,2}}
        budget = {0:1,1:1,2:1}
        self.assertEqual(sum(bool(s) for s in match(g,budget,"scarce").values()), 2)
        self.assertEqual(sum(bool(s) for s in match(g,budget).values()), 3)

    def test_exhaustive(self):
        # Compare to complete enumeration, independent of the path algorithm.
        ids = range(3)
        for mask in range(512):
            g = {p:{r for r in ids if (mask >> (3*p+r)) & 1} for p in ids}
            options = [[c for n in range(3) for c in combinations(g[p], n)] for p in ids]
            possibilities = [(tuple(sum(r in pick for pick in xs) for r in ids),
                              (sum(bool(s) for s in xs), sum(map(len,xs))))
                             for xs in product(*options)]
            for caps in product((1,2),repeat=3):
                want = max(score for loads, score in possibilities
                           if all(a <= b for a,b in zip(loads, caps)))
                picks = match(g, dict(enumerate(caps)))
                self.assertTrue(all(picks[p] <= g[p] and len(picks[p]) <= 2 for p in ids))
                self.assertTrue(all(sum(r in s for s in picks.values()) <= caps[r] for r in ids))
                self.assertEqual((sum(bool(s) for s in picks.values()), sum(map(len,picks.values()))),
                                 want, (mask, caps))


if __name__ == "__main__":
    unittest.main()

