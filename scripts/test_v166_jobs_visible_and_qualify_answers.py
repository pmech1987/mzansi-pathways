#!/usr/bin/env python3
"""v166: job search and job list are never hidden in a fold; choosing a qualification answers on the spot
(what you can apply for + matching jobs + 'See all'), and 'Fits what I completed' includes general jobs."""
import os, unittest
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
read = lambda r: open(os.path.join(ROOT, r), encoding='utf-8').read()


class V166(unittest.TestCase):
    def test_job_search_never_folded(self):
        cl = read('js/clean_layout.js')
        self.assertIn("c.closest('[data-mz-nofold]')", cl)
        self.assertIn('#auto-job-search-input', cl)
        app = read('js/app.js')
        self.assertIn('data-mz-sub="Jobs" data-mz-nofold id="job-search-everywhere"', app)
        self.assertIn('id="work-qual-card" data-mz-nofold', app)

    def test_qualification_answers_on_the_spot(self):
        app = read('js/app.js')
        for frag in ('function qualAnswerHtml(', 'you can apply for:', 'id="wq-see-all"', "window.MZScreens.go('work', 'Jobs')"):
            self.assertIn(frag, app)
        for lvl in ('matric:', 'cert:', 'diploma:', 'degree:'):
            self.assertIn(lvl, app[app.index('const QUAL_CAN'):app.index('function qualAnswerHtml')])

    def test_fits_me_includes_general_jobs(self):
        app = read('js/app.js')
        self.assertIn("items.filter(w => MZWORK.jobQual(w).rank === 0 || MZWORK.fits(state.qualLevel, w) !== false)", app)
        self.assertNotIn("MZWORK.jobQual(w).rank >= 1 && MZWORK.fits(state.qualLevel, w) !== false", app)


if __name__ == '__main__':
    unittest.main()
