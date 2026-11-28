#!/usr/bin/env python3
"""v141 tests for:
1. 1200x630 OpenGraph / WhatsApp share card (og-image.png) — Roadmap #1
2. Self-hosted subset Inter woff2 fonts under 60 KB total — Roadmap #2
3. Data Freshness Dashboard module (js/modules/freshness.js, zero innerHTML) — Roadmap #8
"""
import os, sys, unittest
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


class TestV141ShareCardFontsFreshness(unittest.TestCase):
    def test_og_image_exists_and_matches_spec(self):
        path = os.path.join(ROOT, 'og-image.png')
        self.assertTrue(os.path.isfile(path), 'og-image.png must exist at repo root')
        sz = os.path.getsize(path)
        self.assertGreater(sz, 5000, 'og-image.png looks suspiciously small/blank')
        self.assertLess(sz, 150000, 'og-image.png should stay lightweight (<150 KB) for 3G/WhatsApp previews')
        with Image.open(path) as im:
            self.assertEqual(im.format, 'PNG')
            self.assertEqual(im.size, (1200, 630), 'OpenGraph share card must be exactly 1200x630')
            self.assertEqual(im.mode, 'RGB', 'og-image.png must be opaque RGB (no alpha transparency)')
            self.assertNotEqual(im.getpixel((100, 4)), im.getpixel((600, 4)))
            self.assertNotEqual(im.getpixel((600, 4)), im.getpixel((1000, 4)))

    def test_index_html_declares_1200x630_og_and_twitter_large_image(self):
        html = read('index.html')
        self.assertIn('property="og:image" content="https://pmech1987.github.io/mzansi-pathways/og-image.png"', html)
        self.assertIn('property="og:image:width" content="1200"', html)
        self.assertIn('property="og:image:height" content="630"', html)
        self.assertIn('property="og:image:alt"', html)
        self.assertIn('name="twitter:card" content="summary_large_image"', html)
        self.assertIn('name="twitter:image" content="https://pmech1987.github.io/mzansi-pathways/og-image.png"', html)

    def test_self_hosted_inter_woff2_under_60kb_and_csp_self(self):
        fonts = ('fonts/inter-400.woff2', 'fonts/inter-600.woff2', 'fonts/inter-700.woff2')
        total = 0
        for rel in fonts:
            fp = os.path.join(ROOT, rel)
            self.assertTrue(os.path.isfile(fp), f'Missing self-hosted font: {rel}')
            with open(fp, 'rb') as f:
                hdr = f.read(4)
            self.assertEqual(hdr, b'wOF2', f'{rel} must be a valid WOFF2 font')
            total += os.path.getsize(fp)
        self.assertLess(total, 60 * 1024, f'Total subset Inter woff2 size ({total} B) must stay under 60 KB')
        css = read('css/mzansi_polish.css')
        for rel in fonts:
            self.assertIn('../' + rel, css)
        self.assertIn("font-display:swap", css.replace(' ', ''))
        sw = read('sw.js')
        for rel in fonts:
            self.assertIn("'./" + rel + "'", sw)

    def test_data_freshness_module_is_trusted_dom_and_precached(self):
        js = read('js/modules/freshness.js')
        self.assertNotIn('innerHTML', js, 'freshness.js must use pure DOM creation, never innerHTML')
        self.assertIn('window.MZFreshness', js.replace('root.MZFreshness', 'window.MZFreshness'))
        html = read('index.html')
        self.assertIn('<script src="./js/modules/freshness.js" defer></script>', html)
        sw = read('sw.js')
        self.assertIn("'./js/modules/freshness.js'", sw)
        self.assertIn("'./og-image.png'", sw)
        gen = read('scripts/make_brand_assets.py')
        self.assertIn('def render_og_image', gen)


if __name__ == '__main__':
    unittest.main()
