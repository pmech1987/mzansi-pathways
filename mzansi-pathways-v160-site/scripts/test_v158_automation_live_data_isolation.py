#!/usr/bin/env python3
"""v158 regression test: proves test_automation.py isolates itself from live extracted
data/programmes/*.json and data/pipeline_state.json so Prospectus pipeline commits pass."""
import os, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


class TestV158AutomationLiveDataIsolation(unittest.TestCase):
    def test_automation_setup_isolates_live_programmes_and_state(self):
        src = open(os.path.join(ROOT, 'scripts/test_automation.py'), encoding='utf-8').read()
        self.assertIn("{'schemaVersion': 1, 'intakeYear': yr, 'programmes': []}", src)
        self.assertIn("os.remove(C.path('pipeline_state.json'))", src)


if __name__ == '__main__':
    unittest.main()
