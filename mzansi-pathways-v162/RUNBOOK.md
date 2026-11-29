# Runbook: when something looks wrong

Everything the bots publish goes through one gate (`scripts/push_data.sh`). It stops on: kill switch on, invalid data, an injected `<script>` or a bad link, a sudden shrink of any data file, too many changed files, or anything that looks like a secret. Nothing wrong is published; the job turns red and a GitHub issue ("Automation failed: ...") opens by itself. It closes itself when the job next succeeds.

## 1. Stop the bots (10 seconds)
Edit `data/automation_pause.json` on GitHub: set `"paused": true`, commit. Every bot keeps running its checks but publishes nothing. Set it back to `false` to resume. The weekly digest issue reminds you while it is paused.

## 2. Look at what happened
- Issue "Automation failed: ..." links to the red run. Open the red step.
- `reports/pipeline_report.md`: every programme row and why it was or wasn't verified. "Kept previous rows" means a new prospectus read far worse than the old one (layout change); the old rows were kept on purpose.
- Issue "Data attention list": the one weekly list of things a person should look at.

## 3. Undo a bad publish
Preferred: GitHub > Commits > open the bad `data: ...` commit > **Revert**. Nothing is lost.
If the repository itself is damaged: Actions > any recent run > Artifacts > `data-backup-...` (kept 30 days), unzip, then:
```
python scripts/backup_data.py --list
python scripts/backup_data.py --restore backups/data-<time>.tar.gz
```
Restore checks the checksum first, refuses odd archives, and saves the data it replaces before overwriting.

## 4. Check before you publish your own changes
`python scripts/run_all_checks.py` (needs Python 3.9+, and Node for the site tests). One line per step, PASS or FAIL.

## Safety facts worth knowing
- **Secrets** (`GEMINI_API_KEY`, `ANTHROPIC_API_KEY`) live only in Settings > Secrets and variables > Actions. Workflows pass them as environment variables and never print them. Keys are sent only to `api.anthropic.com` and `generativelanguage.googleapis.com`, in headers, never in URLs, and those calls never follow redirects.
- **If a key leaks:** delete it at the provider (AI Studio / Console), create a new one, update the GitHub secret. Then search the repository for the old one.
- **Outbound fetches** (prospectuses, link checks, job boards) are https only, refuse private/internal addresses (also after redirects), have size and time limits, and identify themselves honestly.
- **Untrusted text:** prospectus text is treated as data. The AI reader is told to ignore instructions inside it, its answer is only a cross-check, and every value must also appear in the document itself.
- **Bots cannot write code to the site.** The digest workflow has read-only code access. The data workflows write only the paths they name (`data`, `reports`, `js`, `inbox`).
- **Recommended GitHub settings (free):** two-factor on your account; Settings > Code security: enable secret scanning, push protection and Dependabot alerts; Settings > Actions > General: "Read repository contents" by default (workflows ask for more only where they need it).
- **Dependabot** opens a pull request when a GitHub Action has an update. Nothing merges by itself; read it and merge.

## 5. Fast Failsafes & Release Verification (v97–v100)
- **One-command emergency data rollback:** `python3 scripts/backup_data.py --restore-latest` (automatically picks the newest checksum-verified backup in `backups/`).
- **System-wide security, SRI, SW & CI audit:** `python3 scripts/health_audit.py`
- **One-command production release check:** `python3 scripts/verify_release.py` (rebuilds `data/sri_manifest.json`, runs all suites via `run_all_checks.py`, and verifies zero stray temp files).

## 6. CI, gates and backups (v140)
- **CI on every push and pull request** (`.github/workflows/ci.yml`): runs `run_all_checks.py` and the browser tests. Read-only, no credentials. A human change is gated exactly like a bot change. Red? Run `python3 scripts/run_all_checks.py` on your computer to see the same failure.
- **What a bot may publish:** only `data/`, `reports/`, `inbox/` and `js/catalogue_data.js`. Anything else is refused, and so is a tracked code file that a step changed without naming it, any symlink, executable or submodule. The step summary lists what was published.
- **Workflow rules enforced by `health_audit.py`:** valid YAML, least-privilege `permissions:`, a `timeout-minutes`, no `pull_request_target`, only `actions/*` and `github/*` actions, no hand-written `git push`, no user text inside shell lines, scripts called as `bash scripts/x.sh` (a zip upload has no executable bit).
- **Backups:** every bot run makes a 30-day backup artifact. Every Sunday `backup-drill.yml` makes a 90-day snapshot and runs `scripts/backup_drill.py`, which restores into a throwaway copy and compares every file byte for byte. If it turns red, an issue opens: take a manual backup and investigate before the next bot run. `python3 scripts/backup_data.py --check` tells you whether the newest backup is intact.
- **Before you start work:** `python3 scripts/doctor.py` (what is installed, bot state, backup age, release match). **Start a release:** `python3 scripts/new_version.py NNN`.
- **Dependabot** now also watches the Python tools in `requirements.txt` (monthly). Merge only when CI is green.
- **Private security reports:** see `SECURITY.md`. Issue forms for wrong data and app bugs are in `.github/ISSUE_TEMPLATE/`.
