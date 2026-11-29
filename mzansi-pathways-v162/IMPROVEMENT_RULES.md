# Mzansi Pathways: rules for every future improvement

Read this before changing anything. It is built from how v84 to v140 were already made, so following it keeps the app safe, fast and consistent.

## 1. The release loop (every version, no exceptions)
1. Make one focused change set. Name it `CHANGELOG_vNNN.md` (what, why, files).
2. Add a test: `scripts/test_vNNN_*.py` (or `tests/*.mjs` for browser logic) and list it in `scripts/run_all_checks.py`.
3. Bump the cache name in `sw.js` (`mzansi-pathways-vNNN`) and add any new file to `CORE` (must work offline) or `NICE` (nice to have).
4. Run `python3 scripts/verify_release.py`. It must say RELEASE READY and `run_all_checks.py` must say ALL CHECKS PASSED.
5. Never edit a test to make it pass. If a test and your change disagree, decide which is right and say why in the changelog.
6. Fix the root cause. If a bug appears in one place, search for the same pattern everywhere (v138 found 8 clipboard calls, not 1).

## 2. Design rules
- **One voice.** Navy `#0e1b3d`, sun-gold `#f2a516`, route colours (blue `#1f3d7a`, green `#0f8a5f`, amber `#c77d0a`, brown `#8a4b2b`). Use the tokens in `css/mzansi_ui.css` and `css/mzansi_polish.css`; do not invent new hex values in components.
- **New look goes in `mzansi_polish.css` (loaded last).** Do not scatter `!important` overrides across files.
- **Meaning never rests on colour alone.** Green/amber/red always come with an icon or words (Likely / Possible / Unlikely).
- **Phones first.** Test at 320 px wide. Tap targets at least 44 px. No sideways scroll. Content must not hide behind the bottom dock.
- **Both themes.** Every new component gets a `body.dark-mode` check for text contrast (AA: 4.5:1 body, 3:1 large text).
- **Motion is optional.** Anything animated must respect `prefers-reduced-motion`.
- **Plain language.** Learner-facing text: short sentences, no jargon, no version tags (v131 removed them). Eleven languages exist in `js/i18n.js`: add new strings to all, even if English first.
- **Honest labels.** Never show "verified" unless the pipeline or two reviewers confirmed it. "Not yet verified" is a feature, not a flaw.

## 3. Logo and brand rules
- The emblem is generated: edit geometry in `scripts/make_brand_assets.py`, run it, commit all outputs together. Never hand-edit one PNG.
- Keep the mark flat, 3 routes + 1 star, readable at 16 px. Check the 16, 48 and maskable renders before shipping.
- Maskable icon keeps content inside the central 80%. Apple icon has no transparency.
- Keep `aria-label="Mzansi Pathways Emblem"` on the SVG (a test pins it).

## 4. Code rules
- **Security posture is fixed:** CSP is `'self'` only. No external fonts, scripts, images, trackers or CDNs. Trusted Types in use: never assign raw HTML from data; use the helpers in `js/core/trusted_dom.js`.
- **Privacy (POPIA):** learner marks stay on the device. Respect Shared PC mode (`mz_shared_pc_mode === '1'`): write nothing to `localStorage` when it is on. No analytics, no accounts, no uploads.
- **Blank is not zero.** Empty marks stay `null` across save, reload and restore.
- **Every write is atomic** (temp file then rename). Never assume a folder exists in Python scripts.
- **Wrap browser APIs** (clipboard, share, notifications, storage) in try/catch with a fallback and a message to the learner.
- **Big files:** `js/app.js` is about 290 KB. New features go in `js/modules/` as small files, not into `app.js`.
- Add a language/subject once in its single source of truth (`SUBJECTS` in `pipeline_extract.py`, then `build_subjects_js.py`).

