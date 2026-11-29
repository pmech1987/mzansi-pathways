#!/usr/bin/env python3
"""v161 regression tests: learner feedback loop (report -> GitHub issue -> re-check queue -> flag in the app),
journey "Not now", safe repair of a missing intermediate certificate, bot-check page detection, and
hand-downloaded prospectus checks."""
import ast, json, os, subprocess, sys, tempfile, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


def node(script):
    r = subprocess.run(['node', '-e', script], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        raise AssertionError(r.stderr or r.stdout)
    return r.stdout.strip()


def issue(n, user, pid, wrong='The APS is wrong', title='Data: X', **kw):
    d = {'number': n, 'title': title, 'state': 'open', 'pull_request': None, 'user': {'id': user}, 'created_at': '2026-11-2%dT00:00:00Z' % (n % 9),
         'body': '### Institution and programme\n\nX\n\n### What is wrong, and what should it say?\n\n%s\n\nprogramme id: %s\n\n### Link\n\nhttps://x.ac.za' % (wrong, pid)}
    d.update(kw)
    return d


class FeedbackQueue(unittest.TestCase):
    def test_counts_distinct_people_and_stores_no_personal_data(self):
        import feedback_from_issues as F
        P = {'up__a': 'up', 'uj__b': 'uj'}
        iss = [issue(1, 11, 'up__a', 'The APS is wrong: call 0821234567'), issue(2, 12, 'up__a'), issue(3, 11, 'up__a'),
               issue(4, 13, 'uj__b', 'This course is closed or not offered'),
               issue(5, 14, 'uj__b', pull_request={'url': 'x'}), issue(6, 15, 'up__a', title='Bug: crash'),
               issue(7, 16, 'evil<script>'), issue(8, 17, 'uj__b', state='closed')]
        q = F.build(iss, P)
        s = json.dumps(q)
        by = {x['programmeId']: x for x in q['items']}
        self.assertEqual(by['up__a']['reports'], 2)
        self.assertTrue(by['up__a']['flag'])
        self.assertEqual(by['up__a']['kinds'], {'aps_wrong': 3})
        self.assertEqual(by['uj__b']['reports'], 1)
        self.assertFalse(by['uj__b']['flag'])
        self.assertEqual(by['uj__b']['kinds'], {'course_closed': 1})
        self.assertEqual(q['unmatchedReports'], 1)
        for leak in ('0821234567', '"user"', 'login', 'https://'):
            self.assertNotIn(leak, s)

    def test_workflow_follows_the_safety_rules(self):
        wf = read('.github/workflows/feedback-queue.yml')
        import yaml
        d = yaml.safe_load(wf)
        self.assertEqual(d['permissions'], {'contents': 'write', 'issues': 'read'})
        self.assertIn('group: mz-data-writes', wf)
        self.assertIn('scripts/run_all_checks.py', wf)
        self.assertIn('bash scripts/push_data.sh', wf)
        self.assertNotIn('${{ github.event.', wf)
        self.assertTrue(os.path.isfile(os.path.join(ROOT, 'data', 'feedback_queue.json')))


class AppFeedback(unittest.TestCase):
    def test_report_link_has_course_id_and_refuses_personal_data(self):
        out = json.loads(node("""const F=require('./js/modules/feedback.js');
const u=F.issueUrl({id:'up__a',name:'BSc & Stuff',inst:'University of Pretoria'},'The APS is wrong','page 41 says 30');
console.log(JSON.stringify({u, bad:['call 0821234567','me@x.com','https://x','8001015009087','+27 821234567'].map(t=>F.BAD.test(t)), ok:F.BAD.test('Page 41 says APS 30')}));"""))
        self.assertTrue(out['u'].startswith('https://github.com/pmech1987/mzansi-pathways/issues/new?template=data_correction.yml'))
        self.assertIn('programme%20id%3A%20up__a', out['u'])
        self.assertIn('BSc%20%26%20Stuff', out['u'])
        self.assertEqual(out['bad'], [True] * 5)
        self.assertFalse(out['ok'])

    def test_cards_offer_report_and_show_flags(self):
        cat = read('js/catalogue.js')
        self.assertIn('data-report-prog="${esc(p.id)}"', cat)
        self.assertIn('data-report-flag="${esc(p.id)}"', cat)
        idx = read('index.html')
        self.assertLess(idx.index('js/modules/feedback.js'), idx.index('js/app.js'))
        self.assertIn("'./js/modules/feedback.js'", read('sw.js'))

    def test_journey_not_now_moves_on_but_never_hides_urgent(self):
        out = node("""const J=require('./js/modules/journey.js');
const a=J.computeJourney({snoozed:['marks']});
const b=J.computeJourney({snoozed:['marks','confirm','picks','plan','docs','proof','cv','job']});
const c=J.computeJourney({snoozed:['marks'],deadlines:[{title:'UMP',days:1}]});
console.log(a.next.id, b.next.id, c.next.id, c.then.id);""")
        self.assertEqual(out, 'confirm marks deadline confirm')
        self.assertIn('snoozed: window.MZJourney && window.MZJourney.snoozedIds', read('js/app.js'))


class FetchRepairs(unittest.TestCase):
    def test_missing_intermediate_is_repaired_only_when_safe(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'fixtures', 'tls_chain_case.py'), ROOT], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        res = ast.literal_eval(r.stdout.strip().splitlines()[-1])
        self.assertEqual(res, {'plain': 'missing_issuer', 'repaired': True, 'untrusted_root': 'rejected',
                               'forged_intermediate': 'rejected', 'garbage': 'rejected', 'private_addr': 'refused'})

    def test_safe_open_refuses_a_non_verifying_context(self):
        import ssl, mz_common as C
        bad = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT); bad.check_hostname = False; bad.verify_mode = ssl.CERT_NONE
        with self.assertRaises(C.UnsafeUrl):
            C.safe_open('https://example.com/', context=bad)

    def test_bot_check_page_gets_a_clear_reason(self):
        import pipeline_sources as S
        page = b'<html><title>Just a moment...</title><script>cf_chl_opt={}</script></html>'
        with tempfile.TemporaryDirectory() as d:
            old = S.CACHE; S.CACHE = d
            try:
                with self.assertRaises(ValueError) as cm:
                    S.download('https://www.vut.ac.za/p.pdf', 'vut_2027', fetch=lambda u: (page, 'text/html'))
                self.assertIn('bot-check page', str(cm.exception))
                with self.assertRaises(ValueError) as cm2:
                    S.download('https://www.vut.ac.za/p.pdf', 'vut_2027b', fetch=lambda u: (b'<html>hello</html>', 'text/html; charset=utf-8'))
                self.assertIn('not a PDF (the server sent text/html)', str(cm2.exception))
                path, sha, size = S.download('https://www.vut.ac.za/p.pdf', 'vut_2027c', fetch=lambda u: (b'\xef\xbb\xbf%PDF-1.7 rest', 'application/pdf'))
                self.assertTrue(open(path, 'rb').read().startswith(b'%PDF'))
            finally:
                S.CACHE = old


