# Changelog — Mzansi Pathways v142 (AI Extraction Agreement Tracker & Subject Boost Simulator)

## Fixed & Improved
1. **Roadmap #6 — Per-Institution AI vs Rules Agreement Tracker (`scripts/build_extraction_stats.py`, `data/extraction_stats.json`, `.github/workflows/prospectus-pipeline.yml`):**
   - Computes deterministic per-institution counts of human-verified rows, auto-extracted rows, AI-checked rows, AI/rules agreement rate, and `needsPromptTuning` (`aiChecked >= 3` and agreement `< 75%`) so maintainers can see exactly which university prospectus layouts need prompt tuning.
   - Wired into `.github/workflows/prospectus-pipeline.yml` right after `build_data_manifest.py` and precached in `sw.js` `NICE`.
2. **Offline Subject Boost / Rewrite Impact Simulator (`js/modules/whatif.js`, `css/mzansi_polish.css`, `index.html`, `sw.js`):**
   - Added a small, Trusted-Types-safe module (`window.MZWhatIf`, pure `document.createElement` + `textContent`) inside the **Plan** tab (`#v94-smart-tools`) that simulates a `+5%` or `+10%` lift on each non-LO subject in memory without changing saved marks, ranking which subject unlocks the most additional university courses for prelims, finals, or Second Chance Matric.
   - Added light + `body.dark-mode` AA styles in `css/mzansi_polish.css` and precached `./js/modules/whatif.js` in `sw.js` `CORE`.

## Tests & Release
- Added `scripts/test_v142_extraction_stats_and_whatif.py` (listed in `scripts/run_all_checks.py`) and Test 8 in `tests/test_render_all_tabs.mjs` (verifying `MZWhatIf.rankSubjectBoosts()` computes accurate course unlocks without mutating the learner's saved marks).
- Bumped `sw.js` -> `mzansi-pathways-v142` via `scripts/new_version.py 142`.
- Verified `python3 scripts/verify_release.py` reports `RELEASE READY` and `run_all_checks.py` reports `ALL CHECKS PASSED`.
