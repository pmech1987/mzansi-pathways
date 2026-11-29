#!/usr/bin/env python3
"""Turn learners' "A course, APS or date is wrong" reports (GitHub issues) into a re-check queue.

    gh api "repos/OWNER/REPO/issues?state=open&per_page=100" > /tmp/issues.json
    python3 scripts/feedback_from_issues.py /tmp/issues.json

Writes data/feedback_queue.json: per course, how many DIFFERENT people reported it and what kind of problem.
The app shows "Reported by learners, being re-checked" on a course once 2+ different people reported it,
and the weekly digest lists the queue so a person checks the official page first.

What it never does: change a number, a date or a verification status; store a GitHub username (only a salted,
one-way hash is used to count distinct reporters, and only the count is written); copy links or personal details.
Issues are untrusted text: size-capped, normalised, and only known fields are read."""
import hashlib, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mz_common as C

MAX_ISSUES = 500
MAX_BODY = 8000
FLAG_AT = 2   # distinct reporters before the app shows a "being re-checked" note
KINDS = [  # first match wins; the app's report form writes these exact words
    ('aps_wrong', r'\baps\b'),
    ('subject_wrong', r'subject|maths|mathematics|english|science|level\s*\d'),
    ('course_closed', r'closed|not offered|no longer|discontinued|full'),
    ('date_wrong', r'date|deadline|clos(?:e|ing) on'),
    ('link_broken', r'link|404|page not found|broken'),
]
PID_RE = re.compile(r'programme id:\s*([A-Za-z0-9_\-.]{3,80})', re.I)


def section(body, label):
    """Text under '### <label>' in a GitHub issue-form body, or ''."""
    m = re.search(r'^###\s*' + re.escape(label) + r'[^\n]*\n+(.*?)(?=^###\s|\Z)', body, re.S | re.M)
    if not m:
        return ''
    v = m.group(1).strip()
    return '' if v == '_No response_' else v


def kind_of(text):
    low = text.lower()
    for k, rx in KINDS:
        if re.search(rx, low):
            return k
    return 'other'


def known_programmes():
    cat = C.load(C.path('catalogue.json'))
    out = {}
    for inst in cat.get('institutions', []):
        for p in inst.get('programmes', []) or []:
            if p.get('id'):
                out[str(p['id'])] = str(inst.get('id', ''))
    return out


def reporter_key(issue, salt):
    who = str(((issue.get('user') or {}).get('id')) or (issue.get('user') or {}).get('login') or issue.get('number'))
    return hashlib.sha256((salt + ':' + who).encode('utf-8')).hexdigest()[:16]


def build(issues, programmes, salt='mz-feedback-v1'):
    items, unmatched = {}, 0
    for iss in (issues or [])[:MAX_ISSUES]:
        if not isinstance(iss, dict) or iss.get('pull_request') is not None or iss.get('state', 'open') != 'open':
            continue
        title = C.normalize_for_security(str(iss.get('title', '')))[:200]
        if not title.lower().startswith('data:'):
            continue
        body = C.normalize_for_security(str(iss.get('body') or ''))[:MAX_BODY]
        wrong = section(body, 'What is wrong')
        m = PID_RE.search(body)
        pid = m.group(1) if m else ''
        if pid not in programmes:
            unmatched += 1
            continue
        it = items.setdefault(pid, {'programmeId': pid, 'institutionId': programmes[pid], 'reporters': set(), 'issues': [], 'kinds': {}, 'firstReported': None})
        it['reporters'].add(reporter_key(iss, salt))
        num = iss.get('number')
        if isinstance(num, int) and num not in it['issues']:
            it['issues'].append(num)
        k = kind_of(wrong or title)
        it['kinds'][k] = it['kinds'].get(k, 0) + 1
        day = str(iss.get('created_at', ''))[:10]
        if re.fullmatch(r'\d{4}-\d{2}-\d{2}', day) and (not it['firstReported'] or day < it['firstReported']):
            it['firstReported'] = day
    out = []
    for it in items.values():
        n = len(it.pop('reporters'))
        it['reports'] = n
        it['flag'] = n >= FLAG_AT
        it['issues'] = sorted(it['issues'])[:20]
        out.append(it)
    out.sort(key=lambda x: (-x['reports'], x['programmeId']))
    return {'schemaVersion': 1, 'generatedAt': C.today().isoformat(), 'flagAt': FLAG_AT,
            'note': 'Learner reports waiting for a person to check the official page. Nothing here changes any number or status.',
            'items': out[:400], 'unmatchedReports': unmatched}


def main(argv):
    if len(argv) != 1:
        print('usage: feedback_from_issues.py issues.json', file=sys.stderr)
        return 2
    try:
        with open(argv[0], encoding='utf-8') as f:
            raw = f.read(5 * 1024 * 1024)
        issues = json.loads(raw)
    except (OSError, ValueError) as e:
        print('could not read issues: %s' % e, file=sys.stderr)
        return 1
    if not isinstance(issues, list):
        print('expected a JSON list of issues', file=sys.stderr)
        return 1
    q = build(issues, known_programmes(), os.environ.get('MZ_FEEDBACK_SALT', 'mz-feedback-v1'))
    changed = C.write_if_changed(C.path('feedback_queue.json'), q)
    flagged = sum(1 for x in q['items'] if x['flag'])
    print('feedback queue: %d courses reported, %d flagged for re-check, %d reports without a known course id%s'
          % (len(q['items']), flagged, q['unmatchedReports'], '' if changed else ' (unchanged)'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
