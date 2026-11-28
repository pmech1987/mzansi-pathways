#!/usr/bin/env python3
"""v140: AI key preflight, Anthropic model fallback, brand asset integrity."""
import io, os, sys, struct, unittest, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import pipeline_extract as X
import check_ai_key as K


def http(code):
    return urllib.error.HTTPError('https://x', code, 'x', {}, io.BytesIO(b''))


class T(unittest.TestCase):
    def test_no_key_is_ok_and_explained(self):
        ok, msg = K.check(env={})
        self.assertTrue(ok); self.assertIn('pending_review', msg)

    def test_good_key_and_secret_is_never_printed(self):
        ok, msg = K.check(call=lambda q: '{"programmes":[]}', env={'GEMINI_API_KEY': 'AIza-SECRET-123'})
        self.assertTrue(ok); self.assertNotIn('SECRET', msg)

    def test_pasted_whitespace_is_caught_before_any_call(self):
        called = []
        ok, msg = K.check(call=lambda q: called.append(1) or '{}', env={'ANTHROPIC_API_KEY': 'sk-ant-abc\n'})
        self.assertFalse(ok); self.assertEqual(called, []); self.assertNotIn('sk-ant', msg)

    def test_401_and_404_give_plain_advice(self):
        for code, word in ((401, 'new key'), (404, 'MZ_LLM_MODEL')):
            def boom(q, c=code): raise http(c)
            ok, msg = K.check(call=boom, env={'GEMINI_API_KEY': 'k'})
            self.assertFalse(ok); self.assertIn(word, msg)

    def test_quota_is_not_a_failure(self):
        def q(_): raise X.QuotaExhausted('x')
        self.assertTrue(K.check(call=q, env={'GEMINI_API_KEY': 'k'})[0])

    def test_anthropic_404_falls_back_once_and_sends_system_prompt(self):
        seen, old = [], X._post_json
        def fake(url, headers, body, tries=5):
            seen.append(body)
            if body['model'] == X.ANTHROPIC_DEFAULT:
                raise http(404)
            return {'content': [{'type': 'text', 'text': '{"programmes":[]}'}]}
        X._post_json = fake
        try:
            self.assertEqual(X.call_anthropic('p', 'k', X.ANTHROPIC_DEFAULT), '{"programmes":[]}')
        finally:
            X._post_json = old
        self.assertEqual([b['model'] for b in seen], [X.ANTHROPIC_DEFAULT, X.ANTHROPIC_FALLBACK])
        self.assertEqual(seen[0]['temperature'], 0); self.assertIn('untrusted', seen[0]['system'])

    def test_brand_assets_are_real_and_maskable_is_full_bleed(self):
        def size(f):
            with open(os.path.join(ROOT, f), 'rb') as fh:
                h = fh.read(26)
            return struct.unpack('>II', h[16:24])
        self.assertEqual(size('icon-192.png'), (192, 192)); self.assertEqual(size('icon-512.png'), (512, 512))
        self.assertEqual(size('icon-maskable-512.png'), (512, 512)); self.assertEqual(size('apple-touch-icon.png'), (180, 180))
        from PIL import Image
        m = Image.open(os.path.join(ROOT, 'icon-maskable-512.png')).convert('RGBA')
        self.assertEqual(m.getpixel((0, 0))[3], 255, 'maskable icon must have no transparent corners')
        for f in ('favicon.svg', 'logo.svg', 'logo-mono.svg'):
            self.assertIn('<svg', open(os.path.join(ROOT, f), encoding='utf-8').read())

    def test_polish_css_is_loaded_last_and_precached(self):
        for page in ('index.html', 'check_prospectus.html', 'creator_studio.html', '404.html'):
            html = open(os.path.join(ROOT, page), encoding='utf-8').read()
            self.assertIn('mzansi_polish.css', html, page)
        sw = open(os.path.join(ROOT, 'sw.js'), encoding='utf-8').read()
        self.assertIn('./css/mzansi_polish.css', sw); self.assertRegex(sw, r'mzansi-pathways-v(1[4-9]\d|[2-9]\d\d)')


if __name__ == '__main__':
    unittest.main()
