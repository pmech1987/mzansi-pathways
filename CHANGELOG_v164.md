# Changelog — Mzansi Pathways v164 (Data Refresh Unblocked)

1. **Data refresh failed every time ("5 errors, 1 failure" in `test_pipeline.py`):** the workflow never installed the PDF reader (poppler) or OCR engine, but its final check runs the prospectus-pipeline tests, which need them. Reproduced exactly by hiding those tools. `data-refresh.yml`, `link-health.yml` (which did not even install the Python packages) and the new `feedback-queue.yml` now install them. Nothing was weakened; the same tests now have what they need. Jobs (117 found on the failed run) publish again.
2. **It cannot quietly happen again (`scripts/health_audit.py`):** the audit now fails any workflow that runs `run_all_checks.py` without installing `poppler-utils` and `requirements.txt`. Tested: it flags the old Data refresh and Link health workflows.
3. **AI reader "JSONDecodeError" (`scripts/pipeline_extract.py`):** Gemini sometimes wraps its answer in ```json fences, adds text around it, or leaves trailing commas, so pages were postponed. New `parse_llm_json()` accepts those; a reply with no data still fails and is retried later. (This fix was in the v159 that was overwritten by the v160 zip.)

Test: `scripts/test_v164_ci_tools_and_ai_json.py`.
