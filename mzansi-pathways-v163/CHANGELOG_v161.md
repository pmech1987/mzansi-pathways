# Changelog — Mzansi Pathways v161 (Learns From Feedback, Fixes Fetch Problems, Talks Like a Person)

Delivered as an add-on pack that applies on top of v159 (header-aware tables, AI page discovery, fenced-JSON fix) without touching `scripts/pipeline_extract.py`, `scripts/run_pipeline.py` or any live data. `apply_v161.py` refuses to overwrite any file that changed after v158 and patches shared files (`run_all_checks.py`, `sw.js`, `requirements.txt`, the pipeline workflow) in place.

## Part C (new): learning from feedback, and fixing skipped institutions instead of leaving them

### Learner feedback loop
1. **"Something wrong? Report it" on every course (`js/modules/feedback.js`, `js/catalogue.js`):** a short form (APS wrong, subject rule wrong, closed, date wrong, link broken, other + optional note) opens a pre-filled GitHub "data correction" issue carrying the course id. No account? "Copy report" sends it to a teacher. Links, phone, email and ID numbers are refused; reports are public and the form says so. Keyboard and screen-reader friendly (focus trap, Escape, labels, 44 px targets, both themes).
2. **Re-check queue (`scripts/feedback_from_issues.py`, `.github/workflows/feedback-queue.yml`):** reads open "Data:" issues, counts DIFFERENT reporters per course (salted one-way hash, only the count is stored), classifies the problem, and writes `data/feedback_queue.json`. It never changes a number, a date or a verification status. Workflow: issues read-only, shared data lock, backup first, all checks, `push_data.sh` last.
3. **Every learner benefits:** once 2+ different people report a course, its card shows "Reported by N learners. Being re-checked: confirm on the official page." The reporter sees "You reported this. Thank you."
4. **The journey listens:** "Not now" on a step sets it aside for 7 days and shows the next one. Urgent deadlines can never be snoozed.

### Skipped institutions: fixes, not excuses
5. **univen (missing intermediate certificate) (`scripts/tls_repair.py`, `scripts/pipeline_sources.py`, `scripts/mz_common.py`):** like a browser, the bot now fetches the missing intermediate from the address inside the site's certificate, accepts it only if it is a CA that really signed the site certificate, and retries with FULL verification (system roots, hostname check, partial-chain trust switched off). Proven with a real local TLS server: broken chain detected, repair connects; untrusted root, forged intermediate, junk data and private addresses all refused. `safe_open` now refuses any TLS context that does not verify.
6. **vut (bot-check page):** detected and explained ("the site showed a bot-check page instead of the PDF…") instead of "not a PDF". We do not try to get around bot protection.
7. **Hand-downloaded official PDFs (`scripts/manual_prospectus.py`, `inbox/prospectus/`):** for bot-checked, flipbook (UJ, SMU) or web-page-only (Wits, SU, CPUT: browser "Save as PDF" of the official admissions page) institutions. A file is used only if the id is known, the source address is https on that institution's official site, it is a real PDF under 140 MB and its first pages mention the intake year. SHA-256 recorded in `reports/manual_prospectus.md`. The pipeline workflow passes accepted files to `run_pipeline.py --pdf`.
8. Fetch retries: 3 attempts for transient errors; certificate errors are not retried pointlessly; clearer "not a PDF (the server sent text/html)" reasons.

### Tests
- `scripts/test_v161c_learning_loop_and_fetch_repairs.py` (10 tests, includes the real-TLS fixture `scripts/fixtures/tls_chain_case.py`).
- New dependency: `cryptography` (certificate parsing for the repair).

## Part A (was v159 on the v158 line): honest numbers & real-phone fixes

Found by running the site in a real 360 px Chromium with the production CSP, clicking every tab and button in light and dark mode, and an automated WCAG contrast pass. All 64 earlier gates were green; none of these were caught by them.

