#!/usr/bin/env python3
"""Restore drill: proves a backup can really be restored. Run weekly by CI; safe to run any time.

    python3 scripts/backup_drill.py

Works on a THROWAWAY COPY of data/: makes a backup, damages the copy (deletes one file, corrupts another),
restores the backup, then checks every file is byte-for-byte identical and every .json parses.
A backup you have never restored is a hope, not a backup. Exit 0 = the drill passed.
"""
import hashlib, json, os, shutil, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mz_common as C
import backup_data as B


def tree_hashes(root):
    out = {}
    for dp, _, fs in os.walk(root):
        for f in fs:
            if f.endswith(('.tmp', '.part')):
                continue
            p = os.path.join(dp, f)
            with open(p, 'rb') as fh:
                out[os.path.relpath(p, root)] = hashlib.sha256(fh.read()).hexdigest()
    return out


def run():
    """Returns (ok, message). Never touches the real data/ or backups/ folders."""
    real_root, real_data = C.ROOT, C.DATA
    tmp = tempfile.mkdtemp(prefix='mz-drill-')
    try:
        shutil.copytree(real_data, os.path.join(tmp, 'data'))
        C.ROOT, C.DATA = tmp, os.path.join(tmp, 'data')
        before = tree_hashes(C.DATA)
        if len(before) < 5:
            return False, 'data/ looks empty (%d files): nothing worth backing up' % len(before)
        archive = B.make('drill')
        if not B.verify(archive):
            return False, 'fresh backup failed its own checksum'
        names = sorted(before)
        os.unlink(os.path.join(C.DATA, names[0]))                       # simulate a deleted file
        with open(os.path.join(C.DATA, names[-1]), 'w', encoding='utf-8') as f:
            f.write('{ corrupted')                                      # simulate a damaged file
        B.restore(archive)
        after = tree_hashes(C.DATA)
        if before != after:
            diff = sorted(set(before) ^ set(after) | {k for k in before if k in after and before[k] != after[k]})
            return False, 'restore did not reproduce the data exactly: %s' % ', '.join(diff[:5])
        for rel in after:
            if rel.endswith('.json'):
                with open(os.path.join(C.DATA, rel), encoding='utf-8') as f:
                    json.load(f)
        return True, 'restore drill passed: %d files restored byte-for-byte' % len(after)
    except Exception as e:
        return False, 'restore drill crashed: %s: %s' % (type(e).__name__, e)
    finally:
        C.ROOT, C.DATA = real_root, real_data
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ok, msg = run()
    print(('OK   ' if ok else 'FAIL ') + msg)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
