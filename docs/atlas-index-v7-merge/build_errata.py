#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""存量改数（勘误落地）：三处
E1 周城孝布 男 117／女 150 → 无出处
E2 围腰镶边 14 → 16、坎肩肩窝 35 → 33（一手 1994 原句为准）
E3 回忆值不得再入尺寸栏 → recall_value

产出：
  errata-applied.csv      逐格 before/after/依据
  dims-inventory-v7.csv   dims-inventory 的补丁版（可直接替换上游表）
上游表一律不改，只登记。
"""
import csv, os, collections

OUT = os.path.dirname(os.path.abspath(__file__))
src = os.path.dirname(os.path.dirname(OUT)) + '/docs/atlas-dims-supply-r20/dims-inventory.csv'


def rd(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


rows = rd(src)
cols = list(rows[0].keys())
idx = {r['rec_id']: r for r in rows}

E = []


def add(eid, rec, field, before, after, basis, url, status='已落地（补丁版）'):
    E.append({'errata_id': eid, 'target_table': 'docs/atlas-dims-supply-r20/dims-inventory.csv',
              'target_rec': rec, 'field': field, 'before': before, 'after': after,
              'basis': basis, 'source_url': url, 'status': status})


E1_URL = 'jinhua-lane-overseas/docs/atlas-collection-r20-object-sizes/README.md §6'
add('E1', 'MF01', 'value_cm／n_cm', '117（n=2，男 117／女 150）', '（清空）无出处；status=no_source',
    '逐馆回查 18 家馆，未在任何可访问藏品页或著录里找到「周城孝布 男 117 / 女 150」这组数；原文链接 shturl.cc 为短链，无可核页面',
    E1_URL)
add('E1', 'MF01', 'evidence_grade', 'B', 'D（无出处）',
    '无出处即无证据级；保留原句另存 recall 备注，不用于尺寸核定', E1_URL)
add('E1', 'MF01', 'note(追记)', '「全库第一条…唯一一条…实长」', '改记：数字未获任何可核来源，仍为无出处；旧记「唯一一条实长」一句撤回',
    'object-sizes 专项 18 馆回查结论；本轮不采集、不重检外网', E1_URL)

WS_URL = 'atlas-r20-film/docs/atlas-collection-r20-wenshi-ziliao/passages.csv（WS20-04／WS20-29／WS20-DN-04／WS20-DN-06）'
add('E2', 'D022', 'value_cm', '14', '撤回（标 superseded_by=D023＝16）',
    '一手为政协《鹤庆文史资料》第3辑 谢嘉槐篇原句「左右两侧直镶各宽16cm」；大理州政府页转抄作 14，偏 −2cm',
    WS_URL)
add('E2', 'D023', 'value_cm', '16', '16（唯一值，升为定值）',
    '同上，原句 16cm；县政府页转抄与一手一致', WS_URL)
add('E2', 'D055', 'value_cm', '35', '撤回（标 superseded_by=D056＝33）',
    '一手原句「肩窝特别大，足有33cm」；州政府页转抄作 35，偏 +2cm', WS_URL)
add('E2', 'D056', 'value_cm', '33', '33（唯一值，升为定值）',
    '同上，原句 33cm；「足有」为强调语，不是约数', WS_URL)
add('E2', 'O05', 'value_cm／value_text', '14（州政府）／16（县政府），n=2，判「无法判定孰是」',
    '16（单一值）；冲突消解为：一手原句为准，州政府页为转抄',
    '同 E2；原 note「两来源互斥，无法判定孰是」改写为「已按一手原句定值」', WS_URL)
add('E2', 'O06', 'value_cm／value_text', '35（州政府）／33（县政府），n=2，判「无法判定孰是」',
    '33（单一值）；同上',
    '同 E2', WS_URL)
add('E2', 'ODN-VEST-01', 'value_cm', '35（armhole，B 级第三方）', '33（标 transferred_error，附注与一手差 +2cm）',
    '第三方器物册把肩窝写作 armhole 35，与一手 33 差 2cm；不改其来源，只标转抄偏差', WS_URL)

add('E3', 'WS20-03/04/08/14/15/22/24/25/26/28/29/30/31/37/40/44 等 25 条量目句', 'value_cm 入口',
    '按尺寸句处理', 'recall_value=yes；不进尺寸栏，只作回忆值',
    '政协文史为「当事人回忆」体例，非实测；尺寸类原句一律标回忆值（recall-caveat.md §1）',
    'atlas-r20-film/docs/atlas-collection-r20-wenshi-ziliao/recall-caveat.md')
add('E3', 'DN-01…DN-10（部件量目 10 条）', 'measures', '按实测尺寸处理',
    'recall_value=yes；量目只作回忆值，量法未注（未知含不含镶边／褶）',
    '同一篇回忆体的成套拆解；原文未注量法，且作者是回忆而非实测',
    'dn-suit.csv ＋ recall-caveat.md §6')
add('E3', 'D024/D025/D026/D027…（甸南量目下游）', 'value_cm', '按实测档引用',
    'recall_value=yes（下游同源）；比照 E2 定值后仍标回忆值',
    '政府页与非遗稿转抄自同一篇回忆体，不因转抄升级为实测',
    WS_URL)

with open(OUT + '/errata-applied.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(E[0].keys()), lineterminator='\n')
    w.writeheader()
    w.writerows(E)

# ---------------- dims-inventory 补丁版 ----------------
P = 'recall_value'
cols2 = cols + [P, 'status', 'superseded_by', 'errata_id']
out = []
for r in rows:
    r = dict(r)
    r[P] = 'no'
    r['status'] = ''
    r['superseded_by'] = ''
    r['errata_id'] = ''
    if r['rec_id'] == 'MF01':
        r['value_cm'] = ''
        r['n_cm'] = '0'
        r['evidence_grade'] = 'D'
        r['note'] = '【R21 勘误】原记 117／150 未在任何可访问藏品页或著录找到，已撤回，仍为无出处；' + r['note']
        r['status'] = 'no_source'
        r['errata_id'] = 'E1'
    if r['rec_id'] in ('D022', 'D055'):
        r['value_cm'] = ''
        r['n_cm'] = '0'
        r['note'] = '【R21 勘误】判 superseded：以一手 1994 原句为准，见 D0%s；本条为政府页转抄，偏差 2cm。' % ('23' if r['rec_id'] == 'D022' else '56') + r['note']
        r['status'] = 'superseded'
        r['superseded_by'] = 'D023' if r['rec_id'] == 'D022' else 'D056'
        r['errata_id'] = 'E2'
    if r['rec_id'] in ('O05',):
        r['value_cm'] = '16'
        r['n_cm'] = '1'
        r['value_text'] = '16 厘米（一手 1994 原句）'
        r['note'] = '【R21 勘误】冲突已消解：一手原句 16cm，州政府页 14 为转抄。'
        r['status'] = 'resolved_canonical'
        r['errata_id'] = 'E2'
    if r['rec_id'] in ('O06',):
        r['value_cm'] = '33'
        r['n_cm'] = '1'
        r['value_text'] = '33 厘米（一手 1994 原句）'
        r['note'] = '【R21 勘误】冲突已消解：一手原句 33cm，州政府页 35 为转抄。'
        r['status'] = 'resolved_canonical'
        r['errata_id'] = 'E2'
    if r['rec_id'] == 'ODN-VEST-01':
        r['value_cm'] = '33'
        r['value_text'] = 'armhole 33（一手 33cm；第三方原记 35 为转抄偏差）'
        r['note'] = '【R21 勘误】第三方 armhole 35 与一手 33 差 +2cm，按一手改 33 并标 transferred_error。'
        r['status'] = 'transferred_error'
        r['errata_id'] = 'E2'
    if r['rec_id'] in ('D023', 'D056'):
        r['note'] = '【R21 勘误】升为唯一值：一手原句即本值。' + r['note']
        r['status'] = 'canonical'
        r['errata_id'] = 'E2'
    if r['rec_id'].startswith(('D02', 'D05', 'O0')) or r['rec_id'] in ('D024',):
        pass
    # 回忆值：甸南套与州/县政府转抄下游
    if r['rec_id'] in ('D022', 'D023', 'D024', 'D055', 'D056', 'O05', 'O06', 'ODN-VEST-01'):
        r[P] = 'yes'
        if not r['errata_id']:
            r['errata_id'] = 'E3'
    out.append(r)

with open(OUT + '/dims-inventory-v7.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=cols2, lineterminator='\n')
    w.writeheader()
    for r in out:
        w.writerow({k: r.get(k, '') for k in cols2})

print('errata rows', len(E))
print('dims rows', len(out), 'recall_value yes', sum(1 for r in out if r[P] == 'yes'))
