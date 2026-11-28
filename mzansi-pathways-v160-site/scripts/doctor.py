#!/usr/bin/env python3
"""One-command health check of YOUR computer and the project. Read-only. Never prints secret values.

    python3 scripts/doctor.py            # friendly report
    python3 scripts/doctor.py --strict   # exit 1 on any FAIL (WARN never fails)

FAIL = something needed is missing. WARN = optional, but you lose a feature.
"""
import glob, importlib.util, json, os, re, shutil, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def have_mod(name):
    return importlib.util.find_spec(name) is not None


def tool_version(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return (r.stdout or r.stderr).strip().split('\n')[0][:60]
    except Exception:
        return ''


def checks(root=ROOT, env=None):
    env = os.environ if env is None else env
    out = []
    add = lambda level, name, msg: out.append((level, name, msg))
    v = sys.version_info
    add('OK' if v >= (3, 9) else 'FAIL', 'Python', '%d.%d.%d%s' % (v[0], v[1], v[2], '' if v >= (3, 9) else ' (need 3.9 or newer)'))
    add('OK' if shutil.which('git') else 'FAIL', 'git', tool_version(['git', '--version']) or 'not found')
    add('OK' if shutil.which('node') else 'WARN', 'Node', tool_version(['node', '--version']) or 'not found (browser-logic tests are skipped)')
    for mod, why in (('pypdf', 'reads prospectus PDFs'), ('reportlab', 'builds test PDFs'), ('PIL', 'logo/icon script'), ('yaml', 'checks workflow files')):
        add('OK' if have_mod(mod) else 'WARN', 'py:' + mod, 'installed' if have_mod(mod) else 'missing (%s): pip install -r requirements.txt' % why)
    for t, why in (('pdftotext', 'poppler-utils: second PDF reader'), ('tesseract', 'reads scanned pages')):
        add('OK' if shutil.which(t) else 'WARN', t, 'found' if shutil.which(t) else 'missing (%s)' % why)
    keys = [k for k in ('GEMINI_API_KEY', 'ANTHROPIC_API_KEY') if env.get(k)]
    add('OK', 'AI key (this computer)', ('set: ' + ', '.join(keys) + ' (value hidden). Test it: python3 scripts/check_ai_key.py') if keys else 'none set here (fine: the key lives in GitHub Secrets)')
    try:
        pause = json.load(open(os.path.join(root, 'data', 'automation_pause.json'), encoding='utf-8'))
        add('WARN' if pause.get('paused') else 'OK', 'Bots', 'PAUSED (kill switch is on)' if pause.get('paused') else 'running')
    except Exception:
        add('FAIL', 'Bots', 'data/automation_pause.json is missing or unreadable')
    bk = sorted(glob.glob(os.path.join(root, 'backups', 'data-*.tar.gz')))
    if bk:
        age = (time.time() - os.path.getmtime(bk[-1])) / 86400
        add('OK' if age < 14 else 'WARN', 'Newest local backup', '%.0f day(s) old' % age)
    else:
        add('WARN', 'Newest local backup', 'none here (CI keeps 30-day and 90-day copies; run scripts/backup_data.py for a local one)')
    try:
        sw = re.search(r"mzansi-pathways-v(\d+)", open(os.path.join(root, 'sw.js'), encoding='utf-8').read()).group(1)
        cl = max(int(m.group(1)) for f in os.listdir(root) for m in [re.match(r'CHANGELOG_v(\d+)\.md$', f)] if m)
        add('OK' if int(sw) == cl else 'FAIL', 'Release', 'service worker v%s, newest changelog v%d%s' % (sw, cl, '' if int(sw) == cl else ' (mismatch: run scripts/new_version.py)'))
    except Exception as e:
        add('FAIL', 'Release', 'could not read sw.js / changelogs: %s' % type(e).__name__)
    return out


def main(argv):
    res = checks()
    for level, name, msg in res:
        print('%-4s %-22s %s' % (level, name, msg))
    fails = sum(1 for r in res if r[0] == 'FAIL')
    print('\n%d fail, %d warn. %s' % (fails, sum(1 for r in res if r[0] == 'WARN'), 'Next: python3 scripts/verify_release.py' if not fails else 'Fix the FAIL lines first.'))
    return 1 if (fails and '--strict' in argv) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
