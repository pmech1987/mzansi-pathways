# Changelog — Mzansi Pathways v155 (Live GitHub Actions & Termux Fixes)

## Fixes for Live Workflows
- **Gemini 404 fix (`scripts/pipeline_extract.py`, `scripts/check_ai_key.py`)**: Switched default Gemini model from deprecated `gemini-2.5-flash` (which returns HTTP 404 on new API keys per Google AI Studio deprecations) to non-deprecated **`gemini-2.5-flash-lite`**, with automatic 404 cascade through `gemini-3.5-flash-lite` → `gemini-3.8-flash` → live `GET /v1beta/models` auto-discovery.
- **Data refresh workflow fix (`.github/workflows/data-refresh.yml`)**: Added `pip install -r requirements.txt` (with pip cache) before `run_all_checks.py` so live job refreshes (117+ open SA roles) pass verification and commit cleanly.
- **Summary step hardening (`.github/workflows/prospectus-pipeline.yml`, `.github/workflows/data-refresh.yml`)**: Added `|| true` to `cat *.log 2>/dev/null` so summary steps never fail with exit code 1 when an earlier step stops before creating a log file.
- **Termux timezone fallback (`scripts/autonomous_ops.py`)**: Added `ZoneInfoNotFoundError` fallback to fixed UTC+2 (`SAST`) so Android Termux runs cleanly even without `tzdata`.
- **Verification**: Added `scripts/test_v155_live_ci_and_gemini_models.py` wired into `scripts/run_all_checks.py`.
