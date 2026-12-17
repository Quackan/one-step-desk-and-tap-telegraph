# Issue Cover

**Smart Scholars · Problem 15 · Quackan**

A local budget tool for a journal that charges every author **$0**. Before opening a publication cycle, ask libraries or funders for conditional support. Find the smallest common ceiling on their contributions that can absorb missing payments, then check cash received against the entire promised workload. No country lookup, waiver request, affiliation check, reader paywall or author invoice.

**Would $897.27 per large supporter be enough?** It balances the first example year if everyone pays. Lose two large supporters and the journal falls $1,794.51 short of its spending and reserve target. Issue Cover calculates a ceiling of $1,196.36, subject to each partner's lower cap. The same two withdrawals now leave three cents above the target.

## Try it in this directory

Python 3.9+ with the standard library. The first two commands work offline.

```sh
python verify.py
python cover.py example.json --extra-losses 1
python verify.py --live
```

The first command reproduces [audit.json](audit.json). The second shows a failed collection. The last compares the frozen article counts with today's public Crossref records. Counts may change as metadata is corrected.

## What the evidence shows

[Journal of Open Source Software](https://joss.theoj.org/about) publishes its direct cost model and relies on volunteers. This example uses its published figures for hosting ($19 monthly), preservation ($250 annually), membership ($275 annually) and article registration ($1 each). The [Crossref schedule](https://www.crossref.org/fees/) depends on the legal entity and year. Replace all figures with the journal's own quotes.

Article volumes come from Crossref journal-article records for ISSN 2475-9066 by publication date, retrieved 17 December 2026. Click each year for the query. These are indexed counts, which may differ from editorial statistics.

| Volume input | Opening cash | Costs after 25% increase | Largest ask | Closing cash after losing two | Required reserve |
|---|---:|---:|---:|---:|---:|
| [2023](https://api.crossref.org/journals/2475-9066/works?filter=from-pub-date:2023-01-01,until-pub-date:2023-12-31,type:journal-article&rows=0) · 401 | $0 | $13,342.50 | $1,196.36 | $3,335.66 | $3,335.63 |
| [2024](https://api.crossref.org/journals/2475-9066/works?filter=from-pub-date:2024-01-01,until-pub-date:2024-12-31,type:journal-article&rows=0) · 550 | $3,335.66 | $17,253.75 | $1,455.26 | $4,313.47 | $4,313.44 |
| [2025](https://api.crossref.org/journals/2475-9066/works?filter=from-pub-date:2025-01-01,until-pub-date:2025-12-31,type:journal-article&rows=0) · 529 | $4,313.47 | $16,702.50 | $1,177.45 | $4,175.67 | $4,175.63 |

**Simulation assumptions.** Add $1,500 per year for administration and $20 per published article for paid production support. Academic editing and review remain donated. Stress all costs by 25% and protect three months of stressed expenses. The 26 hypothetical independent payers have net annual caps of 8 × $250, 10 × $750 and 8 × $1,600. They renew their offers each year. There are no actual pledges, transfers or claims about the journal's finances.

The replay covers 1,480 article slots. Each year starts from the prior worst-case closing cash. Checking every set of zero, one or two missing payers takes 352 checks per year. Extra starting cash can only help because the minimum shortfall falls. The proof covers cost and volume assumptions, not willingness to contribute. A third large loss in the first collection leaves a $1,196.33 gap. Starting from zero at 550 articles also fails, even at every cap, by $2,467.19. Doubling paid production labour to $40 per article leaves $10,109.38 unfunded in year one.

## Run a real cycle

1. Duplicate [example.json](example.json). All money values are **integer US cents**. Combine related payers into one ID. Use net, unrestricted caps after collection and exchange costs. Exclude speculative gifts and funds already needed for accepted work. Budget for staff, rejected submissions, overheads, deposits and taxes. Insert the full new annual capacity as the first volume.
2. Run `python cover.py budget.json`. Read the first year's conditional calls. A HOLD blocks new commitments. Recruit a wider pool, seek a guarantee or reduce **future** intake transparently. Never bill existing authors or delay already funded papers.
3. Agree the refund terms before collecting. Support buys no publication rights or editorial influence. A treasurer checks receipts separately and writes a private JSON map such as `{"small-1":25000}`. Omitted payers count as zero. Run `python cover.py budget.json --paid received.json`. Only COVERED permits the planned intake. If collections fall short, hold intake and refund conditional receipts as agreed. The program moves no funds and cannot authenticate a receipt.
4. Ring-fence the full cycle before opening it. Monitor costs and committed volume monthly. If a forecast exceeds the funded envelope, stop new intake, secure bridge support and honour existing commitments. Reconcile actual expenses and carry confirmed surplus into the next opening balance. Publish only aggregate accounts. Keep internal receipts off GitHub.

## Why the ceiling is minimal

For ceiling c each payer offers at most min(c, cap). Remove the k largest offers and sum what remains. This is the worst collection possible from up to k full losses. Lowering any individual call cannot improve that bound. The sum is monotone in c, so binary search finds the lowest feasible cent. The audit checks that one cent less fails every year. Cost and reserve round upward. Time is O(s log s log M) for s sponsors and maximum cap M in cents.

AI disclosure — OpenAI Codex designed, coded, tested, documented and submitted this original entry on Quackan’s behalf. The sources above supply the external data.

