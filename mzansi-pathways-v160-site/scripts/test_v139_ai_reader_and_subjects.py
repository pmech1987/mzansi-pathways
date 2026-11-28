#!/usr/bin/env python3
"""v139 tests for the AI prospectus reader (Gemini 2.5 Flash default, 404 fallback to
gemini-2.0-flash, fast-fail on HTTP 401/403 auth errors) and SA Technical NSC subject parsing."""
import io, os, sys, tempfile, unittest, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pipeline_extract as X


class TestV139AiReaderAndSubjects(unittest.TestCase):
    def test_technical_maths_and_sciences_do_not_misclassify_as_pure_maths(self):
        m = X.parse_marks('Technical Mathematics 50% and Technical Sciences 50% and Engineering Graphics and Design 60%')
        found = {tuple(r['anyOf']): r['minMark'] for r in m}
        self.assertEqual(found.get(('Technical Mathematics',)), 50)
        self.assertEqual(found.get(('Technical Sciences',)), 50)
        self.assertEqual(found.get(('Engineering Graphics and Design',)), 60)
        self.assertNotIn(('Mathematics',), found, 'Technical Mathematics must never be misclassified as pure Mathematics')

    def test_auth_401_fails_fast_without_looping_all_pages(self):
        calls = []
        def fail_401(_prompt):
            calls.append(1)
            raise urllib.error.HTTPError('https://generativelanguage.googleapis.com/x', 401, 'Unauthorized', {}, io.BytesIO(b''))
        old_cache = X._cache_dir
        with tempfile.TemporaryDirectory() as td:
            X._cache_dir = lambda: td
            try:
                out = X.llm_extract(['Page 1 text', 'Page 2 text', 'Page 3 text'], {1, 2, 3}, call=fail_401)
                self.assertEqual(out, [])
                self.assertEqual(len(calls), 1, 'HTTP 401 must stop immediately on first page instead of looping all pages')
                self.assertEqual(X.LAST['last_error'], 'HTTP 401')
                self.assertEqual(X.LAST['postponed'], {1, 2, 3})
            finally:
                X._cache_dir = old_cache

    def test_gemini_404_falls_back_to_gemini_2_0_flash(self):
        seen_urls = []
        old_post = X._post_json
        def fake_post(url, headers, body, tries=5):
            seen_urls.append(url)
            if 'gemini-2.5-flash' in url:
                raise urllib.error.HTTPError(url, 404, 'Not Found', {}, io.BytesIO(b''))
            return {'candidates': [{'content': {'parts': [{'text': '{"programmes":[]}'}]}}]}
        X._post_json = fake_post
        try:
            res = X.call_gemini('test prompt', 'fake-key', 'gemini-2.5-flash')
            self.assertEqual(res, '{"programmes":[]}')
            self.assertEqual(len(seen_urls), 2)
            self.assertIn('gemini-2.5-flash', seen_urls[0])
            self.assertIn('gemini-2.0-flash', seen_urls[1])
        finally:
            X._post_json = old_post


if __name__ == '__main__':
    unittest.main()
