#!/usr/bin/env python3
"""v136 tests for South African university prospectus/admissions PDF discovery,
priority crawling, BOM-safe PDF validation, and strict off-site/irrelevant rejection."""
import os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pipeline_sources as S


class TestV136ProspectusDiscovery(unittest.TestCase):
    def test_recognises_sa_university_naming_variants(self):
        # UP, Wits, SU, UCT naming patterns without the word "prospectus"
        self.assertGreater(S.score('https://www.up.ac.za/files/undergraduate-programme-information-2027.pdf', 'Undergraduate Programme Information 2027', 2027), 0)
        self.assertGreater(S.score('https://www.wits.ac.za/files/guide-for-applicants-2027.pdf', 'Guide for Applicants 2027', 2027), 0)
        self.assertGreater(S.score('https://www.sun.ac.za/files/undergraduate-yearbook-2027.pdf', 'Undergraduate Yearbook 2027', 2027), 0)
        self.assertGreater(S.score('https://www.uct.ac.za/files/undergraduate-handbook-2027.pdf', 'Undergraduate Admission Requirements', 2027), 0)
        # Irrelevant PDFs still strictly rejected
        self.assertEqual(S.score('https://www.up.ac.za/files/cafeteria-menu-2027.pdf', 'Menu', 2027), -99)
        self.assertEqual(S.score('https://www.up.ac.za/files/annual-report-2027.pdf', 'Annual Report', 2027), -99)

    def test_priority_crawl_finds_admissions_pdf_before_generic_study_links(self):
        # 30 generic /study/item-N links come BEFORE /admissions-guide on the homepage;
        # priority queue must visit /admissions-guide within max_pages=5.
        junk_links = ''.join(f'<a href="/study/club-{i}">Study Club {i}</a>' for i in range(30))
        pages = {
            'https://www.wits.ac.za/': ('<html>' + junk_links + '<a href="/undergraduate-admissions">Undergraduate Admissions</a></html>').encode(),
            'https://www.wits.ac.za/undergraduate-admissions': b'<html><a href="/media/guide-for-applicants-2027.pdf">2027 Guide for Applicants</a></html>',
        }
        fetch = lambda u, limit=0, timeout=0: (pages[u], 'text/html') if u in pages else (_ for _ in ()).throw(OSError('404'))
        found = S.discover('https://www.wits.ac.za/', 2027, fetch=fetch, max_pages=5)
        self.assertTrue(found, 'Priority crawl should discover admissions PDF within max_pages=5')
        self.assertEqual(found[0][1], 'https://www.wits.ac.za/media/guide-for-applicants-2027.pdf')

    def test_download_handles_utf8_bom_before_pdf_header(self):
        old_cache = S.CACHE
        with tempfile.TemporaryDirectory() as td:
            S.CACHE = td
            try:
                p, _, sz = S.download('https://www.up.ac.za/x.pdf', 'bom_test', fetch=lambda u: (b'\xef\xbb\xbf%PDF-1.4\n%%EOF', 'application/pdf'))
                self.assertTrue(os.path.exists(p))
                with open(p, 'rb') as f:
                    self.assertTrue(f.read(5).startswith(b'%PDF-'))
                self.assertGreater(sz, 0)
            finally:
                S.CACHE = old_cache


if __name__ == '__main__':
    unittest.main()
