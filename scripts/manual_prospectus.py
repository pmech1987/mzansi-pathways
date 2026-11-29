#!/usr/bin/env python3
"""Use an official prospectus PDF that a person downloaded by hand (for sites that block bots or only show a flipbook).

Put two files in inbox/prospectus/:
    vut_2027.pdf          the PDF exactly as downloaded from the institution's own website
    vut_2027.source.txt   one line: the https address on the institution's site where you got it

    python3 scripts/manual_prospectus.py           # check the files and explain any problem
    python3 scripts/manual_prospectus.py --args    # print id=path for run_pipeline.py --pdf (used by the workflow)

A file is used only if: the institution id is known, the year is sensible, the source address is https AND on that
institution's official site, the file really is a PDF under 140 MB, and its first pages mention the intake year.
The SHA-256 is written to reports/manual_prospectus.md so anyone can check it is the same file the site publishes.
This never makes anything verified by itself: the normal 15 checks and two reviewers still apply."""
import glob, hashlib, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mz_common as C
from pipeline_verify import same_site

INBOX = os.path.join(C.ROOT, 'inbox', 'prospectus')
MAX_BYTES = 140 * 1024 * 1024


def _first_pages_text(path, n=4):
    try:
        from pypdf import PdfReader
        r = PdfReader(path)
        return ' '.join((r.pages[i].extract_text() or '') for i in range(min(n, len(r.pages))))
    except Exception:
        return ''


def check(path, institutions, read_text=_first_pages_text):
    """Return (institution_id, year, sha256) or raise ValueError with a plain reason."""
    base = os.path.basename(path)
    m = re.fullmatch(r'([a-z0-9_]{2,40})_(20\d\d)\.pdf', base)
    if not m:
        raise ValueError('name it <institution>_<year>.pdf, for example vut_2027.pdf')
    iid, year = m.group(1), int(m.group(2))
    inst = institutions.get(iid)
    if not inst:
        raise ValueError('unknown institution id "%s" (see data/institutions.json)' % iid)
    if not 2024 <= year <= 2040:
        raise ValueError('year %d looks wrong' % year)
    side = path[:-4] + '.source.txt'
    if not os.path.isfile(side):
        raise ValueError('add %s with the official https address you downloaded it from' % os.path.basename(side))
    url = C.read_text(side).strip().splitlines()[0].strip() if C.read_text(side).strip() else ''
    if not C.https_ok(url):
        raise ValueError('the source address must start with https://')
    if not same_site(url, inst.get('officialUrl', '')):
        raise ValueError('the source address is not on %s, the official site' % inst.get('officialUrl', '?'))
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError('file is larger than 140 MB')
    with open(path, 'rb') as f:
        head = f.read(1024)
        if b'%PDF' not in head:
            raise ValueError('this is not a PDF (maybe a saved web page)')
        f.seek(0)
        h = hashlib.sha256()
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    text = read_text(path)
    if text and str(year) not in text and str(year - 1) + '/' + str(year)[2:] not in text:
        raise ValueError('the first pages do not mention %d; is this the right year?' % year)
    return iid, year, h.hexdigest(), url


def main(argv):
    insts = {i['id']: i for i in C.load(C.path('institutions.json')).get('institutions', [])} if os.path.exists(C.path('institutions.json')) else {}
    files = sorted(glob.glob(os.path.join(INBOX, '*.pdf')))
    ok, lines = [], ['# Hand-downloaded prospectus PDFs', '', 'Checked %s. Rows read from these files still need the normal checks and two reviewers.' % C.today().isoformat(), '']
    for p in files:
        try:
            iid, year, sha, url = check(p, insts)
            ok.append('%s=%s' % (iid, os.path.relpath(p, C.ROOT)))
            lines.append('- OK `%s` %d from %s (SHA-256 `%s`)' % (iid, year, url, sha))
        except ValueError as e:
            lines.append('- SKIPPED `%s`: %s' % (os.path.basename(p), e))
            print('manual prospectus skipped: %s: %s' % (os.path.basename(p), e), file=sys.stderr)
    if files:
        os.makedirs(os.path.join(C.ROOT, 'reports'), exist_ok=True)
        C.write_atomic(os.path.join(C.ROOT, 'reports', 'manual_prospectus.md'), '\n'.join(lines) + '\n')
    if '--args' in argv:
        for a in ok:
            print(a)
    else:
        print('\n'.join(lines[4:]) if files else 'No PDFs in inbox/prospectus/.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
