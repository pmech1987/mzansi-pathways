# Changelog — Mzansi Pathways v135 (Prospectus Automation Convergence Fix)

## Fixed
1. **Prospectus Pipeline Never Published Extracted Courses to the Live App (`.github/workflows/prospectus-pipeline.yml`):**
   - **Root Cause:** `prospectus-pipeline.yml` ran `refresh_data.py` and `autonomous_ops.py` without running `build_catalogue.py` or `build_data_manifest.py`, and its commit step (`scripts/push_data.sh ... data reports`) omitted `js/catalogue_data.js`. Newly extracted prospectuses never reached the live PWA and could trigger SRI mismatches against `data/sri_manifest.json`.
   - **Fix:** Added `python3 scripts/build_catalogue.py` and `python3 scripts/build_data_manifest.py` before `autonomous_ops.py`, and included `js/catalogue_data.js` in the `scripts/push_data.sh` publish paths.
2. **Stale `data_manifest.json` in `data-refresh.yml` and `community-submissions.yml`:**
   - **Fix:** Added `python3 scripts/build_data_manifest.py` right after `python3 scripts/build_catalogue.py` in both workflows so `data/data_manifest.json` stays synchronized with newly imported/merged programmes and passes `run_all_checks.py`.
3. **Permanent CI Guard (`scripts/test_v135_pipeline_convergence.py`):**
   - Wired into `scripts/run_all_checks.py` to assert step ordering (`build_catalogue.py` → `build_data_manifest.py` → `autonomous_ops.py`) and `js/catalogue_data.js` commit coverage across all 3 data-writing workflows.
4. **Service Worker & SRI Refresh:**
   - Bumped `sw.js` cache to `mzansi-pathways-v135` and regenerated SRI hashes via `scripts/verify_release.py`.
