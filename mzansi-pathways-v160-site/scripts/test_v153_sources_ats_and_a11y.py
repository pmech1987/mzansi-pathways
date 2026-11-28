#!/usr/bin/env python3
"""v153 tests covering:
1. UNISA 2027 official .ac.za PDF URL + Wits (2026-09-30) and SU (2026-07-31) closing dates in data/sources.json
2. Verified Entersekt Greenhouse board added to data/public_ats_boards.json
3. Dark-mode contrast overrides for .bg-sky-100 and .bg-violet-100 in css/mzansi_polish.css
4. WCAG aria-current="page" on active [data-tab] buttons in js/app.js and index.html
5. Explicit label[for="popia-age-chk"] and aria-label on #popia-age-chk in index.html
"""
import json, os, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


class TestV153SourcesAtsAndA11y(unittest.TestCase):
    def test_unisa_pdf_and_wits_su_closing_dates_in_sources_json(self):
        doc = json.loads(read('data/sources.json'))
        by_id = {s['institutionId']: s for s in doc.get('sources', []) if s.get('intakeYear') == 2027}
        self.assertIn('unisa.ac.za', by_id['unisa'].get('url') or '')
        self.assertTrue((by_id['unisa'].get('url') or '').endswith('.pdf'))
        self.assertEqual(by_id['wits'].get('closes'), '2026-09-30')
        self.assertEqual(by_id['su'].get('closes'), '2026-07-31')
        self.assertIsNone(by_id['ufh'].get('url'))
        configured = [s for s in by_id.values() if s.get('url')]
        self.assertGreaterEqual(len(configured), 12)

    def test_entersekt_greenhouse_board_added(self):
        ats = json.loads(read('data/public_ats_boards.json'))
        slugs = {b.get('slug') for b in ats.get('greenhouseBoards', [])}
        self.assertIn('entersekt', slugs)

    def test_dark_mode_sky_and_violet_badges(self):
        css = read('css/mzansi_polish.css')
        self.assertIn('body.dark-mode .bg-sky-100', css)
        self.assertIn('body.dark-mode .bg-violet-100', css)

    def test_nav_tab_aria_current_and_popia_checkbox_label(self):
        app = read('js/app.js')
        self.assertIn("b.setAttribute('aria-current', 'page')", app)
        self.assertIn("b.removeAttribute('aria-current')", app)
        html = read('index.html')
        self.assertIn('data-tab="results" aria-current="page"', html)
        self.assertIn('for="popia-age-chk"', html)
        self.assertIn('id="popia-age-chk" type="checkbox" required aria-label="', html)


if __name__ == '__main__':
    unittest.main()
