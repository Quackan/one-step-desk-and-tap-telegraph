# Row Witness

**Can an editor reproduce a published number from the records the author cites?**

Open [monthly.csv](monthly.csv). The first row reports 38,189 rentals in January 2011. Its [sidecar](provenance.json) identifies hourly records 1–688 and daily control records 1–31, counted after the header in their respective source files. Only 688 of the 744 possible hourly slots appear. The deposit leaves the other 56 unobserved. Change 38,189 to 38,190 and the verifier puts that month on hold.

This is a working example for the **provenance** option of [Smart Scholars Problem 22](https://smartscholars.in/open-problems.php). The deposited data, recipe, provenance chain and verifier are in this directory. The separate submission email anchors the chain with a digest.

## Check the deposit

Use Python 3.10 or newer with the standard library. Download the [UCI archive](https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip) without repacking it and save it as `bike.zip` in this directory. The verifier runs offline. Use a reviewed copy of the verifier and the receipt retained by the editor.

```text
python witness.py check bike.zip --receipt 199f1d9e1487a26891f6344a2a0be646d8901a164865db98b824eda589b7154f --month 2011-01
python challenge.py bike.zip 199f1d9e1487a26891f6344a2a0be646d8901a164865db98b824eda589b7154f
```

The digest here is for convenience. A digest copied from a potentially altered folder cannot by itself establish trust. Compare it with the one sent separately or use a previously verified immutable revision.

| Check | Observed on the public archive |
|---|---|
| Hourly records → matching daily controls | 17,379 records, all 731 dates reconciled |
| Monthly deposit | 24 rows, 3,292,679 rentals, 165 absent hourly slots |
| Independent rebuild from the archived inputs | Identical receipt |
| Deliberate failures | All 14 held, including a balanced edit to both a category and its total |

[Captured check and challenge output](checks.txt) includes January’s source ranges. Challenge cases run in memory and a temporary directory. They check specific failures rather than estimating a detection rate on fabricated datasets.

## How a journal can use it

1. **At intake** obtain an independently retained source archive hash. Use one hourly CSV and one daily control CSV with separate count columns and a total. Keep both in a ZIP. Edit the member names, date window, source identifier and column names in [recipe.json](recipe.json). Use ISO dates and hour numbers 0–23. Use only authorized data. Keep private sources inside the repository’s controlled environment.
2. **At deposit** place the recipe alone in a fresh directory, then run `python witness.py build source.zip --folder new-deposit`. Keep the printed receipt in the journal record separately. Archive the exact reviewed verifier alongside the two outputs and the recipe. Each input member is limited to 32 MB uncompressed.
3. **At review** use `python witness.py check source.zip --folder new-deposit --receipt DIGEST` with the stored digest. A nonzero exit or missing evidence calls for review. Ask for a corrected version with a new receipt and preserve the original.
4. **At audit** add `--month YYYY-MM` to locate the contributing records for any released row. Record ranges are inclusive. The selection uses the source date field, even if the rows are out of order. Inspect the upstream collection records separately when authenticity is in doubt.

## What is bound together

The four linked events cover archive acquisition, member selection, reconciliation and deposit. Each event ID hashes its sorted compact JSON before adding the ID, with an ending LF. It includes the preceding event ID. SHA-256 covers the archive and individual inputs byte for byte. Text in the deposit uses LF after CRLF normalization. The recipe and verifier are part of the replay. Changing any of these inputs changes the receipt or triggers an earlier check.

The verifier validates the calendar, uniqueness of dates and hourly slots, nonnegative counts and component sums. It compares each day's counts for every component with the daily file before grouping by month. Each monthly proof binds both sets of contributing record ordinals and full parsed record hashes to an output row. Replay regenerates both files and compares them to the deposit.

**Scope.** The data demonstrate a trace from an existing public repository to a derived table. The two tables come from the same release. Agreement does not authenticate original collection, rule out coordinated fabrication before deposit or establish a clinical classifier's accuracy. This example assumes 24 possible slots per calendar day. Time zones with clock changes and sensitive patient records need appropriate local handling. A compromised verifier or replacement of every trust anchor is outside this check.

## Credit and reuse

H. Fanaee-T (2013), [Bike Sharing](https://doi.org/10.24432/C5W894), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source counts come from Capital Bikeshare. Changes here include daily reconciliation, monthly aggregation and slot coverage fields. The derived table is available under the same license. The original archive stays with UCI.

Quackan · Round 1, Problem 22. OpenAI Codex designed, wrote and tested this submission on Quackan’s behalf. Judges can run both scripts locally without a login or external service.

