# Changelog — Mzansi Pathways v162 (Careers, Jobs, Settings and Scanning Actually Work)

Fixes from real-phone screenshots (28 Nov 2026). Builds on v161 (in this zip).

1. **Tapping a career did nothing (`js/app.js`):** the details opened on the hidden "Career path" sub-tab. A tap now opens the career straight away.
2. **"Find jobs" searched the wrong word (`js/catalogue.js`):** "Professional / Enrolled Nurse" searched "Professional". Now "Nurse", "Network Engineer", "Teacher" etc.
3. **Finding jobs (`js/app.js`):** new "Find jobs" card at the top of Jobs. One tap opens real, current results on PNet, Careers24, Indeed SA, LinkedIn, Google Jobs, SA Youth and the government jobs page, with the career or your own words filled in. Works from Career → "Find open jobs".
4. **Automatic jobs (`scripts/fetch_jobs.py`, `data-refresh.yml`):** added the official Adzuna job-search API for South Africa (16 searches: learnerships, internships, entry level, general worker, admin clerk, nurse, electrician…), up to 600 roles a night. Needs free `ADZUNA_APP_ID` + `ADZUNA_APP_KEY` secrets. Fee scams and foreign jobs are still dropped; the key is never logged.
5. **Settings was a long, confusing pile (`js/modules/settings_layout.js`):** grouped into "Back up or move to a new phone", "Easier reading", "Reminders and app" and "Privacy", plain names (no "(v97)"), Done fixed at the bottom, scrollable on small phones, readable in dark mode.
6. **Scan stuck "reading" (`js/ocr.js`):** script loading now times out after 15 s and checks the reading engine really loaded (some hosts answer a missing file with a web page), so the learner gets a clear message in seconds instead of waiting forever. Plain-language notice. Photo reading itself needs `bash scripts/fetch_vendor.sh` once.

7. **Legal check (`js/app.js`):** every Adzuna listing carries the "Jobs by Adzuna" label its API terms require (at least 116 x 23 px, linked to adzuna.co.za). Jobs from public feeds are no longer called "Verified Employer"; they now say "From a public job feed (not checked by a person)".
8. **"How complete is this app?" (`scripts/build_coverage.py`, `js/modules/coverage.js`, `data/coverage.json`):** on Study > Places, learners see what is covered (26 of 26 universities/UoTs with courses, 2027 prospectus found for 12, national TVET list for all 50 colleges) and, in plain words, why each gap exists (no 2027 PDF yet, broken security certificate, blocks downloads, dead link). Rebuilt after every pipeline run from `pipeline.log`.
9. **More jargon removed:** ".json"/".mzenc.json" buttons, "Runtime: v99", "Report 191", "SDP", "ATS Feeds (Greenhouse)" now read as plain words.
10. **Accessibility research pass:** 15 form fields (CV name/phone/email, evidence, interview practice, town, scam checker, registration checks) had only placeholder text, which disappears while typing and is not reliably read by screen readers; all now have proper labels. Header "Home" tap area raised to 44 px.
11. **NSFAS facts updated (`js/modules/funding.js`):** checked against NSFAS's 2027 cycle: bursary at R350 000 or less (SASSA recipients automatically), R600 000 for students with disabilities, the new NSFAS loan for R350 001 to R600 000, and the 2027 window (18 Sep to 31 Oct 2026, now closed). The old "Missing Middle" wording is gone.
12. **Matric results date:** no official date yet for the Class of 2026, so the calendar now says "expected mid-January, DBE confirms the exact day" instead of stating a date as fact.

Test: `scripts/test_v162_careers_jobs_settings_scan.py`.
