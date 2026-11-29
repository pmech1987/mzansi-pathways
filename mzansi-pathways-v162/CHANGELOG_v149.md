# Changelog — Mzansi Pathways v149 (3 More Official 2027 PDFs, Foreign-Remote Job Filter & TVET Freshness)

## 1. Official 2027 Prospectus PDFs (`data/sources.json`)
- Added 3 more confirmed official 2027 `.ac.za` PDF URLs directly in `data/sources.json` (now **8 major SA universities/UoTs confirmed**: UP, UCT, UKZN, NWU, TUT, UFS, DUT, UWC):
  - **UFS (`ufs`, 2027):** `https://www.ufs.ac.za/docs/librariesprovider44/prospectus/ug-prospectus-2027.pdf` (closes `2026-09-30`)
  - **DUT (`dut`, 2027):** `https://www.dut.ac.za/wp-content/uploads/2026/06/Study-Opportunities-2027.pdf`
  - **UWC (`uwc`, 2027):** `https://www.uwc.ac.za/files/files/UWC-2027-Application-Guide.pdf` (closes `2026-09-30`)
- **CPUT (`cput`, 2027):** Kept `url: null` because CPUT publishes its 2027 undergraduate prospectus as an interactive web page rather than a single PDF.

## 2. South African Jobs Accuracy (`scripts/fetch_jobs.py`)
- Fixed a false-positive bug where global ATS postings like `"Remote - United States"` or `"Hybrid - London, UK"` could match the `remote`/`hybrid` keywords; `to_row()` now explicitly rejects non-SA countries/cities unless South Africa is named.
- Added `roleTrack` tagging (`it_support`, `entry_level`, `general`) and prioritized `it_support` and `entry_level` roles ahead of senior/VP roles before the 50-row per-employer cap, while preserving all anti-scam and POPIA filters.

## 3. App UX & Accessibility Fixes (`js/catalogue.js`, `js/modules/freshness.js`)
- Added `aria-label="Search courses, faculties, or institutions"` to `#study-search` in `js/catalogue.js:447` for TalkBack / screen-reader accessibility.
- Updated `js/modules/freshness.js` so all 50 TVET colleges reflect their `tvet_national` coverage (`◔ National TVET (16 courses)`) instead of showing `"○ Not loaded yet"`.

## Tests & Release
- Added `scripts/test_v149_sources_jobs_and_fixes.py` (listed in `scripts/run_all_checks.py`) and Test 13 in `tests/test_render_all_tabs.mjs`.
- Rebuilt `data/data_manifest.json` and `data/extraction_stats.json`, bumped `sw.js` -> `mzansi-pathways-v149` via `scripts/new_version.py 149`, and verified `RELEASE READY` + `ALL CHECKS PASSED (55/55 gates passed)`.
