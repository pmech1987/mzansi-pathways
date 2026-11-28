#!/usr/bin/env python3
"""Start a new release the safe way.

    python3 scripts/new_version.py 141

Bumps the service-worker cache name (so learners get the new app) and creates a CHANGELOG_v141.md stub.
Then: make your change, add a test, run  python3 scripts/verify_release.py.
The health audit fails if sw.js and the newest changelog ever disagree.
"""
import os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
STUB = """# Changelog — Mzansi Pathways v{n} (TITLE)

## Fixed & Improved
1. **WHAT (`file`):** why it mattered, how it was fixed.

## Tests & Release
- Test: `scripts/test_v{n}_*.py` (listed in `scripts/run_all_checks.py`)
- `sw.js` -> `mzansi-pathways-v{n}`; `python3 scripts/verify_release.py` says RELEASE READY
"""


def current(root=ROOT):
    with open(os.path.join(root, 'sw.js'), encoding='utf-8') as f:
        m = re.search(r"const\s+CACHE\s*=\s*'mzansi-pathways-v(\d+)'", f.read())
    if not m:
        raise ValueError("sw.js has no CACHE = 'mzansi-pathways-vNNN'")
    return int(m.group(1))


def bump(n, root=ROOT):
    """Returns a list of what was done. Refuses to go backwards or to skip a clean state."""
    cur = current(root)
    if n <= cur:
        raise ValueError('new version v%d must be higher than the current v%d' % (n, cur))
    p = os.path.join(root, 'sw.js')
    with open(p, encoding='utf-8') as f:
        s = f.read()
    s = s.replace("mzansi-pathways-v%d" % cur, "mzansi-pathways-v%d" % n, 1)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)
    done = ['sw.js cache v%d -> v%d' % (cur, n)]
    cl = os.path.join(root, 'CHANGELOG_v%d.md' % n)
    if not os.path.exists(cl):
        with open(cl, 'w', encoding='utf-8', newline='\n') as f:
            f.write(STUB.format(n=n))
        done.append('created CHANGELOG_v%d.md (fill in the title and the list)' % n)
    return done


def main(argv):
    if len(argv) != 1 or not argv[0].lstrip('v').isdigit():
        print('usage: python3 scripts/new_version.py 141', file=sys.stderr)
        return 2
    try:
        for line in bump(int(argv[0].lstrip('v'))):
            print('OK   ' + line)
    except ValueError as e:
        print('FAIL ' + str(e), file=sys.stderr)
        return 1
    print('Next: make the change, add a test, then python3 scripts/verify_release.py')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
