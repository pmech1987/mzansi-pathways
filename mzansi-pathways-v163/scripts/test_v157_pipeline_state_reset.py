#!/usr/bin/env python3
"""v157 regression test: proves test_pipeline.py runs cleanly even when data/pipeline_state.json
and data/programmes/2027.json are populated with live pending_review rows."""
import os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import test_pipeline as TP


class TestV157PipelineStateReset(unittest.TestCase):
    def test_base_setup_removes_pipeline_state_cleanly(self):
        src = open(os.path.join(ROOT, 'scripts/test_pipeline.py'), encoding='utf-8').read()
        self.assertIn("os.remove(C.path('pipeline_state.json'))", src)
        self.assertNotIn("{'schemaVersion': 1, 'rows': {}}", src)

    def test_pipeline_runs_with_clean_temp_state(self):
        t = TP.PipelineTests('test_first_run_is_pending_second_run_is_auto_verified_with_ai_reader')
        t.setUp()
        try:
            self.assertFalse(os.path.exists(TP.C.path('pipeline_state.json')))
            t.test_first_run_is_pending_second_run_is_auto_verified_with_ai_reader()
        finally:
            t.tearDown()


if __name__ == '__main__':
    unittest.main()