class ManualProspectus(unittest.TestCase):
    def setUp(self):
        import manual_prospectus as M
        self.M = M
        self.insts = {'vut': {'id': 'vut', 'officialUrl': 'https://www.vut.ac.za/'}}
        self.d = tempfile.mkdtemp()

    def make(self, name, body=b'%PDF-1.7\n', source='https://www.vut.ac.za/wp-content/2027.pdf'):
        p = os.path.join(tempfile.mkdtemp(dir=self.d), name)
        open(p, 'wb').write(body)
        if source is not None:
            open(p[:-4] + '.source.txt', 'w').write(source + '\n')
        return p

    def test_good_file_passes(self):
        iid, year, sha, url = self.M.check(self.make('vut_2027.pdf'), self.insts, read_text=lambda p: 'Prospectus 2027')
        self.assertEqual((iid, year, len(sha)), ('vut', 2027, 64))

    def test_every_bad_case_has_a_plain_reason(self):
        cases = [
            (self.make('VUT 2027.pdf'), 'name it'),
            (self.make('xyz_2027.pdf'), 'unknown institution'),
            (self.make('vut_2027.pdf', source=None), 'add vut_2027.source.txt'),
            (self.make('vut_2027.pdf', source='http://www.vut.ac.za/x.pdf'), 'https'),
            (self.make('vut_2027.pdf', source='https://www.mirror-site.co.za/vut.pdf'), 'not on'),
            (self.make('vut_2027.pdf', body=b'<html>saved page</html>'), 'not a PDF'),
        ]
        for path, why in cases:
            with self.assertRaises(ValueError) as cm:
                self.M.check(path, self.insts, read_text=lambda p: '2027')
            self.assertIn(why, str(cm.exception))
        with self.assertRaises(ValueError) as cm:
            self.M.check(self.make('vut_2027.pdf'), self.insts, read_text=lambda p: 'Prospectus 2026')
        self.assertIn('do not mention 2027', str(cm.exception))


if __name__ == '__main__':
    unittest.main()
