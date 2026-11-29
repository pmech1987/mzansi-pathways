# Changelog — Mzansi Pathways v139 (AI Prospectus Reader Overhaul, Reload Null-Mark Fidelity & Shared PC Privacy)

## Fixed & Improved
1. **AI Prospectus Reader Hardened for Live `GEMINI_API_KEY` / `ANTHROPIC_API_KEY` (`scripts/pipeline_extract.py`, `.github/workflows/prospectus-pipeline.yml`):**
   - **Valid Default Models + Automatic 404 Fallback:** Replaced stale default model IDs (`gemini-flash-latest` / `claude-sonnet-5-5`) with stable `gemini-2.5-flash` (with automatic HTTP 404 fallback to `gemini-2.0-flash`) and `claude-sonnet-4-20250514`, plus optional `vars.MZ_LLM_PROVIDER` / `vars.MZ_LLM_MODEL` workflow overrides and free-tier-friendly Gemini pacing (`10 RPM`, `40 calls/day` with persistent page caching).
   - **Fast-Fail Auth Diagnostics (Zero Secret Leakage):** On HTTP `400/401/403`, `llm_extract()` now stops immediately after the first failed page, records `LAST['last_error']`, and prints a clear diagnostic to `stderr` instead of silently looping through every page.
   - **SA Technical & Official Language Subjects in Prospectus Extractor:** Added `Technical Mathematics` (matched before pure `Mathematics` so UoT prospectuses never misclassify Tech Maths as pure Maths), `Technical Sciences`, `Computer Applications Technology (CAT)`, `Engineering Graphics and Design (EGD)`, `South African Sign Language`, `siSwati`, `Xitsonga`, `Tshivenda`, and `isiNdebele`.
2. **Blank Marks Preserved as `null` Across Reloads (`js/modules/storage.js`):**
   - Fixed `MZStorage.repairState()` so blank/cleared subject marks stay `null` instead of being silently coerced to `0%` on reload, routed valid marks through `parseMark()`, and preserved `isFAL`.
3. **Shared PC / School Lab Mode Privacy Guard in Document Checklist (`js/checklist.js`):**
   - Skipped `localStorage.setItem()` in `js/checklist.js` whenever Shared PC Mode (`mz_shared_pc_mode === '1'`) is active.
4. **Regression Tests & Release Verification (`scripts/test_v139_ai_reader_and_subjects.py`, `tests/test_render_all_tabs.mjs`, `sw.js`):**
   - Bumped `sw.js` to `mzansi-pathways-v139`, regenerated SRI hashes, and verified all **46 / 46 ALL CHECKS PASSED**.
