# Changelog — Mzansi Pathways v140 (Brand, Design Polish & AI Reader Ready for a Live Key)

## Logo & brand
1. New emblem: three routes (Plan A/B/C) merge into one path rising to a single star; the "Y" nods to the flag. Flat colours, readable at 16 px, in the app's own navy and sun-gold.
2. Generated from one script (`scripts/make_brand_assets.py`): `favicon.svg`, `logo.svg` (lockup), `logo-mono.svg`, `icon-192/512.png`, a real full-bleed `icon-maskable-512.png` (the old maskable entry clipped the border), `apple-touch-icon.png`.
3. `manifest.json` now lists proper `any` and `maskable` icons; header uses the crisp SVG.

## Look & feel (`css/mzansi_polish.css`, loaded last on every page)
- Tri-colour thread under the header, two-tone focus ring (visible on light, dark and gold), warmer primary buttons with pressed state, consistent elevation, gradient hero accent, CSS-only geometric divider, better dark-mode badges and chips, skeleton/empty states, tidier tables and scrollbars, high-contrast, forced-colors and reduced-motion support.

## AI prospectus reader
- `scripts/check_ai_key.py`: one-command preflight (also the first workflow step). Catches pasted whitespace/quotes, explains 400/401/403/404/429 in plain English, never prints the key.
- Anthropic: default `claude-sonnet-5-5` with one automatic fallback to `claude-sonnet-4-20250514` on HTTP 404, `temperature 0`, and a separate system prompt that treats page text as untrusted data.
- Pipeline log now shows `provider:model` and the last error. `PIPELINE.md` corrected (it still described old defaults) and gained a 4-step live-key checklist.

## Fixed
- `mz_common.save()` created no missing folder, so a fresh checkout (git drops empty folders) failed 6 tests in the v110 community suite. It now creates the folder.

## .github, gates, backups & scripts
- **Real bug fixed:** `community-submissions.yml` was invalid YAML (an unquoted `data: ` on line 58), so GitHub would refuse to run it. Fixed, and the audit now parses every workflow.
- **Real bug fixed:** the scripts had no executable bit, so a repository uploaded from a zip would fail every bot publish and failure alert with "Permission denied". All workflows now call `bash scripts/...`; the audit enforces it.
- **New `ci.yml`:** every push to main and every pull request runs all checks (read-only, no credentials). Before this, only bots were gated.
- **Publish gate (`push_data.sh`):** allowlist (`data/`, `reports/`, `inbox/`, `js/catalogue_data.js`), refuses tracked code changed by a step, symlinks, executables and submodules; more secret shapes (`sk-proj-`, `glpat-`, `ya29.`, `npm_`) with a word-boundary guard against false alarms; publish summary in the run page.
- **Health audit:** workflow hygiene (permissions, timeouts, no `pull_request_target`, only `actions/*`/`github/*`, no hand-written `git push`, no script injection, `bash` prefix) and release consistency (`sw.js` vs newest changelog).
- **Backups:** `backup_data.py --check`, `MZ_BACKUP_KEEP`; `backup_drill.py` proves a restore byte for byte; weekly `backup-drill.yml` keeps a 90-day snapshot and opens an issue on failure.
- **Scripts:** `new_version.py` (bump + changelog stub), `doctor.py` (setup/health report, never prints keys), `requirements.txt` used by the workflows, Dependabot now watches pip too.
- **Repo health files:** `SECURITY.md`, `CODEOWNERS`, PR template with the release checklist, issue forms (wrong data, app bug), expanded `.gitignore`.
- New suite `test_v140b_gates_ci_backups.py` (21 tests; the gate tests run the real `push_data.sh` against a throwaway repo).

## Docs
- `IMPROVEMENT_RULES.md`: rules, checklists and roadmap for all future versions.

## Release
- `sw.js` -> `mzansi-pathways-v140`; new files precached; new suite `test_v140_ai_key_preflight.py`.
