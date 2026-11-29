# Changelog — Mzansi Pathways v166 (Jobs You Can Find, Answers You Can See)

From the owner's phone testing: "jobs can't be searched", "adding my highest qualification shows nothing".

1. **Job search was invisible (`js/clean_layout.js`, `js/app.js`):** the automatic "fold long cards" layout folded the card holding the job search box and job filters, so on a phone it simply wasn't there. Cards can now opt out (`data-mz-nofold`), and anything containing the job search is never folded. The "Find jobs" card and the qualification card are always open.
2. **Choosing a qualification did nothing visible:** the filter changed the list on the Jobs sub-tab while you stayed on Qualify. Now the answer appears right under your choice: what you can apply for with Matric / a certificate or NC(V) / a diploma / a degree, how many jobs in the app fit, the first four with links, and "See all N jobs", which opens the Jobs list already filtered.
3. **"Fits what I completed" hid general jobs:** someone with a diploma can also apply for jobs that need no qualification. The filter and its count now include them (card count and list count now agree).

Test: `scripts/test_v166_jobs_visible_and_qualify_answers.py`.
