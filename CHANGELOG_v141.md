# Changelog — Mzansi Pathways v141 (Share Card, Self-Hosted Inter Font & Data Freshness Dashboard)

Built on the complete `v139` + `v140` foundation following `IMPROVEMENT_RULES.md`, delivering three Roadmap §6 upgrades in one clean release:

## Fixed & Improved
1. **Roadmap #1 — Generated `1200×630` WhatsApp & Social Share Card (`scripts/make_brand_assets.py`, `og-image.png`, `index.html`):**
   - Added `render_og_image()` to `scripts/make_brand_assets.py` generating an opaque RGB `1200×630` `og-image.png` (~88 KB) from the single emblem geometry in the app's navy (`#0e1b3d`/`#16285a`), tri-colour route thread (`#6ea8ff`/`#2fcf8f`/`#f2a516`), and sun-gold (`#ffd24a`).
   - Updated `index.html` (`og:image`, `og:image:width="1200"`, `og:image:height="630"`, `og:image:alt`, `twitter:card="summary_large_image"`, `twitter:image`) and precached `./og-image.png` in `sw.js` `NICE`.
2. **Roadmap #2 — Self-Hosted Subset Inter `.woff2` Fonts Under 60 KB (`fonts/inter-{400,600,700}.woff2`, `css/mzansi_polish.css`, `sw.js`):**
   - Subset Inter Regular (400), SemiBold (600), and Bold (700) to Basic Latin + SA diacritics & UI glyphs (`kern`, `liga`, `tnum`): **38.1 KB total** across all 3 weights (`12.0 + 13.0 + 13.1 KB`, well under the 60 KB budget) with `font-display: swap` and 100% CSP `'self'` compliance (zero external CDNs).
   - Precached all 3 `.woff2` weights in `sw.js` `NICE` so offline phones render consistent typography.
3. **Roadmap #8 — Institution Data Freshness Dashboard (`js/modules/freshness.js`, `css/mzansi_polish.css`, `index.html`, `sw.js`):**
   - Added a small, strict-CSP, Trusted-Types-safe module (`js/modules/freshness.js`, zero `innerHTML` sinks) mounting an expandable **Data Freshness & Last Checked per Institution** card inside Settings.
   - Displays loaded vs unloaded institution counts, 44px filter pills (`With courses` / `Needs check` / `All`), per-institution last-checked dates, and honest icon+text badges (`✓ Verified`, `✓ Auto-checked`, `◔ Indicative`, `○ Not loaded yet` — never colour alone) with full `body.dark-mode` AA contrast.
4. **Intentional Pinned-Test Updates (`scripts/test_v120_ux_polish_and_convergence.py`, `scripts/test_v140_ai_key_preflight.py`):**
   - Updated `test_whatsapp_og_image_is_absolute_https` from `icon-512.png` to `og-image.png` per `IMPROVEMENT_RULES.md` §6.1.
   - Future-proofed `scripts/test_v140_ai_key_preflight.py:71` from exact `'mzansi-pathways-v140'` to regex `mzansi-pathways-v(1[4-9]\d|[2-9]\d\d)` so `scripts/new_version.py` cache bumps (`v141+`) do not trip a stale v140 pin (per `IMPROVEMENT_RULES.md` §1.5).

## Tests & Release
- Expanded `scripts/test_v141_share_card.py` (share card spec, `< 60 KB` WOFF2 font verification, zero-`innerHTML` freshness module & SW precache) and added Test 7 to `tests/test_render_all_tabs.mjs` (all 29 `index.html` scripts boot cleanly + `MZFreshness.summarize()`).
- Bumped `sw.js` -> `mzansi-pathways-v141` via `scripts/new_version.py 141`.
- Verified `python3 scripts/verify_release.py` says `RELEASE READY` and `run_all_checks.py` says `ALL CHECKS PASSED`.
