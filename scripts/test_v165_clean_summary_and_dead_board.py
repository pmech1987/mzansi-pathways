#!/usr/bin/env python3
"""v165: tests that run the publishing gate on a throwaway repo never write into the real GitHub run summary
(they printed fake 'Published by the gate' blocks, e.g. institutions.json -1044 lines), and the dead Lever board is gone."""
import json, os, subprocess, sys, tempfile, unittest
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


class V165(unittest.TestCase):
    def test_gate_tests_strip_the_summary_variable(self):
        for f in ('test_hardening.py', 'test_v140b_gates_ci_backups.py'):
            self.assertIn('GITHUB_STEP_SUMMARY', open(os.path.join(ROOT, 'scripts', f), encoding='utf-8').read(), f)

    def test_gate_tests_write_nothing_to_summary(self):
        s = tempfile.NamedTemporaryFile(delete=False); s.close()
        env = dict(os.environ, GITHUB_STEP_SUMMARY=s.name)
        for f in ('test_hardening.py', 'test_v140b_gates_ci_backups.py'):
            subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', f)], cwd=ROOT, env=env, capture_output=True, timeout=300)
        self.assertEqual(os.path.getsize(s.name), 0)

    def test_dead_lever_board_removed(self):
        d = json.load(open(os.path.join(ROOT, 'data', 'public_ats_boards.json'), encoding='utf-8'))
        self.assertNotIn('offerzen', [b.get('slug') for b in d.get('leverBoards', [])])


if __name__ == '__main__':
    unittest.main()
