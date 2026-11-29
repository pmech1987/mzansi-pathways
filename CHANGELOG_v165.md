# Changelog — Mzansi Pathways v165 (Honest Run Summary)

1. **Fake "Published by the gate" lines in the Data refresh summary:** two tests (`test_hardening.py`, `test_v140b_gates_ci_backups.py`) run the real publishing gate against a throwaway copy of the repo to prove it blocks bad data. They inherited GitHub's `GITHUB_STEP_SUMMARY`, so their test publishes (an `institutions.json` shrunk to 1 line, `new_ok.json`, `mine.json`, `note.json`) were printed in the real run summary, which looked like real damage. Nothing was published to the real repo; the only real publish on that run was `coverage.json`, `open_jobs_live.json` (717 jobs) and `sri_manifest.json`. The tests now remove that variable. Verified: the whole suite writes 0 bytes to the summary.
2. **Dead job source removed (`data/public_ats_boards.json`):** the Lever board "offerzen" returns 404 every night.

Test: `scripts/test_v165_clean_summary_and_dead_board.py`.
