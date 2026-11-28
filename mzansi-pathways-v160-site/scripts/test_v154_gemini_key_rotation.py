#!/usr/bin/env python3
"""v154 tests covering multi-key Gemini rotation (GEMINI_API_KEY + _1.._4):
1. get_gemini_keys() collects GEMINI_API_KEY, _1, _2, _3, _4 in order without duplicates or blanks
2. make_gemini_rotator() automatically fails over on QuotaExhausted (429) and HTTP 403, and raises once all keys fail
3. check_ai_key.check() validates all configured keys and reports rotation pool size without leaking secrets
4. .github/workflows/prospectus-pipeline.yml passes GEMINI_API_KEY + _1.._4 to preflight and pipeline steps
"""
import io, os, sys, unittest, urllib.error

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import pipeline_extract as X
import check_ai_key as CK


class TestV154GeminiKeyRotation(unittest.TestCase):
    def test_get_gemini_keys_order_and_dedup(self):
        env = {
            'GEMINI_API_KEY': 'key-main',
            'GEMINI_API_KEY_1': '',
            'GEMINI_API_KEY_2': 'key-two',
            'GEMINI_API_KEY_3': 'key-two',
            'GEMINI_API_KEY_4': 'key-four',
        }
        self.assertEqual(X.get_gemini_keys(env), ['key-main', 'key-two', 'key-four'])
        self.assertEqual(X.llm_provider({'GEMINI_API_KEY_3': 'only-three'}), 'gemini')

    def test_rotator_fails_over_on_quota_and_403(self):
        seen = []

        def fake_caller(prompt, key, model):
            seen.append(key)
            if key == 'k1':
                raise X.QuotaExhausted('429 on k1')
            if key == 'k2':
                raise urllib.error.HTTPError('https://example.test', 403, 'Forbidden', {}, io.BytesIO(b''))
            return '{"programmes":[]}'

        rot = X.make_gemini_rotator(['k1', 'k2', 'k3', 'k4'], caller=fake_caller)
        self.assertEqual(rot('page 1'), '{"programmes":[]}')
        self.assertEqual(seen, ['k1', 'k2', 'k3'])
        # Subsequent call stays on k3 without retrying exhausted k1/k2
        self.assertEqual(rot('page 2'), '{"programmes":[]}')
        self.assertEqual(seen, ['k1', 'k2', 'k3', 'k3'])

    def test_rotator_raises_when_all_keys_exhausted(self):
        def always_quota(prompt, key, model):
            raise X.QuotaExhausted('quota')

        rot = X.make_gemini_rotator(['k1', 'k2'], caller=always_quota)
        with self.assertRaises(X.QuotaExhausted):
            rot('page 1')

    def test_check_ai_key_reports_pool_without_leaking_key(self):
        env = {'GEMINI_API_KEY': 'secretA', 'GEMINI_API_KEY_2': 'secretB', 'GEMINI_API_KEY_3': 'secretC', 'GEMINI_API_KEY_4': 'secretD'}
        ok, msg = CK.check(call=lambda q: '{"programmes":[]}', env=env)
        self.assertTrue(ok)
        self.assertIn('4 keys in rotation', msg)
        for s in env.values():
            self.assertNotIn(s, msg)

    def test_workflow_passes_all_gemini_key_secrets(self):
        wf = open(os.path.join(ROOT, '.github/workflows/prospectus-pipeline.yml'), encoding='utf-8').read()
        for name in ('GEMINI_API_KEY', 'GEMINI_API_KEY_2', 'GEMINI_API_KEY_3', 'GEMINI_API_KEY_4'):
            self.assertEqual(wf.count(f'{name}: ${{{{ secrets.{name} }}}}'), 2, f'Missing {name} in workflow')


if __name__ == '__main__':
    unittest.main()
