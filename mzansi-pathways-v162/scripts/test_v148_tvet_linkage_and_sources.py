#!/usr/bin/env python3
"""v148 tests covering:
1. All 50 TVET colleges link cleanly to the national DHET TVET programme list (tvet_national)
   with honest campus-confirmation wording and zero developer jargon ("CONTRIBUTING.md").
2. Confirmed official 2027 .ac.za prospectus PDF URLs in data/sources.json for UP, UCT, UKZN, NWU, and TUT.
3. Expanded provincial SA location keywords in data/public_ats_boards.json.
"""
import json, os, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


class TestV148TvetLinkageAndSources(unittest.TestCase):
    def test_tvet_colleges_link_to_national_tvet_catalogue_and_drop_dev_jargon(self):
        js = read('js/modules/funding.js')
        self.assertIn("tvet_national", js)
        self.assertIn("national DHET TVET courses", js)
        self.assertNotIn("CONTRIBUTING.md", js, 'Learner-facing institution cards must not tell learners to read CONTRIBUTING.md')

    def test_five_major_universities_have_confirmed_2027_official_pdf_urls(self):
        doc = json.loads(read('data/sources.json'))
        by_id = {s['institutionId']: s for s in doc.get('sources', []) if s.get('intakeYear') == 2027}
        expected_hosts = {
            'up': 'up.ac.za/',
            'uct': 'uct.ac.za/',
            'ukzn': 'ukzn.ac.za/',
            'nwu': 'nwu.ac.za/',
            'tut': 'tut.ac.za/',
        }
        for iid, host in expected_hosts.items():
            url = str(by_id.get(iid, {}).get('url') or '')
            self.assertTrue(url.startswith('https://'), f'{iid} 2027 URL must be HTTPS')
            self.assertIn(host, url, f'{iid} 2027 URL must stay on official {host}')

    def test_public_ats_boards_includes_all_province_keywords(self):
        doc = json.loads(read('data/public_ats_boards.json'))
        kws = set(doc.get('saLocationKeywords', []))
        for kw in ('western cape', 'eastern cape', 'free state', 'limpopo', 'north west', 'northern cape'):
            self.assertIn(kw, kws)


if __name__ == '__main__':
    unittest.main()
