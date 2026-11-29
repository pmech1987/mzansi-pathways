#!/usr/bin/env python3
"""v147 tests covering:
1. Official confirmed 2027 prospectus URLs in data/sources.json (UP & UCT, official .ac.za hosts only)
2. Upgraded SA public ATS boards in data/public_ats_boards.json (takealotcom, takealotgroup, alxafrica, impact + expanded SA cities)
3. Three app UX/a11y fixes:
   - #auto-job-search-input has aria-label in js/app.js
   - Study empty state includes actionable 1-tap Clear filters button in js/catalogue.js
   - js/modules/freshness.js distinguishes pending_review official prospectus rows from indicative rows
"""
import json, os, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


class TestV147RoundImprovements(unittest.TestCase):
    def test_sources_json_has_confirmed_official_2027_urls(self):
        doc = json.loads(read('data/sources.json'))
        by_id = {s['institutionId']: s for s in doc.get('sources', []) if s.get('intakeYear') == 2027}
        self.assertIn('up.ac.za/', str(by_id['up'].get('url') or ''))
        self.assertIn('uct.ac.za/', str(by_id['uct'].get('url') or ''))
        self.assertEqual(by_id['uct'].get('closes'), '2026-07-31')
        # Ensure every non-null URL in sources.json is HTTPS
        for s in doc.get('sources', []):
            if s.get('url'):
                self.assertTrue(s['url'].startswith('https://'), f"Non-HTTPS source URL: {s['url']}")

    def test_public_ats_boards_has_verified_sa_slugs_and_cities(self):
        doc = json.loads(read('data/public_ats_boards.json'))
        slugs = {b['slug'] for b in doc.get('greenhouseBoards', [])}
        self.assertNotIn('takealot', slugs, 'Stale takealot slug should be replaced by takealotcom')
        for expected in ('takealotcom', 'takealotgroup', 'alxafrica', 'impact', 'luno', 'yoco'):
            self.assertIn(expected, slugs)
        kws = set(doc.get('saLocationKeywords', []))
        for city in ('sandton', 'centurion', 'midrand', 'stellenbosch', 'east london'):
            self.assertIn(city, kws)

    def test_three_real_app_fixes(self):
        app = read('js/app.js')
        self.assertIn('id="auto-job-search-input" type="text" aria-label="Search open jobs"', app)
        cat = read('js/catalogue.js')
        self.assertIn('data-empty-reset-study="1"', cat)
        self.assertIn("querySelectorAll('[data-empty-reset-study]')", cat)
        fr = read('js/modules/freshness.js')
        self.assertIn("p.status === 'pending_review'", fr)
        self.assertIn('Official (pending review:', fr)


if __name__ == '__main__':
    unittest.main()
