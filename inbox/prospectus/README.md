# Hand-downloaded prospectus PDFs

Use this when the pipeline cannot download a prospectus itself, for example:
- the site shows a "checking your browser" page to bots (VUT),
- the prospectus is only a flipbook with a "Download PDF" button (UJ, SMU),
- the PDF is behind a page that needs clicks.

1. Open the institution's **own** website in your browser and download the **official** undergraduate prospectus PDF for the intake year.
2. Save it here as `<institution>_<year>.pdf`, for example `vut_2027.pdf` (ids are in `data/institutions.json`).
3. Next to it, create `<institution>_<year>.source.txt` with one line: the https address on the institution's site where you got it.
4. Commit both files. On the next "Prospectus pipeline" run they are checked (`python3 scripts/manual_prospectus.py`) and read.

Never use a copy from a third-party site, and never rename a 2026 prospectus to 2027. Rows from these files still go through the normal checks and two reviewers.
