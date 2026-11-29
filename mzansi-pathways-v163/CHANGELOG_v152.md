# Changelog — Mzansi Pathways v152 (SMU Closing Date, Dark-Mode Badge Contrast & Work Filter TalkBack States)

## 1. Official 2027 Sources (`data/sources.json`, `js/modules/freshness.js`)
- **SMU (`smu`, 2027):** Recorded confirmed undergraduate closing date `2026-07-31` (per `smu.ac.za/students/apply/online-application/`); SMU's 2026/2027 prospectus is Flipbook-hosted, so `url` stays `null`.
- **WSU, UniZulu, MUT:** Direct 2027 undergraduate PDFs were not returned in search; `url` stays `null` (pipeline discovery handles them).
- **Data Freshness Dashboard (`js/modules/freshness.js`):** Now also reads `./data/sources.json` and displays how many universities have confirmed direct official 2027 PDFs configured for nightly extraction.

## 2. Dark-Mode & TalkBack Accessibility Fixes (`css/mzansi_polish.css`, `js/app.js`)
- **Dark-Mode `.bg-indigo-100` Contrast (`css/mzansi_polish.css`):** Added `body.dark-mode .bg-indigo-100` (`#1e1b4b` background, `#e0e7ff` text, AA > 11:1) so the `IT Support` job badge stays crisp in Dark Mode.
- **WCAG `aria-pressed` on All 4 Work Filter Toggles (`js/app.js`):** Added `aria-pressed="true|false"` to `#it-entry-jobs-btn`, `#closing-soon-jobs-btn`, `#saved-jobs-only-btn`, and `#auto-job-match-btn` so TalkBack announces active filter state.

## Tests & Release
- Added `scripts/test_v152_dark_badges_and_work_a11y.py` (listed in `scripts/run_all_checks.py`).
- Rebuilt `data/data_manifest.json` and `data/extraction_stats.json`, bumped `sw.js` -> `mzansi-pathways-v152` via `scripts/new_version.py 152`, and verified `RELEASE READY` + `ALL CHECKS PASSED (58/58 gates passed)`.
