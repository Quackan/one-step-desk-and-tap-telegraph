# Marker Drift

**A knitting pattern editor can count 16 stitches before and after every row and still miss four different mistakes.** This small Knolo pack gives an agent the rules to find them, show its arithmetic and offer only repairs that pass a second check.

![Five rows with the same total. A misplaced marker changes old and new counts. Moving a yarn over changes only new counts. Shifting an eyelet or reversing the lean of a decrease preserves both counts.](chart.svg)

The most interesting case is **Wrong lean**. Both panels use eight stitches and make eight loops. Both eyelets land in the intended columns. Both decreases lean right. The brief calls for mirror symmetry but never says which half the designer meant to keep. The agent can present two valid one-edit repairs. It has no evidence to choose between them.

## Run the offline check

Use Node.js 22 or later and npm. The example was tested with Node 24.15.0 on Windows. Run these commands inside `marker-drift`. Only the dependency install needs the npm registry or a warm cache.

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm test
node check.mjs --row "K K YO K2TOG K K K K | K K K K K2TOG YO K K"
```

The last command prints the two candidate repairs and the row digest. Try moving the bar one operation to the left. Lowercase and extra spaces are accepted. Put each stitch on its own token and use one bar. The tool rejects unknown operations. A run leaves an isolated `.replay-*` directory for inspection. It needs no account, model, credentials, listening port or private skills.

| Example | Old stitches | New loops | First finding | Valid one-edit repairs |
|---|---|---|---|---:|
| Original | 8 / 8 | 8 / 8 | Match | 0 |
| Marker moved | 7 / 9 | 7 / 9 | Input | 1 |
| Loop across marker | 8 / 8 | 7 / 9 | Output | 1 |
| Eyelet offset | 8 / 8 | 8 / 8 | Eyelet | 1 |
| Wrong lean | 8 / 8 | 8 / 8 | Reflection | 2 |
| Purl borders | 8 / 8 | 8 / 8 | Match | 0 |
| Two edits needed | 8 / 8 | 8 / 8 | Eyelet | 0 |

A repair may move one yarn over, move the marker, or flip one decrease. Zero candidates for a failing row means this limited edit family found no solution. It says nothing about more extensive rewrites.

## Verify the published evidence

The [image](proof/skills.v5) is 6,173 bytes. Its [pin](proof/pin.json) is fixed.

```text
sha256     b83212ab2505a30a7af2bc6c82959823f5abefaaab8a1ae0d20fd5b5944a1005
stateRoot  sha256-8cf78b24afc3aadc7de52694408d093b0b49a6d9d2e42a895dd822bf10ed0967
```

```sh
node node_modules/@knolo/cli/bin/knolo.mjs receipt verify proof/receipt.json --pack proof/skills.v5
node node_modules/@knolo/cli/bin/knolo.mjs receipt cite proof/receipt.json --pack proof/skills.v5
```

Compare with [verify output](proof/verify.json) and [cite output](proof/cite.json). The portable [receipt](proof/receipt.json) covers a query for `marker drift` and three returned objects. It establishes which rules were retrieved. A claim about any particular scarf row still needs its own check.

1. [The build](kit.mjs) gives Knolo Box an isolated home with exactly three original notes. It builds and exports the skills scope under Apache-2.0. It checks the bytes and state root against the published image.
2. [The smoke test](check.mjs) mounts the rebuilt image with the real stdio MCP server, retrieves the three notes, exports a new query receipt and runs the CLI verifier and citation generator. Fresh IDs and timestamps can differ. The ordered object IDs must agree with the published receipt.
3. [The row checker](lace.mjs) reads the machine-readable line from each returned excerpt. The [ledger](notes/ledger.md) supplies stitch costs, the [mirror](notes/mirror.md) supplies reflection partners and the [scarf brief](notes/sample.md) supplies widths and eyelet placement. No model interprets the counts.
4. The checker replays the [seven saved outcomes](proof/decisions.json) against those rules. Each outcome binds the normalized row hash to the frozen bundle citation and records every accepted repair. The local checker also reproduces the diagram, tests 64 edge textures in each of two lean states, and rejects altered answers, missing rules, a changed image and a changed receipt. A saved answer for one row cannot be reused for another just because both use the same verified search.

## Scope and license

This dialect covers one fixed-marker, right-side row of a fictional scarf in working order. It does not assess gauge, fit, stitch tension or the quality of finished fabric. The checklist can be adapted for other designs by changing the notes, rebuilding the image and publishing a new pin with new evidence.

Original synthetic example for the [Knolo Open-Source Challenge, Lane 3](https://github.com/HiveForensics-AI/knolo-core/issues/294). Quackan is the human entrant. OpenAI Codex produced and tested the notes, image, fixtures, code and documentation on the entrant's behalf. The contribution is offered under [Apache-2.0](LICENSE). Dependencies retain their own licenses.

The stitch abbreviations follow [Craft Yarn Council conventions](https://www.craftyarncouncil.com/standards/knitting-abbreviations). The operational workflow follows Knolo's [pack guide](https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/pack-share-mount.md) and [receipt guide](https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/receipt-bundle.md).

