# Shiftbell
[Run the rehearsal](https://quackan.github.io/one-step-desk-and-tap-telegraph/shiftbell/)

Two lanes, one volunteer pool. Shiftbell forecasts arrivals, compares all legal staff splits and shows when nearby events disagree. For SLAY HACKS 2026. This standalone folder contains the entire project.

## Run and verify

Download index.html and engine.js together. Open index.html locally. No setup, services or keys. Optional tests use Node 18+ and run with `node test.cjs` here.

1. The synthetic case starts with 5 of 7 volunteers on badge pickup and 2 on help. Compare 59 expected people waiting at +15 minutes to 20 after moving 3 to help. These are rounded scenario outputs.
2. Change help service to 45 seconds to explore fixing equipment instead. Try 8 total volunteers. Under "Why this forecast?" inspect the six comparisons for seven staff, independent of the chart.
3. Paste 6–300 comparable check-in histories as CSV, each containing six five-minute arrival pairs (pickup, help). Each row covers a separate half hour. Use counts only. Export with Download active CSV and print the proposed shift. No data is transmitted by the app.

## Algorithm

For each event, square-root-transform the six input counts. Compare them with the same six counts for each historical event by squared Euclidean distance. Take the five least distant rows, breaking ties by input order. Predict each future count as a weighted mean using 1 / (0.35 + distance). A nearest squared distance above six marks the forecast tentative. That is a heuristic, not a calibrated confidence bound.

Leave one event out at a time and evaluate mean absolute error per five-minute lane count. If repeating the most recent pair of counts ties or beats the learned method, fall back to that baseline. This comparison is model selection on the supplied history, not an independent estimate of generalization. The demonstration generator in test.cjs has four stylized arrival profiles, independent bounded perturbations and a fixed seed. The synthetic MAEs are 4.35 and 6.63. No real-world effect has been measured.

For each fixed split with both lanes staffed, advance the two queues over three blocks, retaining unmet demand. Each lane completes at most floor(300 × staff / seconds per guest) jobs in a block. Minimize trapezoidal area in person-minutes, then final backlog, then people moved, then pickup staff. Replay the proposed and current allocations against the five nearest actual continuations. The vote counts strict improvements. It is a stress check, not a win probability.

Tests reconstruct all 56 sample rows, check 138,320 staffing candidates, assert tie handling, verify the baseline fallback and out-of-distribution warning, reject invalid input and pin the reference scenario. The implementation assumes constant service times, zero switch cost, evenly spread arrivals and interchangeable volunteers. Equipment, training and individual wait limits require human review. Duplicate or unrepresentative histories can distort the result.

OpenAI Codex generated the idea, code, synthetic data, validation and presentation materials. The running model is local nearest-neighbor regression, with no remote inference.