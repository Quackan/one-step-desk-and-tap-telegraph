# Reference Bell

A journal editor confirms one retraction. Reference Bell finds every matching DOI in the journal's local catalog, adds a notice link beside the citation and puts a message in each verified author's journal inbox. A single SQLite transaction commits the records and messages together. A reader can see which **reference** was retracted without confusing it with the article they are reading.

An example in the sample is particularly useful. [This citing article](https://doi.org/10.1126/science.aad9713) lists both the [retracted paper](https://doi.org/10.1126/science.1256151) and [its notice](https://doi.org/10.1126/science.aac6638). The message acknowledges that context and asks for a review without implying misconduct or demanding a correction.

## Run the example

Download the four files in this folder together. From that directory, use Python 3.10 or later. The first three commands need no network or dependencies.

```sh
python reference_bell.py demo.json --check
python reference_bell.py demo.json --show 10.1126/science.aad9713 --inbox demo-01
python reference_bell.py demo.json --inbox demo-17
```

The first command runs assertions in an empty memory database. The second creates a persistent journal.sqlite3 file, prints one marked record and opens a demo inbox. The third repeats the import and inspects a notice-only example. Expect zero new messages on a repeat and an empty inbox for demo-17. To recheck the source material against live Crossref metadata, run `python audit.py`. It distinguishes changed records from unavailable records. Allow about a minute.

## What the replay measures

| Frozen input or observation | Result |
|---|---:|
| Public works in the fixture | 21 |
| Reference entries returned by Crossref | 2,712 |
| Entries with usable DOIs | 1,900 |
| Entries outside DOI coverage | 812 |
| Works listing the target DOI | 16 |
| Works listing only the notice of the pair | 5 |
| Target records marked | 16 of 16 |
| Notice-only controls marked | 0 of 5 |
| Marked records that also list the notice | 1 |
| Messages delivered to local demo accounts | 16 |
| Additional messages on identical replay | 0 |

This is a selected integration test of one retraction. The labels come from the DOI lists themselves. They test transport and correct direction of the link. They do not establish general detection accuracy or whether any author relied on the retracted findings. The inboxes are simulated journal accounts. No researchers received messages. The demonstration makes no changes to external publisher records.

## Reproduce the sample

On December 17, 2026 Vietnam time, the example used [Crossref's notice metadata](https://api.crossref.org/works/10.1126/science.aac6638), with its Retraction Watch link, and independently checked the direction against [PubMed's notice](https://pubmed.ncbi.nlm.nih.gov/26022417/) and [original record](https://pubmed.ncbi.nlm.nih.gov/25504721/). Crossref describes the [separate update record](https://www.crossref.org/documentation/crossmark/version-control-corrections-and-retractions) convention.

Candidates came from OpenAlex works citing [the paper](https://api.openalex.org/works?filter=cites:W1983960628,has_doi:true&per_page=30&select=doi,title,publication_year) or [the notice](https://api.openalex.org/works?filter=cites:W4234099816,has_doi:true&per_page=20&select=doi,title,publication_year). Of the first 20 candidates for the paper, 16 returned the target DOI in Crossref, two returned empty lists and two were rate limited. The last four were excluded, never scored as negatives. The second query supplied the first five additional works whose returned DOI lists contained the notice and omitted the target. Ordering may change. The frozen file contains the identifiers, reference counts, DOI lists in source order and the target link. It has no author contact data. The field `expected_hits` is used only by the tests.

The separate synthetic tests cover duplicate citations, coauthors, resolver URLs, case differences, shared DOI prefixes, correction notices, unconfirmed targets, missing account mappings, account-scoped read receipts, interrupted feeds and rollback on a changed bibliography.

## Connect a journal

1. Export each local record as `DOI`, `reference_count` and `dois` in citation order. Use null placeholders for missing identifiers if original positions matter. The fixture uses compact DOI-only lists. A key such as 21 denotes the zero-based position in that list, never a printed reference number. Preserve the journal's original text and use the DOI and slot to render the overlay.
2. An editor verifies the notice, its target and any subsequent reinstatement before adding that exact target to `checked_targets`. Take `update-to` from the notice record. A title match, a correction, or the notice DOI alone cannot mark a reference.
3. Map each article DOI to verified internal author account IDs. Never infer identities from names or scrape addresses. Import the module and call `initialize(connection)` once. Run `publish(connection, articles, notices, accounts)` on a dedicated SQLite connection for each batch. Resolve the returned review queue. A missing author can receive the original alert when mapped later.
4. Display `records.document.reference_updates` alongside the corresponding citations in the journal. Escape rendered strings and use the provided DOI resolver URL. Only the signed-in reader's verified server-side account should be passed to `messages` and `acknowledge`. Read status is separate from delivery. The CLI is for trusted operators only.
5. If the feed loses a known relationship, the mark stays in the local record and a review is requested. Changed bibliographies abort the batch. An editor must resolve reinstatements, changed versions or account mistakes with the journal's history available. The prototype does not automate those decisions. A production journal must supply its UI, authentication, protected storage, backups, source refresh and review workflow.

## Entry and authorship

Quoc Anh Ha (Quackan) commissioned this entry for Smart Scholars Round 1, Problem 8. OpenAI Codex selected and checked the public example, designed and implemented the software, ran the tests, wrote this documentation and prepared the submission. No manual study of author intent or live deployment is claimed.

