# Changelog — Mzansi Pathways v150 (10 Confirmed 2027 Official PDFs, Job Role-Track Badges & 5 TalkBack A11y Fixes)

## 1. Official 2027 Prospectus PDFs (`data/sources.json`)
- Added 2 more confirmed official 2027 `.ac.za` PDF URLs directly in `data/sources.json` (reaching **10 confirmed major SA institutions**: UP, UCT, UKZN, NWU, TUT, UFS, DUT, UWC, NMU, UNIVEN):
  - **NMU (`nmu`, 2027):** `https://www.mandela.ac.za/www-new/media/Store/documents/StudyAtMandela/QuickGuides/Apply/NMU-Z-CARD-UNDERGRAD-PROGRAMME_DIGITAL-FA.pdf`
  - **UNIVEN (`univen`, 2027):** `https://www.univen.ac.za/wp-content/uploads/2026/09/2027-Univen-Undergraduate-Prospectus.pdf` (closes `2026-09-30`)
- **Rhodes (`ru`) & Limpopo (`ul`):** Kept `url: null` (direct 2027 undergraduate PDF URL not returned in search; pipeline discovery handles them).

## 2. South African Jobs UX (`js/app.js`)
- Surfaced `roleTrack` badges (`IT Support` / `Entry-Level`) directly on open job cards in the Work tab so learners immediately spot youth and IT-support openings from the public ATS feeds.

## 3. TalkBack / Screen-Reader Accessibility (`js/app.js`)
- Added explicit `aria-label` attributes to 5 previously unlabelled inputs/textareas: `#scan-raw-text`, `#whatif-range`, `#route-search`, `#prosp-input`, and `#cv-raw-text`.

## Tests & Release
- Added `scripts/test_v150_milestone_sources_and_a11y.py` (listed in `scripts/run_all_checks.py`).
- Rebuilt `data/data_manifest.json` and `data/extraction_stats.json`, bumped `sw.js` -> `mzansi-pathways-v150` via `scripts/new_version.py 150`, and verified `RELEASE READY` + `ALL CHECKS PASSED (56/56 gates passed)`.
