#!/usr/bin/env python3
"""Build data/extraction_stats.json measuring per-institution AI vs rules agreement (Roadmap #6).

    python3 scripts/build_extraction_stats.py

Reads data/programmes/*.json and computes per-institution counts of human-verified rows,
auto-extracted rows, AI-checked rows, AI/rules agreement rate, and whether prompt tuning
is recommended (aiChecked >= 3 and aiRulesAgreeRate < 0.75). Writes atomically.
"""
import glob, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mz_common as C

TUNE_MIN_ROWS = 3
TUNE_THRESHOLD = 0.75


def compute_stats(programmes_by_year):
    """Pure computation from {year_str: [programme_dicts]} -> deterministic stats dict."""
    by_inst = {}
    for yr in sorted(programmes_by_year.keys()):
        for p in programmes_by_year[yr]:
            if not isinstance(p, dict):
                continue
            iid = str(p.get('institutionId') or 'unknown').strip().lower()
            rec = by_inst.setdefault(iid, {
                'institutionId': iid,
                'totalRows': 0,
                'humanVerified': 0,
                'autoExtracted': 0,
                'aiChecked': 0,
                'aiRulesAgree': 0,
            })
            rec['totalRows'] += 1
            checks = p.get('autoChecks')
            if isinstance(checks, list):
                rec['autoExtracted'] += 1
                for ck in checks:
                    if isinstance(ck, dict) and ck.get('type') == 'second_extractor_agrees':
                        detail = str(ck.get('detail') or '').lower()
                        if 'not configured' not in detail and 'postponed' not in detail:
                            rec['aiChecked'] += 1
                            if ck.get('ok'):
                                rec['aiRulesAgree'] += 1
                        break
            elif p.get('verificationStatus') == 'verified':
                rec['humanVerified'] += 1

    institutions = []
    for iid in sorted(by_inst.keys()):
        r = by_inst[iid]
        rate = round(r['aiRulesAgree'] / r['aiChecked'], 3) if r['aiChecked'] > 0 else None
        r['aiRulesAgreeRate'] = rate
        r['needsPromptTuning'] = bool(r['aiChecked'] >= TUNE_MIN_ROWS and rate is not None and rate < TUNE_THRESHOLD)
        institutions.append(r)

    total_ai = sum(r['aiChecked'] for r in institutions)
    total_agree = sum(r['aiRulesAgree'] for r in institutions)
    return {
        'schemaVersion': 1,
        'tuneMinRows': TUNE_MIN_ROWS,
        'tuneThreshold': TUNE_THRESHOLD,
        'summary': {
            'institutionsTracked': len(institutions),
            'totalRows': sum(r['totalRows'] for r in institutions),
            'autoExtracted': sum(r['autoExtracted'] for r in institutions),
            'aiChecked': total_ai,
            'aiRulesAgree': total_agree,
            'overallAgreeRate': round(total_agree / total_ai, 3) if total_ai > 0 else None,
            'institutionsNeedingPromptTuning': [r['institutionId'] for r in institutions if r['needsPromptTuning']],
        },
        'institutions': institutions,
    }


def main():
    prog_dir = os.path.join(C.DATA, 'programmes')
    by_year = {}
    if os.path.isdir(prog_dir):
        for fp in sorted(glob.glob(os.path.join(prog_dir, '*.json'))):
            try:
                doc = C.load(fp)
                rows = doc.get('programmes') if isinstance(doc, dict) else None
                if isinstance(rows, list):
                    by_year[os.path.splitext(os.path.basename(fp))[0]] = rows
            except Exception:
                continue
    stats = compute_stats(by_year)
    out_path = os.path.join(C.DATA, 'extraction_stats.json')
    C.save(out_path, stats)
    s = stats['summary']
    print('EXTRACTION STATS READY: institutions=%d rows=%d aiChecked=%d agreeRate=%s' % (
        s['institutionsTracked'], s['totalRows'], s['aiChecked'],
        s['overallAgreeRate'] if s['overallAgreeRate'] is not None else 'n/a'
    ))
    return 0


if __name__ == '__main__':
    sys.exit(main())
