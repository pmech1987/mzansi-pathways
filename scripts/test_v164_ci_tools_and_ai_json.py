#!/usr/bin/env python3
"""v164: every workflow that runs the full check installs the PDF/OCR tools (Data refresh failed without them),
and the AI reader accepts fenced / slightly messy JSON instead of postponing the page."""
import glob, os, subprocess, sys, unittest
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))


class V164(unittest.TestCase):
    def test_workflows_running_checks_install_tools(self):
        for p in glob.glob(os.path.join(ROOT, '.github', 'workflows', '*.yml')):
            t = open(p, encoding='utf-8').read()
            if 'scripts/run_all_checks.py' in t:
                self.assertIn('poppler-utils', t, os.path.basename(p))
                self.assertIn('pip install -r requirements.txt', t, os.path.basename(p))

    def test_audit_has_the_rule(self):
        self.assertIn('without installing poppler-utils and requirements.txt', open(os.path.join(ROOT, 'scripts', 'health_audit.py'), encoding='utf-8').read())

    def test_ai_json_parser(self):
        import pipeline_extract as X
        self.assertEqual(X.parse_llm_json('```json\n{"programmes":[{"name":"BSc","minAps":30,},]}\n```'), {'programmes': [{'name': 'BSc', 'minAps': 30}]})
        self.assertEqual(X.parse_llm_json('Sure! {"programmes": []} Hope that helps.'), {'programmes': []})
        self.assertEqual(X.parse_llm_json('{“programmes”: []}'), {'programmes': []})
        with self.assertRaises(ValueError):
            X.parse_llm_json('I could not find any programmes.')


if __name__ == '__main__':
    unittest.main()
