#!/usr/bin/env python3
"""Build data/coverage.json: for every institution, are its courses loaded, and if not, why not (in plain words).

    python3 scripts/build_coverage.py                 # from the catalogue and sources
    python3 scripts/build_coverage.py pipeline.log    # also read why the last pipeline run skipped places

The app shows this as "What is still missing" so gaps are visible instead of silent, and the weekly digest can
point a person at the institutions that need a hand-downloaded prospectus (inbox/prospectus/README.md).
Reasons from an earlier run are kept until a newer run says something else."""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mz_common as C

SKIP_RE = re.compile(r'skipped:\s*([a-z0-9_]+)\s+(20\d\d):\s*(.+)$', re.I)
PLAIN = [
    (r'no prospectus pdf found', 'No readable {year} prospectus PDF on their website yet (it may be a web page or flipbook).', 'manual'),
    (r'certificate|ssl', "Their website's security certificate is set up wrongly, so automatic downloads fail.", 'site'),
    (r'bot-check|not a pdf', 'Their website blocks automatic downloads.', 'manual'),
    (r'404|not found', 'The prospectus link on their website no longer works.', 'site'),
    (r'no readable text|ocr', 'The prospectus is a scanned image the reader could not read.', 'manual'),
    (r'not on the official site', 'The only prospectus found was not on their official website, so it was not used.', 'manual'),
    (r'timed out|timeout|unreachable|urlopen', 'Their website did not answer.', 'site'),
]


def plain(reason, year):
    low = reason.lower()
    for rx, text, kind in PLAIN:
        if re.search(rx, low):
            return text.format(year=year), kind
    return 'Not loaded yet: ' + reason[:120], 'other'


def read_skips(log_path):
    out = {}
    if not log_path or not os.path.exists(log_path):
        return out
    with open(log_path, encoding='utf-8', errors='replace') as f:
        for line in f:
            m = SKIP_RE.search(line.strip())
            if m:
                out[m.group(1).lower()] = (int(m.group(2)), m.group(3).strip())
    return out


def build(log_path=None):
    insts = C.load(C.path('institutions.json')).get('institutions', [])
    cat = C.load(C.path('catalogue.json')) if os.path.exists(C.path('catalogue.json')) else {'institutions': []}
    by_cat = {i.get('id'): i for i in cat.get('institutions', [])}
    srcs = C.load(C.path('sources.json')).get('sources', []) if os.path.exists(C.path('sources.json')) else []
    src_by = {}
    for s in srcs:
        src_by.setdefault(s.get('institutionId'), []).append(s)
    prev_p = C.path('coverage.json')
    prev = {r['id']: r for r in (C.load(prev_p).get('institutions', []) if os.path.exists(prev_p) else [])}
    skips = read_skips(log_path)
    rows = []
    for inst in insts:
        iid = inst.get('id')
        progs = (by_cat.get(iid) or {}).get('programmes', []) or []
        verified = sum(1 for p in progs if p.get('status') == 'verified' or p.get('verificationStatus') == 'verified')
        s = sorted(src_by.get(iid, []), key=lambda x: x.get('intakeYear', 0))
        latest = s[-1] if s else {}
        row = {'id': iid, 'name': inst.get('name', iid), 'type': inst.get('type', ''), 'province': inst.get('province', ''),
               'officialUrl': inst.get('officialUrl') or inst.get('url', ''), 'courses': len(progs), 'verifiedCourses': verified,
               'prospectusConfigured': bool(latest.get('url')), 'intakeYear': latest.get('intakeYear'), 'closes': latest.get('closes')}
        if iid in skips:
            yr, why = skips[iid]
            row['why'], row['fix'] = plain(why, yr)
        elif iid in prev and prev[iid].get('why') and not progs:
            row['why'], row['fix'] = prev[iid]['why'], prev[iid].get('fix', 'other')
        elif not progs:
            if inst.get('type') == 'TVET':
                row['why'], row['fix'] = 'College-specific courses not loaded yet; the national TVET course list is shown instead.', 'tvet'
            else:
                row['why'], row['fix'] = 'Courses not loaded yet.', 'other'
        rows.append(row)
    rows.sort(key=lambda r: (r['courses'] > 0, r['type'], r['name']))
    have = [r for r in rows if r['courses'] > 0]
    by_type = {}
    for r in rows:
        t = by_type.setdefault(r['type'] or 'Other', {'total': 0, 'withCourses': 0})
        t['total'] += 1
        t['withCourses'] += 1 if r['courses'] else 0
    national = len((by_cat.get('tvet_national') or {}).get('programmes', []) or [])
    return {'schemaVersion': 1, 'generatedAt': C.today().isoformat(), 'institutions': rows,
            'summary': {'total': len(rows), 'withCourses': len(have), 'courses': sum(r['courses'] for r in rows), 'nationalTvetCourses': national, 'byType': by_type}}


def main(argv):
    out = build(argv[0] if argv else None)
    C.write_if_changed(C.path('coverage.json'), out)
    s = out['summary']
    print('COVERAGE: %d of %d institutions have courses loaded (%d courses); missing: %d' % (s['withCourses'], s['total'], s['courses'], s['total'] - s['withCourses']))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
