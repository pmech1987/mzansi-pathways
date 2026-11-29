#!/usr/bin/env python3
"""v140b: publish-gate allowlist, workflow hygiene audit, restore drill, release helpers, CI files."""
import json, os, shutil, subprocess, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import health_audit as HA
import backup_drill as BD
import new_version as NV
import doctor as DOC

NEEDS = unittest.skipUnless(shutil.which('git') and shutil.which('bash'), 'needs git and bash')


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


@NEEDS
class Gate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.remote, self.work = os.path.join(self.tmp, 'remote.git'), os.path.join(self.tmp, 'work')
        self.sh('git init -q --bare -b main ' + self.remote, self.tmp)
        os.makedirs(self.work)
        shutil.copytree(os.path.join(ROOT, 'data'), os.path.join(self.work, 'data'))
        shutil.copytree(os.path.join(ROOT, 'scripts'), os.path.join(self.work, 'scripts'), ignore=shutil.ignore_patterns('__pycache__'))
        os.makedirs(os.path.join(self.work, 'js')); os.makedirs(os.path.join(self.work, '.github'))
        for rel, txt in (('js/app.js', 'console.log(1)\n'), ('js/catalogue_data.js', 'window.X=1\n'), ('.github/x.yml', 'a: 1\n'), ('sw.js', 'x\n')):
            open(os.path.join(self.work, rel), 'w').write(txt)
        open(os.path.join(self.work, '.gitignore'), 'w').write('__pycache__/\nbackups/\n')
        for c in ('git init -q -b main', 'git add -A', 'git -c user.name=t -c user.email=t@t commit -q -m base', 'git remote add origin ' + self.remote, 'git push -q -u origin main'):
            self.sh(c, self.work)
        self.head0 = self.head()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def sh(self, cmd, cwd):
        r = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, cmd + r.stdout + r.stderr)

    def head(self):
        return subprocess.run(['git', '--git-dir', self.remote, 'rev-parse', 'main'], capture_output=True, text=True).stdout.strip()

    def push(self, *paths):
        env = {k: v for k, v in os.environ.items() if k != 'GITHUB_STEP_SUMMARY'}   # keep test publishes out of the real run summary
        return subprocess.run(['bash', os.path.join(self.work, 'scripts', 'push_data.sh'), 'test'] + list(paths or ['data']), cwd=self.work, capture_output=True, text=True, env=env)

    def put(self, rel, txt):
        p = os.path.join(self.work, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(txt)

    def refused(self, r, word):
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr); self.assertIn(word, r.stderr); self.assertEqual(self.head(), self.head0)

    def test_bot_may_publish_the_catalogue_bundle(self):
        self.put('js/catalogue_data.js', 'window.X=2\n')
        r = self.push('js'); self.assertEqual(r.returncode, 0, r.stderr); self.assertNotEqual(self.head(), self.head0)

    def test_bot_cannot_publish_app_code_even_if_asked(self):
        self.put('js/app.js', 'evil()\n'); self.refused(self.push('js'), 'never publish')      # edited tracked code: tamper layer
        self.sh('git checkout -q js/app.js', self.work)
        self.put('js/evil.js', 'evil()\n'); self.refused(self.push('js'), 'only publish')       # brand-new file: allowlist layer

    def test_bot_cannot_publish_workflows_or_scripts(self):
        self.put('.github/x.yml', 'a: 2\n'); self.refused(self.push('.github'), 'never publish')
        self.sh('git checkout -q .github/x.yml', self.work)
        self.put('scripts/new_thing.sh', 'echo hi\n'); self.refused(self.push('scripts'), 'only publish')

    def test_a_step_that_secretly_edits_code_stops_the_run(self):
        self.put('data/new_ok.json', '{"a": 1}'); self.put('sw.js', 'tampered\n')   # tracked code file changed, not named
        self.refused(self.push('data'), 'bots may never publish')

    def test_symlinks_and_executables_are_refused(self):
        os.symlink('/etc/passwd', os.path.join(self.work, 'data', 'link.json'))
        r = self.push('data')   # the data validator or the gate's own mode check stops it; either way nothing is published
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr); self.assertEqual(self.head(), self.head0)

    def test_new_secret_shapes_are_refused_without_printing_them(self):
        for secret in ('sk-proj-' + 'A' * 30, 'glpat-' + 'b' * 24, 'ya29.' + 'c' * 30):
            self.put('data/note.json', json.dumps({'x': secret}))
            r = self.push('data')
            self.refused(r, 'secret'); self.assertNotIn(secret, r.stdout + r.stderr)
            self.sh('git reset -q && rm -f data/note.json', self.work)

    def test_words_ending_in_sk_are_not_false_alarms(self):
        self.put('data/note.json', json.dumps({'url': 'https://x.example/task-' + 'a' * 45}))
        r = self.push('data'); self.assertEqual(r.returncode, 0, r.stderr)


