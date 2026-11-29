## What changed and why
<!-- One or two sentences a learner-facing person could understand. -->

## Release checklist (see IMPROVEMENT_RULES.md)
- [ ] `CHANGELOG_vNNN.md` written (`python3 scripts/new_version.py NNN` creates it and bumps `sw.js`)
- [ ] A test covers the change and is listed in `scripts/run_all_checks.py`
- [ ] `python3 scripts/verify_release.py` says RELEASE READY
- [ ] Phone check at 320 px wide, light and dark
- [ ] No new external scripts, fonts, images or trackers (CSP stays `'self'`)
- [ ] No learner data collected or sent; Shared PC mode respected
- [ ] No secrets, keys or personal data in the diff
