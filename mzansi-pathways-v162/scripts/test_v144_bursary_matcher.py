#!/usr/bin/env python3
"""v144 tests for the offline Funding & Bursary Route Matcher (js/modules/bursary_match.js)."""
import json, os, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


class TestV144BursaryMatcher(unittest.TestCase):
    def test_bursary_match_module_is_trusted_dom_and_precached(self):
        js = read('js/modules/bursary_match.js')
        self.assertNotIn('innerHTML', js, 'bursary_match.js must use pure DOM creation')
        self.assertIn('MZBursaryMatch', js)
        self.assertIn('noopener noreferrer', js)
        html = read('index.html')
        self.assertIn('<script src="./js/modules/bursary_match.js" defer></script>', html)
        sw = read('sw.js')
        self.assertIn("'./js/modules/bursary_match.js'", sw)
        self.assertIn("'./data/bursaries.json'", sw)

    def test_bursaries_json_has_https_official_urls(self):
        doc = json.loads(read('data/bursaries.json'))
        rows = doc.get('bursaries') or []
        self.assertGreaterEqual(len(rows), 5)
        for r in rows:
            self.assertTrue(str(r.get('officialUrl', '')).startswith('https://'), f"Non-HTTPS URL in {r.get('id')}")


if __name__ == '__main__':
    unittest.main()
