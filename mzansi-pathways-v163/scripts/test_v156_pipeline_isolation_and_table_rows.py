#!/usr/bin/env python3
"""v156 tests covering live Prospectus Pipeline run #3 fixes:
1. scripts/test_pipeline.py isolates synthetic tests from live data/programmes/2027.json rows and GEMINI_API_KEY*
2. requirements.txt includes fonttools for CFF Type1 SA prospectus PDFs
3. rules_extract() parses inline SA prospectus table rows where programme name and APS share one line
"""
import os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import pipeline_extract as X


class TestV156PipelineIsolationAndTableRows(unittest.TestCase):
    def test_test_pipeline_isolates_live_programmes_and_gemini_keys(self):
        tp = open(os.path.join(ROOT, 'scripts/test_pipeline.py'), encoding='utf-8').read()
        self.assertIn("{'schemaVersion': 1, 'intakeYear': yr, 'programmes': []}", tp)
        self.assertIn('GEMINI_API_KEY_4', tp)

    def test_requirements_includes_fonttools(self):
        req = open(os.path.join(ROOT, 'requirements.txt'), encoding='utf-8').read().lower()
        self.assertIn('fonttools', req)

    def test_rules_extract_parses_inline_sa_table_rows(self):
        page = "Faculty of Engineering\nBSc Computer Science   APS 34   Mathematics 60%   English 50%\nDiploma in Information Technology   APS: 24   Mathematical Literacy 50%"
        cands = {c['name']: c for c in X.rules_extract([page])}
        self.assertIn('BSc Computer Science', cands)
        self.assertEqual(cands['BSc Computer Science']['minAps'], 34.0)
        self.assertIn({'anyOf': ['Mathematics'], 'minMark': 60}, cands['BSc Computer Science']['subjects'])
        self.assertIn('Diploma in Information Technology', cands)
        self.assertEqual(cands['Diploma in Information Technology']['minAps'], 24.0)


if __name__ == '__main__':
    unittest.main()