class Hygiene(unittest.TestCase):
    GOOD = 'permissions:\n  contents: read\njobs:\n  a:\n    timeout-minutes: 5\n    steps:\n      - uses: actions/checkout@v4\n'

    def test_good_workflow_is_clean(self):
        self.assertEqual(HA.workflow_problems('ok.yml', self.GOOD), [])

    def test_each_bad_pattern_is_caught(self):
        cases = {
            'permissions': 'jobs:\n  a:\n    timeout-minutes: 5\n',
            'timeout': 'permissions:\n  contents: read\njobs: {}\n',
            'pull_request_target': self.GOOD + 'on: pull_request_target\n',
            'third-party': self.GOOD + '      - uses: someone/evil-action@v1\n',
            'pushes': self.GOOD + '      - run: git push origin main\n',
            'injection': self.GOOD + '      - run: echo ${{ github.event.issue.title }}\n',
            'executable bit': self.GOOD + '      - run: scripts/push_data.sh msg data\n',
        }
        for word, txt in cases.items():
            self.assertTrue(any(word in p for p in HA.workflow_problems('bad.yml', txt)), word)

    def test_bash_prefixed_scripts_are_fine(self):
        self.assertEqual(HA.workflow_problems('ok.yml', self.GOOD + '      - run: bash scripts/push_data.sh msg data\n'), [])

    def test_env_mapping_of_user_input_is_allowed(self):
        self.assertEqual(HA.workflow_problems('ok.yml', self.GOOD + '        env:\n          ONLY: ${{ github.event.inputs.only }}\n'), [])

    def test_every_real_workflow_parses_as_yaml(self):
        import yaml
        d = os.path.join(ROOT, '.github', 'workflows')
        for n in os.listdir(d):
            yaml.safe_load(read('.github/workflows/' + n))   # the community workflow used to be invalid YAML

    def test_ci_is_read_only_and_has_no_secrets(self):
        t = read('.github/workflows/ci.yml')
        self.assertIn('contents: read', t); self.assertNotIn('contents: write', t); self.assertNotIn('secrets.', t)
        self.assertIn('pull_request:', t); self.assertIn('run_all_checks.py', t)


class Backups(unittest.TestCase):
    def test_restore_drill_passes_on_the_real_data(self):
        ok, msg = BD.run(); self.assertTrue(ok, msg)

    def test_drill_never_touches_real_data_or_backups(self):
        import mz_common as C
        before = BD.tree_hashes(C.DATA); had = os.path.isdir(os.path.join(ROOT, 'backups'))
        BD.run()
        self.assertEqual(before, BD.tree_hashes(C.DATA)); self.assertEqual(had, os.path.isdir(os.path.join(ROOT, 'backups')))
        self.assertEqual(C.ROOT, ROOT)

    def test_backup_check_flag_exists(self):
        self.assertIn('--check', read('scripts/backup_data.py'))

    def test_weekly_drill_workflow_keeps_snapshot_90_days_and_alerts(self):
        t = read('.github/workflows/backup-drill.yml')
        self.assertIn('retention-days: 90', t); self.assertIn('backup_drill.py', t); self.assertIn('ci_status.sh fail', t)
        self.assertNotIn('contents: write', t)


class ReleaseHelpers(unittest.TestCase):
    def test_new_version_bumps_sw_and_makes_changelog(self):
        tmp = tempfile.mkdtemp()
        try:
            open(os.path.join(tmp, 'sw.js'), 'w').write("const CACHE = 'mzansi-pathways-v140';\n")
            done = NV.bump(141, tmp)
            self.assertIn('v141', open(os.path.join(tmp, 'sw.js')).read()); self.assertTrue(os.path.exists(os.path.join(tmp, 'CHANGELOG_v141.md')))
            self.assertEqual(len(done), 2)
            with self.assertRaises(ValueError): NV.bump(141, tmp)
            with self.assertRaises(ValueError): NV.bump(100, tmp)
        finally:
            shutil.rmtree(tmp)

    def test_audit_catches_sw_and_changelog_disagreement(self):
        old = HA.ROOT; tmp = tempfile.mkdtemp()
        try:
            open(os.path.join(tmp, 'sw.js'), 'w').write("const CACHE = 'mzansi-pathways-v139';\n"); open(os.path.join(tmp, 'CHANGELOG_v140.md'), 'w').write('x')
            HA.ROOT = tmp; HA.ERRORS.clear(); HA.audit_release_consistency()
            self.assertTrue(any('bump sw.js' in e for e in HA.ERRORS))
        finally:
            HA.ROOT = old; HA.ERRORS.clear(); shutil.rmtree(tmp)

    def test_doctor_never_prints_key_values(self):
        out = ' '.join(m for _, _, m in DOC.checks(env={'GEMINI_API_KEY': 'AIza-SECRET-VALUE'}))
        self.assertNotIn('SECRET', out); self.assertIn('GEMINI_API_KEY', out)

    def test_community_files_exist(self):
        for f in ('SECURITY.md', '.github/CODEOWNERS', '.github/pull_request_template.md', '.github/ISSUE_TEMPLATE/data_correction.yml', 'requirements.txt'):
            self.assertTrue(os.path.isfile(os.path.join(ROOT, f)), f)
        self.assertIn('pip', read('.github/dependabot.yml')); self.assertIn('github-actions', read('.github/dependabot.yml'))


if __name__ == '__main__':
    unittest.main()
