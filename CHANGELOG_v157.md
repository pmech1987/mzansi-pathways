# Changelog — Mzansi Pathways v157 (Hotfix: `pipeline_state.json` Test Isolation)

## Fix
- **`scripts/test_pipeline.py`**: Fixed `KeyError: 'docs'` during live `Prospectus pipeline` post-extraction verification by removing the copied temp `pipeline_state.json` in `Base.setUp()` instead of writing a dict missing `'docs'`.
- **`scripts/run_pipeline.py`**: Added `state.setdefault('docs', {})` and `state.setdefault('rows', {})` defense-in-depth on state load.
- **Verification**: Added `scripts/test_v157_pipeline_state_reset.py` wired into `scripts/run_all_checks.py`.
