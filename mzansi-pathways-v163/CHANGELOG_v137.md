# Changelog — Mzansi Pathways v137 (End-to-End Saved Courses → Plan & Dossier Sync)

## Fixed & Improved
1. **Interactive `Add to Plan` / `✓ In my Plan` Toggle (`js/catalogue.js`):**
   - Course cards on the Study tab now show a live active emerald toggle (`✓ In my Plan`, `aria-pressed="true"`) when a course is saved in `state.studyPlanPicks`, and tapping it again cleanly removes it with instant UI feedback instead of staying static blue.
2. **Saved Study Courses Exported into Family Dossier, Family Talk Script & WhatsApp Share (`js/modules/study.js`, `js/app.js`):**
   - `buildFamilyDossier()` (Download Dossier `.txt`), `buildFamilyTalkScript()` (Family Talk Script / Read Plan Aloud), and `#copy-plan-btn` (Share Family Plan for WhatsApp) now all include every course the learner saved from Study Paths (`state.studyPlanPicks`) along with institution name, minimum APS, and official website URL.
3. **Permanent Regression Test (`tests/test_render_all_tabs.mjs`):**
   - Added end-to-end runtime verification that saved courses render `✓ In my Plan` (`aria-pressed="true"`) on the Study tab and flow into both `buildFamilyDossier()` and `buildFamilyTalkScript()`.
4. **Service Worker & SRI Refresh:**
   - Bumped `sw.js` cache to `mzansi-pathways-v137` and regenerated SRI hashes via `scripts/verify_release.py`.
