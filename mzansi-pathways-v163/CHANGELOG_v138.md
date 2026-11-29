# Changelog — Mzansi Pathways v138 (Resilient Android Clipboard & RFC 5545 Calendar DTEND)

## Fixed & Improved
1. **Resilient Mobile Clipboard Across All 8 Copy Actions (`js/app.js`):**
   - **Root Cause:** Three `navigator.clipboard.writeText(...)` calls (ATS CV, scam checklist, job apply link) lacked `.catch()` handlers (causing silent unhandled Promise rejections on Android Chrome / WebViews when clipboard permission is blocked), while five WhatsApp/plan copy buttons relied solely on deprecated `document.execCommand('copy')`.
   - **Fix:** Added unified `copyTextSafe(text, okMsg, failMsg)` that tries `navigator.clipboard.writeText()` first, falls back cleanly on rejection to `textarea` + `execCommand('copy')`, and always shows clear learner feedback.
2. **RFC 5545 All-Day `DTEND` in Offline `.ics` Calendar Reminders (`js/calendar.js`):**
   - Added UTC next-day `DTEND;VALUE=DATE:<YYYYMMDD + 1 day>` right after `DTSTART;VALUE=DATE:` (properly rolling across month/year boundaries like `20261130` → `20261201`) for reliable imports into Google Calendar, Samsung Calendar, and Apple Calendar.
3. **Permanent Regression Test (`tests/test_render_all_tabs.mjs`):**
   - Added Test 5 asserting RFC 5545 `DTEND` month rollover and `copyTextSafe` fallback when `navigator.clipboard.writeText` rejects.
4. **Service Worker & SRI Refresh:**
   - Bumped `sw.js` cache to `mzansi-pathways-v138` and regenerated SRI hashes via `scripts/verify_release.py`.
