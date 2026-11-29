# Changelog — Mzansi Pathways v163 (New Logo: "Sunrise Path")

1. **Logo A chosen by the owner (`scripts/make_brand_assets.py`):** a road climbing a green hill toward a sun-gold sun, on navy ("your way forward"; it also reads as a person under the sun). One geometry generates every file: `favicon.svg`, `logo.svg`, `logo-mono.svg` (road cut out so it works on any colour), `icon-192/512.png`, `icon-maskable-512.png` (inside the 80% safe zone), `apple-touch-icon.png` and the 1200x630 `og-image.png`. The road is drawn wider than in the sketch so it stays visible on small icons; sun and hill read even at 16 px.
2. **Phones kept showing the old logo:** `_headers` lets browsers keep icons for 7 days and installed apps keep their icon until the manifest changes. Icon addresses in `index.html`, `404.html`, `creator_studio.html`, `check_prospectus.html` and `manifest.json` now carry `?v=163`, so phones fetch the new logo.
3. **WhatsApp/Facebook previews showed no picture:** `og:image`, `og:url` and `twitter:image` pointed at `pmech1987.github.io`, which does not serve the site. They now point at the live site, `https://mzansi-pathways.pages.dev/`. Two older tests (`test_v120_*`, `test_v141_*`) pinned the old address; they were wrong once the site moved, so they were updated to the live address.

4. **Health audit (`scripts/health_audit.py`):** a version tag on an icon address (`?v=163`) is now understood; the real file must still exist.

Test: `scripts/test_v163_logo_a_and_share.py`.