### Fixed: wrong or misleading information
1. **"0 Matching Routes Ready" on Results (`js/app.js`):** the chip counted only the built-in demo routes, which are all unverified, so it read 0 for every learner. It now uses the real course catalogue ("44 courses you likely qualify for", "10 close") with the same per-course count as the Study screen, and the chips open Study already filtered.
2. **"You already meet minimum subject rules" (`js/app.js`, `js/modules/results.js`):** shown to everyone for the same reason. New `findCatalogueBottleneck()` measures which single subject, raised by 10%, opens the most real courses ("Your biggest lever is Mathematics: 48% → 58% would open about 10 more courses").
3. **Example marks looked like the learner's own (`js/app.js`):** a first visit showed "Confirmed NSC Summary · APS 27 · Bachelor's Pass" from built-in demo marks. Now a clear "These are example marks, not yours" note with **Clear example marks and type mine** (focuses the first mark box) and **Scan or paste my results**. The summary label only says "Confirmed" after the learner confirms.
4. **Readiness 75% with nothing done (`js/app.js`):** it counted empty subject rows, demo plan picks and the demo evidence entry. It now counts only real progress.
5. **Every deadline said "Verify Intake" (`js/modules/funding.js`):** the badge searched for month names ("nov") but deadlines are stored as `2026-11-30`. It now uses the date: Closed / Closes today / Closes in N days / Open.
6. **Study count tiles changed with the filter (`js/catalogue.js`):** after tapping "Likely", "Close" read 0 and "Show everything" shrank. The tiles now always describe the whole search.
7. **Private company tagged "Government post" (`js/modules/work.js`):** a gov.za link outranked "(Pty) Ltd". A registered company name now wins.
8. **`getCounts().planSize` was always 0 (`js/modules/selectors.js`):** it read `state.plan`; the app stores `state.plans`. Both are accepted.

### Fixed: broken features
9. **PDF CV import never worked (`js/ocr.js`):** `import('./vendor/...')` inside `js/ocr.js` resolves to `/js/vendor/...` (404). All vendor paths now resolve from the page. pdf.js 6.2.108 (legacy build for older phones, Apache-2.0) is bundled in `vendor/pdfjs/` and loads only when a PDF is chosen. Tested end-to-end under the real CSP.
10. **Missing `scripts/fetch_vendor.sh`:** referenced since v57 but never shipped. Added (pinned versions, https only, atomic writes) to install Tesseract (photo reading) and mammoth (Word files), which could not be bundled from this environment.
11. **CDN retry that the CSP always blocks (`js/ocr.js`):** removed; the learner gets a clear message instead. The fallback text no longer says "on the right" (wrong on phones).

### Fixed: phone layout and accessibility
12. **Sideways overflow at 360 px** on Work (job JSON buttons, +30 px) and Evidence & CV (import buttons, +61 px): button groups can wrap now.
13. **Plan A/B/C board squeezed into a sideways-scrolling table:** the v125 stacked-cards class was on the comparison table instead. The board now stacks into cards; the comparison table cells carry programme labels.
14. **10 file pickers unreachable by keyboard / switch access:** they were `display:none` inside labels. Now visually hidden but focusable, with a visible focus ring; the label buttons get 44 px tap height.
15. **Contrast (WCAG AA), 5 failures → 0:** "Check my marks first" was 1.16:1 in dark mode; also dark-mode amber-700 / emerald-700 text and the ticked-document line-through in both themes.
16. **Words glued together:** "Assessment:Confirm", "Options:You", "4196for", "ready—Check", "Source:", "Est. Cost:", "Reality Check:".

### CI
17. **Visual smoke never changed tab (`scripts/visual_smoke.mjs`):** it set `window.state`, but `state` is a `let` inside app.js, so all 10 screenshots were the Results screen. Its overflow check was also blind (`overflow-x: clip` keeps `scrollWidth` equal to the viewport). It now clicks the real tab buttons, covers all 6 tabs, asserts the tab became active, and flags any element wider than 360 px outside a scroll container. Run against v158 it reports the Work and Evidence overflow; on v159 it passes. `CHROME_PATH` lets it run locally.

### Tests & Release
- `scripts/test_v161a_honest_counts_and_real_phone_fixes.py` (15 tests; 14 fail on v158) in `scripts/run_all_checks.py`.
- Shipped in v161 (`sw.js` → `mzansi-pathways-v161`).

