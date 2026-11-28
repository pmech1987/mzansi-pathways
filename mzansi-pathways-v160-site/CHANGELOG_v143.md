# Changelog — Mzansi Pathways v143 (Real-Browser 360px Visual CI & Grade 9/10 Subject-Choice Guard)

## Fixed & Improved
1. **Roadmap #4 — Automated Real-Browser 360px Mobile Visual Check (`.github/workflows/visual-check.yml`, `scripts/visual_smoke.mjs`):**
   - Runs headless Chromium via `playwright-core` in GitHub Actions against a local static server on every PR and manual dispatch, rendering all 5 main tabs (`results`, `study`, `work`, `plan`, `careers`) at `360×740` in both Light Mode and Dark Mode.
   - Fails CI if any tab throws a `pageerror`, hits `"This screen could not load."`, or has horizontal overflow (`> 4 px`), and uploads all 10 mobile PNG screenshots as a 14-day workflow artifact.
2. **Offline Grade 9/10/11 Subject-Choice Impact Guard (`js/modules/subject_guard.js`, `index.html`, `sw.js`):**
   - Added a small, Trusted-Types-safe module (`window.MZSubjectGuard`, pure `document.createElement` + `textContent`) inside the **Plan** tab (`#v94-smart-tools`) so learners considering switching **Mathematics → Mathematical Literacy** or dropping **Physical Sciences** see the exact number of university courses that close vs stay open — without modifying their saved marks.
   - Precached `./js/modules/subject_guard.js` in `sw.js` `CORE`.

## Tests & Release
- Added `scripts/test_v143_subject_guard_and_visual_ci.py` (listed in `scripts/run_all_checks.py`) and Test 9 in `tests/test_render_all_tabs.mjs` verifying `MZSubjectGuard.compareMathSwitch()` detects courses closing on `Mathematics → Mathematical Literacy` without mutating saved subjects.
- Bumped `sw.js` -> `mzansi-pathways-v143` via `scripts/new_version.py 143`.
- Verified `python3 scripts/verify_release.py` says `RELEASE READY` and `run_all_checks.py` says `ALL CHECKS PASSED`.
