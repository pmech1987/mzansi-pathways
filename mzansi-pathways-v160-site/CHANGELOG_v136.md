# Changelog — Mzansi Pathways v136 (SA Prospectus Discovery Overhaul)

## Fixed & Improved
1. **South African University Prospectus Naming Coverage (`scripts/pipeline_sources.py`):**
   - **Root Cause:** `score()` previously hard-rejected any PDF whose URL/text lacked the literal word `"prospectus"`, dropping official admissions PDFs from UP (`Undergraduate Programme Information`), Wits (`Guide for Applicants`), SU (`Undergraduate Yearbook`), and UCT (`Undergraduate Handbook` / `Admission Requirements`).
   - **Fix:** Added SA university admissions naming phrases and doc/admissions combinations while keeping unrelated PDFs (`menu.pdf`, `annual-report.pdf`) strictly rejected (`-99`).
2. **Priority-Based Same-Site Crawl (`scripts/pipeline_sources.py`):**
   - Replaced blind FIFO BFS in `discover()` with a priority queue (`_nav_priority`) so pages mentioning `prospectus`, `admission`, `undergrad`, `applicant`, `handbook`, or `yearbook` are visited first before generic `/study/` links exhaust `max_pages=25`.
3. **Transient `.ac.za` Retry & BOM-Safe PDF Download (`scripts/pipeline_sources.py`):**
   - Added polite 2-attempt retry on transient HTTP `429/500/502/503/504` and network timeouts in `http_get()`, and UTF-8 BOM-safe `%PDF` detection/stripping in `download()`.
4. **Permanent Regression Guard (`scripts/test_v136_prospectus_discovery.py`):**
   - Wired into `scripts/run_all_checks.py` and verified all **45 / 45 ALL CHECKS PASSED**.
5. **Service Worker & SRI Refresh:**
   - Bumped `sw.js` cache to `mzansi-pathways-v136` and regenerated SRI hashes via `scripts/verify_release.py`.
