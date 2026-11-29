#!/usr/bin/env python3
"""v160 regression tests: the adaptive "My next steps" journey, plain-language copy,
and screen-splitting that survives copy edits."""
import json, os, re, subprocess, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


def node(script):
    r = subprocess.run(['node', '-e', script], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        raise AssertionError(r.stderr or r.stdout)
    return r.stdout.strip()


J = "const J=require('./js/modules/journey.js');"


class JourneyLogic(unittest.TestCase):
    def test_fresh_learner_starts_at_marks(self):
        out = json.loads(node(J + "const j=J.computeJourney({exampleMarks:true,docsTotal:6});"
                              "console.log(JSON.stringify({n:j.next.id,d:j.doneN,t:j.total,s:j.stage.name}))"))
        self.assertEqual(out, {'n': 'marks', 'd': 0, 't': 8, 's': 'Getting started'})

    def test_steps_adapt_to_low_marks_and_mood(self):
        out = node(J + "const a=J.computeJourney({marksComplete:true,passLevel:'Higher Certificate Pass',marksVerified:true});"
                       "const b=J.computeJourney({mood:'second_chance'});"
                       "console.log(a.next.id, a.steps.some(x=>x.id==='routes'), b.steps.some(x=>x.id==='improve'))")
        self.assertEqual(out, 'routes true true')

    def test_deadline_jumps_ahead_and_keeps_then_step(self):
        out = json.loads(node(J + "const j=J.computeJourney({deadlines:[{title:'Far',days:40},{title:'UMP',days:2},{title:'Past',days:-3}]});"
                              "console.log(JSON.stringify({n:j.next.id,title:j.next.title,then:j.then&&j.then.id,t:j.total}))"))
        self.assertEqual(out['n'], 'deadline')
        self.assertEqual(out['title'], 'UMP: 2 days left')
        self.assertEqual(out['then'], 'marks')
        self.assertEqual(out['t'], 8, 'an urgent reminder is not counted as a step')

    def test_all_done_is_ready_to_apply(self):
        out = node(J + "const j=J.computeJourney({marksComplete:true,marksVerified:true,picks:2,planStarted:true,docsDone:4,docsTotal:6,evidenceReal:true,cvReady:true,savedJobs:1,passLevel:\"Bachelor's Pass\"});"
                       "console.log(j.next===null, j.doneN+'/'+j.total, j.stage.name)")
        self.assertEqual(out, 'true 8/8 Ready to apply')

    def test_render_escapes_and_is_accessible(self):
        out = node(J + "const r=J.render({deadlines:[{title:'<img src=x>',days:1}]},{celebrate:false}).html;"
                       "console.log(r.includes('<img')?'RAW':'SAFE', r.includes('role=\"progressbar\"'), r.includes('aria-current=\"step\"'), /style=/.test(r))")
        self.assertEqual(out, 'SAFE true true false')

    def test_celebrates_each_step_once_and_never_in_shared_pc_mode(self):
        out = node("""
const store={};globalThis.localStorage={getItem:k=>k in store?store[k]:null,setItem:(k,v)=>{store[k]=String(v)}};
let shared=null;globalThis.sessionStorage={getItem:k=>k==='mz_shared_pc_mode'?shared:null};
const J=require('./js/modules/journey.js');
const a=J.render({exampleMarks:true}).fresh;                 // first visit: just remember
const b=J.render({marksComplete:true}).fresh;                // finished marks: celebrate
const c=J.render({marksComplete:true}).fresh;                // already celebrated
shared='1'; const before=JSON.stringify(store);
const d=J.render({marksComplete:true,marksVerified:true}).fresh;
console.log(JSON.stringify([a,b,c,d, JSON.stringify(store)===before]));""")
        self.assertEqual(json.loads(out), [[], ['marks'], [], [], True])


class AppIntegration(unittest.TestCase):
    def test_journey_loaded_before_app_and_offline(self):
        idx = read('index.html')
        self.assertLess(idx.index('js/modules/journey.js'), idx.index('js/app.js'))
        self.assertIn("'./js/modules/journey.js'", read('sw.js'))

    def test_app_uses_journey(self):
        app = read('js/app.js')
        self.assertIn('function journeySnapshot()', app)
        self.assertIn('${renderJourneyBlock()}', app)
        self.assertIn('function updateHomeContinue()', app)
        self.assertIn('state.journeyTriedWhatIf = true', app)
        self.assertIn('state.journeyPlanTouched = true', app)
        # example plan picks must not trigger deadline alarms
        self.assertIn('const ownPlan =', app)
        self.assertLess(app.index('${exampleNote}'), app.index('${renderJourneyBlock()}'))

    def test_calendar_exposes_short_named_defaults(self):
        cal = read('js/calendar.js')
        self.assertIn('defaults: DEFAULT_DEADLINES.slice()', cal)
        self.assertIn("province: 'Mpumalanga'", cal)

    def test_progress_bar_needs_no_inline_style(self):
        css = read('css/mzansi_polish.css')
        for pct in range(10, 101, 10):
            self.assertIn('.mzj-fill[data-pct="%d"]{width:%d%%}' % (pct, pct), css)
        self.assertIn('prefers-reduced-motion:no-preference){.mzj-step.is-fresh', css)


class PlainLanguage(unittest.TestCase):
    JARGON = ['deterministic eligibility', 'Zero Scraping', 'Download Dossier', 'Profile Match Live Feed',
              'Post-School Pathway Assessment', 'Decision Board</h', 'Standard Intake Assessment',
              'Indicator Scanner', 'PBKDF2 120,000 rounds', 'Export Lightweight Plain-Text ATS CV']

    def test_no_jargon_in_learner_screens(self):
        blob = read('js/app.js') + read('js/modules/ui.js') + read('index.html')
        for j in self.JARGON:
            self.assertTrue(j not in blob, 'jargon still on screen: ' + j)

    def test_screen_rules_know_new_headings(self):
        sc = read('js/screens.js')
        for frag in ('^your marks', 'more ways in', '^my plan a, b and c', 'when things usually happen',
                     'your proof and your cv', 'past online job systems', 'jobs that match you', '^where to find real jobs', "getAttribute('data-mz-sub')"):
            self.assertIn(frag, sc, frag)
        app = read('js/app.js')
        # each renamed heading still matches its rule
        rules = {'Your marks': r'^your marks\b', 'My Plan A, B and C': r'^my plan a, b and c',
                 'Your proof and your CV': r'your proof and your cv', 'Will my CV get past online job systems?': r'past online job systems'}
        for heading, rx in rules.items():
            self.assertIn(heading, app)
            self.assertTrue(re.search(rx, heading, re.I))


if __name__ == '__main__':
    unittest.main()
