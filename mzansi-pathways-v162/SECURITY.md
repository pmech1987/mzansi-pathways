# Security

## Report a problem privately
Use **Security > Report a vulnerability** on the GitHub repository (private advisory). Please do not open a public issue for a security problem, and never post keys, marks or personal data.

## What we protect
- **Learners:** marks and plans stay on the learner's device. No accounts, no analytics, no uploads.
- **The site:** strict Content-Security-Policy (`'self'` only), Trusted Types, SRI hashes for every script and style, service-worker integrity.
- **The bots:** they can publish only `data/`, `reports/`, `inbox/` and `js/catalogue_data.js`, only after every check passes, only through `scripts/push_data.sh`. A kill switch (`data/automation_pause.json`) stops them in seconds. See RUNBOOK.md.
- **Keys:** AI keys live only in GitHub Actions Secrets. If one leaks, delete it at the provider, create a new one, update the secret.

## In scope
The app, its service worker, the data files, the GitHub workflows and scripts.

## Out of scope
Institutions' own websites and prospectuses, and anything that needs the learner's phone to already be compromised.
