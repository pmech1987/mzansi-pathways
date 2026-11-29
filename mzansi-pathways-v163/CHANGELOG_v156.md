# Changelog — Mzansi Pathways v156 (Unblock Live Prospectus Commits & Table Extraction)

## Fixes from Live Prospectus Pipeline Run #3
- **Test isolation fix (`scripts/test_pipeline.py`)**: `Base.setUp()` now initializes clean empty temp `data/programmes/*.json` and `data/pipeline_state.json` and strips `GEMINI_API_KEY*` during synthetic tests (restoring in `tearDown`). Fixes the failure where newly extracted real `pending_review` rows in `data/programmes/2027.json` leaked into the synthetic `auto_verified` test and blocked `Commit`.
- **CFF Type1 PDF font decoding (`requirements.txt`)**: Added `fonttools>=4.50,<5` so `pypdf` decodes CFF Type1 fonts (`BasicSans`, `MyriadPro`, `BebasNeuePro`) in South African university prospectuses cleanly.
- **Inline SA prospectus table rows (`scripts/pipeline_extract.py`)**: `rules_extract()` now also parses single-line table rows where a programme name and its APS/subject requirements share one line (e.g. `BSc Computer Science   APS 34   Mathematics 60%`), increasing real prospectus page coverage across the 12 configured 2027 PDFs.
- **Verification**: Added `scripts/test_v156_pipeline_isolation_and_table_rows.py` wired into `scripts/run_all_checks.py`.
