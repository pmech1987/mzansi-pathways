#!/usr/bin/env python3
"""v151 tests covering:
1. Eleven confirmed official 2027 .ac.za prospectus PDF URLs in data/sources.json (+ UMP 2026-11-30 closing date)
2. 1-tap IT & Entry-Level Only filter button (#it-entry-jobs-btn) in js/app.js
3. #qual-level select aria-label in js/app.js and confirmed UMP 2027 deadline in js/calendar.js
"""
import json, os, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


class TestV151VutUmpAndItFilter(unittest.TestCase):
    def test_eleven_major_institutions_have_confirmed_2027_official_pdf_urls(self):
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
            'vut': 'vut.ac.za/',
        }
        for iid, host in expected.items():
            url = str(by_id.get(iid, {}).get('url') or '')
            self.assertTrue(url.startswith('https://'), f'{iid} 2027 URL must be HTTPS')
            self.assertIn(host, url, f'{iid} 2027 URL must be on official {host}')
        self.assertEqual(by_id['ump'].get('closes'), '2026-11-30')

    def test_it_entry_jobs_filter_qual_level_a11y_and_ump_calendar_deadline(self):
        app = read('js/app.js')
        self.assertIn('id="it-entry-jobs-btn"', app)
        self.assertIn('state.itEntryJobsOnly', app)
        self.assertIn('id="qual-level" aria-label="Highest qualification"', app)
        cal = read('js/calendar.js')
        self.assertIn('ump-ug-2027', cal)
        self.assertIn('2026-11-30', cal)


if __name__ == '__main__':
    unittest.main()
