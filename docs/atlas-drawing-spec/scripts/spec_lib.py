# -*- coding: utf-8 -*-
"""绘图任务书（docs/atlas-drawing-spec）取证层：只读旧账，抽取 A 档 25 格的影像、
形制研究像素框、尺寸/比例依据与文献原文。不写图、不改旧账、不联网。
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent                            # atlas-index-r2/docs/atlas-drawing-spec
IDX = DOCS.parent                             # atlas-index-r2/docs
WS_ROOT = IDX.parent                          # atlas-index-r2
ROOT = WS_ROOT.parent                         # march-dali-costume
WS = ROOT / 'atlas-collection-r7'
AC = ROOT / 'atlas-collection'
FP = ROOT / 'atlas-form-pilot'
EI = ROOT / 'atlas-evidence-index'

sys.path.insert(0, str(IDX / 'atlas-index-v2b'))
sys.path.insert(0, str(WS_ROOT / 'build/atlas-drawing-spec/.pylibs'))
import readiness_core as rc  # noqa: E402

PART_LABELS = rc.PART_LABELS
PART_ORDER = rc.PART_ORDER

# 绘制项 → 该矩阵部件下的具体可画件
DRAW_ITEM_PLAN = {
    'head': ['冠与头饰层', '头巾层数与包头'],
    'shirt': ['领襟', '袖形', '袖缘', '下摆开衩'],
    'vest': ['领襟', '袖窿与下摆'],
    'outer-robe': ['领襟', '袖形', '袖缘', '下摆开衩'],
    'apron': ['围腰', '系带·腰带'],
    'sash': ['系带·腰带'],
    'trousers': ['裤形与裤脚'],
    'shoes': ['鞋'],
    'silver': ['饰件'],
    'accessory': ['饰件'],
    'textile': ['织物纹样单元'],
    'ritual': ['仪式组件'],
}

# 绘制项取锚点时的图面关键词
ITEM_KEYWORDS = {
    '冠与头饰层': ['冠', '头饰', '风冠', '凤冠', '绣球', '帽', '缨', '珠'],
    '头巾层数与包头': ['头巾', '包头', '头帕', '帕'],
    '领襟': ['领', '襟', '领口', '门襟', '衽', '盘扣', '扣'],
    '袖形': ['袖'],
    '袖缘': ['袖口', '袖端', '袖缘', '反折', '织带', '花边', '缘'],
    '下摆开衩': ['下摆', '后片', '底缘', '开衩', '襬', '后摆'],
    '围腰': ['围腰', '围裙'],
    '系带·腰带': ['腰带', '腰带', '系带', '带', '围腰把手', '飘带'],
    '裤形与裤脚': ['裤', '裤口'],
    '鞋': ['鞋'],
    '饰件': ['饰', '花', '链', '镜', '银', '珠', '团', '胸', '墨镜', '胸花', '领带'],
    '织物纹样单元': ['织物', '布', '绣', '纹', '绣片'],
    '仪式组件': ['仪式', '供', '礼'],
    '袖窿与下摆': ['背心', '袖窿', '下摆', '拼', '背心'],
}

IMAGE_KINDS = {'photo', 'person', 'exhibition', 'object', 'documentary'}
NON_IMAGE_KINDS = {'literature', 'historical-photo'}

VIEW_RANK = {'front': 0, 'oblique': 1, 'side': 2, 'back': 3, 'detail': 4, 'top': 5, 'group': 6, 'multi': 7, 'other': 9}


def read_csv(path, delim=','):
    with open(path, encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh, delimiter=delim))


def load_ledger():
    """image-ledger：record_id → 原件本地路径/宽高/许可/题注/限制。"""
    rows = read_csv(IDX / 'atlas-index-v2b/image-ledger.csv')
    by_id = {}
    for r in rows:
        key = r['record_id']
        by_id.setdefault(key, r)
    return by_id


def load_raw_evidence():
    """按 layer 读取原始 evidence，补充 wear_state / limits / source_url 等字段。"""
    files = {
        'baseline': EI / 'build/atlas-index-continuation/evidence.csv',
        'r3': AC / 'docs/atlas-collection-round3/evidence.csv',
        'r4': AC / 'docs/atlas-collection-round4/evidence.csv',
        'r5': AC / 'docs/atlas-collection-round5/evidence.csv',
        'r6': AC / 'docs/atlas-collection-round6/evidence.csv',
        'r7': WS / 'docs/atlas-collection-round7/evidence.csv',
        'r8': AC / 'docs/atlas-collection-round8/evidence.csv',
        'r9': AC / 'docs/atlas-collection-round9/evidence.csv',
        'r10': AC / 'docs/atlas-collection-round10/evidence.csv',
        'r8arch': ROOT / 'atlas-archive-r8/docs/atlas-collection-archive/evidence.csv',
        'round11': AC / 'docs/atlas-collection-round11/evidence.csv',
        'tier-a-supplement': WS / 'docs/atlas-tier-a-supplement/evidence.csv',
        'supplements-binchuan-wase': AC / 'docs/atlas-binchuan-wase/evidence-delta.csv',
    }
    out = defaultdict(dict)
    id_field = {
        'tier-a-supplement': 'evidence_id',
        'supplements-binchuan-wase': 'record_id',
    }
    for layer, path in files.items():
        if not path.exists():
            continue
        f = id_field.get(layer, 'record_id')
        for r in read_csv(path):
            rid = r.get(f, '')
            if rid:
                out[layer][rid] = r
    # zhoucheng-wedding figures
    for r in read_csv(FP / 'docs/atlas-zhoucheng-wedding/figures.tsv', delim='\t'):
        out['zhoucheng-wedding'][r['id']] = r
    # diannan-zhoucheng image-delta
    for r in read_csv(FP / 'docs/atlas-diannan-zhoucheng/image-delta.csv'):
        out['supplements-diannan-zhoucheng'][r['id']] = r
    return out


def strip_prefix(record_id):
    for p in ('ZW-', 'DZ-', 'BW-'):
        if record_id.startswith(p):
            return record_id[len(p):]
    return record_id


def build_cells():
    recs = rc.load_records()
    cells = rc.build_evidence_cells(recs, {}, {}, {})
    tiers = {}
    for k, cell in cells.items():
        res = rc.assign_tier(cell, k[0], k[1], k[2], k[3])
        tiers[k] = res[0] if isinstance(res, (tuple, list)) else res
    return recs, cells, tiers


def cell_view_stats(cell):
    """返回 (全视角计数, 干净视角计数(剔除群像), 群像数, other数)"""
    return rc.view_stats(cell['views'])


def parse_views_summary(text):
    """'正11/侧1/背3/多0/斜4/特7/俯0/群0' → dict"""
    out = {}
    for chunk in text.split('/'):
        chunk = chunk.strip()
        if not chunk:
            continue
        label, _, num = chunk[0], chunk[1:], None
        digits = ''.join(ch for ch in chunk[1:] if ch.isdigit())
        out[label] = int(digits) if digits else 0
    return out


def cells_profile():
    recs, cells, tiers = build_cells()
    ledger = load_ledger()
    raw = load_raw_evidence()
    A = sorted([k for k in cells if tiers[k] == 'A'],
               key=lambda k: (k[0], PART_ORDER.index(k[3]) if k[3] in PART_ORDER else 99))
    out = []
    for idx, k in enumerate(A, 1):
        cell = cells[k]
        branch, age, occ, part = k
        cnt, st, group, other = cell_view_stats(cell)
        rows = []
        for r in cell['records']:
            rid = r['record_id']
            base = strip_prefix(rid)
            lay = r['layer']
            led = ledger.get(base) or ledger.get(rid) or {}
            rawrow = raw.get(lay, {}).get(base) or {}
            rows.append({
                'record_id': rid,
                'base_id': base,
                'layer': lay,
                'status': r['status'],
                'kind': r['kind'],
                'view': r['view'],
                'view_tags': sorted(r['view_tags']),
                'caption': r['caption'],
                'quote': r.get('quote', ''),
                'parts': r.get('parts', ''),
                'local_path': led.get('local_path', '') or rawrow.get('local_path', ''),
                'width': led.get('width', ''),
                'height': led.get('height', ''),
                'rights': led.get('rights', '') or rawrow.get('rights', ''),
                'limits': led.get('limits', '') or rawrow.get('limits', ''),
                'wear_state': rawrow.get('wear_state', ''),
                'source_url': led.get('source_url', '') or rawrow.get('source_url', ''),
                'batch': led.get('batch', lay),
            })
        out.append({
            'cell_id': 'A%02d' % idx,
            'branch': branch,
            'branch_name': rc.BRANCH_NAME.get(branch, branch),
            'age': age,
            'occasion': occ,
            'part': part,
            'part_label': PART_LABELS.get(part, part),
            'n_research': len(cell['research']),
            'n_strict': len(cell['strict']),
            'views': st,
            'views_all': dict(cnt),
            'group': group,
            'other': other,
            'views_summary': '正%d/侧%d/背%d/多%d/斜%d/特%d/俯%d/群%d' % (
                st['front'], st['side'], st['back'], st['multi'], st['oblique'], st['detail'], st['top'], group),
            'records': rows,
        })
    return out


def split_parts(text):
    return sorted(set(rc.split_parts(text)))


if __name__ == '__main__':
    prof = cells_profile()
    for c in prof:
        print(c['cell_id'], c['branch'], c['age'], c['occasion'], c['part'], c['views_summary'])
