# Changelog — Mzansi Pathways v133 (Critical Hotfix + Institutions Collapse)

## Fixed
1. **Critical Crash on Initial Boot (`ReferenceError: esc is not defined`):**
   - **Root Cause:** `js/app.js:1084` inside `renderResults()` called `esc(s.name || 'Subject')` instead of `escapeHtml(s.name || 'Subject')` (introduced in v120). On real phones, `safeRender()` caught the `ReferenceError` and displayed `"This screen could not load. Your saved information is safe on this phone."` on the Home/Results tab.
   - **Fix:** Replaced `esc(...)` with `escapeHtml(...)` at `js/app.js:1084` and verified zero remaining stray `esc(` calls in `js/app.js`.
   - **Permanent Guard:** Added `tests/test_render_all_tabs.mjs` (wired into `scripts/run_all_checks.py`) which boots all 18 core scripts in a Node `vm` DOM sandbox and renders every main tab (`results`, `careers`, `study`, `plan`, `work`), failing immediately if any tab hits the `"This screen could not load."` fallback or throws a `ReferenceError`.
2. **Institutions List Clutter (Unloaded TVET Colleges):**
   - **Fix:** Updated `js/modules/funding.js` (`renderInstitutions`) so institutions with qualifying/close matches (or loaded courses before marks are complete) render first, while institutions with 0 matches or no loaded prospectus yet collapse cleanly inside an expandable `Other institutions` drawer (`#inst-other-drawer`), remaining 100% searchable and filterable.
3. **Service Worker & SRI Refresh:**
   - Bumped `sw.js` cache to `mzansi-pathways-v133` and regenerated SRI hashes via `scripts/verify_release.py`.
