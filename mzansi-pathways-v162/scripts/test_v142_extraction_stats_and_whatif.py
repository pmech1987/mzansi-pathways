#!/usr/bin/env python3
"""v142 tests for:
1. Per-institution AI vs rules extraction agreement stats (scripts/build_extraction_stats.py -> data/extraction_stats.json)
2. Offline Subject Boost / Rewrite Impact Simulator (js/modules/whatif.js, pure DOM nodes, wired in index.html & sw.js)
"""
import json, os, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import build_extraction_stats as BES


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


class TestV142ExtractionStatsAndWhatIf(unittest.TestCase):
    def test_compute_stats_flags_low_agreement_institution_for_prompt_tuning(self):
        sample = {
            '2027': [
                {'institutionId': 'up', 'autoChecks': [{'type': 'second_extractor_agrees', 'ok': True, 'detail': 'ok'}]},
                {'institutionId': 'up', 'autoChecks': [{'type': 'second_extractor_agrees', 'ok': True, 'detail': 'ok'}]},
                {'institutionId': 'up', 'autoChecks': [{'type': 'second_extractor_agrees', 'ok': True, 'detail': 'ok'}]},
                {'institutionId': 'wits', 'autoChecks': [{'type': 'second_extractor_agrees', 'ok': False, 'detail': 'mismatch'}]},
                {'institutionId': 'wits', 'autoChecks': [{'type': 'second_extractor_agrees', 'ok': False, 'detail': 'mismatch'}]},
                {'institutionId': 'wits', 'autoChecks': [{'type': 'second_extractor_agrees', 'ok': True, 'detail': 'ok'}]},
                {'institutionId': 'uct', 'verificationStatus': 'verified'},
            ]
        }
        st = BES.compute_stats(sample)
        by_id = {r['institutionId']: r for r in st['institutions']}
        self.assertEqual(by_id['up']['aiRulesAgreeRate'], 1.0)
        self.assertFalse(by_id['up']['needsPromptTuning'])
        self.assertEqual(by_id['wits']['aiRulesAgreeRate'], 0.333)
        self.assertTrue(by_id['wits']['needsPromptTuning'])
        self.assertEqual(by_id['uct']['humanVerified'], 1)
        self.assertEqual(st['summary']['institutionsNeedingPromptTuning'], ['wits'])

    def test_extraction_stats_json_exists_and_wired_in_workflow(self):
        fp = os.path.join(ROOT, 'data', 'extraction_stats.json')
        self.assertTrue(os.path.isfile(fp), 'data/extraction_stats.json must exist')
        doc = json.loads(read('data/extraction_stats.json'))
        self.assertEqual(doc.get('schemaVersion'), 1)
        self.assertIn('summary', doc)
        wf = read('.github/workflows/prospectus-pipeline.yml')
        self.assertIn('python3 scripts/build_extraction_stats.py', wf)

    def test_whatif_module_is_trusted_dom_and_precached(self):
        js = read('js/modules/whatif.js')
        self.assertNotIn('innerHTML', js, 'whatif.js must use pure DOM creation')
        self.assertIn('MZWhatIf', js)
        html = read('index.html')
        self.assertIn('<script src="./js/modules/whatif.js" defer></script>', html)
        sw = read('sw.js')
        self.assertIn("'./js/modules/whatif.js'", sw)
        self.assertIn("'./data/extraction_stats.json'", sw)


if __name__ == '__main__':
    unittest.main()
