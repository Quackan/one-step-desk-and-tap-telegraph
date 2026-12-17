# Review Relay

**A private shortlist for a small editorial office · Smart Scholars Problem 16 · Quackan**

A volunteer who says yes to two papers may be the only expert for a third. Give each manuscript a first reviewer wherever possible. Then fill second seats by rearranging tentative matches within the same batch. Show unresolved papers to an editor. Nobody receives an automatic invitation.

## Five-minute desk trial

Use Python 3.9+ with no packages. The first two commands stay offline.

```sh
python relay.py roster.csv --on 2026-12-17
python -m unittest -v
python benchmark.py
```

The fictional [roster](roster.csv) gives P1 two reviewers (R2 and R3), leaves R1 available for P2 with R4, and flags P3 for recruitment with only R9 available. Change R9's P3 withdrawal field to YES and rerun. P3 should have two vacancies. The script prints JSON to the terminal. Only the benchmark needs the internet on its first run.

## Use with a real journal

1. Invite volunteers to opt into a bounded batch of anonymized abstracts. Record an explicit YES per paper, a deadline, the right to withdraw and a workload limit. Keep the identity key, supporting documents and contact information in the journal's protected system. Collect the minimum data needed. No access to author names is required by the solver.
2. For each candidate, a human editor verifies recent relevant work or methods experience, records a private reference and checks independence. Apply the journal's conflict policy to coauthors, shared institutions, supervisory ties, personal and financial interests. Require the reviewer's own declaration too. Flag missing information for follow-up. Recheck any conflict between the two proposed reviewers before inviting them.
3. Copy the CSV header. Use opaque codes and one row per manuscript–reviewer pair. Set qualified and independent to YES only after the checks, include both evidence references, record withdrawn as NO, and bound the validity period with ISO dates. Use remaining capacity after other commitments. Use the same capacity for each appearance of a reviewer. Include an explicit NO with a reserve code and zero capacity for a paper with no candidates so it appears in the vacancy list.
4. Run locally with today's date. Review the hold counts and paper-level vacancies. Check evidence, subject coverage and the final pairing before sending invitations manually. A reference string is a pointer, never proof. The journal remains responsible for identity, expertise and independence.
5. Freeze accepted assignments outside the tool. Subtract held and accepted work from capacity before a fresh batch. This version is for batches seeking two new reviewers per paper. Handle a remaining single vacancy manually. Recheck consent at invitation, honour withdrawals, delete expired data according to policy and keep all live rosters private.

## Evidence from actual bids

[PrefLib dataset 00037](https://preflib.github.io/PrefLib-Jekyll/dataset/00037) contains anonymized AAMAS bidding data. Thanks to the conference contributors and to Nicholas Mattei and Toby Walsh, *PrefLib: A Library for Preferences*, ADT 2013. [Source files](https://github.com/PrefLib/PrefLib-Data/tree/main/datasets/00037%20-%20aamas) were retrieved on 17 December 2026. The benchmark checks file hashes, reads each year's category labels and uses only YES bids. It reports aggregate counts. The two earlier files have no explicit conflict category. The 2021 file has 2,945 conflict pairs. No selected pair overlapped one.

**Replay assumption** · Two slots per reviewer, two requested reviews per paper. This tests allocation after a hypothetical clearance step. The ballots record historical willingness. They cannot establish current availability, expertise, full independence or actual invitation acceptance. The separate roster tests exercise those gates with fictitious data. No one was contacted.

| Year | Papers | Reviewers | YES bids | Papers with no match, greedy → relay | With two, greedy → relay | Seats, greedy → relay |
|---|---:|---:|---:|---:|---:|---:|
| 2015 | 613 | 201 | 1,257 | 301 → 277 | 32 → 8 | 344 → 344 |
| 2016 | 442 | 161 | 800 | 213 → 200 | 26 → 17 | 255 → 259 |
| 2021 | 526 | 667 | 6,665 | 11 → 10 | 474 → 503 | 989 → 1,019 |

In 2021, 23 papers still needed recruitment, down from 52. The solver took a median of about 7 ms for the 2021 allocation across 11 local runs, excluding data loading and human checks. This measures computation only. Actual turnaround needs an editorial pilot. The 2015 and 2016 opt-in subsets are sparse. Prioritizing a first reader spreads scarce capacity more widely and **leaves fewer complete pairs** in those years. An office that must complete a small set first should run a priority cohort separately.

[Full results](results.json) cover limits of one through six. In 2021 with two slots, 50 shuffled paper orders for greedy produced 459–478 complete pairs (median 469). Scarcity ordering alone produced 499. At four slots, all three methods reached 507. The advantage depends on capacity.

## Reproduction and checks

Greedy uses increasing paper ID and chooses the least-loaded available YES bidder, breaking ties by reviewer ID. The scarcity baseline starts with the fewest eligible bidders. Both take a first pass before a second. Relay adds a breadth-first search for a chain of swaps ending at spare capacity. It applies a whole chain only when another seat can be filled. Intermediate papers retain their number of reviewers.

The offline tests compare first-reader coverage and then total seats with exhaustive enumeration on all 512 three-by-three eligibility graphs under eight capacity settings each. They also check the consent and evidence filters, bad imports and a case requiring a swap. The public replay rejects capacity violations and any non-YES pair. It downloads only fixed public bid files into a local cache. Journal rosters are never read by that command.

AI disclosure — OpenAI Codex designed, implemented, tested, documented and submitted this original entry on Quackan’s behalf.

