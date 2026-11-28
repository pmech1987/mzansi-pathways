# Changelog — Mzansi Pathways v134 (Smart University Ranking, Close-Only Tap Fix & WebView Boot Guard)

## Fixed & Improved
1. **No More Empty Screen When Tapping a Close-Only University (`js/catalogue.js`, `js/modules/funding.js`, `js/app.js`):**
   - Previously, tapping a university with `0` likely matches and `> 0` close matches forced `show: 'yes'`, landing learners on an empty `"No courses match these filters"` screen.
   - Now every university row in **Step 2 · Pick a university** (`data-study-uni`) and every institution card (`data-study-inst`) sets `data-study-mode` (`yes` when likely > 0, `close` when likely === 0 and close > 0, `all` otherwise) with matching button labels (`See X close courses →`).
2. **Core Promise University Ranking & Home-Province Tie-Breaker (`js/catalogue.js`, `js/modules/funding.js`):**
   - Ranked both **Step 2 · Pick a university** and the **Institutions** list strictly by: `likely desc → close desc → home-province match → loaded courses → alphabetical name`, adding a `Near home` badge for institutions in the learner's chosen province.
   - Collapsed 0-likely + 0-close universities in **Step 2** into an expandable `Other institutions` drawer when marks are complete.
3. **Restricted WebView Service-Worker Boot Guard (`js/backup.js`):**
   - Guarded `navigator.serviceWorker.getRegistration` with `typeof ... === 'function'` so restricted Android WebViews and private browsing modes boot all 28 scripts with zero `TypeError` crashes.
4. **Full 28-Script Boot & Ranking Regression Test (`tests/test_render_all_tabs.mjs`):**
   - Upgraded the runtime VM test to boot all 28 `<script>` tags from `index.html` with zero boot errors, verify all 5 main tabs render cleanly, verify `data-study-mode="close"` on close-only universities, and verify home-province ranking.
5. **Service Worker & SRI Refresh:**
   - Bumped `sw.js` cache to `mzansi-pathways-v134` and regenerated SRI hashes via `scripts/verify_release.py`.
