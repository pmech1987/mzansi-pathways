# Changelog — Mzansi Pathways v158 (Final Live Commit Unblock: `test_automation.py` Isolation)

## Fix
- **`scripts/test_automation.py`**: Isolated `Base.setUp()` from live extracted `data/programmes/*.json` and `data/pipeline_state.json` so `DigestTests` pass even after the live Prospectus Pipeline populates real `pending_review` rows.
- **Verification**: Added `scripts/test_v158_automation_live_data_isolation.py` wired into `scripts/run_all_checks.py`, and simulated a full live post-extraction run locally confirming **64/64 gates pass**.
