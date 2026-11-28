# Changelog — Mzansi Pathways v154 (4-Key Gemini Rotation)

## AI Prospectus Pipeline — 4-Key Gemini Rotation Pool
- **Automatic key rotation (`scripts/pipeline_extract.py`)**: Added `get_gemini_keys()` and `make_gemini_rotator()` supporting `GEMINI_API_KEY`, `GEMINI_API_KEY_2`, `GEMINI_API_KEY_3`, and `GEMINI_API_KEY_4` (plus `_1` and `_TWO/_THREE/_FOUR` aliases). When any key hits HTTP 429 (`QuotaExhausted`) or 401/403, the pipeline automatically rotates to the next key and retries the same page without losing progress.
- **Scaled free-tier daily cap (`scripts/pipeline_extract.py`)**: Default daily page cap scales automatically with the number of configured Gemini keys (`40 × keys`, e.g., **160 pages/run** with 4 keys) unless overridden via `MZ_LLM_MAX_CALLS`.
- **Multi-key preflight (`scripts/check_ai_key.py`)**: Validates all configured Gemini keys for stray whitespace/quotes and rotates through them during preflight, reporting the pool size without ever printing any secret.
- **GitHub Actions wiring (`.github/workflows/prospectus-pipeline.yml`)**: Passes `GEMINI_API_KEY`, `GEMINI_API_KEY_2`, `GEMINI_API_KEY_3`, and `GEMINI_API_KEY_4` into both the preflight and pipeline steps; updated strict secret-line regex in `scripts/test_hardening.py` to accept standard POSIX/GitHub secret names (`[A-Z][A-Z0-9_]*`).
- **Verification**: Added `scripts/test_v154_gemini_key_rotation.py` wired into `scripts/run_all_checks.py`.