### Still for a person to do
- Run `bash scripts/fetch_vendor.sh` once (Termux or a GitHub Action), commit `vendor/`, so photo scanning and Word CV import work.
- New learner-facing strings are English only; add them to the 10 draft language packs during the native-speaker review.

## Part B (was v160 on the v158 line): journey & plain language

### New: "My next steps" (`js/modules/journey.js`)
A short path at the top of Results that changes as the learner moves forward:
1. **One clear next step**, with a plain reason ("One wrong number can hide a course you qualify for") and one big button that opens the exact screen and sub-tab (e.g. My marks, Documents, Costs & dates).
2. **It grows:** 8 steps from typing your own marks to saving a job. Stages move from *Getting started* → *On your way* → *Nearly there* → *Ready to apply*, with a progress bar (no inline styles, CSP-safe).
3. **It adapts:** lower marks or "marks lower than I hoped" adds *Look at colleges, trades and learnerships*; "I want to improve a subject" adds *See what a better mark would open*; a deadline in the next 14 days jumps to the top ("University of Mpumalanga applications: 2 days left"), with the normal next step shown underneath ("After that: …").
4. **It celebrates:** each finished step gets one "Nice one! You finished: …" message and a small pop (only when motion is allowed). Never repeated, and not on the first visit.
5. **Welcome back:** the home screen shows "Welcome back · 3 of 8 steps done" with the next step, so the app picks up where the learner left off.
6. **Honest and private:** steps count only real actions (example marks, example plan picks and the example evidence do not count, and example plan picks never trigger deadline alarms). The only thing stored is which steps were already celebrated, on the device; nothing in Shared PC / Class Mode. The returning-bursar Funza date is skipped for new matrics, and the UMP date only shows to Mpumalanga learners.
7. Replaces the old "Next best step" bar and the "Readiness %" badge (now "3 of 8 steps done").

### Plain language everywhere a learner looks
About 70 headings, buttons and explanations rewritten, for example:
- "Post-School Pathway Assessment … deterministic eligibility across University, TVET, QCTO" → "Your options after school. Check your marks, see which universities, colleges, trades and jobs fit you…"
- "Planning Focus: Standard Intake / Bridging & Support Routes / Rewrite" → "How do you feel about your results? Applying as normal / Marks lower than I hoped / I want to improve a subject", with warm replies ("Lower marks are not the end…").
- "Plan A / Plan B / Plan C Decision Board", "Download Dossier (.txt)", "Family Talk Script" → "My Plan A, B and C", "Download my plan", "Help me talk to my family".
- "Free, Legal Open-Job Sources (Zero Scraping · Still-Open Closing Dates)" → "Where to find real jobs (free and safe)"; "Automatic Open-Job Search & Profile Match Live Feed: +2" → "Jobs that match you · 2 new".
- "Trust Status / Source Check / Scam Check" → "Is it real? / Where it comes from / Scam check".
- "SA Recruitment Scam Indicator Scanner" → "Is this job advert a scam?"; "Is my CV ATS friendly?" → "Will my CV get past online job systems?"
- Backup and privacy text in Settings explained without "PBKDF2 120,000 rounds" or "Zero-Scraping Charter".

### Sturdier screen splitting (`js/screens.js`)
Sub-tabs were assigned by matching heading text, so renaming a heading silently moved (or hid) a section; "My marks" vanished in testing. Rules now know the new headings, and any section can declare its sub-tab with `data-mz-sub`. A browser comparison against v158 confirms every sub-tab holds the same sections.

### Tests & Release
- `scripts/test_v161b_journey_and_plain_language.py` (12 tests: journey logic, adaptation, deadlines, celebrate-once, Shared PC privacy, escaping, accessibility, no-jargon list, screen rules).
- Browser: 12-screen visual smoke, 198-button click-through with 0 errors, WCAG contrast 0 failures in light and dark.
- journey.js and feedback.js are precached for offline use.

### Still for a person to do
- The new wording is English. Add it to the 10 draft language packs during native-speaker review.
- Run `bash scripts/fetch_vendor.sh` once so photo scanning and Word CV import work.
