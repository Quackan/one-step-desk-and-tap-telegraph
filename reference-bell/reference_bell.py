"""Reference Bell | Smart Scholars 8 | Quackan | Python 3.10+, standard library.
Run python reference_bell.py demo.json --check to replay the public example.
See README.md for journal integration, the review boundary and data provenance.
"""
import argparse
import hashlib
import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path
from urllib.parse import quote, unquote
from datetime import datetime, timezone


def doi(value):
    """Match whole identifiers only. Terminal punctuation can be part of a DOI."""
    value = str(value or "").strip()
    raw = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", value, flags=re.I)
    if value != raw:
        raw = unquote(raw)
    raw = re.sub(r"^doi:\s*", "", raw, flags=re.I).lower()
    return raw if re.fullmatch(r"10\.\d{4,9}/[^\s\x00-\x1f\x7f]+", raw) else ""


def url(identifier):
    return "https://doi.org/" + quote(identifier, safe="/")


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def key(*parts):
    return hashlib.sha256(encode(parts).encode()).hexdigest()


SCHEMA = """
CREATE TABLE IF NOT EXISTS records(
 paper TEXT PRIMARY KEY, document TEXT NOT NULL, changed_utc TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS inbox(
 event TEXT, account TEXT, paper TEXT, body TEXT NOT NULL, created_utc TEXT NOT NULL,
 read_utc TEXT, PRIMARY KEY(event, account), FOREIGN KEY(paper) REFERENCES records(paper));
CREATE TABLE IF NOT EXISTS history(
 event TEXT PRIMARY KEY, paper TEXT, cited TEXT, notice TEXT, first_seen TEXT);
CREATE INDEX IF NOT EXISTS inbox_by_user ON inbox(account,read_utc);
"""


def initialize(con):
    con.execute("PRAGMA foreign_keys=ON")
    con.executescript(SCHEMA)


def approved_pairs(notices):
    # A feed alone never authorizes notification. Publisher review is per pair.
    pairs = {}
    for notice in notices:
        n = doi(notice["DOI"])
        approved = {doi(x) for x in notice.get("checked_targets", [])}
        for edge in notice["update-to"]:
            t = doi(edge.get("DOI"))
            if not n or not t or n == t or t not in approved:
                continue
            if edge.get("type") != "retraction":
                continue
            pairs.setdefault(t, {})[n] = {
                "notice": n, "link": url(n), "source": edge.get("source"),
                "date": edge.get("updated", {}).get("date-parts"),
            }
    return pairs


def publish(con, articles, notices, verified_accounts):
    """Install a complete local reference overlay and deliver to the journal inbox.

    A missing feed item must never silently erase a previously issued mark.
    A changed source bibliography goes to the editor for reconciliation.
    """
    pairs = approved_pairs(notices)
    summary = dict(records=0, doi_slots=0, missing_doi=0, marked_records=0,
                   marked_slots=0, new_messages=0, both=0, review=[])
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    seen = set()
    with con:
        con.execute("BEGIN IMMEDIATE")
        for article in articles:
            paper = doi(article["DOI"])
            if not paper or paper in seen:
                raise ValueError("Invalid or duplicate citing article: " + paper)
            seen.add(paper)
            refs = article["dois"]
            if not isinstance(refs, list) or len(refs) > article["reference_count"]:
                raise ValueError("Inconsistent reference counts")
            normalized = [doi(r) for r in refs]
            valid = {r for r in normalized if r}
            summary["records"] += 1
            slots = sum(bool(r) for r in normalized)
            summary["doi_slots"] += slots
            summary["missing_doi"] += article["reference_count"] - slots
            old = con.execute("SELECT document FROM records WHERE paper=?", (paper,)).fetchone()
            doc = json.loads(old[0]) if old else dict(article, reference_updates={})
            if any(doc[k] != article[k] for k in ("dois", "reference_count")):
                raise ValueError("Bibliography changed. Review and version it first: " + paper)
            if not valid:
                summary["review"].append([paper, "no usable reference DOIs"])
            marks = doc["reference_updates"]
            for i, target in enumerate(normalized):
                for n, metadata in pairs.get(target, {}).items():
                    if paper in (target, n):
                        continue
                    change = dict(metadata, cited=target, reference_status="retracted",
                                  notice_also_cited=n in valid)
                    marks.setdefault(str(i), {})[n] = change
            if not old or old[0] != encode(doc):
                con.execute("""INSERT INTO records VALUES(?,?,?) ON CONFLICT(paper) DO UPDATE
                               SET document=excluded.document,changed_utc=excluded.changed_utc""",
                            (paper, encode(doc), now))
            summary["marked_records"] += int(bool(marks))
            summary["marked_slots"] += len(marks)
            if not marks:
                continue
            recipients = verified_accounts.get(paper, [])
            if not isinstance(recipients, list) or any(
                    not isinstance(a, str) or not a.strip() for a in recipients):
                raise ValueError("Use a list of verified journal account IDs")
            if not recipients:
                summary["review"].append([paper, "missing verified author account"])
            deliveries = {}
            for index, changes in marks.items():
                for n, change in changes.items():
                    target = change["cited"]
                    token = key(paper, target, n)
                    deliveries[token] = change
                    if n not in pairs.get(target, {}):
                        summary["review"].append([paper, "recheck missing feed link", n])
            for token, change in deliveries.items():
                target, n = change["cited"], change["notice"]
                if n not in pairs.get(target, {}):
                    continue
                con.execute("INSERT OR IGNORE INTO history VALUES(?,?,?,?,?)",
                            (token, paper, target, n, now))
                also = change["notice_also_cited"]
                summary["both"] += int(also)
                body = (f"Your article {url(paper)} references {url(target)}. "
                        f"The cited work was retracted. Read the notice at {url(n)}. "
                        + ("Your references also include the notice. " if also else "")
                        + "Please review the context. If the citation already discusses the "
                          "retraction, no change may be needed. Otherwise contact the editor "
                          "if a correction is appropriate. This alert concerns the cited work only.")
                for account in sorted(set(recipients)):
                    summary["new_messages"] += con.execute(
                        "INSERT OR IGNORE INTO inbox VALUES(?,?,?,?,?,NULL)",
                        (token, account, paper, body, now)).rowcount
    return summary


