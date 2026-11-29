#!/usr/bin/env python3
"""v152 tests covering:
1. SMU confirmed 2027 undergraduate closing date (2026-07-31) in data/sources.json
2. Dark-mode contrast override for .bg-indigo-100 in css/mzansi_polish.css
3. WCAG aria-pressed state on all 4 Work tab filter toggle buttons in js/app.js
4. Configured 2027 PDF source count surfaced in js/modules/freshness.js
"""
import json, os, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


class TestV152DarkBadgesAndWorkA11y(unittest.TestCase):
    def test_smu_closing_date_recorded_in_sources_json(self):
        doc = json.loads(read('data/sources.json'))
        by_id = {s['institutionId']: s for s in doc.get('sources', []) if s.get('intakeYear') == 2027}
        self.assertEqual(by_id['smu'].get('closes'), '2026-07-31')

    def test_dark_mode_indigo_badge_and_work_toggle_aria_pressed(self):
        css = read('css/mzansi_polish.css')
        self.assertIn('body.dark-mode .bg-indigo-100', css)
        app = read('js/app.js')
        for btn_id in ('it-entry-jobs-btn', 'closing-soon-jobs-btn', 'saved-jobs-only-btn', 'auto-job-match-btn'):
            self.assertIn(f'id="{btn_id}" aria-pressed="', app, f'Missing aria-pressed on #{btn_id}')

    def test_freshness_dashboard_reads_sources_json_count(self):
        fr = read('js/modules/freshness.js')
        self.assertIn('./data/sources.json', fr)
        self.assertIn('official 2027 PDFs configured', fr)


if __name__ == '__main__':
    unittest.main()
