#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v7 统计与对账：stats-v7.json + v6-v7-diff.csv（逐格同键 + 汇总行）"""
import csv, json, collections, os

OUT = os.path.dirname(os.path.abspath(__file__))
V6 = OUT + '/../atlas-index-v6-coverage'


def rd(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


rec = rd(OUT + '/records-v7.csv')
cov = rd(OUT + '/coverage-v7.csv')
cov6 = rd(V6 + '/coverage-v6.csv')
loc = rd(OUT + '/locations-v7.csv')
s6 = json.load(open(V6 + '/stats-v6.json'))
new = [r for r in rec if r['round'] == 'R21']
base = [r for r in rec if r['round'] != 'R21']

# ---------------- 逐格同键对账 ----------------
key = lambda c: (c['location_key'], c['occasion'], c['age_band'], c['angle'])
K6 = {key(c) for c in cov6}
K7 = {key(c) for c in cov}
assert K6 == K7, 'cell key universe changed: %d vs %d' % (len(K6), len(K7))

v6_filled = {key(c) for c in cov6 if c['cell_state'] == 'filled'}
img_filled = {key(c) for c in cov if c['cell_state_image'] == 'filled'}
any_filled = {key(c) for c in cov if c['cell_state'] == 'filled'}
lost = v6_filled - img_filled
new_text_cells = any_filled - v6_filled
new_img_cells = img_filled - v6_filled

lvl6 = collections.Counter(c['fallback_level'] for c in cov6 if c['cell_state'] == 'filled')
lvl_img = collections.Counter(c['fallback_level'] for c in cov if c['cell_state_image'] == 'filled')
lvl_any = collections.Counter(c['fallback_level'] for c in cov if c['cell_state'] == 'filled')
lvl5 = collections.Counter(c['fallback_level'] for c in cov6 if c['cell_state_v5'] == 'filled')

# 地点层级构成
loc_lvl = collections.Counter(x['fallback_level'] for x in loc)

# ---------------- 身份统计 ----------------
bucket = collections.Counter(r['ethnic_bucket'] for r in rec)
bucket_new = collections.Counter(r['ethnic_bucket'] for r in new)
bai = sum(1 for r in rec if r['counted_bai'] == '1')
bai_matrix = sum(1 for r in rec if r['matrix_state'] == '入格' and r['counted_bai'] == '1')
bai_unattr = bai - bai_matrix
bai_written = sum(1 for r in rec if r['ethnic_tier'].startswith('N1') and r['counted'] == '1')
bai_inferred = sum(1 for r in rec if r['ethnic_tier'] in ('P', 'L') and r['counted'] == '1')
net_new = sum(int(r['net_new']) for r in new)

lane_new = collections.Counter(r['lane'] for r in new if r['net_new'] == '1')
lane_rows = collections.Counter(r['lane'] for r in new)
lane_dup = collections.Counter(r['lane'] for r in new if r['counted'] == '0')

text_units_in = sum(1 for r in new if r['matrix_state'] == '入格' and r['unit_type'] != 'image')
img_units_in = sum(1 for r in rec if r['matrix_state'] == '入格' and r['unit_type'].startswith('image'))

text_cells = sum(1 for c in cov if int(c['text_count']) > 0)
text_cell_units = sum(int(c['text_count']) for c in cov)

stats = {
  'built_from': {
    'records_v6': 'docs/atlas-index-v6-coverage/records-v6.csv',
    'coverage_v6': 'docs/atlas-index-v6-coverage/coverage-v6.csv',
    'locations_v6': 'docs/atlas-index-v6-coverage/locations-v6.csv',
    'sources': {
      'sp20': 'atlas-r20-film/docs/atlas-collection-r20-village-gazetteer',
      'ws20': 'atlas-r20-film/docs/atlas-collection-r20-wenshi-ziliao',
      'dn': 'atlas-r20-film/docs/atlas-collection-r20-wenshi-ziliao/dn-suit.csv',
      'os': 'jinhua-lane-overseas/docs/atlas-collection-r20-object-sizes',
      'sv': 'atlas-r20-nianhua/docs/atlas-collection-r20-silver-weight',
      'mr': 'jinhua-lane-gov/docs/atlas-collection-r20-mourning-roles',
      'ac': 'atlas-archive-r8/docs/atlas-collection-r20-accessories',
      'bz': 'atlas-r20-heqing-benzhu/docs/atlas-collection-r20-heqing-jianchuan-benzhu',
      'cp': 'atlas-form-pilot/docs/atlas-texts-r20-contemporary-parts',
      'bs': 'atlas-overseas-r8/docs/atlas-collection-r20-baishuyi',
    },
  },
  'records_total': len(rec),
  'records_v6': len(base),
  'records_new_rows': len(new),
  'records_counted': sum(1 for r in rec if r['counted'] == '1'),
  'records_not_counted': sum(1 for r in rec if r['counted'] == '0'),
  'net_new': net_new,
  'net_new_by_lane': dict(lane_new),
  'new_rows_by_lane': dict(lane_rows),
  'new_rows_not_counted_by_lane': dict(lane_dup),
  'bucket': dict(bucket),
  'bucket_v6': dict(collections.Counter(r['ethnic_bucket'] for r in base)),
  'bucket_new': dict(bucket_new),
  'bai_total': bai,
  'bai_written': bai_written,
  'bai_inferred': bai_inferred,
  'bai_matrix': bai_matrix,
  'bai_unattributed': bai_unattr,
  'cells_total': len(cov),
  'cells_evidence_any': len(any_filled),
  'cells_evidence_image': len(img_filled),
  'cells_evidence_v6': len(v6_filled),
  'cells_evidence_v5': len([c for c in cov6 if c['cell_state_v5'] == 'filled']),
  'cells_new_by_text': len(new_text_cells),
  'cells_new_by_image': len(new_img_cells),
  'cells_lost': len(lost),
  'cell_keys_equal': len(K6) == len(K7),
  'text_cells': text_cells,
  'text_units_in_matrix': text_units_in,
  'image_units_in_matrix': img_units_in,
  'units_in_matrix': bai_matrix,
  'fill_any': {k: [v, {'village': 39712, 'town': 20128, 'county': 9792, 'site': 2720}[k],
                   round(v / {'village': 39712, 'town': 20128, 'county': 9792, 'site': 2720}[k] * 100, 2)]
               for k, v in lvl_any.items()},
  'fill_image': {k: [v, {'village': 39712, 'town': 20128, 'county': 9792, 'site': 2720}[k],
                     round(v / {'village': 39712, 'town': 20128, 'county': 9792, 'site': 2720}[k] * 100, 2)]
                 for k, v in lvl_img.items()},
  'fill_v6': {k: [v, {'village': 39712, 'town': 20128, 'county': 9792, 'site': 2720}[k],
                  round(v / {'village': 39712, 'town': 20128, 'county': 9792, 'site': 2720}[k] * 100, 2)]
              for k, v in lvl6.items()},
  'fill_v5': {k: [v, {'village': 39712, 'town': 20128, 'county': 9792, 'site': 2720}[k],
                  round(v / {'village': 39712, 'town': 20128, 'county': 9792, 'site': 2720}[k] * 100, 2)]
              for k, v in lvl5.items()},
  'locations': len(loc),
  'locations_by_level': dict(loc_lvl),
  'out_of_prefecture_locations': sum(1 for x in loc if x['out_of_prefecture'] == 'yes'),
  'avg_units_per_filled_cell': round(bai_matrix / len(any_filled), 2),
  'avg_images_per_filled_cell': round(img_units_in / len(any_filled), 2),
  'strict': 0, 'publishable': 0, 'ready': 0,
  'invariants': {
    'cell_keys_equal_72352': len(K6) == len(K7),
    'image_filled_village': lvl_img['village'],
    'image_filled_town': lvl_img['town'],
    'image_filled_county': lvl_img['county'],
    'image_filled_site': lvl_img['site'],
    'v6_image_filled_village': lvl6['village'],
    'v6_image_filled_town': lvl6['town'],
    'v6_image_filled_county': lvl6['county'],
    'v6_image_filled_site': lvl6['site'],
    'levels_unchanged': {
      'village': lvl_img['village'] == lvl6['village'],
      'town': lvl_img['town'] == lvl6['town'],
      'county': lvl_img['county'] == lvl6['county'],
      'site': lvl_img['site'] == lvl6['site'],
    },
    'locations_unchanged': len(loc) == 133,
  },
  'v6_ref': {
    'records_total': s6['records_total'],
    'bai_total': s6['bai_total'],
    'bai_matrix': s6['bai_matrix'],
    'cells_evidence': s6['cells_evidence'],
    'net_new': s6['net_new'],
  },
}
json.dump(stats, open(OUT + '/stats-v7.json', 'w'), ensure_ascii=False, indent=2)

# ---------------- v6-v7-diff.csv ----------------
diff_rows = []
for k in sorted(any_filled | v6_filled, key=lambda x: (x[0], x[1], x[2], x[3])):
    c7 = next(c for c in cov if key(c) == k)
    c6 = next(c for c in cov6 if key(c) == k)
    if int(c7['net_new_count']) == int(c6['net_new_count']) and int(c7['text_count']) == 0:
        continue
    diff_rows.append({
        'layer': 'cell',
        'location_key': k[0], 'fallback_level': c7['fallback_level'],
        'occasion': k[1], 'age_band': k[2], 'angle': k[3],
        'v6_count': c6['net_new_count'], 'v7_count': c7['net_new_count'],
        'delta_image': int(c7['net_new_count']) - int(c6['net_new_count']),
        'v7_text_count': c7['text_count'],
        'state_v6': c6['cell_state'], 'state_v7': c7['cell_state'],
        'state_change': c7['state_change'],
    })

summary = [
 ('records 总数', len(base), len(rec), len(new), '九路增行，v6 一行未删'),
 ('计入（counted=1）', stats['records_counted'] - sum(1 for r in new if r['counted'] == '1'),
  stats['records_counted'], sum(1 for r in new if r['counted'] == '1'), '新证据除判重／无原文依据者外计入'),
 ('净新（去重后）', 0, net_new, net_new, '本轮净新＝计入且非判重、非同源成套'),
 ('白族可用（写族名）', 761, bai_written, bai_written - 761, '新证据里原文明写白族者补入'),
 ('白族可用（地名推定）', 879, bai_inferred, bai_inferred - 879, '村／县落位推定'),
 ('白族可用合计', s6['bai_total'], bai, bai - s6['bai_total'], '两栏合计'),
 ('白族可用（入矩阵）', s6['bai_matrix'], bai_matrix, bai_matrix - s6['bai_matrix'], '文本证据亦可入格，但单列为文本层'),
 ('白族可用（未落格）', s6['bai_unattributed'], bai_unattr, bai_unattr - s6['bai_unattributed'], 'R7 未注记录仍不进格'),
 ('工艺参照', s6['bucket']['工艺参照'], bucket['工艺参照'], bucket['工艺参照'] - s6['bucket']['工艺参照'], '器物/工艺著录'),
 ('他族或未注', s6['bucket']['他族或未注'], bucket['他族或未注'], bucket['他族或未注'] - s6['bucket']['他族或未注'], '原文判非白族'),
 ('不计入', s6['records_not_counted'], stats['records_not_counted'],
  stats['records_not_counted'] - s6['records_not_counted'], '判重／无村名原文依据'),
 ('有证据格（任一证据）', s6['cells_evidence'], len(any_filled), len(any_filled) - s6['cells_evidence'], '文本层新填 21 格中的新增部分'),
 ('有证据格（图像层）', s6['cells_evidence'], len(img_filled), len(img_filled) - s6['cells_evidence'], '图像层不变：无新图'),
 ('格总数（分母）', s6['cells_total'], len(cov), 0, 'cell 宇宙照 v6 不动'),
 ('地点数', s6['locations'], len(loc), 0, '133 地点不变，不新增地点'),
 ('村 填充率（%）', s6['fill']['village'][2], stats['fill_any']['village'][2],
  round(stats['fill_any']['village'][2] - s6['fill']['village'][2], 2), '文本层补 2 格'),
 ('镇 填充率（%）', s6['fill']['town'][2], stats['fill_any']['town'][2],
  round(stats['fill_any']['town'][2] - s6['fill']['town'][2], 2), '文本层补 2 格'),
 ('县/州外 填充率（%）', s6['fill']['county'][2], stats['fill_any']['county'][2],
  round(stats['fill_any']['county'][2] - s6['fill']['county'][2], 2), '文本层补 6 格'),
 ('场合场地 填充率（%）', s6['fill']['site'][2], stats['fill_any']['site'][2], 0.0, '不变'),
 ('归零格（仍未填）', 54, 54 - len([c for c in new_text_cells if c[0] == '大理州（县级未落）' and c[1] == '婚礼/回门']), 0,
  'v6 的 54 归零格中仅「大理州（县级未落）×婚礼/回门」1 格由文史文本回填，其余 53 格仍为 0；归零格族名逐条复核见 county-ethnic-fill.csv'),
 ('strict／publishable', '0／0', '0／0', 0, '恒 0'),
]
for name, a, b, d, reason in summary:
    diff_rows.append({'layer': 'summary', 'location_key': name, 'fallback_level': '',
                      'occasion': '', 'age_band': '', 'angle': '',
                      'v6_count': a, 'v7_count': b, 'delta_image': d,
                      'v7_text_count': '', 'state_v6': '', 'state_v7': '',
                      'state_change': reason})

with open(OUT + '/v6-v7-diff.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(diff_rows[0].keys()), lineterminator='\n')
    w.writeheader()
    w.writerows(diff_rows)

print(json.dumps({k: stats[k] for k in ['records_total', 'records_new_rows', 'net_new',
                                        'bai_total', 'bai_matrix', 'bai_unattributed',
                                        'cells_evidence_any', 'cells_evidence_image',
                                        'cells_new_by_text', 'cells_new_by_image',
                                        'cells_lost', 'text_cells', 'units_in_matrix',
                                        'invariants']}, ensure_ascii=False, indent=1))
print('diff rows', len(diff_rows))
