# Panel Pairs

Smart Scholars problem 5. A local check for repeated patches in submitted figures. An editor gets point pairs to compare with the source, never an automatic finding of misconduct.

## Review a submission

Use Python 3.13 with `pip install -r requirements.txt`. Save an upright PNG or JPEG from the manuscript. Run `python scan.py figure.png > evidence.json` in a UTF-8 shell and open inspect.html in a recent browser. Choose the same image and its JSON. Toggle the point links off to look at the underlying features. Check whether the caption explains a repeated panel. If unclear, request the original panels. Avoid uploading unpublished manuscripts to third parties. Process untrusted images in a restricted environment.

The scanner caps analysis resolution at 1,150 pixels on the long side. It extracts SIFT descriptors, skips near-self matches and retains distant candidates passing a 0.64 nearest-neighbor ratio test. Both directions enter a robust fit for a translation, rotation and uniform scale. A location can contribute to only one spatially independent match. At least five matches spanning 18 analysis pixels trigger comparison. Coordinates refer to the decoded source image, including orientation correction.

## Public check

Run `python test_scan.py` for a known 340-pixel displacement, an independent random field, a blank and a corrupt input. Run `python benchmark.py` to fetch the authors' [MICC-F220](https://www.micc.unifi.it/downloads/MICC-F220.zip) archive or pass its path. The script verifies the digest, processes all 220 photographs before opening the label file, and writes [image-level evidence](audit.json). No training or per-image settings.

| MICC ground truth | Flag | Below threshold |
| --- | ---: | ---: |
| Copy-move | 95 | 15 |
| Original | 15 | 95 |

Sensitivity and specificity were each 86.36% on this set. The false-positive and false-negative rates were each 13.64%. The image set contains related scenes and altered versions. It measures photographic copy-move detection only. No performance is claimed for scientific panels, other alterations or locating the exact modified pixels. Small, smooth or distorted copies can evade the test. Natural repeats can fool it. Start with a local shadow evaluation before using it for triage.

[Amerini et al., 2011](https://github.com/lambertoballan/sift-forensic) provide the benchmark and prior work on SIFT forensics. This implementation uses OpenCV primitives and NumPy. Only outputs and code are included. Quackan commissioned the entry and OpenAI Codex wrote and ran the code and prepared the submission.
