# Changelog — Mzansi Pathways v153 (Round 7)

## GATHER — Official 2027 Sources (`data/sources.json`)
- **UNISA (`unisa`)**: Added confirmed official 2027 `.ac.za` follow-on qualifications PDF URL (`https://www.unisa.ac.za/static/corporate_web/Content/Apply%20for%20admission/Documents/Unisa-follow-on%20qualifications-per-college-updated-2027.pdf`), bringing confirmed official 2027 `.ac.za` PDFs to **12**.
- **Wits (`wits`)**: Recorded confirmed 2027 undergraduate closing date **`2026-09-30`** (per official `https://www.wits.ac.za/undergraduate/apply-to-wits/`; Health Sciences/Architecture/Audiology/SLP/Film & TV close `2026-06-30`).
- **Stellenbosch (`su`)**: Recorded confirmed 2027 undergraduate closing date **`2026-07-31`** (per official `http://blogs.sun.ac.za/open-day/files/2026/03/Faculty-FAQ-Eng.pdf`).
- **UFH (`ufh`)**: Kept `url: null` (only 2026 application process PDF returned; never back-dated).

## JOBS — Public ATS Boards (`data/public_ats_boards.json`)
- Added **Entersekt** (`entersekt`, Western Cape) — verified South African fintech & cybersecurity Greenhouse ATS board (`https://boards.greenhouse.io/entersekt/jobs/6270040004`) — bringing verified public ATS boards to **8** (7 Greenhouse + 1 Lever) while preserving all anti-scam, foreign-remote, and POPIA filters.

## FIX — Accessibility & Dark-Mode Contrast
- **Dark-mode badge contrast (`css/mzansi_polish.css`)**: Added `body.dark-mode .bg-sky-100` and `body.dark-mode .bg-violet-100` overrides, closing the last 2 uncovered `bg-*-100` pill classes in `js/`.
- **WCAG `aria-current="page"` on navigation tabs (`js/app.js`, `index.html`)**: `safeRender()` now sets `aria-current="page"` on the active `[data-tab]` button and removes it from inactive tabs, with initial state set on the Results tab.
- **Explicit POPIA checkbox association (`index.html`)**: Added `for="popia-age-chk"` on the wrapping `<label>` and `aria-label` on `#popia-age-chk`, giving 100% of interactive inputs in `index.html` explicit accessible names.

## VERIFICATION
- Added `scripts/test_v153_sources_ats_and_a11y.py` wired into `scripts/run_all_checks.py`.
