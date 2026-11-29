#!/usr/bin/env python3
"""v159 regression tests: honest counts on Results, example-mark labelling, real deadline badges,
private-employer job kind, plans key in getCounts, PDF import path, keyboard-reachable file pickers,
stacked Plan board on phones, and a visual smoke check that really switches tabs."""
import os, re, subprocess, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


def node(script):
    r = subprocess.run(['node', '-e', script], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        raise AssertionError(r.stderr or r.stdout)
    return r.stdout.strip()


class PureModules(unittest.TestCase):
    def test_get_counts_reads_plans(self):
        out = node("const S=require('./js/modules/selectors.js');"
                   "console.log(S.getCounts({plans:{A:'a',B:'b',C:null}}).planSize, S.getCounts({plan:{A:'x',B:null,C:'y'}}).planSize)")
        self.assertEqual(out, '2 2')

    def test_catalogue_bottleneck_finds_best_subject(self):
        out = node("""global.window=global;require('./js/modules/results.js');
const subs=[{name:'Mathematics',mark:48},{name:'English Home Language',mark:64,isHomeLanguage:true},{name:'Life Orientation',mark:80,isLifeOrientation:true}];
const fake=s=>{const m=s.find(x=>x.name==='Mathematics').mark;return {qualify:m>=58?15:5,open:0,close:0,incomplete:0};};
const r=MZResults.findCatalogueBottleneck(subs,fake);
const none=MZResults.findCatalogueBottleneck(subs,()=>({qualify:0,open:0,incomplete:0}));
const inc=MZResults.findCatalogueBottleneck(subs,()=>({incomplete:3}));
console.log(JSON.stringify([r.base,r.best.subject,r.best.to,r.best.unlocked,none.base,none.best,inc]));""")
        self.assertEqual(out, '[5,"Mathematics",58,10,0,null,null]')

    def test_deadline_badge_uses_real_dates(self):
        out = node("""global.window=global;require('./js/modules/funding.js');
const g=MZFunding.getDeadlineBadge, n=new Date(2026,10,28);
console.log(['2026-06-30','2026-11-28','2026-11-29','2026-12-20','2027-01-31','Open / Rolling','TBC'].map(d=>g(d,n).label).join('|'));""")
        self.assertEqual(out, 'Closed (check next intake)|Closes today|Closes in 1 day|Closes in 22 days|Open|Open / Rolling|Check closing date')

    def test_private_company_with_gov_link_is_private(self):
        out = node("""global.window=global;require('./js/modules/work.js');const k=MZWorkMod.jobKindOf;
console.log([k({employer:'Highveld Systems (Pty) Ltd',url:'https://www.gov.za/x'}),k({employer:'Provincial Department',url:'https://www.labour.gov.za'}),k({employer:'Acme Ltd',title:'IT Learnership'})].join(','));""")
        self.assertEqual(out, 'private,gov,learn')


class AppSource(unittest.TestCase):
    def setUp(self):
        self.app = read('js/app.js')

    def test_results_chips_use_real_catalogue(self):
        self.assertNotIn('Matching Routes Ready', self.app)
        self.assertIn('MZCAT.summaryByCourse(getActiveSubjects(), window)', self.app)
        self.assertNotIn('MZCAT.summaryFor(getActiveSubjects(), window)', self.app)
        self.assertIn("state.studyF = { show: q }", self.app)
        self.assertNotIn("'You already meet minimum subject rules for the loaded pathways.'", self.app)

    def test_example_marks_are_labelled_and_clearable(self):
        self.assertIn('function showingExampleMarks()', self.app)
        self.assertIn('These are example marks, not yours.', self.app)
        self.assertIn("id=\"clear-example-marks-btn\"", self.app)
        self.assertIn("'Example marks (not yours)'", self.app)
        self.assertNotIn("'Confirmed NSC Summary'", self.app)

    def test_readiness_counts_only_real_progress(self):
        fn = self.app[self.app.index('function getReadinessRing()'):]
        fn = fn[:fn.index('\n    }\n')]
        self.assertIn('showingExampleMarks()', fn)
        self.assertIn("e.id !== 'ev1'", fn)
        self.assertNotIn('state.subjects.length >= 6', fn)

    def test_no_glued_label_text(self):
        self.assertIsNone(re.search(r':</strong>\$\{', self.app))
        self.assertNotIn('4196</span>for', self.app)

    def test_file_pickers_are_keyboard_reachable(self):
        for rel in ('js/app.js', 'index.html'):
            self.assertIsNone(re.search(r'type="file"[^>]*class="hidden"', read(rel)), rel)
        self.assertIn('.mz-file{', read('css/mzansi_polish.css'))

    def test_button_groups_can_wrap(self):
        self.assertNotIn('flex flex-wrap gap-1.5 shrink-0', self.app)

    def test_plan_board_stacks_on_phones(self):
        self.assertIn('<table class="mz-plan-table w-full text-xs text-left border-collapse">\n              <thead>', self.app)
        self.assertGreaterEqual(self.app.count('data-label="${escapeHtml(p.name)}"'), 5)


class Catalogue(unittest.TestCase):
    def test_study_tiles_ignore_show_filter(self):
        cat = read('js/catalogue.js')
        self.assertIn('function summaryByCourse(subs, E)', cat)
        self.assertIn('summaryFor, summaryByCourse,', cat)
        self.assertIn("const qAll = (f.show && f.show !== 'all')", cat)
        self.assertIn('${allTotal}</div>Show everything', cat)


class OcrAndVendor(unittest.TestCase):
    def test_vendor_paths_resolve_from_page(self):
        ocr = read('js/ocr.js')
        self.assertIn("pageUrl('./vendor/pdfjs/')", ocr)
        self.assertNotIn('buildWorker(false)', ocr)
        self.assertNotIn('on the right', ocr)

    def test_pdfjs_bundled_and_fetch_script_present(self):
        for rel in ('vendor/pdfjs/pdf.min.mjs', 'vendor/pdfjs/pdf.worker.min.mjs', 'vendor/pdfjs/LICENSE'):
            self.assertTrue(os.path.isfile(os.path.join(ROOT, rel)), rel)
        sh = os.path.join(ROOT, 'scripts', 'fetch_vendor.sh')
        self.assertTrue(os.path.isfile(sh))
        r = subprocess.run(['bash', '-n', sh], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("--proto '=https'", read('scripts/fetch_vendor.sh'))


class VisualSmoke(unittest.TestCase):
    def test_visual_smoke_really_switches_tabs(self):
        vs = read('scripts/visual_smoke.mjs')
        self.assertNotIn('window.state.tab', vs)
        self.assertIn('btn.click()', vs)
        self.assertIn("'vault'", vs)
        self.assertIn('content wider than 360px', vs)
        r = subprocess.run(['node', '--check', os.path.join(ROOT, 'scripts', 'visual_smoke.mjs')], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == '__main__':
    unittest.main()
