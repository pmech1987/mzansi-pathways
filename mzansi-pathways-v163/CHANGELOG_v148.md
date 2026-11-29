# Changelog — Mzansi Pathways v148 (TVET National Programme Linkage, 3 More Official 2027 PDFs & Gate Visibility)

## 1. TVET Colleges Now Show National DHET Programmes & Departments (`js/modules/funding.js`)
- **Root Cause:** All 50 individual TVET colleges in `data/institutions.json` showed `"Your match here: None loaded yet"` because the 16 national DHET TVET programmes (across 11 departments, NC(V) L2–L4 & Report 191 N1–N6) were stored under `tvet_national` in `js/catalogue_data.js` and never linked to individual TVET cards.
- **Fix:** Updated `renderInstitutions()` so every TVET college without campus-specific rows links to `tvet_national` with honest campus-confirmation wording (`16 national DHET TVET courses across 11 departments — confirm campus availability with the college`) and a 1-tap `See national TVET courses →` button (`data-study-inst="tvet_national"`).
- Removed developer-facing `"Found a mistake? Tell the app owner (see CONTRIBUTING.md)."` from institution cards and replaced it with plain learner guidance.

## 2. Three More Official 2027 Prospectus PDF URLs (`data/sources.json`)
- Added confirmed official 2027 `.ac.za` PDF URLs directly in `data/sources.json` (bringing total confirmed direct 2027 PDFs to 5: UP, UCT, UKZN, NWU, TUT):
  - **UKZN (`ukzn`, 2027):** `https://saa.ukzn.ac.za/wp-content/uploads/2026/08/Undergrad-2027-Final.pdf`
  - **NWU (`nwu`, 2027):** `https://studies.nwu.ac.za/sites/studies.nwu.ac.za/files/files/undergrad/2027-Grade-12-prospectus.pdf`
  - **TUT (`tut`, 2027):** `https://www.tut.ac.za/media/tshwane-interim/site-content/documents/First-Year-Course_Information.pdf`

## 3. Jobs & Verification Visibility (`data/public_ats_boards.json`, `scripts/run_all_checks.py`)
- Added all 9 SA province names to `saLocationKeywords` in `data/public_ats_boards.json` so provincial roles on Greenhouse/Lever are never filtered out.
- Updated `scripts/run_all_checks.py` to print the exact passed gate count (`ALL CHECKS PASSED (N/N gates passed)`).

## Tests & Release
- Added `scripts/test_v148_tvet_linkage_and_sources.py` (listed in `scripts/run_all_checks.py`) and Test 12 in `tests/test_render_all_tabs.mjs`.
- Rebuilt `data/data_manifest.json` and `data/extraction_stats.json`, bumped `sw.js` -> `mzansi-pathways-v148` via `scripts/new_version.py 148`, and verified `RELEASE READY` + `ALL CHECKS PASSED`.
