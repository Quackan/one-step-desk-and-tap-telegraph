# DOI Replay

Which papers contributed to a particular model? This tool rebuilds the released classifier from its per-paper contributions before it issues any credit. Every positive receipt links the paper DOI, model digest, training input digest, journal ISSN and exact number of updates. A paper in the source collection but outside the training split gets no credit for that model.

## Reproduce with Python 3.13

Run in this directory. No packages, credentials or downloads are required for the benchmark. The first command creates both model files and regenerates results.json.

    python benchmark.py
    python replay.py fold0.json 3ff04ba6f5675ef896c4d996e3bbed838fd4b2db706067f15f6bdf6f978df342 10.1017/jfm.2014.675
    python replay.py fold1.json ce0a8fd2a5cfdc8e523dfa0c4863593544c01c1207b9b672ff9cbbf03480cac9 10.1017/jfm.2014.675

The same paper earns credit in fold 0 only. For a live metadata check with curl, run

    python source.py fold0.json 3ff04ba6f5675ef896c4d996e3bbed838fd4b2db706067f15f6bdf6f978df342 10.1017/jfm.2014.675

The live check reproduced this paper’s training input on December 18, 2026. Only the example was independently refreshed. Network failure or later changes in title metadata can prevent a match.

## Evidence

The frozen features.json contains 2,000 public [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) journal-article records represented by DOI, ISSN and hashed title token numbers. collect.py reproduces the query in a clean directory, taking the first 500 results per journal by publication date from 2015 through 2024. Live ordering and records may change. Neither abstracts nor article bodies were used.

A seeded shuffle assigns complementary training sets to two multinomial naive Bayes models. Each paper appears once in training and once as a held-out control. Training updates the class prior and token counts while recording each consumed row. Independent of the split assignments, the verifier checks the pinned release, reconstructs the model and requires a digest match. The benchmark compares its receipts to the original split assignments.

| Test | Fold 0 | Fold 1 |
|---|---:|---:|
| Correctly credited | 1,000/1,000 | 1,000/1,000 |
| Correctly excluded | 1,000/1,000 | 1,000/1,000 |
| Alteration or wrong pin refused | 4/4 | 4/4 |
| Held-out journal prediction | 84.8% | 86.4% |

Training inclusion is an exact accounting task here. Journal prediction is a separate sanity check that the fitted counts support inference. The tamper tests delete a row with and without changing the pin, insert a held-out row without updating weights and substitute an unrelated pin.

## Trust limits

Publish the digest independently alongside the model release. A party controlling both model and pin could substitute a consistent alternative. Identical features can produce indistinguishable contributions. Public title hashes are lossy and offer no confidentiality. Use only with authorized data. The receipt records use, confers no consent and cannot audit an opaque third-party model, undisclosed pretraining or a trainer who falsifies the record before release.

Quackan · OpenAI Codex designed and implemented the method, ran the tests and prepared the documentation.
