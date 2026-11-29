#!/usr/bin/env python3
"""v162: career taps open the career, 'Find jobs' searches real SA job sites, Adzuna job source, tidy Settings, scan never hangs."""
import json, os, subprocess, sys, unittest
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
read = lambda r: open(os.path.join(ROOT, r), encoding='utf-8').read()


class V162(unittest.TestCase):
    def test_career_tap_opens_career_path(self):
        self.assertIn("window.MZScreens.go('careers', 'Career path')", read('js/app.js'))

    def test_job_query_is_the_real_job(self):
        out = subprocess.run(['node', '-e', "global.window=global;require('./js/catalogue_data.js');require('./js/catalogue.js');const f=MZCAT.jobQueryFor;console.log([f({title:'Professional / Enrolled Nurse'}),f({title:'Network Engineer / IT Technician'}),f({title:'Intermediate / Senior Phase Teacher'})].join('|'))"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(out.stdout.strip(), 'Nurse|Network Engineer|Teacher', out.stderr)

    def test_find_jobs_card_links_real_sites(self):
        app = read('js/app.js')
        for frag in ('id="job-search-everywhere"', 'https://www.pnet.co.za/jobs/', 'https://www.careers24.com/jobs/kw-', 'https://za.indeed.com/jobs?q=', 'job-everywhere-form'):
            self.assertIn(frag, app)

    def test_adzuna_source_parses_filters_and_hides_key(self):
        import fetch_jobs as F
        seen = []
        def getter(url):
            seen.append(url)
            return {'results': [{'title': 'Electrical learnership', 'location': {'display_name': 'Ekurhuleni, Gauteng'}, 'redirect_url': 'https://www.adzuna.co.za/details/1', 'company': {'display_name': 'Acme'}},
                                {'title': 'Clerk - registration fee R300', 'location': {'display_name': 'Durban'}, 'redirect_url': 'https://www.adzuna.co.za/details/2', 'company': {'display_name': 'X'}}]}
        rows = F.fetch_adzuna(['learnership'], 'ID', 'KEY', getter=getter)
        self.assertIn('/jobs/za/search/1?', seen[0])
        kw = ['south africa', 'gauteng', 'durban']
        out = [F.to_row(x, {'employer': x['employer'], 'defaultProvince': ''}, 'adzuna', kw) for x in rows]
        self.assertEqual(out[0]['province'], 'Gauteng')
        self.assertIsNone(out[1], 'fee scam must be dropped')
        self.assertIsNone(F.fetch_adzuna(app_id='', app_key=''))
        self.assertIn('ADZUNA_APP_KEY: ${{ secrets.ADZUNA_APP_KEY }}', read('.github/workflows/data-refresh.yml'))
        self.assertNotIn("C.log('WARN adzuna \"%s\" failed (%s)' % (q, e))", read('scripts/fetch_jobs.py'))

    def test_adzuna_attribution_and_honest_feed_label(self):
        app = read('js/app.js')
        self.assertIn('class="mz-adzuna"', app)
        self.assertIn("sourceType: String(j.sourceType || '')", app)
        self.assertNotIn("'Verified Employer / Public Feed'", app)
        self.assertIn('min-width:116px;min-height:24px', read('css/mzansi_polish.css'))

    def test_settings_grouped_and_done_last(self):
        sl = read('js/modules/settings_layout.js')
        for t in ('Back up or move to a new phone', 'Easier reading', 'Reminders and app', 'Privacy', 'mz-set-foot'):
            self.assertIn(t, sl)
        idx = read('index.html')
        self.assertGreater(idx.index('settings_layout.js'), idx.index('js/backup.js'))
        self.assertIn("'./js/modules/settings_layout.js'", read('sw.js'))

    def test_coverage_list_explains_gaps_in_plain_words(self):
        import build_coverage as B, tempfile
        log = tempfile.NamedTemporaryFile('w', suffix='.log', delete=False)
        log.write('  skipped: wits 2027: no prospectus PDF found on https://www.wits.ac.za/\n  skipped: univen 2027: could not fetch (CERTIFICATE_VERIFY_FAILED)\n  skipped: vut 2027: could not fetch (not a PDF)\n'); log.close()
        out = B.build(log.name)
        by = {r['id']: r for r in out['institutions']}
        self.assertIn('2027 prospectus', by['wits']['why'])
        self.assertIn('security certificate', by['univen']['why'])
        self.assertIn('blocks automatic downloads', by['vut']['why'])
        self.assertEqual(out['summary']['total'], len(out['institutions']))
        self.assertIn('build_coverage.py pipeline.log', read('.github/workflows/prospectus-pipeline.yml'))
        cov = read('js/modules/coverage.js')
        self.assertIn('How complete is this app?', cov)
        self.assertIn("box.setAttribute('data-mzp', 'Institutions')", cov)
        self.assertIn("'./js/modules/coverage.js'", read('sw.js'))

    def test_no_file_jargon_for_learners(self):
        blob = read('js/app.js') + read('index.html') + read('js/backup.js') + read('js/catalogue.js')
        for j in ('Import Custom Prospectus Rules (.json)', 'Encrypt & Download (.mzenc.json)', "'Runtime: v99", 'Public ATS Feeds (Greenhouse)', 'QCTO Accredited SDP Search', 'Report 191 Engineering'):
            self.assertTrue(j not in blob, j)

    def test_every_form_field_has_a_label(self):
        app = read('js/app.js')
        for i in ('cv-email', 'cv-name', 'cv-phone', 'cv-target-role', 'ev-skill', 'ev-tools', 'ev-story', 'star-draft', 'local-town-input', 'muni-name', 'muni-url', 'flyer-raw-text', 'cipc-check-input', 'dhet-reg-check-input', 'scam-in'):
            import re
            m = re.search(r'<(?:input|textarea)\b[^>]*\bid="%s"[^>]*>' % i, app)
            self.assertTrue(m and 'aria-label=' in m.group(0), i)

    def test_nsfas_2027_rules_and_window(self):
        out = subprocess.run(['node', '-e', "global.window=global;require('./js/modules/funding.js');const f=MZFunding.getNsfasPreCheck;const n=new Date('2026-11-28');const o=new Date('2026-10-01');console.log(JSON.stringify([f(300000,n).band,f(450000,n).detail.includes('NSFAS student loan'),f(450000,n).detail.includes('disability'),f(300000,n).detail.includes('closed on 31 October 2026'),f(300000,o).detail.includes('open until 31 October 2026'),f(700000,n).band]))"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(json.loads(out.stdout), ['NSFAS bursary range (R350 000 or less a year)', True, True, True, True, 'Above NSFAS limits (more than R600 000 a year)'], out.stderr)

    def test_scan_cannot_hang(self):
        ocr = read('js/ocr.js')
        self.assertIn('timed out', ocr)
        self.assertIn("typeof root.Tesseract.createWorker !== 'function'", ocr)
        self.assertNotIn('./vendor/tesseract/) is not bundled on this server', read('js/app.js'))


if __name__ == '__main__':
    unittest.main()
