# Changelog — Mzansi Pathways v144 (Offline Funding & Bursary Route Matcher)

## Fixed & Improved
1. **Offline Funding & Bursary Route Matcher (`js/modules/bursary_match.js`, `css/mzansi_polish.css`, `index.html`, `sw.js`):**
   - Added a small, Trusted-Types-safe module (`window.MZBursaryMatch`, pure `document.createElement` + `textContent`) inside the **Plan** tab (`#v94-smart-tools`) that ranks the official South African funding channels from `data/bursaries.json` (NSFAS, Funza Lushaka, SETA learnerships/bursaries, Employer scarce-skills bursaries, and University merit/financial aid funds) against the learner's household income band, NSC pass level, APS, and subjects.
   - Displays honest icon+text fit badges (never colour alone) and 44px direct `Official portal ↗` links (`rel="noopener noreferrer"`), with zero invented rand amounts or closing dates.
   - Precached `./js/modules/bursary_match.js` in `sw.js` `CORE`.

## Tests & Release
- Added `scripts/test_v144_bursary_matcher.py` (listed in `scripts/run_all_checks.py`) and Test 10 in `tests/test_render_all_tabs.mjs` verifying `MZBursaryMatch.matchRoutes()` against real `data/bursaries.json` for both STEM Bachelor and non-Bachelor learner profiles.
- Bumped `sw.js` -> `mzansi-pathways-v144` via `scripts/new_version.py 144`.
- Verified `python3 scripts/verify_release.py` reports `RELEASE READY` and `run_all_checks.py` reports `ALL CHECKS PASSED`.