def messages(con, account):
    """The host journal supplies the signed-in account, never a URL parameter."""
    return con.execute("""SELECT event, body, read_utc FROM inbox WHERE account=?
                          ORDER BY created_utc, event""", (account,)).fetchall()


def acknowledge(con, account, event):
    with con:
        return con.execute("""UPDATE inbox SET read_utc=CURRENT_TIMESTAMP
                             WHERE event=? AND account=? AND read_utc IS NULL""",
                           (event, account)).rowcount


def replay(data):
    with closing(sqlite3.connect(":memory:")) as c:
        initialize(c)
        rows, notes, owners = data["articles"], data["notices"], data["accounts"]
        run = lambda: publish(c, rows, notes, owners)
        a = run()
        assert [a[k] for k in ("records","doi_slots","missing_doi","marked_records",
                               "marked_slots","both","new_messages")] == [21,1900,812,16,16,1,16]
        assert a["review"] == []
        assert run()["new_messages"] == 0
        for paper, doc in c.execute("SELECT paper,document FROM records"):
            marked = bool(json.loads(doc)["reference_updates"])
            assert marked == (paper in data["expected_hits"])
            assert len(messages(c, owners[paper][0])) == int(marked)
        author = owners[data["expected_hits"][0]][0]
        token, body, _ = messages(c, author)[0]
        assert "10.1126/science.aac6638" in body
        assert acknowledge(c, "other-user", token) == 0
        assert acknowledge(c, author, token) == 1
        assert run()["new_messages"] == 0 and messages(c, author)[0][2]
        assert publish(c, rows, [], owners)["marked_records"] == 16
        assert len(publish(c, rows, [], owners)["review"]) == 16
        # Synthetic edge cases, separate from the public replay.
        test = "10.5555/citing"
        t, n = "10.5555/cited", "10.5555/notice"
        r = [{"DOI":test,"reference_count":4,"dois":[t+"x",t,"https://doi.org/10.5555/CITED",n]}]
        edge = {"type":"correction","DOI":t}
        ns = [{"DOI":n,"checked_targets":[t],"update-to":[edge]}]
        assert publish(c, r, ns, {})["marked_slots"] == 0
        edge["type"] = "retraction"
        assert publish(c, r, [dict(ns[0],checked_targets=[])], {})["marked_slots"] == 0
        assert len(publish(c, r, ns, {})["review"]) == 1
        b = publish(c, r, ns, {test:["A","A","B"]})
        assert (b["marked_slots"],b["new_messages"]) == (2,2)
        assert len(messages(c,"B")) == 1
        try:
            publish(c, [dict(r[0],DOI="10.5555/new"),dict(r[0],dois=[n])], ns, {})
        except ValueError:
            assert not c.execute("SELECT 1 FROM records WHERE paper='10.5555/new'").fetchone()
        else:
            raise AssertionError("Expected rollback on reference changes")
        assert doi("doi:10.5555/AbC.") == "10.5555/abc."
        assert not doi("https://example.org/10.5555/not-a-resolver")
        print("PASS: public replay, redelivery, isolation, audit trail, edge cases and rollback.")
        print(encode(a))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path)
    p.add_argument("--db", default="journal.sqlite3")
    p.add_argument("--check",action="store_true")
    p.add_argument("--show", help="Inspect one citing article in the local journal")
    p.add_argument("--inbox", help="Operator inspection of a local test inbox")
    args = p.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    if args.check:
        if not __debug__:
            raise SystemExit("Please rerun without Python optimization so checks are enabled.")
        replay(data)
        return
    with closing(sqlite3.connect(args.db)) as c:
        initialize(c)
        print(encode(publish(c, data["articles"], data["notices"], data["accounts"])))
        if args.show:
            row = c.execute("SELECT document FROM records WHERE paper=?", (doi(args.show),)).fetchone()
            if row:
                doc = json.loads(row[0])
                print(encode({"DOI":doc["DOI"],"reference_updates":doc["reference_updates"]}))
        if args.inbox:
            for _, text, read in messages(c, args.inbox):
                print("Read" if read else "Unread", text)


if __name__ == "__main__":
    main()

