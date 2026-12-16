import importlib.util
import tempfile
import unittest
from pathlib import Path

import folio


class ReceiptTests(unittest.TestCase):
    doi = "10.5555/work"
    a, b = b"%PDF-1.4\nA", b"%PDF-1.4\nB"
    pin = {"doi": doi, "before": folio.digest(a), "after": folio.digest(b),
           "notice": "https://example.org/correction"}

    def test_noop(self):
        self.assertEqual(folio.compare(self.doi, self.a, self.a, [self.pin])["state"], "unchanged")

    def test_review_keeps_identity(self):
        missing = folio.compare(self.doi, self.a, self.b)
        linked = folio.compare("https://doi.org/10.5555/WORK", self.a, self.b, [self.pin]*2)
        self.assertEqual((missing["state"], linked["state"]), ("review_required", "linked"))
        self.assertEqual(linked["links"], [self.pin["notice"]])
        self.assertEqual(missing["change_id"], linked["change_id"])

    def test_stale_or_wrong_notice(self):
        for doi, a, b in [(self.doi, self.b, self.a), (self.doi, self.a, self.b+b"!"),
                          ("10.5555/other", self.a, self.b)]:
            self.assertEqual(folio.compare(doi, a, b, [self.pin])["state"], "review_required")

    def test_storage_round_trip_and_tamper(self):
        with tempfile.TemporaryDirectory() as folder:
            src = Path(folder)/"current.pdf"
            dest = Path(folder)/"archive"
            def run(data):
                src.write_bytes(data)
                return folio.watch(dest, self.doi, src, [self.pin])
            first = run(self.a)
            self.assertEqual(run(self.a)["head"], first["head"])
            self.assertEqual(run(self.b)["notice"]["state"], "linked")
            self.assertEqual(run(self.a)["notice"]["state"], "review_required")
            self.assertEqual(len(list(dest.rglob("*.pdf"))), 2)
            self.assertEqual(len(list(dest.rglob("*.json"))), 3)
            row = next(dest.rglob("00000001.json"))
            folio.dump(row, dict(folio.read(row), captured_utc="edited"))
            with self.assertRaisesRegex(ValueError, "Broken archive"):
                run(self.b)

    def test_archive_bytes_checked(self):
        with tempfile.TemporaryDirectory() as folder:
            src = Path(folder)/"article.pdf"
            src.write_bytes(self.a)
            folio.watch(folder, self.doi, src)
            next(Path(folder).rglob(folio.digest(self.a)+".pdf")).write_bytes(self.b)
            with self.assertRaisesRegex(ValueError, "Archive bytes"):
                folio.watch(folder, self.doi, src)

    def test_corner_pixel(self):
        # Uneven dimensions ensure the last row and last column are included.
        raw = bytes(3*49*81)
        changed = folio.tiles((49,81,raw), (49,81,raw[:-1]+b"\x01"))
        self.assertEqual("".join(changed).count("1"), 1)
        self.assertEqual(changed[-1][-1], "1")

    def test_public_evidence_linkage(self):
        examples = folio.read(folio.ROOT/"editions.json")
        records = folio.read(folio.ROOT/"evidence.json")
        self.assertEqual(len({s["publisher"] for s in examples}), 3)
        for sample, output in zip(examples, records, strict=True):
            review = sample["review"]
            self.assertEqual(sample["key"], output["key"])
            self.assertEqual(output["withheld"], "review_required")
            self.assertEqual(output["notice"]["state"], "linked")
            self.assertEqual(output["notice"]["links"], [review["notice"]])
            self.assertEqual(sample["expected_pages"], output["located"])
            for name in ("before","after"):
                self.assertEqual(output["notice"][name], review[name])


@unittest.skipUnless(importlib.util.find_spec("pymupdf"), "Optional rendering dependency")
class PageChecks(unittest.TestCase):
    def pdf(self, text="A", offset=0, pages=1, subject="a"):
        import pymupdf
        with pymupdf.open() as doc:
            doc.set_metadata({"subject": subject})
            for _ in range(pages):
                page = doc.new_page()
                page.insert_text((80, 110), text)
                page.draw_line((60, 300), (200, 300+offset), color=(0,0,1))
            return doc.tobytes()

    def test_only_vector_shape_changed(self):
        found = folio.page_delta(self.pdf(), self.pdf(offset=18))["changed"][0]
        self.assertFalse(found["text"])
        self.assertTrue(found["visual"])

    def test_only_metadata_changed(self):
        a, b = self.pdf(), self.pdf(subject="b")
        self.assertEqual(folio.compare("work",a,b)["state"], "review_required")
        self.assertEqual(folio.page_delta(a,b)["changed"], [])

    def test_text_and_extra_page(self):
        found = folio.page_delta(self.pdf(), self.pdf(text="B",pages=2))["changed"]
        self.assertTrue(found[0]["text"] and found[0]["visual"])
        self.assertEqual(found[1], {"page":2,"length_change":"added"})


if __name__ == "__main__":
    unittest.main()

