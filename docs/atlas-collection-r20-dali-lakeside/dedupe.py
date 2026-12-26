#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Deduplicate this round's candidates against the whole-repo baseline.

Also compares candidates against each other (in-round duplicates). Writes
dedup.csv. No network. Nothing deleted.
"""
import csv, glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, 'build')


def bits(x):
    return bin(x).count('1')


def main():
    base = json.load(open(os.path.join(BUILD, 'baseline.json'), encoding='utf-8'))
    bsha, bd, burl = set(base['sha']), set(base['dhash']), set(base['url'])
    rows, seen_sha, seen_dh = [], {}, {}
    for path in sorted(glob.glob(os.path.join(BUILD, 'candidates', '*.csv'))):
        for r in csv.DictReader(open(path, encoding='utf-8')):
            sha, dh, url = r['sha256'].lower(), r['sha_dhash'].lower(), r['media_url']
            verdict, note = 'unique', ''
            if sha in bsha:
                verdict, note = 'dup_sha_baseline', 'sha256 命中历史轮次'
            else:
                dhv = int(dh, 16)
                near = [b for b in bd if bits(int(b, 16) ^ dhv) <= 6]
                if near:
                    verdict, note = 'dup_dhash_baseline', 'dHash 距离<=6 于基线 %s' % near[0]
                elif url in burl:
                    verdict, note = 'dup_url_baseline', '媒体 URL 命中历史轮次'
                elif sha in seen_sha:
                    verdict, note = 'dup_sha_inround', '同轮重复 %s' % seen_sha[sha]
                else:
                    for o, d in seen_dh.items():
                        if bits(int(o, 16) ^ dhv) <= 6:
                            verdict, note = 'dup_dhash_inround', '同轮近似 %s' % d
                            break
            if verdict == 'unique':
                seen_sha[sha] = r['cand_id']
                seen_dh[dh] = r['cand_id']
            rows.append({
                'cand_id': r['cand_id'], 'slug': r['slug'], 'village_page': r['page_url'],
                'media_url': r['media_url'], 'sha256': sha, 'sha_dhash': dh,
                'pixel_size': r['pixel_size'], 'bytes': r['bytes'],
                'verdict': verdict, 'note': note, 'path': r['path'],
            })
    out = os.path.join(HERE, 'dedup.csv')
    with open(out, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['cand_id', 'slug', 'village_page', 'media_url', 'sha256',
                                           'sha_dhash', 'pixel_size', 'bytes', 'verdict', 'note', 'path'])
        w.writeheader()
        w.writerows(rows)
    print('candidates', len(rows))
    from collections import Counter
    print(Counter(r['verdict'] for r in rows))


if __name__ == '__main__':
    main()
