#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""RB 四批复核 + 53 归零县级格补族名

只登记、不改上游。两条产物：
  rb-recheck.csv          —— RB06/RB02/RB04/RB05 逐条复核（原判理由 vs 现证据）
  county-ethnic-fill.csv  —— 53 个归零县级格的逐记录族属复核
"""
import csv, json, os, re, collections

OUT = os.path.dirname(os.path.abspath(__file__))
IDX = os.path.dirname(os.path.dirname(OUT))
AUD = IDX + '/docs/atlas-ledger-audit-r20'
V6 = IDX + '/docs/atlas-index-v6-coverage'


def rd(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


rec7 = rd(OUT + '/records-v7.csv')
new = [r for r in rec7 if r['round'] == 'R21']
v6 = [r for r in rec7 if r['round'] != 'R21']
by_id = collections.defaultdict(list)
for r in v6:
    by_id[r['record_id']].append(r)

# 新证据索引：馆藏号 / 器物名 token
new_doc = []
for r in new:
    new_doc.append({
        'id': r['record_id'], 'lane': r['lane'], 'tier': r['ethnic_tier'],
        'quote': r['quote'] if 'quote' in r else '',
        'blob': (r['ethnic_basis'] + r['count_reason'] + r['kind']),
        'key': r['location_key'],
    })


def num_tokens(s):
    return set(re.findall(r'[0-9]{3,}\.[0-9]{2}\.[0-9]{4}|[0-9]{4}\.[0-9]{2}\.[0-9]{4}|E-M[0-9]{3}', s or ''))


Bai = ['白族', '民家']
OTHER = ['苗族', '傣族', '彝族', '瑶族', '壮族', '汉族', '纳西', '傈僳', '回族',
         '藏族', '拉祜', '哈尼', '普米', '白依', '摩梭', '佤族', '布朗']

FAMILY = {
    'r20-silver': ['r21-silver-weight'],
    'r20-textile-objects': ['r21-object-sizes', 'r21-baishuyi'],
    'r20-accessories': ['r21-accessories'],
    'v4-base': ['r21-object-sizes', 'r21-contemporary-parts'],
    'r20-smvk': ['r21-object-sizes'],
    'r20-benzhu-procession': ['r21-benzhu-frames'],
    'r20-heqing-benzhu': ['r21-benzhu-frames'],
    'r20-bridal-headdress': ['r21-ws20-wenshi', 'r21-contemporary-parts'],
    'r20-diannan-bride': ['r21-ws20-wenshi'],
    'r20-urban-dali': ['r21-sp20-zhoucheng-gazetteer'],
}

# ---------------------------------------------------------------- RB 复核
RB_FILES = ['rb06-audit.csv', 'rb02-audit.csv', 'rb04-audit.csv', 'rb05-audit.csv']
rows_out = []
for fn in RB_FILES:
    tag = fn.split('-')[0].upper()
    for a in rd(AUD + '/' + fn):
        rid = a['record_id']
        caption = (a.get('caption_orig') or a.get('caption_original') or a.get('caption') or '')
        quote = a.get('evidence_quote') or ''
        coll = (a.get('collection_no') or '')
        prior_bucket = a.get('bucket', '')
        prior_action = a.get('action', '')
        prior_tier = a.get('ethnic_tier', '')
        basis_prior = a.get('ethnic_basis', '') or a.get('grade_why', '')
        toks = num_tokens(coll)
        fam = FAMILY.get(a.get('lane', ''), [])
        hits = []
        for d in new_doc:
            if toks and (toks & num_tokens(d['quote'] + d['blob'])):
                hits.append(d)
        cty = (a.get('county') or '')
        fam_hits = [d for d in new_doc if d['lane'] in fam and cty and d['key'].startswith(cty + '|')]
        # 现证据判定
        ev_text = caption + ' ' + quote
        now_bai = any(b in ev_text for b in Bai)
        now_other = [o for o in OTHER if o in ev_text]
        if hits and now_bai:
            verdict, why = '可翻（白族可用）', '本轮新证据 %s 明写白族' % ','.join(h['id'] for h in hits)
        elif now_bai and prior_bucket in ('他族或未注', '不计入', '工艺参照'):
            verdict, why = '可翻（白族可用）', '原题注／原句已明写白族，原判过严'
        elif now_other and prior_bucket in ('白族可用', '白族可用（推定）'):
            verdict, why = '建议改判（他族）', '原题注明写「%s」，与白族可用冲突' % now_other[0]
        elif now_other:
            verdict, why = '维持（他族）', '原题注／原句明写「%s」，原判成立' % now_other[0]
        elif hits:
            verdict, why = '待核', '本轮新证据 %s 触及同件，但未明写族属' % ','.join(h['id'] for h in hits)
        elif fam_hits:
            verdict, why = '维持（同族新证据未改族属判）', (
                '本轮同族证据 %d 条（%s）补的是尺寸／重量／形制字段，未触及族属判据，原判不变'
                % (len(fam_hits), '、'.join(sorted({d['lane'] for d in fam_hits}))))
        else:
            verdict, why = '维持（无新增证据）', '本轮九路未触及该条，原判理由不变'
        rows_out.append({
            'batch': tag, 'record_id': rid, 'lane': a.get('lane', ''),
            'kind': a.get('kind', ''), 'prior_grade': a.get('grade', ''),
            'prior_tier': prior_tier, 'prior_bucket': prior_bucket,
            'prior_action': prior_action, 'prior_reason': basis_prior[:300],
            'prior_counted': a.get('counted_now', ''), 'prior_matrix': a.get('matrix_now', ''),
            'object_ref': coll or a.get('object_name', '') or a.get('subject', '') or a.get('title_orig', ''),
            'evidence_now': (ev_text.strip()[:300] if ev_text.strip() else '（本批未登记题注）'),
            'new_evidence_ids': ','.join(h['id'] for h in hits),
            'verdict': verdict, 'verdict_reason': why,
            'upstream_changed': 'no',
            'note': '只登记不改上游：本条不修改 atlas-ledger-audit-r20 任何表',
        })

with open(OUT + '/rb-recheck.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()), lineterminator='\n')
    w.writeheader()
    w.writerows(rows_out)
print('rb-recheck rows', len(rows_out), collections.Counter(r['verdict'] for r in rows_out))
print('by batch', collections.Counter(r['batch'] for r in rows_out))

# ---------------------------------------------------------------- 53 归零县级格
dropped = rd(V6 + '/dropped-cells.csv')
zeroed = [(x['location_key'], x['occasion'], x['age_band'], x['angle'])
          for x in dropped if x['state'] == '归零' and x['fallback_level'] == 'county']
# 补上镇级 1 格单列（本表只管县级 53 格）
rb_lookup = {}
for a in rows_out:
    rb_lookup.setdefault(a['record_id'], a)
aud_caption = {}
for fn in RB_FILES:
    for a in rd(AUD + '/' + fn):
        aud_caption.setdefault(a['record_id'], (
            a.get('caption_orig') or a.get('caption_original') or a.get('caption') or '',
            a.get('page_url') or a.get('evidence_url') or a.get('collection_no') or ''))

fill_rows = []
cell_summary = collections.OrderedDict()
for k in zeroed:
    cell_recs = [r for r in v6 if (r['location_key'], r['occasion'], r['age_band'], r['angle']) == k
                 and r['counted'] == '1' and r['counted_bai'] == '0']
    cell_summary[k] = {'records': len(cell_recs), 'filled_bai': 0, 'kept_ws': 0, 'confirmed_other': 0}
    for r in cell_recs:
        cap, url = aud_caption.get(r['record_id'], ('', ''))
        ev = cap.strip() or r['ethnic_basis']
        # 排除地名自带的「白族」与程度词
        ev_clean = re.sub(r'（[^）]*白族[^）]*）', '', ev)
        ev_clean = ev_clean.replace('非白族', '他族').replace('不是白族', '他族')
        ev_clean = ev_clean.replace('白族可用', '').replace('白族聚居', '')
        now_other = [o for o in OTHER if o in ev_clean]
        now_bai = [b for b in Bai if b in ev_clean]
        has_verbatim = bool(cap.strip())
        if now_other:
            verdict, eth_out, basis_quote = '确认他族', now_other[0], ev[:220]
            cell_summary[k]['confirmed_other'] += 1
        elif now_bai and has_verbatim:
            verdict, eth_out, basis_quote = '补「白族」', '白族', cap[:220]
            cell_summary[k]['filled_bai'] += 1
        elif now_bai:
            verdict, eth_out, basis_quote = '待核（上游未存题注原文）', '未注', ev[:220]
            cell_summary[k]['kept_ws'] += 1
        else:
            verdict, eth_out, basis_quote = '留「未注」', '未注', ev[:220]
            cell_summary[k]['kept_ws'] += 1
        fill_rows.append({
            'county': k[0], 'location_key': k[0], 'fallback_level': 'county',
            'occasion': k[1], 'age_band': k[2], 'angle': k[3],
            'record_id': r['record_id'], 'kind': r['kind'], 'lane': r['lane'],
            'prior_tier': r['ethnic_tier'], 'prior_bucket': r['ethnic_bucket'],
            'prior_ethnic_basis': r['ethnic_basis'][:240],
            'recheck_verdict': verdict, 'ethnic_after': eth_out,
            'basis_sentence': basis_quote,
            'source': url if url else (r['src_url'] if 'src_url' in r else ''),
            'cell_effect': ('该格可复得（如按白族可用回列）' if verdict == '补「白族」' else '该格仍为 0'),
            'note': '仅当原文明确族属时补；无原文依据留未注，不推村、不推族',
        })

with open(OUT + '/county-ethnic-fill.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(fill_rows[0].keys()), lineterminator='\n')
    w.writeheader()
    w.writerows(fill_rows)

tot = collections.Counter(r['recheck_verdict'] for r in fill_rows)
print('county-ethnic-fill rows', len(fill_rows), tot)
print('cells', len(cell_summary))
recoverable = sum(1 for k, v in cell_summary.items() if v['records'] and v['filled_bai'] == v['records'])
print('cells fully recoverable if readmitted:', recoverable)
json.dump({'cells': len(cell_summary),
           'records': len(fill_rows),
           'verdicts': dict(tot),
           'recoverable_cells': recoverable},
          open(OUT + '/county-ethnic-fill.summary.json', 'w'), ensure_ascii=False, indent=2)
