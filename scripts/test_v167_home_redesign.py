#!/usr/bin/env python3
"""v167: Home redesign (approved mock-up): direct question, 'Enter my marks', routes list below the tiles,
live tile numbers from the learner's own marks, and no 'Welcome back' for first-time visitors."""
import os, unittest
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
read = lambda r: open(os.path.join(ROOT, r), encoding='utf-8').read()


class V167(unittest.TestCase):
    def test_home_copy_and_order(self):
        idx = read('index.html')
        self.assertIn('Where can your marks take you?', idx)
        self.assertIn('id="mz-check" class="mzh-cta">Enter my marks', idx)
        self.assertLess(idx.index('class="mzh-cards"'), idx.index('class="mzh-ladder"'))

    def test_live_tiles_and_first_visit_wording(self):
        app = read('js/app.js')
        self.assertIn("tile('study', (sm.qualify + sm.open) + ' courses fit you", app)
        self.assertIn("if (!showingExampleMarks() && window.MZCAT)", app)
        self.assertIn("'Start here'", app)


if __name__ == '__main__':
    unittest.main()