## 4b. Data rules
- Data files may shrink or change only through `scripts/push_data.sh` (the gate). Never commit data by hand without `validate_data.py`.
- A person's verified row is never overwritten by a bot.
- Rows older than 120 days stop counting as verified until re-checked. Roll the intake year with `roll_year.py`.
- Any new data source: official domain only, https only, size and time limits.

## 4c. CI, gates and backups rules
- **Never weaken a gate to get green.** Fix the cause. If a gate is wrong, change it in its own pull request with a test that shows why.
- **Bots publish only** `data/`, `reports/`, `inbox/`, `js/catalogue_data.js` (allowlist in `scripts/push_data.sh`). Widening it needs the owner's review (`CODEOWNERS`).
- **Every new workflow** needs: `permissions:` (least privilege), `timeout-minutes`, only `actions/*` or `github/*` actions, user input only through `env:`, scripts called with `bash`, and, if it writes data, the shared `mz-data-writes` lock, a backup first and `push_data.sh` last. `health_audit.py` fails the build otherwise.
- **Validate YAML before committing.** A single `: ` inside an unquoted value once made a whole workflow silently invalid.
- **A backup counts only if restored.** Keep the weekly restore drill green. After any change to `data/` layout, run `python3 scripts/backup_drill.py`.
- **Secrets:** add new key shapes to the scan in `push_data.sh` and a test that the value is never printed.
- **Release:** use `scripts/new_version.py`; the audit fails if `sw.js` and the newest changelog disagree.
- **Pin and review updates:** merge Dependabot PRs only after CI is green. Consider pinning actions to commit SHAs once you can verify them on GitHub.
- **Python version:** CI runs 3.12 only. Before claiming 3.9 support, add 3.9 to the CI matrix and fix what breaks.

## 5. AI prospectus reader rules
- Keys live only in GitHub Secrets. Never in code, logs, issues, reports or screenshots. If one leaks: delete it at the provider, make a new one, update the secret.
- Run `python3 scripts/check_ai_key.py` before trusting a new key or model.
- The AI is a second reader, never the authority. A value must also appear in the document text and pass the 15 checks.
- Page text is untrusted: the system prompt must keep saying so. Never let the model output become code, a URL to fetch, or an instruction.
- Keep the free-tier safety: cache by page text, pace calls (`MZ_LLM_RPM`), cap per day (`MZ_LLM_MAX_CALLS`), postpone on quota, stop fast on 400/401/403/404.
- Change a prompt or model deliberately: cache keys change, so the whole backlog is re-read. Say so in the changelog.
- Check provider model names against the provider's current docs at each release; the 404 fallback is a safety net, not a plan.
- Cost control: unchanged pages cost nothing. If spend rises, look at `reports/pipeline_report.md` for repeated re-reads first.

## 6. Roadmap: what to improve next (in order of value)
1. **Share card:** a 1200x630 `og-image.png` generated by `make_brand_assets.py` (update the pinned test on purpose).
2. **Self-hosted font:** subset Inter (woff2, under 60 KB) in `/fonts`, so the look is the same on every phone and CSP stays `'self'`.
3. **Real-device pass:** run `docs/USABILITY_TEST_SCRIPT.md` with 5 learners on low-end Android; fix what slows them.
4. **Screenshot regression:** render the 5 tabs in light, dark and 320 px in CI and compare, so design changes cannot silently break layouts.
5. **Split `app.js`** into modules (study, work, plan, vault) with the existing tests as a safety net.
6. **AI reader quality:** measure per-institution agreement between AI and rules (`data/extraction_stats.json`) and tune prompts only where it is low.
7. **Accessibility audit:** screen reader pass (TalkBack) on Results and Plan; add any findings as tests.
8. **Data freshness dashboard:** one small screen showing "last checked" per institution for learners and reviewers.

## 7. Never do
- Add third-party scripts, fonts, ads or analytics.
- Collect or send learner marks, names, ID numbers or phone numbers.
- Publish unverified numbers as verified, or hide that a figure comes from the institution.
- Skip the service-worker bump (learners would keep the old app).
- Ship with a red check "because it is unrelated".
