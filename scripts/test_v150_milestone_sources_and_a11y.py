#!/usr/bin/env python3
"""v150 milestone tests covering:
1. Ten confirmed official 2027 .ac.za prospectus PDF URLs in data/sources.json
   (UP, UCT, UKZN, NWU, TUT, UFS, DUT, UWC, NMU, UNIVEN)
2. Five previously unlabelled inputs/textareas in js/app.js now carry explicit aria-label attributes
3. Work tab job cards display IT Support / Entry-Level roleTrack badges
"""
import json, os, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


class TestV150MilestoneSourcesAndA11y(unittest.TestCase):
    def test_ten_major_institutions_have_confirmed_2027_official_pdf_urls(self):
        doc = json.loads(read('data/sources.json'))
        by_id = {s['institutionId']: s for s in doc.get('sources', []) if s.get('intakeYear') == 2027}
        expected = {
            'up': 'up.ac.za/',
            'uct': 'uct.ac.za/',
            'ukzn': 'ukzn.ac.za/',
            'nwu': 'nwu.ac.za/',
            'tut': 'tut.ac.za/',
            'ufs': 'ufs.ac.za/',
            'dut': 'dut.ac.za/',
            'uwc': 'uwc.ac.za/',
            'nmu': 'mandela.ac.za/',
            'univen': 'univen.ac.za/',
        }
        for iid, host in expected.items():
            url = str(by_id.get(iid, {}).get('url') or '')
            self.assertTrue(url.startswith('https://'), f'{iid} 2027 URL must be HTTPS')
            self.assertIn(host, url, f'{iid} 2027 URL must be on official {host}')
        self.assertEqual(by_id['univen'].get('closes'), '2026-09-30')

    def test_five_inputs_and_textareas_have_aria_labels_and_role_track_badge_exists(self):
        app = read('js/app.js')
        for snippet in (
            'id="scan-raw-text" aria-label="Paste or edit scanned report card lines"',
            'id="whatif-range" aria-label="Simulated Mathematics mark percentage"',
            'id="route-search" aria-label="Search study routes"',
            'id="prosp-input" aria-label="Paste prospectus lines to parse"',
            'id="cv-raw-text" aria-label="Paste your previous CV text"',
            "w.roleTrack === 'it_support'",
        ):
            self.assertIn(snippet, app, f'Missing expected snippet in js/app.js: {snippet}')


if __name__ == '__main__':
    unittest.main()
