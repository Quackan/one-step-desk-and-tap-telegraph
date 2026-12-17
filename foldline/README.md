# Foldline

Write in reading order and print a pocket zine on a single sheet. Foldline is for teachers, zine tables and people with one printer and no layout software.

[Open the studio](https://quackan.github.io/one-step-desk-and-tap-telegraph/foldline/)

## Try it in one minute

1. Select an upside-down panel. Choose **Read page** to edit it upright. Try replacing the heading and switching from ripples to a compass.
2. Select **Print sheet**. The eight pages rearrange for a single cut. Switch from A4 to Letter. Try three hundred letters on a page with artwork and check the warning. Shorten the text to enable printing.
3. Save an editable JSON draft or a standalone SVG print sheet. The draft in browser storage is private to that browser profile. Export your draft before clearing it or changing devices.
4. Print landscape, single-sided, no headers or margins. Fold into a 4 by 2 grid, slit only the solid line across the middle two columns, refold lengthwise with ink out, push ends together and wrap the covers around the pages. Try a proof before printing copies.

## Run and test

Download this folder. Open index.html directly in a modern browser, or run `python -m http.server 8000 --bind 127.0.0.1` here and visit http://127.0.0.1:8000/. No package install, server account, key or analytics. Run `node test.cjs` to check imposition, rotation, the single cut, reading order, fit warnings, broken files and escaping. Print sizes and text metrics also depend on the printer and local fonts. Very long words may break between characters.

The same SVG engine renders the upright panel, sheet, print output and vector export. The top row is 5, 4, 3, 2 rotated by half a turn. The bottom row is 6, 7, 8, 1 upright. [Folding reference](https://xsislabs.com/blogs/news/eight-page-one-sheet-zine-page-order-folding-proof). No external template or assets are bundled.

Created for Syntax Hacks 2026 by Quackan with OpenAI Codex. Quackan commissioned and authorized the entry. Codex designed and implemented the interface and layout engine, wrote the sample walk and tests, and assisted with publication and submission. The app itself uses browser APIs without an AI service.
