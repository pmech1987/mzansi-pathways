# Changelog — Mzansi Pathways v160 (A Guide That Talks Like a Person and Grows With You)

## New: "My next steps" (`js/modules/journey.js`)
A short path at the top of Results that changes as the learner moves forward:
1. **One clear next step**, with a plain reason ("One wrong number can hide a course you qualify for") and one big button that opens the exact screen and sub-tab (e.g. My marks, Documents, Costs & dates).
2. **It grows:** 8 steps from typing your own marks to saving a job. Stages move from *Getting started* → *On your way* → *Nearly there* → *Ready to apply*, with a progress bar (no inline styles, CSP-safe).
3. **It adapts:** lower marks or "marks lower than I hoped" adds *Look at colleges, trades and learnerships*; "I want to improve a subject" adds *See what a better mark would open*; a deadline in the next 14 days jumps to the top ("University of Mpumalanga applications: 2 days left"), with the normal next step shown underneath ("After that: …").
4. **It celebrates:** each finished step gets one "Nice one! You finished: …" message and a small pop (only when motion is allowed). Never repeated, and not on the first visit.
5. **Welcome back:** the home screen shows "Welcome back · 3 of 8 steps done" with the next step, so the app picks up where the learner left off.
6. **Honest and private:** steps count only real actions (example marks, example plan picks and the example evidence do not count, and example plan picks never trigger deadline alarms). The only thing stored is which steps were already celebrated, on the device; nothing in Shared PC / Class Mode. The returning-bursar Funza date is skipped for new matrics, and the UMP date only shows to Mpumalanga learners.
7. Replaces the old "Next best step" bar and the "Readiness %" badge (now "3 of 8 steps done").

## Plain language everywhere a learner looks
About 70 headings, buttons and explanations rewritten, for example:
- "Post-School Pathway Assessment … deterministic eligibility across University, TVET, QCTO" → "Your options after school. Check your marks, see which universities, colleges, trades and jobs fit you…"
- "Planning Focus: Standard Intake / Bridging & Support Routes / Rewrite" → "How do you feel about your results? Applying as normal / Marks lower than I hoped / I want to improve a subject", with warm replies ("Lower marks are not the end…").
- "Plan A / Plan B / Plan C Decision Board", "Download Dossier (.txt)", "Family Talk Script" → "My Plan A, B and C", "Download my plan", "Help me talk to my family".
- "Free, Legal Open-Job Sources (Zero Scraping · Still-Open Closing Dates)" → "Where to find real jobs (free and safe)"; "Automatic Open-Job Search & Profile Match Live Feed: +2" → "Jobs that match you · 2 new".
- "Trust Status / Source Check / Scam Check" → "Is it real? / Where it comes from / Scam check".
- "SA Recruitment Scam Indicator Scanner" → "Is this job advert a scam?"; "Is my CV ATS friendly?" → "Will my CV get past online job systems?"
- Backup and privacy text in Settings explained without "PBKDF2 120,000 rounds" or "Zero-Scraping Charter".

## Sturdier screen splitting (`js/screens.js`)
Sub-tabs were assigned by matching heading text, so renaming a heading silently moved (or hid) a section; "My marks" vanished in testing. Rules now know the new headings, and any section can declare its sub-tab with `data-mz-sub`. A browser comparison against v158 confirms every sub-tab holds the same sections.

## Tests & Release
- `scripts/test_v160_journey_and_plain_language.py` (12 tests: journey logic, adaptation, deadlines, celebrate-once, Shared PC privacy, escaping, accessibility, no-jargon list, screen rules).
- Browser: 12-screen visual smoke, 198-button click-through with 0 errors, WCAG contrast 0 failures in light and dark.
- `sw.js` → `mzansi-pathways-v160` (journey.js precached for offline).

## Still for a person to do
- The new wording is English. Add it to the 10 draft language packs during native-speaker review.
- Run `bash scripts/fetch_vendor.sh` once so photo scanning and Word CV import work.
