# Frame Ledger

Did the astronomical photograph in a paper come from the stated exposure? This is a retrospective journal audit of Calgary at night. It uses the original camera sensor array, independently archived publication files and image geometry. The output is a checkable sidecar record that an editor can store with a paper. No image is republished here.

**Publication.** John C. Barentine, [Methods for Assessment and Monitoring of Light Pollution around Ecologically Sensitive Sites](https://doi.org/10.3390/jimaging5050054), Journal of Imaging 5(5), 54 (2019), figure 2. [PMC open article](https://pmc.ncbi.nlm.nih.gov/articles/PMC8320940/).

**Capture.** [ISS045-E-155026, NASA Johnson Space Center](https://eol.jsc.nasa.gov/SearchPhotos/photo.pl?mission=ISS045&roll=E&frame=155026). The NASA catalogue associates that ID with an original Nikon file. The EXIF exposure time and camera must agree with the catalogue. Image courtesy of the Earth Science and Remote Sensing Unit, NASA Johnson Space Center.

## Audit result

The 4,940 × 3,292 visible sensor array, NASA catalogue and journal caption agree on the source. The Nikon D4 capture clock read 2015-11-28 07:07:18. Of 518 distinct feature matches with the 744 × 1,054 published graphic, 345 were used to fit the mapping. 151 of 173 held-out pairs landed within three pixels (87.3%). Matches covered all nine grid cells. Figure 3 produced only 11 candidate matches and the adjacent NASA JPEG from 46 seconds earlier produced ten. Both failed. Three incorrect digest controls also failed. These are correspondence counts for one case, not a classification accuracy estimate.

## Reproduce from public sources

Use a fresh folder for evidence. Open the NASA link above, find **Raw file from camera**, and select **Request**. NASA stages the file and provides a download after several minutes. Save the original as iss045e155026.NEF. The JPEG preview cannot substitute for this file. In the evidence folder, run these commands using curl (curl.exe in Windows PowerShell).

    curl -fSL "https://eol.jsc.nasa.gov/SearchPhotos/photo.pl?mission=ISS045&roll=E&frame=155026" -o calgary.html
    curl -fSL "https://pmc-oa-opendata.s3.amazonaws.com/PMC8320940.1/PMC8320940.1.xml" -o article.xml
    curl -fSL "https://pmc-oa-opendata.s3.amazonaws.com/PMC8320940.1/jimaging-05-00054-g002.jpg" -o fig2.jpg
    curl -fSL "https://pmc-oa-opendata.s3.amazonaws.com/PMC8320940.1/jimaging-05-00054-g003.jpg" -o fig3.jpg
    curl -fSL "https://eol.jsc.nasa.gov/DatabaseImages/ESC/large/ISS045/ISS045-E-155025.JPG" -o adjacent.jpg

From the code folder, use Python 3.13 and the pinned dependencies.

    python -m pip install -r requirements.txt
    python verify.py path/to/evidence
    python check.py path/to/evidence

Only local files are read by these scripts. The second command checks the main link. The third also runs controls. If a pinned digest has changed, check archive revisions and investigate before refreshing any lock. The catalogue HTML is dynamic and checked by fields. The original file, published graphic and article XML are pinned by SHA-256.

## How to review the evidence

1. Confirm the source ID in the archived article caption and the figure's graphic link. Check the model and exposure second in the NEF against NASA's catalogue. Check the identifiers in the catalogue by eye as well.
2. Compute an intensity statistic for each 4 by 4 block of the visible Bayer sensor array. Subtract the average channel black level, use square-root compression and normalize at the 99.9th percentile. No embedded JPEG is used.
3. Compare SIFT descriptors to grayscale samples from the actual published figure. Keep nearest matches below 0.74 of the second-best distance and use each rounded coordinate at most once per side. Freeze a seeded split. Fit a robust affine transform on two thirds. Test the rest within three published pixels. The map runs from sensor blocks to figure pixels. Require at least 12 fitting inliers, eight held-out hits, 60% held-out agreement and support in four of nine grid cells.
4. Repeat with figure 3 and a different exposure in the NASA sequence. Test three incorrect expected hashes. Review the per-run counts in results.json.

This is a single published case with within-image validation. Nearby features can be correlated. Registration measures shared scene structure and tolerates cropping, scaling, color changes and the figure's scale bar. It cannot identify every edit, prove a unique exposure among near-duplicates or establish an unbroken historical custody log. The trust anchors are the public NASA and journal archives. Hashes pin retrieved bytes from audit time. A forged archive, forged camera metadata or misplaced editorial credit would require separate investigation. The journal has not adopted this tool.

Quackan · Smart Scholars problem 37. OpenAI Codex designed, coded and tested the audit. Original imagery and publication remain with their respective sources.
