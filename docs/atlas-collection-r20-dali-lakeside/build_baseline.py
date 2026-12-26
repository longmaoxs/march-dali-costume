#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the dedup baseline for r20-dali-lakeside.

Harvests every 64-hex SHA256 and every 16-hex dHash plus every media URL from the
sibling atlas workspaces' CSVs (all earlier rounds, atlas-index-v2b image-ledger,
atlas-index-v4-coverage records). Writes baseline.json / baseline.csv into build/.
Standard library only. Nothing is written outside this round directory.
"""
import csv, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../../..'))  # march-dali-costume/
BUILD = os.path.join(HERE, 'build')
REPO = os.path.abspath(os.path.join(HERE, '../..'))

CANDIDATE_ROOTS = [
    os.path.join(ROOT, 'atlas-collection'),
    os.path.join(ROOT, 'atlas-index-r2'),
    os.path.join(ROOT, 'atlas-evidence-index'),
    os.path.join(ROOT, 'atlas-form-pilot'),
    os.path.join(ROOT, 'atlas-overseas-r8'),
    os.path.join(ROOT, 'atlas-texts-r8'),
    os.path.join(ROOT, 'atlas-archive-r8'),
    os.path.join(ROOT, 'atlas-r20-eryuan'),
    os.path.join(ROOT, 'atlas-r20-film'),
    os.path.join(ROOT, 'atlas-r20-nianhua'),
    os.path.join(ROOT, 'atlas-r20-torch'),
    os.path.join(ROOT, 'jinhua-atlas-pilot'),
    os.path.join(ROOT, 'jinhua-lane-academic'),
    os.path.join(ROOT, 'jinhua-lane-gov'),
    os.path.join(ROOT, 'jinhua-lane-overseas'),
    os.path.join(ROOT, 'jinhua-lane-ugc'),
    REPO,
]

HEX64 = re.compile(r'^[0-9a-f]{64}$')
HEX16 = re.compile(r'^[0-9a-f]{16}$')
URLF = re.compile(r'^https?://')


def harvest():
    sha, dh, url = set(), set(), set()
    for base in CANDIDATE_ROOTS:
        if not os.path.isdir(base):
            continue
        for path in glob.glob(os.path.join(base, '**', '*.csv'), recursive=True):
            if os.sep + '.git' + os.sep in path or '/build/' in path:
                continue
            try:
                with open(path, newline='', encoding='utf-8', errors='replace') as fh:
                    rd = csv.DictReader(fh)
                    if not rd.fieldnames:
                        continue
                    for row in rd:
                        for f, v in row.items():
                            if not v or not isinstance(v, str):
                                continue
                            v = v.strip().lower()
                            if HEX64.match(v):
                                sha.add(v)
                            elif HEX16.match(v):
                                dh.add(v)
                            elif URLF.match(v) and len(v) < 400:
                                url.add(v)
            except Exception as exc:  # noqa: BLE001
                print('skip', path, exc, file=sys.stderr)
    return sha, dh, url


def main():
    os.makedirs(BUILD, exist_ok=True)
    sha, dh, url = harvest()
    json.dump({'sha': sorted(sha), 'dhash': sorted(dh), 'url': sorted(url)},
              open(os.path.join(BUILD, 'baseline.json'), 'w', encoding='utf-8'))
    print('sha256', len(sha), 'dhash64', len(dh), 'url', len(url))


if __name__ == '__main__':
    main()
