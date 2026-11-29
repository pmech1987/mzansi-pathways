#!/usr/bin/env python3
"""v143 tests for:
1. Roadmap #4 real-browser 360px visual check workflow (.github/workflows/visual-check.yml + scripts/visual_smoke.mjs)
2. Offline Grade 9/10/11 Subject-Choice Impact Guard (js/modules/subject_guard.js)
"""
import os, subprocess, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import health_audit as HA


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


class TestV143SubjectGuardAndVisualCI(unittest.TestCase):
    def test_visual_check_workflow_passes_hygiene_and_smoke_script_syntax(self):
        wf = read('.github/workflows/visual-check.yml')
        self.assertEqual(HA.workflow_problems('visual-check.yml', wf), [], 'visual-check.yml must pass all workflow hygiene checks')
        self.assertIn('scripts/visual_smoke.mjs', wf)
        self.assertIn('mobile-360px-screenshots', wf)
        r = subprocess.run(['node', '--check', os.path.join(ROOT, 'scripts', 'visual_smoke.mjs')], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, f'visual_smoke.mjs syntax error: {r.stderr}')

    def test_subject_guard_module_is_trusted_dom_and_precached(self):
        js = read('js/modules/subject_guard.js')
        self.assertNotIn('innerHTML', js, 'subject_guard.js must use pure DOM creation')
        self.assertIn('MZSubjectGuard', js)
        html = read('index.html')
        self.assertIn('<script src="./js/modules/subject_guard.js" defer></script>', html)
        sw = read('sw.js')
        self.assertIn("'./js/modules/subject_guard.js'", sw)


if __name__ == '__main__':
    unittest.main()
