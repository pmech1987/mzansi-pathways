# Changelog — Mzansi Pathways v151 (VUT 2027 PDF, UMP 2027 Closing Date & 1-Tap IT/Entry-Level Job Filter)

## 1. Official 2027 Prospectus Sources (`data/sources.json`, `js/calendar.js`)
- **VUT (`vut`, 2027):** Added confirmed official 2027 PDF URL (`https://vut.ac.za/wp-content/uploads/2026/03/2027-Undergraduate-Minimum-Admission-Requirements.pdf`) — bringing confirmed direct official 2027 `.ac.za` PDFs to **11 major SA institutions** (UP, UCT, UKZN, NWU, TUT, UFS, DUT, UWC, NMU, UNIVEN, VUT).
- **UMP (`ump`, 2027):** Recorded confirmed undergraduate closing date `2026-11-30` (free application for 2027+, per `ump.ac.za`) in `data/sources.json` and added `ump-ug-2027` to the offline `.ics` deadline reminders in `js/calendar.js`.
- **CUT (`cut`) & SPU (`spu`):** Kept `url: null` (direct 2027 undergraduate PDF URLs were not returned in search).

## 2. South African Jobs UX (`js/app.js`)
- Added a 1-tap **`IT & Entry-Level`** filter toggle (`#it-entry-jobs-btn`) in the Work tab (`state.itEntryJobsOnly`) so learners can filter open jobs down to IT Support and entry-level/youth roles with one tap, wired cleanly into `Reset Filters` and `Clear All Filters`.

## 3. Accessibility (`js/app.js`)
- Added `aria-label="Highest qualification"` to `#qual-level` (closing the last unlabelled `<select>` in `js/`).

## Tests & Release
- Added `scripts/test_v151_vut_ump_and_it_filter.py` (listed in `scripts/run_all_checks.py`).
- Rebuilt `data/data_manifest.json` and `data/extraction_stats.json`, bumped `sw.js` -> `mzansi-pathways-v151` via `scripts/new_version.py 151`, and verified `RELEASE READY` + `ALL CHECKS PASSED (57/57 gates passed)`.
