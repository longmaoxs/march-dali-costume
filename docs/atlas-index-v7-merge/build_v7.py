#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R21-W1 · v6 → v7 总合并

步骤：
 1) 载入 v6 基线（records-v6 / coverage-v6 / locations-v6）
 2) 九路适配 → 新记录（判重、族属、落位、计入）
 3) 合出 records-v7.csv
 4) 重建覆盖矩阵 coverage-v7 / locations-v7 / stats-v7 / v6-v7-diff
"""
import csv, json, os, re, collections, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adapters as A

IDX = A.IDX
OUT = IDX + '/docs/atlas-index-v7-merge'
V6 = IDX + '/docs/atlas-index-v6-coverage'

V6_COLS = list(A.rd(V6 + '/records-v6.csv')[0].keys())
ADD_COLS = ['unit_type', 'unit_level', 'src_url', 'source_group', 'recall_value',
            'recall_note', 'net_new', 'count_reason', 'errata', 'verify_note']
ALL_COLS = V6_COLS + ADD_COLS


def blank_row():
    return {k: '' for k in ALL_COLS}


def main():
    v6 = A.rd(V6 + '/records-v6.csv')
    for r in v6:
        r['unit_type'] = 'image' if r['asset_state'] == 'has_sha256' else 'image-url'
        r['unit_level'] = 'frame'
        r['src_url'] = ''
        r['source_group'] = r['lane']
        r['recall_value'] = 'no'
        r['recall_note'] = ''
        r['net_new'] = '0'
        r['count_reason'] = 'v6 基线（R21 未改判）'
        r['errata'] = ''
        r['verify_note'] = ''

    sha_set = set(r['sha256'] for r in v6 if r['sha256'])
    sha_map = {r['sha256']: r['row_uid'] for r in v6 if r['sha256']}

    adapters = [A.a_sp20(), A.a_ws20(), A.a_dnsuit(), A.a_objectsizes(), A.a_silver(),
                A.a_mourning(), A.a_accessories(), A.a_benzhu(sha_set, sha_map),
                A.a_contemporary(), A.a_baishuyi()]

    new_rows = []
    for batch in adapters:
        for d in batch:
            row = blank_row()
            row.update({
                'row_uid': '%s#1' % d['rec_id'],
                'round': 'R21', 'record_id': d['rec_id'], 'lane': d['lane'],
                'locality_raw': '|'.join([x for x in [d['c'], d.get('t', ''), d.get('v', ''), d.get('s', '')] if x]),
                'v3_location_key': '', 'county': d['c'], 'town': d.get('t', ''),
                'village': d.get('v', ''), 'site': d.get('s', ''),
                'location_key': d['key'], 'fallback_level': d['lvl'],
                'placement_rule': d['rule'], 'basis': d['kind'],
                'placement_note': d.get('pnote', ''),
                'occasion': d['occ'], 'occasion_raw': d['occ'],
                'age_band': d['age'], 'age_raw': '未注',
                'angle': d['angle'], 'angle_raw': '未注',
                'grade': d['grade'], 'grade_source': d['gsource'],
                'counted': str(d['counted']),
                'sha256': d.get('sha256', ''), 'image_key': '', 'dhash': '',
                'asset_state': 'has_sha256' if d.get('sha256') else 'no_asset',
                'dedup_basis': d.get('dup_reason', '') if d.get('dup_of') else '',
                'dup_of': d.get('dup_of', ''), 'branch_id': d.get('group', ''),
                'kind': d['kind'],
                'ethnic_tier': d['tier'], 'ethnic_tier_label': A.ETH_LABEL[d['tier']],
                'ethnic_basis': d['ebasis'],
                'ethnic_bucket': A.BUCKET[d['tier']] if d['counted'] else '不计入',
                'counted_bai': '1' if (d['counted'] and A.BUCKET[d['tier']] in ('白族可用', '白族可用（推定）')) else '0',
                'matrix_state': '入格' if (d['counted'] and d['key'] and A.BUCKET[d['tier']] in ('白族可用', '白族可用（推定）')) else '不入格',
                'readmitted_1947': 'no',
                'audit_bucket': A.BUCKET[d['tier']] if d['counted'] else '不计入',
                'audit_note': d.get('counted_reason', ''),
                'unit_type': d['unit_type'], 'unit_level': d.get('unit_level', ''),
                'src_url': d.get('url', ''), 'source_group': d.get('group', ''),
                'recall_value': d.get('recall', 'no'), 'recall_note': d.get('recall_note', ''),
                'net_new': '0', 'count_reason': d.get('counted_reason', ''),
                'errata': '', 'verify_note': '',
            })
            # 净新：计入 且 非判重 且 未被 override 归零
            ov = d.get('net_override', None)
            netnew = 1 if (d['counted'] and not d.get('dup_of') and ov != 0) else 0
            if ov == 0 and not d.get('dup_of'):
                netnew = 0
            row['net_new'] = str(netnew)
            new_rows.append(row)

    all_rows = v6 + new_rows
    with open(OUT + '/records-v7.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=ALL_COLS, lineterminator='\n')
        w.writeheader()
        for r in all_rows:
            w.writerow({k: r.get(k, '') for k in ALL_COLS})

    # ---------------- 覆盖矩阵重建 --------------
    cov6 = A.rd(V6 + '/coverage-v6.csv')
    img = collections.Counter()
    txt = collections.Counter()
    for r in all_rows:
        if r['counted_bai'] != '1' or r['matrix_state'] != '入格':
            continue
        cell = (r['location_key'], r['occasion'], r['age_band'], r['angle'])
        if r['unit_type'].startswith('image'):
            img[cell] += 1
        else:
            txt[cell] += 1

    grades = collections.defaultdict(lambda: collections.Counter())
    rounds = collections.defaultdict(set)
    for r in all_rows:
        if r['matrix_state'] != '入格' or r['counted_bai'] != '1':
            continue
        cell = (r['location_key'], r['occasion'], r['age_band'], r['angle'])
        grades[cell][r['grade']] += 1
        rounds[cell].add(r['round'])

    cov7 = []
    for c in cov6:
        cell = (c['location_key'], c['occasion'], c['age_band'], c['angle'])
        n_img = img.get(cell, 0)
        n_txt = txt.get(cell, 0)
        st = 'zero' if (n_img + n_txt) == 0 else 'filled'
        st_img = 'zero' if n_img == 0 else 'filled'
        cov7.append(dict(
            county=c['county'], town=c['town'], village=c['village'], site=c['site'],
            location_key=c['location_key'], fallback_level=c['fallback_level'],
            out_of_prefecture=c['out_of_prefecture'], occasion=c['occasion'],
            age_band=c['age_band'], angle=c['angle'],
            net_new_count=n_img, net_new_count_v6=int(c['net_new_count']),
            net_new_count_v5=int(c['net_new_count_v5']), delta=n_img - int(c['net_new_count']),
            text_count=n_txt, text_count_v6=0, text_delta=n_txt,
            grade_A=grades[cell]['A'], grade_B=grades[cell]['B'],
            grade_C=grades[cell]['C'], grade_D=grades[cell]['D'],
            rounds=(';'.join(sorted(rounds[cell])) if rounds[cell] else c['rounds']),
            cell_state=st, cell_state_v6=c['cell_state'],
            cell_state_image=st_img, state_change=('新填' if (st == 'filled' and c['cell_state'] == 'zero') else
                                                  ('回零' if (st == 'zero' and c['cell_state'] == 'filled') else '不变')),
            bai_share=c['bai_share'],
        ))
    with open(OUT + '/coverage-v7.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(cov7[0].keys()), lineterminator='\n')
        w.writeheader()
        w.writerows(cov7)

    # ---------------- 地点表 --------------
    loc6 = A.rd(V6 + '/locations-v6.csv')
    loc7 = []
    for x in loc6:
        k = x['location_key']
        im = sum(v for (key, o, ag, an), v in img.items() if key == k)
        tx = sum(v for (key, o, ag, an), v in txt.items() if key == k)
        cell_any = sum(1 for c in cov7 if c['location_key'] == k and c['cell_state'] == 'filled')
        cell_img = sum(1 for c in cov7 if c['location_key'] == k and c['cell_state_image'] == 'filled')
        loc7.append(dict(
            county=x['county'], town=x['town'], village=x['village'], site=x['site'],
            fallback_level=x['fallback_level'], location_key=k,
            out_of_prefecture=x['out_of_prefecture'],
            images_v5=x['images_v5'], images_v6=x['images_v6'], images_v7=im,
            images_bai=im,
            cells_evidenced_v5=x['cells_evidenced_v5'], cells_evidenced_v6=x['cells_evidenced_v6'],
            cells_evidenced_v7=cell_any, cells_image_v7=cell_img,
            cells_delta_any=cell_any - int(x['cells_evidenced_v6']),
            blocks_v5=x['blocks_v5'], blocks_v6=x['blocks_v6'],
            blocks_v7=sum(1 for c in cov7 if c['location_key'] == k and c['cell_state'] == 'filled'
                          and c['occasion'] == '未注' and c['age_band'] == '未标'),
            grade_A=x['grade_A'], grade_B=x['grade_B'], grade_C=x['grade_C'], grade_D=x['grade_D'],
            text_units=tx, registered_in=x['registered_in'], zero_target=x['zero_target'],
        ))
    with open(OUT + '/locations-v7.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(loc7[0].keys()), lineterminator='\n')
        w.writeheader()
        w.writerows(loc7)

    return v6, new_rows, all_rows, cov7, loc7, cov6


if __name__ == '__main__':
    v6, new_rows, all_rows, cov7, loc7, cov6 = main()
    print('v6 rows', len(v6), 'new rows', len(new_rows), 'v7 rows', len(all_rows))
    c = collections.Counter((r['unit_type'], r['counted']) for r in new_rows)
    print('new by unit/counted:', dict(c))
    print('net_new new rows:', sum(int(r['net_new']) for r in new_rows))
