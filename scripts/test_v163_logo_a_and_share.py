#!/usr/bin/env python3
"""v163: logo A ("Sunrise path") everywhere, icons refreshed on phones (cache-busted), share card on the live site."""
import os, re, unittest
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
read = lambda r: open(os.path.join(ROOT, r), encoding='utf-8').read()


class V163(unittest.TestCase):
    def test_emblem_is_sunrise_path(self):
        fav = read('favicon.svg')
        self.assertIn('aria-label="Mzansi Pathways Emblem"', fav)
        self.assertIn('<circle cx="64" cy="40" r="16" fill="#f2a516"/>', fav)
        self.assertIn('fill="#0f8a5f"', fav)
        self.assertIn('stroke="#ffffff"', fav)
        self.assertIn('mask="url(#mpRoad)"', read('logo-mono.svg'))

    def test_icons_are_new_and_readable(self):
        from PIL import Image
        im = Image.open(os.path.join(ROOT, 'icon-512.png')).convert('RGB')
        self.assertEqual(im.getpixel((256, 160)), (242, 165, 22), 'sun-gold sun near the top')
        g = im.getpixel((170, 380))
        self.assertTrue(g[1] > g[0] and g[1] > g[2], 'green hill lower left: %s' % (g,))
        w = im.getpixel((256, 380))
        self.assertTrue(min(w) > 230, 'white road in the middle: %s' % (w,))
        m = Image.open(os.path.join(ROOT, 'icon-maskable-512.png')).convert('RGBA')
        self.assertEqual(m.getpixel((0, 0))[3], 255)

    def test_phones_fetch_the_new_icon(self):
        man = read('manifest.json')
        self.assertGreaterEqual(len(re.findall(r'\?v=\d+', man)), 4)
        self.assertIn('./favicon.svg?v=', read('index.html'))

    def test_share_card_points_at_live_site(self):
        idx = read('index.html')
        self.assertIn('property="og:image" content="https://mzansi-pathways.pages.dev/og-image.png"', idx)
        self.assertNotIn('pmech1987.github.io', idx)


if __name__ == '__main__':
    unittest.main()
