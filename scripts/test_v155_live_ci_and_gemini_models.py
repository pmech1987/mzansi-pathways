#!/usr/bin/env python3
"""v155 tests covering live GitHub Actions & Termux fixes:
1. Default Gemini model switched from deprecated gemini-2.5-flash to gemini-2.5-flash-lite with 2026 fallback chain + /v1beta/models auto-discovery
2. data-refresh.yml installs requirements.txt before run_all_checks.py (so 117+ live SA jobs commit cleanly)
3. prospectus-pipeline.yml Summary step does not exit 1 when pipeline.log is absent
4. autonomous_ops.py includes a fixed UTC+2 SAST fallback when tzdata is missing (Android Termux)
"""
import io, os, sys, unittest, urllib.error
from unittest import mock

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import pipeline_extract as X


class TestV155LiveCiAndGeminiModels(unittest.TestCase):
    def test_gemini_default_is_non_deprecated_and_cascades_on_404(self):
        self.assertEqual(X.GEMINI_DEFAULT, 'gemini-2.5-flash-lite')
        seen = []

        def fake_post(url, hdrs, payload):
            seen.append(url)
            if 'gemini-3.5-flash-lite' not in url:
                raise urllib.error.HTTPError(url, 404, 'Not Found', {}, io.BytesIO(b''))
            return {'candidates': [{'content': {'parts': [{'text': '{"programmes":[]}'}]}}]}

        with mock.patch.object(X, '_post_json', side_effect=fake_post):
            out = X.call_gemini('probe', 'fake-key', X.GEMINI_DEFAULT)
        self.assertEqual(out, '{"programmes":[]}')
        self.assertIn('gemini-2.5-flash-lite', seen[0])
        self.assertIn('gemini-3.5-flash-lite', seen[1])

    def test_data_refresh_installs_requirements_and_summary_safe(self):
        dr = open(os.path.join(ROOT, '.github/workflows/data-refresh.yml'), encoding='utf-8').read()
        self.assertIn('pip install -r requirements.txt', dr)
        self.assertIn('cat import.log refresh.log 2>/dev/null || true;', dr)

    def test_prospectus_pipeline_summary_safe_without_log(self):
        pp = open(os.path.join(ROOT, '.github/workflows/prospectus-pipeline.yml'), encoding='utf-8').read()
        self.assertIn('cat pipeline.log 2>/dev/null || true;', pp)

    def test_autonomous_ops_has_sast_zoneinfo_fallback(self):
        ao = open(os.path.join(ROOT, 'scripts/autonomous_ops.py'), encoding='utf-8').read()
        self.assertIn('ZoneInfoNotFoundError', ao)
        self.assertIn('dt.timedelta(hours=2)', ao)


if __name__ == '__main__':
    unittest.main()
