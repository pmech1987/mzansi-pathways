# Changelog — Mzansi Pathways v147 (Official 2027 Prospectus URLs, Verified SA ATS Job Boards & 3 UX/A11y Fixes)

## 1. Official Prospectus Sources (`data/sources.json`)
- Confirmed and added official 2027 undergraduate prospectus PDF URLs directly on `.ac.za` domains:
  - **UP (`up`, 2027):** `https://drupalwebprod-files.up.ac.za/Public/2026-01/UP_UG%20Prospectus%202027_NSC-IEB_DevV5_web_0.pdf?VersionId=mFTqP2HthIDn48ISjWf4b4g6CtdE6beU`
  - **UCT (`uct`, 2027):** `https://uct.ac.za/sites/default/files/media/documents/2027-uct-undergraduate-prospectus-1-april-2026.pdf` (closing date `2026-07-31` confirmed from official UCT 2027 Directions for Undergraduate Applicants).
- **UJ (`uj`, 2027):** Left `url: null` because UJ hosts its 2027 prospectus on third-party FlippingBook (`mydigitalpublication.co.za`) rather than a direct PDF on `uj.ac.za`.

## 2. South African Jobs & Public ATS Boards (`data/public_ats_boards.json`)
- Fixed broken Greenhouse slug `takealot` -> `takealotcom` and added `takealotgroup` (which hosts live Cape Town IT Support roles accepting Higher Certificate / NCV IT), `alxafrica` (Johannesburg), and `impact` (Cape Town Technical Services / IT Support).
- Expanded `saLocationKeywords` with `sandton`, `centurion`, `midrand`, `stellenbosch`, `umhlanga`, `east london`, `kimberley`, and `rustenburg` while keeping all anti-scam and POPIA filters intact.

## 3. Three App Fixes (`js/app.js`, `js/catalogue.js`, `js/modules/freshness.js`)
1. **Work Search Accessibility (`js/app.js:1831`):** Added `aria-label="Search open jobs"` to `#auto-job-search-input` so TalkBack / screen readers announce the search field properly.
2. **Study Empty-State 1-Tap Recovery (`js/catalogue.js:471`):** Added an actionable 44px `Clear all filters` button (`data-empty-reset-study="1"`) directly inside the 0-results Study banner so mobile users do not have to scroll back up to reset filters.
3. **Honest `pending_review` Freshness Classification (`js/modules/freshness.js`):** Separated `pending_review` official prospectus rows (`◔ Official (pending review)`) from indicative rows (`◔ Indicative`) in the Data Freshness Dashboard.

## Tests & Release
- Added `scripts/test_v147_round_improvements.py` (listed in `scripts/run_all_checks.py`) and Test 11 in `tests/test_render_all_tabs.mjs`.
- Rebuilt `data/data_manifest.json` and `data/extraction_stats.json`, bumped `sw.js` -> `mzansi-pathways-v147` via `scripts/new_version.py 147`, and verified `RELEASE READY` + `ALL CHECKS PASSED`.
