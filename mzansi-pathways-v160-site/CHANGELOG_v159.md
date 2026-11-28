# Changelog — Mzansi Pathways v159 (Honest Numbers, Real-Phone Fixes & a Visual Check That Works)

Found by running the site in a real 360 px Chromium with the production CSP, clicking every tab and button in light and dark mode, and an automated WCAG contrast pass. All 64 earlier gates were green; none of these were caught by them.

## Fixed: wrong or misleading information
1. **"0 Matching Routes Ready" on Results (`js/app.js`):** the chip counted only the built-in demo routes, which are all unverified, so it read 0 for every learner. It now uses the real course catalogue ("44 courses you likely qualify for", "10 close") with the same per-course count as the Study screen, and the chips open Study already filtered.
2. **"You already meet minimum subject rules" (`js/app.js`, `js/modules/results.js`):** shown to everyone for the same reason. New `findCatalogueBottleneck()` measures which single subject, raised by 10%, opens the most real courses ("Your biggest lever is Mathematics: 48% → 58% would open about 10 more courses").
3. **Example marks looked like the learner's own (`js/app.js`):** a first visit showed "Confirmed NSC Summary · APS 27 · Bachelor's Pass" from built-in demo marks. Now a clear "These are example marks, not yours" note with **Clear example marks and type mine** (focuses the first mark box) and **Scan or paste my results**. The summary label only says "Confirmed" after the learner confirms.
4. **Readiness 75% with nothing done (`js/app.js`):** it counted empty subject rows, demo plan picks and the demo evidence entry. It now counts only real progress.
5. **Every deadline said "Verify Intake" (`js/modules/funding.js`):** the badge searched for month names ("nov") but deadlines are stored as `2026-11-30`. It now uses the date: Closed / Closes today / Closes in N days / Open.
6. **Study count tiles changed with the filter (`js/catalogue.js`):** after tapping "Likely", "Close" read 0 and "Show everything" shrank. The tiles now always describe the whole search.
7. **Private company tagged "Government post" (`js/modules/work.js`):** a gov.za link outranked "(Pty) Ltd". A registered company name now wins.
8. **`getCounts().planSize` was always 0 (`js/modules/selectors.js`):** it read `state.plan`; the app stores `state.plans`. Both are accepted.

## Fixed: broken features
9. **PDF CV import never worked (`js/ocr.js`):** `import('./vendor/...')` inside `js/ocr.js` resolves to `/js/vendor/...` (404). All vendor paths now resolve from the page. pdf.js 6.2.108 (legacy build for older phones, Apache-2.0) is bundled in `vendor/pdfjs/` and loads only when a PDF is chosen. Tested end-to-end under the real CSP.
10. **Missing `scripts/fetch_vendor.sh`:** referenced since v57 but never shipped. Added (pinned versions, https only, atomic writes) to install Tesseract (photo reading) and mammoth (Word files), which could not be bundled from this environment.
11. **CDN retry that the CSP always blocks (`js/ocr.js`):** removed; the learner gets a clear message instead. The fallback text no longer says "on the right" (wrong on phones).

## Fixed: phone layout and accessibility
12. **Sideways overflow at 360 px** on Work (job JSON buttons, +30 px) and Evidence & CV (import buttons, +61 px): button groups can wrap now.
13. **Plan A/B/C board squeezed into a sideways-scrolling table:** the v125 stacked-cards class was on the comparison table instead. The board now stacks into cards; the comparison table cells carry programme labels.
14. **10 file pickers unreachable by keyboard / switch access:** they were `display:none` inside labels. Now visually hidden but focusable, with a visible focus ring; the label buttons get 44 px tap height.
15. **Contrast (WCAG AA), 5 failures → 0:** "Check my marks first" was 1.16:1 in dark mode; also dark-mode amber-700 / emerald-700 text and the ticked-document line-through in both themes.
16. **Words glued together:** "Assessment:Confirm", "Options:You", "4196for", "ready—Check", "Source:", "Est. Cost:", "Reality Check:".

## CI
17. **Visual smoke never changed tab (`scripts/visual_smoke.mjs`):** it set `window.state`, but `state` is a `let` inside app.js, so all 10 screenshots were the Results screen. Its overflow check was also blind (`overflow-x: clip` keeps `scrollWidth` equal to the viewport). It now clicks the real tab buttons, covers all 6 tabs, asserts the tab became active, and flags any element wider than 360 px outside a scroll container. Run against v158 it reports the Work and Evidence overflow; on v159 it passes. `CHROME_PATH` lets it run locally.

## Tests & Release
- `scripts/test_v159_honest_counts_and_real_phone_fixes.py` (15 tests; 14 fail on v158) in `scripts/run_all_checks.py`.
- `sw.js` → `mzansi-pathways-v159`; `python3 scripts/verify_release.py` says RELEASE READY.

## Still for a person to do
- Run `bash scripts/fetch_vendor.sh` once (Termux or a GitHub Action), commit `vendor/`, so photo scanning and Word CV import work.
- New learner-facing strings are English only; add them to the 10 draft language packs during the native-speaker review.
