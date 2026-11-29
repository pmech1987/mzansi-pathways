#!/usr/bin/env python3
"""v135 regression guard: ensure all data-writing GitHub Actions workflows rebuild
js/catalogue_data.js and data/data_manifest.json before autonomous_ops.py (SRI)
and commit js/catalogue_data.js so automated prospectus runs reach the live PWA."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent

def check_order(text: str, steps: list[str], label: str) -> None:
    pos = -1
    for s in steps:
        idx = text.find(s)
        assert idx != -1, f"{label}: missing required command `{s}`"
        assert idx > pos, f"{label}: `{s}` must appear after previous build step"
        pos = idx

def main() -> int:
    pp = (ROOT / '.github/workflows/prospectus-pipeline.yml').read_text(encoding='utf-8')
    check_order(pp, [
        'python3 scripts/build_catalogue.py',
        'python3 scripts/build_data_manifest.py',
        'python3 scripts/refresh_data.py',
        'python3 scripts/autonomous_ops.py',
        'js/catalogue_data.js',
    ], 'prospectus-pipeline.yml')

    dr = (ROOT / '.github/workflows/data-refresh.yml').read_text(encoding='utf-8')
    check_order(dr, [
        'python3 scripts/build_catalogue.py',
        'python3 scripts/build_data_manifest.py',
        'python3 scripts/autonomous_ops.py',
    ], 'data-refresh.yml')

    cs = (ROOT / '.github/workflows/community-submissions.yml').read_text(encoding='utf-8')
    check_order(cs, [
        'python3 scripts/build_catalogue.py',
        'python3 scripts/build_data_manifest.py',
        'python3 scripts/autonomous_ops.py',
        'js/catalogue_data.js',
    ], 'community-submissions.yml')

    print('PASS: all 3 data-writing workflows rebuild catalogue_data.js + data_manifest.json before SRI and publish cleanly')
    return 0

if __name__ == '__main__':
    sys.exit(main())
