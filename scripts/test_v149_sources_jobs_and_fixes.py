#!/usr/bin/env python3
"""v149 tests covering:
1. Eight confirmed official 2027 .ac.za prospectus PDF URLs in data/sources.json (UP, UCT, UKZN, NWU, TUT, UFS, DUT, UWC)
2. scripts/fetch_jobs.py rejects non-SA Remote/Hybrid roles ("Remote - USA", "Hybrid - London") and prioritizes IT-support/entry-level SA roles
3. App fixes: #study-search aria-label in js/catalogue.js and TVET national fallback in js/modules/freshness.js
"""
import json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import fetch_jobs as FJ


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


class TestV149SourcesJobsAndFixes(unittest.TestCase):
    def test_eight_major_institutions_have_confirmed_2027_official_pdf_urls(self):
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
        }
        for iid, host in expected.items():
            url = str(by_id.get(iid, {}).get('url') or '')
            self.assertTrue(url.startswith('https://'), f'{iid} URL must be HTTPS')
            self.assertIn(host, url, f'{iid} URL must be on official {host}')
        self.assertEqual(by_id['ufs'].get('closes'), '2026-09-30')
        self.assertEqual(by_id['uwc'].get('closes'), '2026-09-30')

    def test_fetch_jobs_rejects_foreign_remote_and_tags_it_support_and_entry_level(self):
        board = {'slug': 'impact', 'employer': 'impact.com (South Africa)', 'defaultProvince': 'Western Cape'}
        kws = ['south africa', 'cape town', 'johannesburg', 'remote', 'hybrid']
        us_remote = FJ.to_row({'title': 'IT Support Engineer', 'location': 'Remote - United States', 'url': 'https://job-boards.greenhouse.io/impact/jobs/1'}, board, 'greenhouse', kws)
        uk_hybrid = FJ.to_row({'title': 'Junior Analyst', 'location': 'Hybrid - London, UK', 'url': 'https://job-boards.greenhouse.io/impact/jobs/2'}, board, 'greenhouse', kws)
        self.assertIsNone(us_remote, 'Remote - United States must be rejected')
        self.assertIsNone(uk_hybrid, 'Hybrid - London, UK must be rejected')

        sa_it = FJ.to_row({'title': 'IT Support Technician', 'location': 'Cape Town, South Africa', 'url': 'https://job-boards.greenhouse.io/impact/jobs/3'}, board, 'greenhouse', kws)
        sa_jr = FJ.to_row({'title': 'Junior Operations Associate', 'location': 'Remote - South Africa', 'url': 'https://job-boards.greenhouse.io/impact/jobs/4'}, board, 'greenhouse', kws)
        self.assertIsNotNone(sa_it)
        self.assertEqual(sa_it['roleTrack'], 'it_support')
        self.assertIsNotNone(sa_jr)
        self.assertEqual(sa_jr['roleTrack'], 'entry_level')

    def test_study_search_aria_label_and_freshness_tvet_recognition(self):
        cat = read('js/catalogue.js')
        self.assertIn('id="study-search" type="search" aria-label="Search courses, faculties, or institutions"', cat)
        fr = read('js/modules/freshness.js')
        self.assertIn('National TVET', fr)


if __name__ == '__main__':
    unittest.main()
