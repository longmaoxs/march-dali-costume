# -*- coding: utf-8 -*-
"""绘图前证据就绪度总表构建脚本（docs/atlas-index-v2b 增量版，只读旧账，输出安全文本）。

复用 docs/atlas-index-v2/readiness_core.py 口径，仅追加 v2 快照后交付的三批：
round11（290）、texts-r8b（4图版）、atlas-tier-a-supplement（21）。

输入（只读）：
- atlas-evidence-index/build/atlas-index-continuation/evidence.csv（基线索引，含研究/严格/候选）
- atlas-collection/docs/atlas-collection-round3..6,8,9/evidence.csv
- atlas-collection-r7/docs/atlas-collection-round7/evidence.csv
- atlas-archive-r8/docs/atlas-collection-archive/evidence.csv
- atlas-texts-r8/docs/atlas-texts-r8/plates.csv + literature.tsv
- atlas-form-pilot/docs/atlas-diannan-zhoucheng/image-delta.csv
- atlas-collection/docs/atlas-binchuan-wase/evidence-delta.csv
- atlas-form-pilot/docs/atlas-zhoucheng-wedding/figures.tsv
- atlas-form-pilot/docs/atlas-furen-form-r3..r3g/observations.json + atlas-garment-study/observations.json
- atlas-evidence-index/docs/atlas-branch-history/*、atlas-branch-history-p0/*、atlas-rounds-r3r4/*
- atlas-collection-r7/02-form/proportions/*、drawing/contracts/*、components/*
- atlas-collection-r7/docs/atlas-geography-check/*、atlas-attribution-fix/*

输出（本目录）：
- matrix.tsv
- sources-index.csv
- summary.json
"""
import csv
import json
import re
import hashlib
from pathlib import Path
from collections import defaultdict, Counter
import yaml

HERE = Path(__file__).resolve().parent
BASE = HERE
ROOT = HERE.parents[2]               # march-dali-costume
WS = ROOT / 'atlas-collection-r7'    # atlas-collection-r7
AC = ROOT / 'atlas-collection'
FP = ROOT / 'atlas-form-pilot'
EI = ROOT / 'atlas-evidence-index'
TX = ROOT / 'atlas-texts-r8'
AR = ROOT / 'atlas-archive-r8'
BUILD = ROOT / 'atlas-index-r2/build/atlas-index-v2b'

DATE = '2026-12-24'

def read_csv(path, delim=','):
    with open(path, encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh, delimiter=delim))

def rel(p):
    try:
        return str(Path(p).resolve().relative_to(ROOT))
    except Exception:
        return str(p)

# ---------------------------------------------------------------------------
# 1. 受控词表与规范化
# ---------------------------------------------------------------------------
PART_ALIASES = [
    ('head', ['head', 'headdress', 'hat', 'hats', '头饰', '头巾', '头帕', '帽', '帽子', '包头', '帽花',
              '冠', '花冠', '高冠', '凤凰帽', '盘盘帽', '虎头帽', '童帽', '尖尖帽', '鼓钉帽', '鱼尾帽',
              '帽帮', '头囊', '头箍', '勒子', '方巾', '斗笠', '头饰等']),
    ('hair', ['hair', '束发', '发式', '盘发', '发辫', '辫', '发饰']),
    ('collar', ['collar', '领', '衣领', '领饰', '云肩', '披肩', 'shawl']),
    ('under-layer', ['under-layer', 'underlayer', '衬衣', '内衣', '内衫', '底衣', '白内衫', '肚兜']),
    ('shirt', ['shirt', 'blouse', 'sleeve', 'jacket', 'upper', '上衣', '衬衫', '长袖衣', '短衣', '大襟衫',
               '右衽衫', '衣身', '上衣后襟', '袖管', '长衣', '袖套', '袖口', '绣衣', '浅蓝长袖', '大襟衣',
               '粉色袖', '绣花袖套', '袖', '袖端']),
    ('vest', ['vest', '坎肩', '领褂', '比甲', '背心', '马甲', '褂']),
    ('outer-robe', ['outer-robe', 'outerrobe', '长衫', '长衣', '罩衣', '外衣', '外搭', '长袍', 'robe',
                    'coat', '大衣', '袍', '西服', '西装']),
    ('apron', ['apron', '围腰', '围裙', '系腰', '围腰布', '腰片', '围片', '腰靠']),
    ('sash', ['sash', '腰带', '腰帶', '飘带', '系带', '绑带', 'ribbon']),
    ('trousers', ['trousers', 'pants', '裤', '长裤', '大裆裤', '裤装', '裤脚', '下装', 'lower', 'leggings']),
    ('skirt', ['skirt', '裙', '裙装', '百褶裙', '长裙']),
    ('legwear', ['legwear', '绑腿', '腿套', '脚套', '裹腿']),
    ('shoes', ['shoes', 'shoe', '鞋', '绣花鞋', '布鞋', '花鞋', '靴', '凉鞋', '猫头鞋', '猪头鞋', '童鞋',
               '鞋垫', 'barefoot']),
    ('silver', ['silver', '银饰', '银链', '银耳环', '银手镯', '银饰玉珠', '银泡', '铝泡', '胸饰', '银扭丝',
                '玉珠', '金属饰', '饰品', '胸链', '项链', '耳环', '手镯', '珠饰', '胸镜', '圆镜', '胸前镜',
                '金饰', '花饰', '耳饰', '垂饰', '珠串', '珠链']),
    ('textile', ['textile', '布料', '织物', '面料', '扎染', '扎染布', '绣片', '刺绣', '绣件', '花边',
                 '布片', '布', '纹样', '绣品', '绣绷', '绣架', '绣样', '绣花', '绣边', '丝线', '织机',
                 '织布', 'embroidery', '绣面', '绣料']),
    ('carried', ['carried', '背扇', '背被', '背包', '绣花背包', '挎包', '包', '袋', '竹篮', '背孩带',
                 '裹背', '收口香包', '香包']),
    ('ritual', ['ritual', '孝布', '礼巾', '纸扎', '纸钱', '供桌', '仪式', 'paper-offering', 'prop']),
    ('full', ['garment', '服饰', '民族服饰', '服装', '全套', '整套', 'dress', '套装', '白族服饰', '便装',
              '舞台服', '演出服', '服装形制展示', '服饰展示', '服装展示', '日常', '工艺', '童装',
              'embroidered clothes）']),
]
PART_ORDER = ['head', 'hair', 'collar', 'under-layer', 'shirt', 'vest', 'outer-robe', 'apron', 'sash',
              'trousers', 'skirt', 'legwear', 'shoes', 'silver', 'textile', 'carried', 'ritual', 'full',
              'accessory']
PART_LABELS = {
    'head': '头饰/头巾/帽', 'hair': '束发', 'collar': '领/云肩/披肩', 'under-layer': '衬衣/内层',
    'shirt': '上衣/袖', 'vest': '领褂/坎肩/背心', 'outer-robe': '长衣/长衫/外套', 'apron': '围腰/围裙',
    'sash': '腰带/飘带', 'trousers': '裤/下装', 'skirt': '裙', 'legwear': '绑腿', 'shoes': '鞋',
    'silver': '银饰/胸饰', 'textile': '织物/面料/绣片', 'carried': '背扇/包/携持物', 'ritual': '仪式组件',
    'full': '整套/未分件', 'accessory': '其他配饰/道具',
}
IGNORE_TOKENS = {'—', '无', '未知', '-', '未逐件注）', '无单件标签）', '无逐图图注。', '组末标@憨憨色色团团',
                 '下方尺和色卡', '架上多顶', '祖母', '红', '无逐图题注', '（空白）', '未逐图注明', '未注'}

def norm_part_token(tok):
    t = tok.strip().lower()
    if not t or t in IGNORE_TOKENS:
        return None
    for canon, aliases in PART_ALIASES:
        for a in aliases:
            if t == a.lower():
                return canon
    cands = []
    for canon, aliases in PART_ALIASES:
        for a in aliases:
            if a.lower() in t:
                cands.append((len(a), canon))
    if cands:
        cands.sort(reverse=True)
        return cands[0][1]
    if any(k in t for k in ['银', '金', '玉', '珠', '饰']):
        return 'silver'
    if '绣' in t or '花' in t:
        return 'textile'
    if any(k in t for k in ['道具', '相框', '灶台', '书法', '花木', '麦克风', '托盘', '乐器', '霸王鞭',
                            '架子', '桌', '机', '灯', '车', '伞', '扇', '椅', '柜']):
        return 'accessory'
    return 'accessory'

def split_parts(raw):
    if not raw or not str(raw).strip():
        return ['full']
    s = str(raw)
    toks = re.split(r'[|/，,、；;（）()\s]+', s)
    out = []
    for p in toks:
        n = norm_part_token(p)
        if n and n not in out:
            out.append(n)
    if not out:
        n = norm_part_token(s)
        if n:
            out = [n]
    return out or ['full']

AGE_ORDER = ['儿童', '少年', '少女', '少年男', '青年', '新娘/新妇', '新郎', '中年', '老年', '男装/男性',
             '女性（年龄未注）', '混合/群像（未逐人）', '器物/无穿戴者', '历史图版（跨府分类）', '未注']
OCC_ORDER = ['婚礼/婚服', '节庆/民俗', '日常/劳作', '丧葬', '展陈/展示', '工艺/教学', '舞台/展演',
             '肖像/采访', '历史图版/文献', '未注']

def _text_of(r):
    return ' | '.join([(r.get('age') or ''), (r.get('role') or ''), (r.get('person_or_object') or ''),
                       (r.get('caption') or ''), (r.get('quote') or '')])

def norm_age(r):
    if r.get('age_override'):
        return r['age_override']
    age = (r.get('age') or '').strip()
    role = (r.get('role') or '').strip()
    po = (r.get('person_or_object') or '').strip()
    cap = (r.get('caption') or '').strip()
    quote = (r.get('quote') or '').strip()
    ab = (r.get('age_band') or '').strip()
    kind = (r.get('kind') or '').strip()
    text = ' | '.join([age, role, po, cap])
    if kind in ('museum-object', 'object', 'exhibition', 'catalogue-preview', 'illustration') or \
            any(k in po for k in ['object', '离体', '器物', '人台', '展品', '藏品', '纸扎', '陈设']) or \
            any(k in text for k in ['离体器物', '馆藏器物']):
        if any(k in text for k in ['新娘', '新妇']):
            pass
        else:
            return '器物/无穿戴者'
    if any(k in text for k in ['新娘', '新妇', '红妆姑娘', '拜堂']):
        return '新娘/新妇'
    if '新郎' in text:
        return '新郎'
    if any(k in text for k in ['老年', '老妇', '奶奶', '老人', '阿奶', '老绣娘', '老外婆', '姑妮姆', '年过七旬']):
        return '老年'
    m = re.search(r'(\d{2,3})\s*岁', text)
    if m and int(m.group(1)) >= 60:
        return '老年'
    if ab in ('中年', '中老年') or any(k in text for k in ['中年', '中老年']):
        return '中年'
    if ab == '青年' or any(k in text for k in ['青年', '年轻女子']):
        return '青年'
    if '少女' in text:
        return '少女'
    if '少年男' in text or '少男' in text or ('少年' in text and '男' in text):
        return '少年男'
    if '少年' in text:
        return '少年'
    if any(k in text for k in ['儿童', '孩童', '小女孩', '小男孩', '宝宝', '幼儿', '女童', '男童', '小太子',
                               '小太子妃', '童装', '儿童服']):
        return '儿童'
    m = re.search(r'(\d{1,2})\s*岁', text)
    if m:
        a = int(m.group(1))
        if a <= 12:
            return '儿童'
        if a <= 17:
            return '少年'
    if ab == '儿童':
        return '儿童'
    if ab == '少女':
        return '少女'
    if any(k in text for k in ['男性', '男装', '男服', '男青年', '小伙', '男孩']) or po.startswith('男'):
        return '男装/男性'
    if any(k in text for k in ['女性', '妇女', '女子', '姑娘', '她们', '姐妹们', '绣娘', '主妇', '老婆婆', '阿婆']) \
            or po.startswith('女'):
        return '女性（年龄未注）'
    if any(k in text for k in ['群像', '多人', '人群', '群众', '村民', '群体', '合影', '大家', '人们', '游客',
                               '学生', '演员', '选手', '队伍']):
        return '混合/群像（未逐人）'
    return '未注'

def norm_occasion(r):
    if r.get('occasion_override'):
        return r['occasion_override']
    occ = (r.get('occasion') or '').strip()
    role = (r.get('role') or '').strip()
    cap = (r.get('caption') or '').strip()
    quote = (r.get('quote') or '').strip()
    text = ' | '.join([occ, role, cap])
    if any(k in text for k in ['丧葬', '丧礼', '孝服', '送葬', '纸扎', '祭品', '烧纸', '哭丧']):
        return '丧葬'
    if re.search(r'(?i)funeral|mourning', text):
        return '丧葬'
    if re.search(r'(?i)wedding|marriage|婚礼|新婚|迎亲|接亲|新娘装|新郎|婚服|订婚|回门|后喜|喜宴|流水席|红妆', text):
        return '婚礼/婚服'
    if any(k in text for k in ['节庆', '节日', '火把节', '歌会', '太子会', '栽秧节', '绕三灵', '庙会', '巡游',
                               '二月八', '三月街', '庆典', '民俗活动', '石宝山', '节场']):
        return '节庆/民俗'
    if re.search(r'(?i)festival|festival-stage', text):
        return '节庆/民俗'
    if any(k in text for k in ['日常', '生活', '街', '赶集', '摆摊', '家中', '居家', '劳作', '田间', '采茶',
                               '织布', '插秧', '田野']):
        return '日常/劳作'
    if re.search(r'(?i)labor', text):
        return '日常/劳作'
    if any(k in text for k in ['表演', '舞台', '演出', '走秀', '舞蹈', '合唱', '霸王鞭', '展演']):
        return '舞台/展演'
    if re.search(r'(?i)stage|performance', text):
        return '舞台/展演'
    if any(k in text for k in ['刺绣', '制作', '传习', '教学', '培训', '非遗课堂', '工艺', '绣坊', '绣娘',
                               '织机', '布扎']):
        return '工艺/教学'
    if re.search(r'(?i)craft', text):
        return '工艺/教学'
    if any(k in text for k in ['展陈', '展览', '陈列', '展品', '展柜', '展样', '馆藏展示', '展签', '博物馆',
                               '精品展', '巡回展', '肖像展', '采风', '肖像', '人台', '成品展示', '展陈']):
        return '展陈/展示'
    if re.search(r'(?i)exhibition|display', text):
        return '展陈/展示'
    if any(k in text for k in ['采访', '访谈', '工作场景', '画架', '作画']):
        return '肖像/采访'
    return '未注'

def norm_view(r):
    if r.get('view_override') is not None:
        return set(r['view_override'])
    v = (r.get('view') or '').strip()
    low = v.lower()
    tags = set()
    if any(k in low for k in ['multiple', '多视', '多角度', '正/背/侧', '多视角']):
        tags.add('multi')
    if any(k in low for k in ['背面', 'back', '背向', '侧后', '后向']) or '背' in v:
        tags.add('back')
    if any(k in low for k in ['严格侧面', '侧面', 'side', '侧向', '侧正面', '侧身']) and '斜侧' not in v and '侧后' not in v:
        tags.add('side')
    if any(k in low for k in ['正面', 'front', '正向', '平铺', 'flat', 'display', '坐姿', '站姿', '全身', '半身',
                              '俯拍', '俯视']):
        tags.add('front')
    if any(k in low for k in ['斜侧', '斜前', '3-4侧', 'oblique', '斜俯', '俯斜', '侧斜', '斜向', '斜']):
        tags.add('oblique')
    if any(k in low for k in ['特写', 'detail', '局部', 'close-up', '近景']):
        tags.add('detail')
    if any(k in low for k in ['群像', 'group', '合影', '人群', '队伍', '队列', '多人']):
        tags.add('group')
    if any(k in low for k in ['俯拍', '俯视', '俯斜', '顶']):
        tags.add('top')
    if not tags:
        tags.add('other')
    return tags

# ---------------------------------------------------------------------------
# 2. 载入证据记录
# ---------------------------------------------------------------------------
BRANCHES = read_csv(WS / 'data/branches.csv')
BRANCH_NAME = {b['branch']: b['name'] for b in BRANCHES}
BRANCH_LEVEL = {b['branch']: b['level'] for b in BRANCHES}
BRANCH_NAME['appendix'] = '州外与散居'
BRANCH_LEVEL['appendix'] = 'L1'
BRANCH_NAME['unattributed'] = '未归支系（群像/馆藏/语境）'
BRANCH_LEVEL['unattributed'] = '—'
BRANCH_NAME['part-level'] = '部件级形制研究（未归支系）'
BRANCH_LEVEL['part-level'] = '—'
BRANCH_ORDER = [b['branch'] for b in BRANCHES] + ['appendix', 'unattributed', 'part-level']

LAYER_INFO = {
    'baseline': {
        'label': '基线索引（续核，含第一/二轮存量）',
        'path': 'atlas-evidence-index/build/atlas-index-continuation/evidence.csv',
        'doc': 'atlas-evidence-index/docs/atlas-continuation.md',
        'source_id': 'SRC-LEDGER-BASE',
    },
    'r3': {'label': '第三轮（辅仁177件/脉源/新增公开源）', 'path': 'atlas-collection/docs/atlas-collection-round3/evidence.csv',
           'doc': 'atlas-collection/docs/atlas-collection-round3/README.md', 'source_id': 'SRC-LEDGER-R3'},
    'r4': {'label': '第四轮（薄弱支系/婚礼/丧葬/少年）', 'path': 'atlas-collection/docs/atlas-collection-round4/evidence.csv',
           'doc': 'atlas-collection/docs/atlas-collection-round4/README.md', 'source_id': 'SRC-LEDGER-R4'},
    'r5': {'label': '第五轮（凤羽/甸南婚礼/玄金花画册）', 'path': 'atlas-collection/docs/atlas-collection-round5/evidence.csv',
           'doc': 'atlas-collection/docs/atlas-collection-round5/README.md', 'source_id': 'SRC-LEDGER-R5'},
    'r6': {'label': '第六轮（右所/王秉秀/杨文焕/芸作）', 'path': 'atlas-collection/docs/atlas-collection-round6/evidence.csv',
           'doc': 'atlas-collection/docs/atlas-collection-round6/README.md', 'source_id': 'SRC-LEDGER-R6'},
    'r7': {'label': '第七轮（博物馆/高校馆藏/图录）', 'path': 'atlas-collection-r7/docs/atlas-collection-round7/evidence.csv',
           'doc': 'atlas-collection-r7/docs/atlas-collection-round7/README.md', 'source_id': 'SRC-LEDGER-R7'},
    'r8': {'label': '第八轮（老年/婚礼/少年/丧葬定向）', 'path': 'atlas-collection/docs/atlas-collection-round8/evidence.csv',
           'doc': 'atlas-collection/docs/atlas-collection-round8/README.md', 'source_id': 'SRC-LEDGER-R8'},
    'r9': {'label': '第九轮（县市-乡镇-村逐级检索）', 'path': 'atlas-collection/docs/atlas-collection-round9/evidence.csv',
           'doc': 'atlas-collection/docs/atlas-collection-round9/README.md', 'source_id': 'SRC-LEDGER-R9'},
    'r10': {'label': '第十轮（非遗名录与传承人名单定向补证）', 'path': 'atlas-collection/docs/atlas-collection-round10/evidence.csv',
            'doc': 'atlas-collection/docs/atlas-collection-round10/README.md', 'source_id': 'SRC-LEDGER-R10'},
    'round11': {'label': '第十一轮（摄影展赛/摄影家作品集/摄影博客，290净新增）',
                'path': 'atlas-collection/docs/atlas-collection-round11/evidence.csv',
                'doc': 'atlas-collection/docs/atlas-collection-round11/README.md', 'source_id': 'SRC-LEDGER-R11'},
    'r8arch': {'label': '第八轮存档补采（Wayback公开快照）', 'path': 'atlas-archive-r8/docs/atlas-collection-archive/evidence.csv',
               'doc': 'atlas-archive-r8/docs/atlas-collection-archive/README.md', 'source_id': 'SRC-LEDGER-R8ARCH'},
    'texts-r8': {'label': '民国及以前文献与历史图版（5幅公有领域图版）',
                 'path': 'atlas-texts-r8/docs/atlas-texts-r8/plates.csv',
                 'doc': 'atlas-texts-r8/docs/atlas-texts-r8/README.md', 'source_id': 'SRC-LEDGER-TEXTS'},
    'texts-r8b': {'label': 'texts r8b 历史图版补遗（4幅清代民国图版；跨府分类）',
                  'path': 'atlas-texts-r8/docs/atlas-texts-r8b/plates.csv',
                  'doc': 'atlas-texts-r8/docs/atlas-texts-r8b/README.md', 'source_id': 'SRC-LEDGER-TEXTS8B'},
    'tier-a-supplement': {'label': 'A档25格定向补证（21幅补充线索/研究图）',
                          'path': 'atlas-collection-r7/docs/atlas-tier-a-supplement/evidence.csv',
                          'doc': 'atlas-collection-r7/docs/atlas-tier-a-supplement/README.md', 'source_id': 'SRC-LEDGER-TIERA'},
    'supplements-diannan-zhoucheng': {
        'label': '甸南/周城实物补采（23个新研究画面）',
        'path': 'atlas-form-pilot/docs/atlas-diannan-zhoucheng/image-delta.csv',
        'doc': 'atlas-form-pilot/docs/atlas-diannan-zhoucheng/README.md',
        'source_id': 'SRC-LEDGER-DZ'},
    'supplements-binchuan-wase': {
        'label': '宾川/挖色穿戴补采（40个净增画面）',
        'path': 'atlas-collection/docs/atlas-binchuan-wase/evidence-delta.csv',
        'doc': 'atlas-collection/docs/atlas-binchuan-wase/README.md',
        'source_id': 'SRC-LEDGER-BW'},
    'zhoucheng-wedding': {
        'label': '周城与苍洱婚礼双方及婚后穿戴（21个研究画面）',
        'path': 'atlas-form-pilot/docs/atlas-zhoucheng-wedding/figures.tsv',
        'doc': 'atlas-form-pilot/docs/atlas-zhoucheng-wedding/README.md',
        'source_id': 'SRC-LEDGER-ZW'},
}

def load_records(only_layers=None):
    recs = []
    def wanted(layer):
        return only_layers is None or layer in only_layers
    # --- baseline research / strict / candidate
    for r in (read_csv(EI / 'build/atlas-index-continuation/evidence.csv') if wanted('baseline') else []):
        st = (r.get('status') or '').strip()
        if st not in ('research', 'strict', 'candidate'):
            continue
        recs.append({
            'uid': 'baseline:' + r['record_id'], 'record_id': r['record_id'], 'layer': 'baseline',
            'branch': (r.get('branch') or '').strip() or 'unattributed', 'status': st,
            'age': r.get('age', ''), 'age_band': r.get('age_band', ''), 'role': r.get('role', ''),
            'person_or_object': r.get('person_or_object', ''), 'caption': r.get('caption', ''),
            'quote': r.get('quote', ''), 'occasion': r.get('occasion', ''), 'parts': r.get('parts', ''),
            'view': r.get('view', ''), 'kind': r.get('kind', ''), 'source_family': r.get('source_family', ''),
            'attribution_scope': 'strict_audited' if st == 'strict' else ('branch_reported' if r.get('branch') else 'unattributed'),
        })
    # --- rounds 3-9 + archive
    round_files = [
        ('r3', AC / 'docs/atlas-collection-round3/evidence.csv'),
        ('r4', AC / 'docs/atlas-collection-round4/evidence.csv'),
        ('r5', AC / 'docs/atlas-collection-round5/evidence.csv'),
        ('r6', AC / 'docs/atlas-collection-round6/evidence.csv'),
        ('r7', WS / 'docs/atlas-collection-round7/evidence.csv'),
        ('r8', AC / 'docs/atlas-collection-round8/evidence.csv'),
        ('r9', AC / 'docs/atlas-collection-round9/evidence.csv'),
        ('r10', AC / 'docs/atlas-collection-round10/evidence.csv'),
        ('r8arch', AR / 'docs/atlas-collection-archive/evidence.csv'),
    ]
    for layer, path in round_files:
        if not wanted(layer):
            continue
        for r in read_csv(path):
            br = (r.get('branch') or '').strip()
            recs.append({
                'uid': layer + ':' + r['record_id'], 'record_id': r['record_id'], 'layer': layer,
                'branch': br or 'unattributed', 'status': 'research',
                'age': r.get('age', ''), 'age_band': '', 'role': r.get('role', ''),
                'person_or_object': r.get('person_or_object', ''), 'caption': r.get('caption', ''),
                'quote': r.get('quote', ''), 'occasion': r.get('occasion', ''), 'parts': r.get('parts', ''),
                'view': r.get('view', ''), 'kind': r.get('kind', ''), 'source_family': r.get('source_family', ''),
                'attribution_scope': 'branch_reported' if br else 'unattributed',
            })
    # --- round11
    if wanted('round11'):
        for r in read_csv(AC / 'docs/atlas-collection-round11/evidence.csv'):
            br = (r.get('branch') or '').strip()
            if br in ('(未归支系)', '未归支系'):
                br = ''
            recs.append({
                'uid': 'round11:' + r['record_id'], 'record_id': r['record_id'], 'layer': 'round11',
                'branch': br or 'unattributed', 'status': 'research',
                'age': r.get('age', ''), 'age_band': '', 'role': r.get('role', ''),
                'person_or_object': r.get('person_or_object', ''), 'caption': r.get('caption', ''),
                'quote': r.get('quote', ''), 'occasion': r.get('occasion', ''), 'parts': r.get('parts', ''),
                'view': r.get('view', ''), 'kind': r.get('kind', ''), 'source_family': r.get('source_family', ''),
                'attribution_scope': 'branch_reported' if br else 'unattributed',
            })
    # --- texts r8 plates
    for p in (read_csv(TX / 'docs/atlas-texts-r8/plates.csv') if wanted('texts-r8') else []):
        recs.append({
            'uid': 'texts-r8:' + p['plate_id'], 'record_id': p['plate_id'], 'layer': 'texts-r8',
            'branch': 'dali-yunnan', 'status': 'research', 'age': '', 'age_band': '',
            'role': '', 'person_or_object': 'historical plate', 'caption': p.get('caption_zh', ''),
            'quote': p.get('caption_original', ''), 'occasion': '历史图版/文献', 'parts': p.get('components', ''),
            'view': '正面（版画）', 'kind': 'historical-photo', 'source_family': p.get('family_id', ''),
            'attribution_scope': 'state_wide_historical',
            'age_override': '历史图版（跨府分类）', 'occasion_override': '历史图版/文献',
            'view_override': ['front', 'side'],
        })
    # --- texts r8b plates
    if wanted('texts-r8b'):
        for p in read_csv(TX / 'docs/atlas-texts-r8b/plates.csv'):
            recs.append({
                'uid': 'texts-r8b:' + p['plate_id'], 'record_id': p['plate_id'], 'layer': 'texts-r8b',
                'branch': 'dali-yunnan', 'status': 'research', 'age': '', 'age_band': '',
                'role': '', 'person_or_object': 'historical plate', 'caption': p.get('caption_zh', ''),
                'quote': p.get('caption_original', ''), 'occasion': '历史图版/文献',
                'parts': p.get('components', ''), 'view': '正面（版画）', 'kind': 'historical-photo',
                'source_family': p.get('family_id', ''), 'attribution_scope': 'state_wide_historical',
                'age_override': '历史图版（跨府分类）', 'occasion_override': '历史图版/文献',
                'view_override': ['front', 'side'],
            })
    # --- tier-a supplement (21 supplementary/research images)
    if wanted('tier-a-supplement'):
        ta_src = {r['source_id']: r for r in read_csv(WS / 'docs/atlas-tier-a-supplement/sources.csv')}
        for r in read_csv(WS / 'docs/atlas-tier-a-supplement/evidence.csv'):
            raw_br = (r.get('branch_id') or '').strip()
            if raw_br == 'jianchuan-baqiu':
                br, attr = 'jianchuan', 'county_or_state_context'
            elif raw_br == 'unattributed' or raw_br not in BRANCH_NAME:
                br, attr = 'unattributed', 'unattributed'
            else:
                br, attr = raw_br, 'branch_reported'
            is_obj = '器物' in (r.get('person_or_object') or '')
            family = (ta_src.get(r.get('source_id', ''), {}) or {}).get('family', r.get('source_id', ''))
            recs.append({
                'uid': 'tier-a-supplement:' + r['evidence_id'], 'record_id': r['evidence_id'],
                'layer': 'tier-a-supplement', 'branch': br, 'status': 'research',
                'age': r.get('age', ''), 'age_band': '', 'role': '',
                'person_or_object': r.get('person_or_object', ''), 'caption': r.get('caption_original', ''),
                'quote': r.get('caption_original', '') or r.get('identity_basis', ''),
                'occasion': r.get('occasion', ''), 'parts': r.get('parts_visible', ''),
                'view': r.get('view', ''), 'kind': 'object' if is_obj else 'documentary',
                'source_family': family, 'attribution_scope': attr,
            })
    # --- supplements: diannan-zhoucheng research rows
    for r in (read_csv(FP / 'docs/atlas-diannan-zhoucheng/image-delta.csv') if wanted('supplements-diannan-zhoucheng') else []):
        if r.get('decision') != '新研究':
            continue
        scope = r.get('scope', '')
        br = 'heqing-diannan' if scope == '甸南' else ('dali-zhoucheng' if scope == '周城' else 'unattributed')
        subj = r.get('subject', '')
        loc = r.get('locator', '')
        vis = r.get('visible', '')
        text = subj + ' ' + loc + ' ' + vis
        if scope == '周城' and ('周城型' in text or '006125' in text or '001124' in text or '001126' in text):
            attr = 'type_name_only'
        elif '人台' in subj or '展' in text or '陈列' in subj:
            attr = 'exhibit_context'
        else:
            attr = 'branch_reported'
        parts_key = ' '.join([subj, loc, vis])
        is_obj = (any(k in subj for k in ['上衣', '背心', '长衫', '挡袖', '帽', '围腰', '云肩', '鞋'])
                  and '人台' not in subj and '劳作' not in subj and '受访' not in subj and '展示人物' not in subj)
        if any(k in text for k in ['劳作', '受访']):
            occ_ov = '日常/劳作'
        else:
            occ_ov = '展陈/展示'
        recs.append({
            'uid': 'supplements-diannan-zhoucheng:' + r['id'], 'record_id': 'DZ-' + r['id'],
            'layer': 'supplements-diannan-zhoucheng', 'branch': br, 'status': 'research',
            'age': '', 'age_band': '', 'role': subj, 'person_or_object': subj,
            'caption': loc + ' ' + vis, 'quote': vis, 'occasion': occ_ov,
            'parts': parts_key, 'view': r.get('view', ''),
            'kind': 'object' if is_obj else 'documentary',
            'source_family': 'diannan-zhoucheng', 'attribution_scope': attr,
            'occasion_override': occ_ov,
        })
    # --- supplements: binchuan-wase net frames
    bmap = {'萂村': 'binchuan', '宾川县范围': 'binchuan', '鹤庆甸南': 'heqing-diannan', '挖色': 'dali-wase',
            '挖色镇范围': 'dali-wase', '州域馆陈，产地待核': 'dali-yunnan', '大理沙村': 'dali-yunnan',
            '鹤庆新华': 'heqing', '宾川三河': 'dali-yunnan'}
    for r in (read_csv(AC / 'docs/atlas-binchuan-wase/evidence-delta.csv') if wanted('supplements-binchuan-wase') else []):
        if str(r.get('net_views', '')).strip() != '1':
            continue
        br = bmap.get(r.get('branch', ''), 'unattributed')
        age_raw = r.get('attested_age', '')
        age_val = '' if age_raw in ('不适用', '未证') else age_raw
        cap = (r.get('original_caption_or_context', '') + ' ' + r.get('visible_structure', '')).strip()
        occ_raw = r.get('attested_occasion', '')
        attr = 'branch_reported'
        if r.get('branch') in ('宾川县范围', '挖色镇范围', '州域馆陈，产地待核', '大理沙村', '宾川三河'):
            attr = 'county_or_state_context'
        recs.append({
            'uid': 'supplements-binchuan-wase:' + r['record_id'], 'record_id': 'BW-' + r['record_id'],
            'layer': 'supplements-binchuan-wase', 'branch': br, 'status': 'research',
            'age': age_val, 'age_band': '', 'role': age_raw, 'person_or_object': r.get('original_caption_or_context', ''),
            'caption': cap, 'quote': r.get('visible_structure', ''), 'occasion': '' if occ_raw == '未证' else occ_raw,
            'parts': cap, 'view': r.get('view', ''),
            'kind': 'object' if age_raw == '不适用' else 'documentary',
            'source_family': r.get('source_id', ''), 'attribution_scope': attr,
        })
    # --- zhoucheng-wedding research figures (split per subject code)
    subj_age = [('B', '新娘/新妇'), ('G', '新郎'), ('A', '混合/群像（未逐人）'), ('O', '混合/群像（未逐人）'),
                ('U', '未注'), ('?', '未注')]
    for r in (read_csv(FP / 'docs/atlas-zhoucheng-wedding/figures.tsv', delim='\t') if wanted('zhoucheng-wedding') else []):
        if r.get('status') != '研究':
            continue
        sid = r.get('subject', '')
        codes = [c.strip().split('-')[-1] for c in sid.split('|')]
        if sid.startswith('Z23'):
            br, attr = 'dali-zhoucheng', 'branch_context_attributed'
        elif sid.startswith('C26'):
            br, attr = 'dali-yunnan', 'town_context_attributed'
        else:
            br, attr = 'heqing', 'side_context'
        ages = []
        for c in codes:
            for code, label in subj_age:
                if c == code and label not in ages:
                    ages.append(label)
        if not ages:
            ages = ['未注']
        for idx, age_label in enumerate(ages):
            recs.append({
                'uid': 'zhoucheng-wedding:' + r['id'] + ':' + str(idx),
                'record_id': 'ZW-' + r['id'], 'layer': 'zhoucheng-wedding', 'branch': br,
                'status': 'research', 'age': '', 'age_band': '', 'role': age_label,
                'person_or_object': '人物/服饰（婚礼研究格）',
                'caption': r.get('locator', '') + ' ' + r.get('visible', ''),
                'quote': r.get('visible', ''), 'occasion': '婚礼/婚服',
                'parts': r.get('visible', '') + ' ' + r.get('locator', ''), 'view': r.get('angle', ''),
                'kind': 'documentary', 'source_family': 'zhoucheng-wedding', 'attribution_scope': attr,
                'age_override': age_label,
                'occasion_override': '婚礼/婚服',
                'same_suit_hint': '部分（同场婚礼新娘/新郎正、背、侧后；非四视图、非同套全件）'
                if br == 'dali-zhoucheng' else '',
            })
    # normalize each record
    for r in recs:
        r['age_norm'] = norm_age(r)
        r['occ_norm'] = norm_occasion(r)
        r['view_tags'] = norm_view(r)
        r['part_list'] = split_parts(r.get('parts', ''))
        # image_uid dedupes subject-split copies of the same source image
        if r['layer'] == 'zhoucheng-wedding':
            r['image_uid'] = 'zhoucheng-wedding:' + r['record_id']
        else:
            r['image_uid'] = r['uid']
    return recs

# ---------------------------------------------------------------------------
# 3. 局部形制研究（辅仁 r3..r3g + AF-120/121/122）
# ---------------------------------------------------------------------------
FORM_LAYERS = [
    ('r3', 'atlas-furen-form-r3', '辅仁部件研究 r3（10件/31原照/82观察/280框）'),
    ('r3b', 'atlas-furen-form-r3b', '辅仁部件研究 r3b（12件/26原照/96观察/283框）'),
    ('r3c', 'atlas-furen-form-r3c', '辅仁部件研究 r3c（14件/24原照/115观察/330框）'),
    ('r3d', 'atlas-furen-form-r3d', '辅仁部件研究 r3d（15件/25原照/132观察/275框）'),
    ('r3e', 'atlas-furen-form-r3e', '辅仁部件研究 r3e（20件/26原照/135观察/210框）'),
    ('r3f', 'atlas-furen-form-r3f', '辅仁部件研究 r3f（24件/40原照/175观察/230框）'),
    ('r3g', 'atlas-furen-form-r3g', '辅仁部件研究 r3g（30件/30原照/236观察/246框）'),
    ('r3h', 'atlas-furen-form-r3h', '辅仁部件研究 r3h（52件/52原照/469观察/551框）'),
    ('garment', 'atlas-garment-study', '辅仁 AF-120/121/122 局部形制研究（3件/6原照/18观察对/36框）'),
]
FORM_PART_MAP = [
    ('apron', ['围腰', '圍腰', '围裙', '圍裙']),
    ('head', ['童帽', '帽', '头帕', '頭帕', '头巾', '頭巾']),
    ('outer-robe', ['长衫', '長衫', '长衣', '長衣', '長袍']),
    ('vest', ['背心', '背心']),
    ('shirt', ['上衣', '上衣']),
    ('textile', ['围腰绑手', '圍腰綁手', '围腰绣带', '圍腰繡帶', '繡花片', '绣花片', '衣用布料', '布料', '織品',
                 '半成品', '縫綁染']),
    ('accessory', ['围涎', '圍涎', '肚兜', '圍兜']),
    ('carried', ['背扇', '揹兒帶', '背包', '袋']),
    ('shoes', ['鞋']),
    ('silver', ['银链', '銀鍊', '胸饰', '胸飾', '胸链', '胸鍊', '針線筒']),
    ('sash', ['腰带', '腰帶', '腰饰', '腰飾']),
]

def form_part_of(item):
    cls = ' '.join([str(item.get('object_class', '')), str(item.get('short_label', '')),
                    str(item.get('card_type_name', ''))])
    for part, keys in FORM_PART_MAP:
        if any(k in cls for k in keys):
            return part
    return 'accessory'

def load_form_studies():
    entries = []
    part_items = defaultdict(list)
    for layer, dirname, label in FORM_LAYERS:
        obs_path = FP / 'docs' / dirname / 'observations.json'
        data = json.loads(obs_path.read_text(encoding='utf-8'))
        items = data.get('items', [])
        for it in items:
            part = form_part_of(it)
            card = it.get('card', {})
            dims = card.get('dimensions', {}) if isinstance(card, dict) else {}
            if isinstance(dims, str):
                try:
                    dims = eval(dims)
                except Exception:
                    dims = {}
            if layer == 'garment':
                n_img = len(it.get('images', {})) if isinstance(it.get('images'), dict) else len(it.get('images', []))
                obs = len(it.get('rows', []))
                boxes = sum((1 if row.get('front_px') else 0) + (1 if row.get('back_px') else 0) for row in it.get('rows', []))
                views = {'front', 'back'}
                mult = True
                proportions = it.get('proportions', [])
            else:
                n_img = len(it.get('images', []))
                obs_list = it.get('observations', [])
                obs = len(obs_list)
                boxes = sum(len(o.get('boxes', [])) for o in obs_list)
                vc = it.get('view_coverage', {})
                views = set()
                if isinstance(vc, dict):
                    for key in ('front', 'side', 'back', 'detail'):
                        val = str(vc.get(key, '')).strip()
                        if not val:
                            continue
                        if val.startswith('无') or '无独立' in val[:8] or '未展示' in val or '未证' in val[:4]:
                            continue
                        views.add(key)
                    # fallback for any non-standard coverage text
                    if not views and any(not str(v).strip().startswith('无') for v in vc.values()):
                        views.add('front')
                mult = n_img >= 2 or 'multi' in views or len(views) >= 2
                proportions = []
            rec = {
                'layer': layer, 'batch': label, 'id': it.get('id', ''), 'accession': it.get('accession', ''),
                'short_label': it.get('short_label', ''), 'object_class': it.get('object_class', it.get('garment_class', '')),
                'card_type_name': it.get('card_type_name', '') or ('周城型（简述）' if layer == 'garment' else ''),
                'card_usage_text': it.get('card_usage_text', ''),
                'part': part, 'images': n_img, 'observations': obs, 'boxes': boxes,
                'views': sorted(views), 'multi_view': mult,
                'dims': dims, 'proportions': proportions,
                'branch_claim': it.get('branch_claim', ''),
                'ref': rel(obs_path),
            }
            entries.append(rec)
            part_items[part].append(rec)
    return entries, part_items

# ---------------------------------------------------------------------------
# 4. 尺寸/比例依据（r7 02-form）
# ---------------------------------------------------------------------------
DIM_PART_MAP = [
    ('apron', ['围腰', '围裙', '围腰把手', '围腰绣带', '腰片']),
    ('sash', ['腰带', '围腰带', '飘带', '系带']),
    ('head', ['帽', '头巾', '方巾', '帽花', '包头']),
    ('outer-robe', ['长衫', '长衣', '绕三灵女服']),
    ('shirt', ['上衣', '袖套', '袖口']),
    ('vest', ['背心', '坎肩']),
    ('shoes', ['鞋']),
    ('silver', ['银链', '针筒', '胸饰']),
    ('trousers', ['裤']),
    ('full', ['白族女子套装', '女服', '套装']),
]

def dim_part_of(obj):
    s = str(obj)
    for part, keys in DIM_PART_MAP:
        if any(k in s for k in keys):
            return part
    return 'full'

def load_dimensions():
    info = {'by_branch_part': defaultdict(list), 'ratios_by_branch_part': defaultdict(list),
            'heqing_dianbei_measures': [], 'garment_proportions': []}
    dim_path = WS / '02-form/proportions/_sources/object-dimensions-2026-12-05.yaml'
    dims = yaml.safe_load(dim_path.read_text(encoding='utf-8'))
    for branch, body in (dims.get('branches') or {}).items():
        for it in body.get('items', []):
            part = dim_part_of(it.get('object', ''))
            vals = it.get('values_cm')
            info['by_branch_part'][(branch, part)].append({
                'id': it.get('id', ''), 'object': it.get('object', ''), 'values_cm': vals,
                'construction': it.get('construction', ''), 'source': it.get('source', ''),
                'grade': it.get('grade', ''), 'limits': it.get('limits', ''),
            })
    # object ratios (heqing-diannan)
    ratio_path = WS / '02-form/proportions/heqing-diannan/object-ratios.yaml'
    ratios = yaml.safe_load(ratio_path.read_text(encoding='utf-8'))
    for rt in ratios.get('ratios', []):
        part = dim_part_of(rt.get('object', ''))
        info['ratios_by_branch_part'][('heqing-diannan', part)].append({
            'id': rt.get('id', ''), 'object': rt.get('object', ''), 'relation': rt.get('relation', ''),
            'values': rt.get('values', {}), 'interpretation': rt.get('interpretation', ''),
        })
    # heqing-dianbei girl measured ratios
    pb_path = WS / '02-form/proportions/P-heqing-dianbei-girl.yaml'
    pb = yaml.safe_load(pb_path.read_text(encoding='utf-8'))
    info['heqing_dianbei_girl'] = pb
    # garment study proportions
    gs = json.loads((FP / 'docs/atlas-garment-study/observations.json').read_text(encoding='utf-8'))
    for it in gs.get('items', []):
        for pr in it.get('proportions', []):
            info['garment_proportions'].append({
                'item': it.get('id'), 'accession': it.get('accession'), 'view': pr.get('view'),
                'ratio': pr.get('ratio_w_over_h'), 'span_px': pr.get('span_px'), 'error': pr.get('error'),
                'bounds_px': pr.get('bounds_px'), 'endpoints': pr.get('endpoints'),
            })
    return info

def fmt_cm(vals):
    if isinstance(vals, dict):
        parts = []
        for k, v in vals.items():
            if isinstance(v, list):
                parts.append(f"{k}={'-'.join(str(x) for x in v)}")
            elif isinstance(v, dict):
                parts.append(f"{k}=" + '/'.join(f"{kk}:{vv}" for kk, vv in v.items()))
            else:
                parts.append(f"{k}={v}")
        return '，'.join(parts)
    if isinstance(vals, list):
        return '×'.join(str(x) for x in vals)
    return str(vals)

def build_dim_text(branch, part, diminfo):
    chunks = []
    entries = diminfo['by_branch_part'].get((branch, part), [])
    if entries:
        bits = []
        for e in entries[:4]:
            bits.append(f"{e['object']} {fmt_cm(e['values_cm'])}cm[级{e['grade']}]")
        if len(entries) > 4:
            bits.append(f"等{len(entries)}项")
        chunks.append('馆卡/文献物件尺寸（非人体H，测点/测量状态未证）：' + '；'.join(bits))
    ratios = diminfo['ratios_by_branch_part'].get((branch, part), [])
    if ratios:
        bits = [f"{r['object']}：{r['relation']}={r['values'].get('ratio')}（同文献物件内比，非穿戴H）" for r in ratios[:4]]
        chunks.append('馆藏/文献物件内比：' + '；'.join(bits))
    if branch == 'dali-zhoucheng' and part in ('shirt', 'vest', 'outer-robe'):
        gps = [g for g in diminfo['garment_proportions'] if g['item'] in ('AF-120', 'AF-121', 'AF-122')]
        gp_bits = []
        for g in gps:
            if part == 'shirt' and g['item'] == 'AF-120' or part == 'vest' and g['item'] == 'AF-121' or part == 'outer-robe' and g['item'] == 'AF-122':
                gp_bits.append(f"{g['item']} {g['view']} W/H={g['ratio']}（±{g['error']}，{g['span_px'][0]}×{g['span_px'][1]}px）")
        if gp_bits:
            chunks.append('同图平铺投影比（非实物尺寸/非人体H）：' + '；'.join(gp_bits))
    if branch == 'heqing-dianbei' and part == 'head':
        pb = diminfo.get('heqing_dianbei_girl') or {}
        ms = pb.get('measures', [])
        bits = [f"{m.get('name')}={m.get('ratio')}H（{m.get('min')}–{m.get('max')}）" for m in ms[:5]]
        if bits:
            chunks.append('P-heqing-dianbei-girl 已测同图头宽比（measured；基于E-P009/E-P012/E-P013旧登记照；侧面缺、无法解锁四视图）：' + '；'.join(bits))
    if not chunks:
        chunks.append('未证（无分支级可核尺寸/比例；需同人同套同图H+目标件同框，平铺/人台/文献尺寸不可换算）')
    return '；'.join(chunks)

# ---------------------------------------------------------------------------
# 5. 文献/史料与待证项
# ---------------------------------------------------------------------------
BRANCH_PENDING = {
    'binchuan': '萂村白底多视合成/展示图无逐图题注、年龄与场合多未注；《萂村》画册原摄影/ISBN/授权缺；鸡足山沙址与萂村少年男/少女、童帽同件正背缺；丧葬/回门逐图身份缺',
    'dali-yunnan': '馆藏总目/藏品号与图录未获（省博2020展7支、大理州博28套、民博、北服）；可发布授权与肖像同意0；跨府历史图版不可作现代支系依据',
    'dali-zhoucheng': '缺同人同套正/侧/背严格全身照与授权；周城型馆卡采集村/征集卡/尺标缺；《杨氏启礼族谱序》原谱未获；喜洲/周城分记',
    'dali-xizhou': '喜洲本村独立服饰图/馆藏0；芸作银绣坊归周城村；《喜洲镇志》正文/王柯论文全文未获',
    'dali-haidong': '省博“海东老年赶会服”仅展签描述、无藏品号/图；海东镇/洱海东岸片区歧义；缺同人侧背与严格授权',
    'dali-shangguan': '上关镇/喜洲上关村歧义未决；王秉秀盛装同人正/侧/背与2021高清原刊缺；鱼尾帽/7米包头实物缺',
    'dali-wase': '少女/婚后/老年三档同人正侧背缺；高建辉馆陈原件/背面/尺标缺；挖色≠海东，镇域图不可当村服',
    'dali-yinqiao': '银桥茶厂少男少女逐图姓名年龄性别缺；湾桥/凤仪直接形制与乾隆《赵州志》原文缺；古生村仅活动语境',
    'dalishi': '龙下登灯笼队/龙丫头为仪式角色服装，逐人身份与监护人同意缺；不可作日常少年/少女档',
    'eryuan': '县级/乡镇走秀与儿童舞台服多，支系归属待考；松鹤村属茈碧湖镇，梅林走秀不可归凤羽/邓川',
    'eryuan-fengyu': '凌峰原刊/凤凰帽原摄影与授权未获；同人同套正/侧/背与逐图实名原注缺；凤凰帽白语全文/口述与高子涵、杨浩来全文缺',
    'eryuan-dengchuan': '邓川镇本镇日常服饰单图0；右所城西/阿吉慧异体未证；《洱源县民族宗教志》1960年代邓川少女头饰内页付费未取；鼓钉帽/鱼尾帽实物缺',
    'eryuan-laping': '仅省博展签描述、无藏品号与图；腊坪与西山/乔后关系未证；《白族社会历史调查》西山调查原文未获',
    'eryuan-xishan-qiaohou': '西山/乔后实物与调查原文缺；乔后布鞋7图以制鞋老人为主、缺穿戴正侧背与同人身份',
    'heqing': '县级图多、未分甸南/甸北；松桂/六合白族妇女装原刊未获；白依人火草衣不得混入白族六合妇女装',
    'heqing-dianbei': '佩戴侧面缺（G1.5 BLOCKED）；“白蝴蝶”与“六银簪”是否同物待田野；比例仅旧登记照同图H且围裙垂长等缺；缺严格/授权',
    'heqing-diannan': '同人同套正/侧/背全身缺；陈萍征集套藏号/原刊/尺标未获；杨文焕/杨芝雄全套新娘装原图缺；彩龙帖作者姓名/村籍/授权缺；帽花左右与镜像待核',
    'heqing-liuhe': '六合白族妇女装公开图0（公开影像为彝族支系白依人火草衣）；中江无独立服饰材料；王文铭《大理文化》2005(1)原刊缺；“2丈4尺”仅网络线索',
    'jianchuan': '县展演/新郎/中年妇女图混县域；三河/金华/沙溪须拆档；旧志原书与全文缺',
    'jianchuan-jinhua': '严格18张可发布仍0（授权/肖像同意缺）；省博金华新娘服藏品号/高清图/图录缺；日常女装与三河黑包头须分村；非鞋部件背面缺',
    'jianchuan-sanhe': '三河兔耳帽/服饰实物与馆藏0；三河—九河逐项对比缺；少年/已婚身份原注缺',
    'jianchuan-shaxi': '米子坪山花服实物/旧照0；石宝山歌会9图为48小时预览页、非长期刊载；逐图题注/身份/授权缺',
    'lanping': '拉玛人实物/照片/色彩/年龄婚否仅摘要+石登乡一个田野点；民博4104为勒墨人非拉玛；张岳芳4图仅半身同人；缺第二村',
    'lijiang-jiuhe': '实物尺寸与“12条布/册首巾/搿角子”关系未核；张娟论文全文缺；九河4图逐图无题注；白语称谓缺母语者复核',
    'midu': '《弥渡县志》原文未读；无白族服饰实物/图；仅《蛮书》白崖城史地',
    'other-counties': '州内其他县未录；需按县补条目与实物',
    'weishan': '《巍山彝族回族自治县志》付费未读；仅1图为地域语境（未注民族/支系），无直接服饰实物',
    'xiangyun': '《祥云县志》/民族宗教志未读；培训/庙会图未归支系；无直接服饰实物',
    'yangbi': '仅白塔箐当代报道1条；无实物/馆藏/图；刺绣与头帕/裹背形制缺',
    'yunlong': '云龙9图为梨花节走秀/展演群像，无逐图题注、村籍与身份；云龙关坪/黑布帕/白石须分档',
    'yunlong-baishi': '长新完小为老绣片/嫁衣再设计展演服，非日常传统；白石羊皮衣7图缺身份/正侧背；羊皮衣材质与形制待核',
    'yunlong-guanping': '字勤飞9图640px无逐图题注；新娘/老年同人正侧背与逐图身份缺；高建辉m6203原图/展签缺；杨会芬/杨明祥图-人绑定待核',
    'yunlong-heibupa': '“二丈四尺/未婚不露顶/婚后露顶/红绳分盘/银双尖簪”公开无原文，建议撤回或降为未证；仅泛述；实物/馆藏0',
    'baoshan-ashizhai': '村别实地服饰图缺（仅2018会议1图与瓦窑三寨语境）；7米白/黑布包头实物缺；“三道海贝”属碧江/勒墨人勿混',
    'appendix': '玉溪因远等州外散居仅当代记录1条；缺实物/图/尺寸；不可与兰坪/九河混档',
    'unattributed': '无支系归属，保留观察但不入正式矩阵；馆藏/群像/语境图不可冒充任何支系；需补采集村/支系原文与人物身份',
    'part-level': '馆卡型名（周城型/沙坪型/白族型/大理型）≠村籍；缺采集村/征集卡/原始无 watermark 图/带尺标正背/授权；单视角件不得外推背侧与厚度',
}

def load_literature():
    lit_rows = []
    bh_dir = EI / 'docs/atlas-branch-history'
    entries = json.loads((bh_dir / 'literature-entries.json').read_text(encoding='utf-8'))
    if isinstance(entries, dict):
        entries = entries.get('entries', [])
    for e in entries:
        eid = str(e.get('id') or e.get('entry_id') or '')
        branches = e.get('branches', '')
        ctx = e.get('context_branches', '')
        if isinstance(branches, str):
            branches_text = branches.strip("[]'\"")
        else:
            branches_text = '|'.join(branches)
        if isinstance(ctx, str):
            ctx_text = ctx.strip("[]'\"")
        else:
            ctx_text = '|'.join(ctx)
        scope = branches_text + ((' / context: ' + ctx_text) if ctx_text else '')
        parts = e.get('parts', '')
        if isinstance(parts, str):
            parts = parts.strip("[]'\"")
        else:
            parts = '|'.join(parts)
        lit_rows.append({
            'source_id': 'LIT-BH-' + eid,
            'source_class': 'literature_history',
            'title': e.get('title', ''),
            'author_or_issuer': e.get('author', ''),
            'year': str(e.get('year', '')),
            'branch_scope': scope,
            'evidence_tier': e.get('tier', '') or e.get('evidence_tier', ''),
            'relation': 'direct' if branches_text else 'context',
            'locator_type': 'ledger',
            'locator_or_path': 'atlas-evidence-index/docs/atlas-branch-history/literature-by-branch.tsv',
            'url': e.get('source_url', '') + ((' ; ' + e['alt_url']) if e.get('alt_url') else ''),
            'usable_for': e.get('form_scope', '') or e.get('provable', ''),
            'caveats': e.get('unverified', ''),
            'used_in': 'matrix: literature (branch-history)',
            'parts': parts,
            'entry_ref': eid,
        })
    # p0 literature
    p0_path = EI / 'docs/atlas-branch-history-p0/literature.tsv'
    for r in read_csv(p0_path, delim='\t'):
        lit_rows.append({
            'source_id': 'LIT-P0-' + r.get('entry_id', ''),
            'source_class': 'literature_history_p0',
            'title': r.get('title', ''),
            'author_or_issuer': r.get('author', ''),
            'year': str(r.get('year', '')),
            'branch_scope': r.get('branch_ids', ''),
            'evidence_tier': r.get('evidence_tier', ''),
            'relation': r.get('relation', ''),
            'locator_type': 'ledger',
            'locator_or_path': 'atlas-evidence-index/docs/atlas-branch-history-p0/literature.tsv',
            'url': r.get('source_url', ''),
            'usable_for': r.get('form_scope', '') or r.get('provable', ''),
            'caveats': r.get('unverified', ''),
            'used_in': 'matrix: literature (branch-history-p0)',
            'parts': r.get('parts', ''),
            'entry_ref': r.get('entry_id', ''),
        })
    # texts r8 literature
    for r in read_csv(TX / 'docs/atlas-texts-r8/literature.tsv', delim='\t'):
        lit_rows.append({
            'source_id': 'LIT-TX8-' + r.get('record_id', ''),
            'source_class': 'literature_history_texts',
            'title': r.get('title', ''),
            'author_or_issuer': r.get('author', ''),
            'year': str(r.get('year', '')),
            'branch_scope': r.get('branch_scope', ''),
            'evidence_tier': r.get('evidence_type', ''),
            'relation': 'direct/context',
            'locator_type': 'ledger',
            'locator_or_path': 'atlas-texts-r8/docs/atlas-texts-r8/literature.tsv',
            'url': r.get('source_url', ''),
            'usable_for': (r.get('notes', '') or '')[:400],
            'caveats': r.get('limits', ''),
            'used_in': 'matrix: literature (texts-r8)',
            'parts': r.get('parts_covered', ''),
            'entry_ref': r.get('record_id', ''),
        })
    return lit_rows, entries

def part_match(text, part):
    if not text:
        return False
    s = str(text)
    for canon, aliases in PART_ALIASES:
        if canon == part:
            if any(a in s for a in aliases if len(a) >= 1):
                return True
    return False

# ---------------------------------------------------------------------------
# 6. 来源索引
# ---------------------------------------------------------------------------
def build_sources(lit_rows, form_entries):
    rows = []
    def add(sid, cls, title, issuer, year, bscope, tier, loc, path, url, usable, caveats, used_in):
        rows.append({
            'source_id': sid, 'source_class': cls, 'title': title, 'author_or_issuer': issuer, 'year': year,
            'branch_scope': bscope, 'evidence_tier': tier, 'relation': '', 'locator_type': loc,
            'locator_or_path': path, 'url': url, 'usable_for': usable, 'caveats': caveats,
            'used_in': used_in, 'parts': '', 'entry_ref': '',
        })
    # ledgers & docs
    ledger_specs = [
        ('SRC-LEDGER-BASE', 'baseline index ledger (research/strict/candidate)',
         'atlas-evidence-index/build/atlas-index-continuation/evidence.csv', 'atlas-evidence-index/docs/atlas-continuation.md',
         '基线 1023 关联（研究349/严格18/候选567）；研究唯一画面292'),
        ('SRC-LEDGER-R3', 'round3 证据台账（322图）', 'atlas-collection/docs/atlas-collection-round3/evidence.csv',
         'atlas-collection/docs/atlas-collection-round3/README.md', '辅仁177件254图+脉源+新增公开源；严格/可发布0'),
        ('SRC-LEDGER-R4', 'round4 证据台账（92图）', 'atlas-collection/docs/atlas-collection-round4/evidence.csv',
         'atlas-collection/docs/atlas-collection-round4/README.md', '萂村丧葬/甸南婚礼/九河/银桥/长新等；严格/可发布0'),
        ('SRC-LEDGER-R5', 'round5 证据台账（17图）', 'atlas-collection/docs/atlas-collection-round5/evidence.csv',
         'atlas-collection/docs/atlas-collection-round5/README.md', '凤羽4/玄金花画册13；严格/可发布0'),
        ('SRC-LEDGER-R6', 'round6 证据台账（27图）', 'atlas-collection/docs/atlas-collection-round6/evidence.csv',
         'atlas-collection/docs/atlas-collection-round6/README.md', '右所/王秉秀/杨文焕/芸作/瓦窑；严格/可发布0'),
        ('SRC-LEDGER-R7', 'round7 证据台账（34图）', 'atlas-collection-r7/docs/atlas-collection-round7/evidence.csv',
         'atlas-collection-r7/docs/atlas-collection-round7/README.md', '五馆+高校+图录；馆藏号0/34；严格/可发布0'),
        ('SRC-LEDGER-R8', 'round8 证据台账（94图）', 'atlas-collection/docs/atlas-collection-round8/evidence.csv',
         'atlas-collection/docs/atlas-collection-round8/README.md', '凤羽30/甸南28/老年/少年/婚礼；严格/可发布0'),
        ('SRC-LEDGER-R9', 'round9 证据台账（84图）', 'atlas-collection/docs/atlas-collection-round9/evidence.csv',
         'atlas-collection/docs/atlas-collection-round9/README.md', '萂村35/上关双廊13/凤羽9/沙溪9；严格/可发布0'),
        ('SRC-LEDGER-R8ARCH', 'archive r8 证据台账（24图）', 'atlas-archive-r8/docs/atlas-collection-archive/evidence.csv',
         'atlas-archive-r8/docs/atlas-collection-archive/README.md', 'Wayback公开快照找回；云龙9/周城7；严格/可发布0'),
        ('SRC-LEDGER-TEXTS', 'texts r8 历史图版（5图）+文献17条', 'atlas-texts-r8/docs/atlas-texts-r8/plates.csv',
         'atlas-texts-r8/docs/atlas-texts-r8/README.md', '1761/1873/1883公有领域图版；非支系级'),
        ('SRC-LEDGER-DZ', '甸南/周城实物补采（23新研究）', 'atlas-form-pilot/docs/atlas-diannan-zhoucheng/image-delta.csv',
         'atlas-form-pilot/docs/atlas-diannan-zhoucheng/README.md', '周城9/甸南14；Au-120/121/122平铺正反；严格0'),
        ('SRC-LEDGER-BW', '宾川/挖色补采（40净增）', 'atlas-collection/docs/atlas-binchuan-wase/evidence-delta.csv',
         'atlas-collection/docs/atlas-binchuan-wase/README.md', '萂村/宾川/挖色/甸南/新华；严格0'),
        ('SRC-LEDGER-ZW', '周城/苍洱婚礼研究（21研究画面）', 'atlas-form-pilot/docs/atlas-zhoucheng-wedding/figures.tsv',
         'atlas-form-pilot/docs/atlas-zhoucheng-wedding/README.md', '实婚叙事同场新娘/新郎正/背/侧后；非四视图'),
        ('SRC-ROUNDS-R3R4', 'r3/r4并入复核与门禁清单', 'atlas-evidence-index/docs/atlas-rounds-r3r4/gate-checklist.csv',
         'atlas-evidence-index/docs/atlas-rounds-r3r4/README.md', '严格18/可发布0；S1–S7/P1–P5逐项缺口'),
        ('SRC-BRANCH-HISTORY', '35支系历史文献台账（95条/344行）', 'atlas-evidence-index/docs/atlas-branch-history/README.md',
         'atlas-evidence-index/docs/atlas-branch-history/literature-by-branch.tsv', '核心68+当代27；34/35有直接条目'),
        ('SRC-BRANCH-HISTORY-P0', 'P0/P1补缺与旧志对校（74条/35复核）', 'atlas-evidence-index/docs/atlas-branch-history-p0/README.md',
         'atlas-evidence-index/docs/atlas-branch-history-p0/literature.tsv', '旧志对校14条、纠错9处；仍缺项清单'),
        ('SRC-SUPPLEMENTS', '四地两批补采交叉核对（可画边界）', 'atlas-evidence-index/docs/atlas-supplements/README.md',
         'atlas-evidence-index/docs/atlas-supplements/components.tsv', '101嵌图差额/55主线/12旁支；strict/publish 0'),
        ('SRC-GEO-CHECK', '地名与支系归属核对（50项）', 'atlas-collection-r7/docs/atlas-geography-check/village-branch.tsv',
         'atlas-collection-r7/docs/atlas-geography-check/README.md', '确认35/部分7/更正5/存疑2/未找到1'),
        ('SRC-ATTR-FIX', '归属补证与更正对照（110行/42证据）', 'atlas-collection-r7/docs/atlas-attribution-fix/corrections.tsv',
         'atlas-collection-r7/docs/atlas-attribution-fix/README.md', '上关/4104/荛村/六合/喜洲/邓川/阿石寨/彩龙/甸南'),
        ('SRC-R7-DIMS', '物件尺寸参考YAML（甸南/甸北/周城）', 'atlas-collection-r7/02-form/proportions/_sources/object-dimensions-2026-12-05.yaml',
         'atlas-collection-r7/02-form/proportions/README.md', 'cm物件尺寸，非人体H；grade B/C；测点/状态未证'),
        ('SRC-R7-RATIOS', '甸南物件内比与比例任务', 'atlas-collection-r7/02-form/proportions/heqing-diannan/object-ratios.yaml',
         'atlas-collection-r7/02-form/proportions/heqing-diannan/README.md', '9条物件内比；human_scale_available=false'),
        ('SRC-R7-DB-RATIO', '甸北少女同图头宽比（measured）', 'atlas-collection-r7/02-form/proportions/P-heqing-dianbei-girl.yaml',
         'atlas-collection-r7/02-form/proportions/heqing-dianbei/README.md', '头宽H比；基于旧登记照；侧面缺/围裙垂长缺'),
        ('SRC-R7-CONTRACTS', '绘图契约（周城/甸北）', 'atlas-collection-r7/02-form/drawing/contracts/dali-zhoucheng.yaml',
         'atlas-collection-r7/02-form/drawing/contracts/heqing-dianbei.yaml', 'drawable=false/generation_allowed=false；逐槽allowed/forbidden'),
        ('SRC-R7-COMPONENTS', '部件形制YAML（28条，支系已核）', 'atlas-collection-r7/02-form/components/head/head-heqing-diannan.yaml',
         'atlas-collection-r7/02-form/components/README.md', '已核部件形制claims；未达四视图/严格'),
        ('SRC-FORM-ALL', '局部形制研究总表（辅仁125件+AF3件）', 'atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json',
         'atlas-form-pilot/docs/atlas-garment-study/README.md', '128件/208原照/989观察/1890像素框；branch_claim全空'),
    ]
    for sid, title, path, doc, usable in ledger_specs:
        add(sid, 'ledger_or_analysis', title, 'march-dali-costume 项目工作区', DATE, '多支系/部件',
            '研究台账/分析', 'ledger', path, '', usable, '只读；不构成再发布许可；详见对应README', 'matrix: basis_paths')
    # add individual form study layer rows
    for layer, dirname, label in FORM_LAYERS:
        sid = 'SRC-FORM-' + layer.upper()
        add(sid, 'form_study', label, 'atlas-form-pilot', DATE, '未归支系（馆卡型名）', '内部形制研究',
            'ledger', f'atlas-form-pilot/docs/{dirname}/observations.json',
            f'atlas-form-pilot/docs/{dirname}/README.md' if (FP / 'docs' / dirname / 'README.md').exists() else '',
            '局部形制研究/像素框依据；不计严格/可发布', '不改正式配额；branch_claim空；单视角不可外推', 'matrix: form_study_basis')
    # add literature rows
    for r in lit_rows:
        rows.append(r)
    # texts plates as source rows
    for p in read_csv(TX / 'docs/atlas-texts-r8/plates.csv'):
        rows.append({
            'source_id': 'PLATE-' + p['plate_id'], 'source_class': 'historical_plate',
            'title': p.get('title_cn', ''), 'author_or_issuer': p.get('author', ''), 'year': str(p.get('year', '')),
            'branch_scope': p.get('branch_scope', ''), 'evidence_tier': '历史图版', 'relation': 'context',
            'locator_type': 'plate', 'locator_or_path': 'atlas-texts-r8/docs/atlas-texts-r8/plates.csv',
            'url': p.get('source_page_url', ''), 'usable_for': p.get('caption_zh', '')[:400],
            'caveats': p.get('limits', ''), 'used_in': 'matrix: literature (texts-r8 plates)',
            'parts': p.get('components', ''), 'entry_ref': p.get('plate_id', ''),
        })
    # dedupe source ids
    seen = set(); out = []
    for r in rows:
        if r['source_id'] in seen:
            continue
        seen.add(r['source_id']); out.append(r)
    return out

# ---------------------------------------------------------------------------
# 7. 汇总与分级
# ---------------------------------------------------------------------------
def view_stats(views):
    c = Counter()
    clean = {'front': 0, 'side': 0, 'back': 0, 'multi': 0, 'oblique': 0, 'detail': 0, 'top': 0}
    group = 0
    other = 0
    for tags in views:
        for t in tags:
            c[t] += 1
        if 'group' in tags:
            group += 1
        else:
            for k in clean:
                if k in tags:
                    clean[k] += 1
        if tags == {'other'}:
            other += 1
    return c, clean, group, other

def assign_tier(cell, branch, age, occ, part):
    nR = len(cell['research']); nS = len(cell['strict']); n = nR + nS
    c, clean, group, other = view_stats(cell['views'])
    if n == 0:
        return 'C', '无研究级图像'
    if branch == 'unattributed':
        return 'C', '未归支系：保留观察但不入正式矩阵，不能作支系绘图依据'
    clean_n = sum(1 for tags in cell['views'] if 'group' not in tags and
                  (tags & {'front', 'side', 'back', 'multi', 'oblique', 'detail', 'top'}))
    if clean_n == 0:
        return 'C', '只有群像/语境或不可用视角，无单人/单件可见结构'
    strict_cov = (nS >= 2 and ((clean['front'] >= 1 and (clean['side'] + clean['back'] + clean['multi'] + clean['oblique']) >= 1)
                                or clean['side'] >= 1 or clean['back'] >= 1 or clean['multi'] >= 1))
    coverage_ok = ((clean['front'] >= 1 and (clean['side'] >= 1 or clean['back'] >= 1 or clean['multi'] >= 1))
                   or (clean['multi'] >= 1 and (clean['front'] + clean['side'] + clean['back']) >= 1)
                   or strict_cov)
    allowed_ages = ('儿童', '少年', '少女', '少年男', '青年', '新娘/新妇', '新郎', '中年', '老年')
    identity_ok = age in allowed_ages
    if age == '器物/无穿戴者':
        identity_ok = occ == '展陈/展示'
    occasion_ok = occ not in ('未注', '舞台/展演', '工艺/教学', '肖像/采访', '历史图版/文献')
    if nS >= 2:
        occasion_ok = True
    not_mostly_group = clean_n >= group
    level_ok = BRANCH_LEVEL.get(branch) == 'L3'
    scope_ok = branch not in ('unattributed', 'dali-yunnan') and not branch.startswith('appendix')
    if coverage_ok and identity_ok and occasion_ok and not_mostly_group and level_ok and scope_ok and (n >= 2 or nS >= 2):
        note = '多视角/正背覆盖+身份/场合明确；仅限局部形制研究/试点，非严格/可发布'
        if cell.get('attribution_scope') == 'type_name_only':
            note += '；馆卡型名≠村籍'
        return 'A', note
    miss = []
    if coverage_ok and (not identity_ok or not occasion_ok or not not_mostly_group or not level_ok or not scope_ok):
        if not identity_ok: miss.append('年龄/身份未注或群像')
        if not occasion_ok: miss.append('场合未注或仅工艺/舞台/肖像/历史图版语境')
        if not not_mostly_group: miss.append('群像占比高')
        if not level_ok: miss.append('非L3支系/县域或州域语境')
        if not scope_ok: miss.append('州域通用层/州外/未归支系')
        return 'B', '有可见结构但缺关键项（' + '；'.join(miss) + '）'
    return 'B', '有研究级图但缺侧/背/多视角或严格依据（可试画，仅限可见局部）'

def same_suit_text(branch, age, occ, part, cell, nS, clean, group, multi):
    hints = []
    for r in cell['records']:
        h = r.get('same_suit_hint')
        if h and h not in hints:
            hints.append(h)
    if hints:
        return '；'.join(hints[:2])
    if nS > 0:
        return '非同人同套四视图（严格单幅/多幅审核；人物13/鞋5，未成完整正/侧/背）'
    if branch == 'binchuan' and any(x.get('layer') == 'r5' for x in cell['records']):
        return '部分（《萂村》画册页同人正/背两视翻拍；非原始文件）'
    if branch == 'heqing-diannan' and age == '新娘/新妇' and occ == '婚礼/婚服':
        return '未证同人同套正/侧/背全身（多来源代表集；彩龙帖作者自述新娘但仅正/侧/半身）'
    if branch == 'eryuan-fengyu' and age == '老年':
        return '非同人同套（多为不同奶奶/群体/肖像；无单人四视图）'
    if branch == 'dali-zhoucheng' and occ == '婚礼/婚服':
        return '部分（同场婚礼新娘/新郎正、背、侧后；非四视图/非同套全件）'
    if multi >= 1:
        return '多视合成/多角度（需逐件核对是否同物/同套；不得默认同人同套）'
    if group >= 1 and clean.get('front', 0) == 0:
        return '群像/多人，不可拼套或作同人同套'
    return '无同人同套正/侧/背证据'

def build_evidence_cells(records, diminfo, form_part_items, lit_entries):
    cells = defaultdict(lambda: {'research': set(), 'strict': set(), 'publishable': set(), 'candidate': set(),
                                 'views': [], 'layers': Counter(), 'kinds': Counter(), 'records': []})
    for r in records:
        if not r['branch']:
            r['branch'] = 'unattributed'
        for part in r['part_list']:
            key = (r['branch'], r['age_norm'], r['occ_norm'], part)
            cell = cells[key]
            if r['status'] == 'candidate':
                cell['candidate'].add(r['uid']); continue
            if r['status'] == 'strict':
                cell['strict'].add(r['uid'])
            else:
                cell['research'].add(r['uid'])
            cell['views'].append(r['view_tags'])
            cell['layers'][r['layer']] += 1
            cell['kinds'][r['kind']] += 1
            cell['records'].append(r)
    # build literature lookup by branch
    return cells

def literature_text(branch, part, bh_rows, p0_rows, texts_count):
    direct = [e for e in bh_rows if e.get('branch_id') == branch and e.get('relation') == 'direct']
    context = [e for e in bh_rows if e.get('branch_id') == branch and e.get('relation') != 'direct']
    core_tiers = ('史料', '志书', '学术', '馆藏', '民间说法')
    direct_core = [e for e in direct if e.get('evidence_tier') in core_tiers]
    by_tier = Counter(e.get('evidence_tier', '') for e in direct_core)
    tier_bits = '/'.join(f"{k}{v}" for k, v in by_tier.items() if v)
    part_direct = [e for e in direct if part_match(e.get('parts', ''), part)]
    p0_direct = [r for r in p0_rows if branch in (r.get('branch_ids', '') or '') and r.get('relation') == 'direct']
    p0_part = [r for r in p0_direct if part_match(r.get('parts', ''), part)]
    chunks = []
    if direct_core:
        chunks.append(f"支系史文献：直接核心{len(direct_core)}条" + (f"（{tier_bits}）" if tier_bits else '') + f"、语境{len(context)}条")
    elif direct:
        chunks.append(f"支系史文献：直接当代{len(direct)}条、语境{len(context)}条（缺核心历史条目）")
    elif context:
        chunks.append(f"支系史文献：无直接条目、仅语境{len(context)}条")
    else:
        chunks.append('支系史文献：无直接条目')
    if part_direct:
        ids = '、'.join(f"{e.get('entry_id','')}" for e in part_direct[:3])
        chunks.append(f"部件相关{len(part_direct)}条（{ids}）")
    if p0_direct:
        chunks.append(f"P0补缺直接{len(p0_direct)}条" + (f"（部件相关{len(p0_part)}条）" if p0_part else ''))
    if branch == 'dali-yunnan' and texts_count:
        chunks.append(f"historical plates {texts_count}幅/文献30条（r8 1761/1873/1883 + r8b 1761/1769/1873/清末；跨府分类，非现代支系）")
    return '；'.join(chunks)

def pending_text(branch, part, age, occ, st, cell, form_part_items):
    items = []
    base = BRANCH_PENDING.get(branch, '')
    if base:
        items.append(base)
    if st['nS'] == 0:
        items.append('无严格准入（S1–S7未过）')
    items.append('可发布0（影像再分发许可/肖像同意未核）')
    if age in ('未注', '混合/群像（未逐人）'):
        items.append('缺年龄/身份原注或单人身份绑定')
    if occ in ('未注',):
        items.append('缺场合原注')
    if st['n'] == 0:
        items.append('无研究级图像（需补可定位新帧）')
    elif st['clean']['side'] == 0 and st['clean']['back'] == 0:
        items.append('缺严格侧面与背面')
    elif st['clean']['side'] == 0:
        items.append('缺严格侧面')
    elif st['clean']['back'] == 0:
        items.append('缺背面')
    if not form_part_items.get(part):
        items.append('该部件无像素框形制研究')
    # dedupe preserve order
    out = []
    for x in items:
        if x and x not in out:
            out.append(x)
    return '；'.join(out[:5])


def _counts(cell):
    return (len(cell['research']) if cell else 0, len(cell['strict']) if cell else 0,
            len(cell['publishable']) if cell else 0, len(cell['candidate']) if cell else 0)


def main():
    OUT = BASE
    OUT.mkdir(parents=True, exist_ok=True)
    BUILD.mkdir(parents=True, exist_ok=True)
    records = load_records()
    base_records = load_records(only_layers={'baseline'})
    form_entries, form_part_items = load_form_studies()
    diminfo = load_dimensions()
    lit_rows, bh_entries = load_literature()
    bh_rows = read_csv(EI / 'docs/atlas-branch-history/literature-by-branch.tsv', delim='\t')
    p0_rows = read_csv(EI / 'docs/atlas-branch-history-p0/literature.tsv', delim='\t')
    texts_r8_count = len(read_csv(TX / 'docs/atlas-texts-r8/plates.csv'))
    texts_r8b_count = len(read_csv(TX / 'docs/atlas-texts-r8b/plates.csv'))
    texts_count = texts_r8_count + texts_r8b_count

    base_cells = build_evidence_cells(base_records, {}, {}, [])
    cells = build_evidence_cells(records, diminfo, form_part_items, bh_rows)

    form_part_summary = {}
    for part, its in form_part_items.items():
        has_dims = sum(1 for x in its if x.get('dims') and any(x['dims'].get(k) not in (None, '', '0.0', 0) for k in ('length_cm', 'width_cm', 'height_cm')))
        has_multi = sum(1 for x in its if x.get('multi_view'))
        has_boxes = sum(1 for x in its if x.get('boxes', 0) > 0)
        obs_total = sum(x['observations'] for x in its)
        box_total = sum(x['boxes'] for x in its)
        img_total = sum(x['images'] for x in its)
        type_counter = Counter(x.get('card_type_name', '') for x in its if x.get('card_type_name'))
        form_part_summary[part] = {
            'items': len(its), 'images': img_total, 'observations': obs_total, 'boxes': box_total,
            'multi_view_items': has_multi, 'with_card_dims': has_dims, 'with_boxes': has_boxes,
            'card_types': dict(type_counter),
            'batches': sorted(set(x['batch'] for x in its)),
        }

    out_rows = []
    for key, cell in cells.items():
        branch, age, occ, part = key
        nR = len(cell['research']); nS = len(cell['strict']); nPub = len(cell['publishable'])
        if nR + nS + nPub == 0:
            continue
        nCand = len(cell['candidate'])
        base_cell = base_cells.get(key)
        bR, bS, bPub, bCand = _counts(base_cell)
        c, clean, group, other = view_stats(cell['views'])
        scopes = [r.get('attribution_scope', '') for r in cell['records']]
        if branch == 'unattributed':
            att = 'unattributed_context'
        elif 'strict_audited' in scopes or 'branch_reported' in scopes:
            att = 'branch_attributed'
        elif 'branch_context_attributed' in scopes:
            att = 'branch_context_attributed'
        elif 'town_context_attributed' in scopes:
            att = 'town_context_attributed'
        elif 'type_name_only' in scopes:
            att = 'type_name_only'
        elif 'exhibit_context' in scopes:
            att = 'exhibit_context'
        elif 'state_wide_historical' in scopes:
            att = 'state_wide_historical'
        else:
            att = 'county_or_state_context'
        cell['attribution_scope'] = att
        tier, reason = assign_tier(cell, branch, age, occ, part)
        fs = form_part_summary.get(part)
        form_basis = ''
        if fs:
            form_basis = (f"部件级未归支系形制研究：{fs['items']}件/{fs['images']}原照/{fs['observations']}观察/"
                          f"{fs['boxes']}像素框（多视/正反{fs['multi_view_items']}件，馆卡尺寸{fs['with_card_dims']}件；"
                          f"branch_claim空，型名仅馆卡，不作本支系归属证明）")
        dim_basis = build_dim_text(branch, part, diminfo)
        lit_basis = literature_text(branch, part, bh_rows, p0_rows, texts_count)
        st = {'nR': nR, 'nS': nS, 'n': nR + nS, 'clean': clean, 'group': group, 'other': other}
        pend = pending_text(branch, part, age, occ, st, cell, form_part_items)
        same_suit = same_suit_text(branch, age, occ, part, cell, nS, clean, group, clean.get('multi', 0))
        view_summary = (f"正{clean['front']}/侧{clean['side']}/背{clean['back']}/多{clean['multi']}/斜{clean['oblique']}/"
                        f"特{clean['detail']}/俯{clean['top']}/群{group}")
        layer_list = sorted(cell['layers'].keys(), key=lambda x: list(LAYER_INFO.keys()).index(x) if x in LAYER_INFO else 99)
        batches = ','.join(layer_list)
        paths = []
        for l in layer_list:
            if l in LAYER_INFO:
                paths.append(LAYER_INFO[l]['path'])
                paths.append(LAYER_INFO[l]['doc'])
        paths.append('atlas-form-pilot/docs/atlas-furen-form-r3h/observations.json')
        paths.append('atlas-form-pilot/docs/atlas-garment-study/observations.json')
        if diminfo['by_branch_part'].get((branch, part)):
            paths.append('atlas-collection-r7/02-form/proportions/_sources/object-dimensions-2026-12-05.yaml')
        if diminfo['ratios_by_branch_part'].get((branch, part)):
            paths.append('atlas-collection-r7/02-form/proportions/heqing-diannan/object-ratios.yaml')
        if branch == 'heqing-dianbei' and part == 'head':
            paths.append('atlas-collection-r7/02-form/proportions/P-heqing-dianbei-girl.yaml')
        paths.append('atlas-evidence-index/docs/atlas-branch-history/literature-by-branch.tsv')
        paths.append('atlas-evidence-index/docs/atlas-branch-history-p0/literature.tsv')
        seenp = set(); p2 = []
        for x in paths:
            if x not in seenp:
                seenp.add(x); p2.append(x)
        out_rows.append({
            'row_kind': 'evidence_cell', 'branch_id': branch, 'branch_name': BRANCH_NAME.get(branch, branch),
            'branch_level': BRANCH_LEVEL.get(branch, ''), 'attribution_scope': att,
            'age_group': age, 'occasion': occ, 'part': part, 'part_label': PART_LABELS.get(part, part),
            'tier': tier, 'tier_scope': 'branch_partial_only' if tier in ('A', 'B') else 'not_drawable',
            'tier_reason': reason,
            'baseline_research_images': bR, 'baseline_strict_images': bS, 'baseline_publishable_images': bPub,
            'baseline_candidate_images': bCand,
            'research_images': nR, 'strict_images': nS, 'publishable_images': nPub, 'candidate_images': nCand,
            'delta_research_images': nR - bR, 'delta_strict_images': nS - bS,
            'delta_publishable_images': nPub - bPub,
            'front_clean': clean['front'], 'side_count': clean['side'], 'back_count': clean['back'],
            'multi_view_count': clean['multi'], 'oblique_count': clean['oblique'], 'detail_count': clean['detail'],
            'top_count': clean['top'], 'group_count': group, 'view_summary': view_summary,
            'same_person_same_suit': same_suit, 'form_study_basis': form_basis,
            'dimension_ratio_basis': dim_basis, 'literature_sources': lit_basis,
            'pending_items': pend, 'source_layers': batches, 'source_batches': batches,
            'basis_paths': ';'.join(p2[:10]), 'form_items': 0, 'form_images': 0,
            'form_observations': 0, 'form_boxes': 0, 'notes': reason,
        })
    # add part-level form study basis rows
    for part in PART_ORDER:
        fs = form_part_summary.get(part)
        if not fs:
            continue
        out_rows.append({
            'row_kind': 'form_study_basis', 'branch_id': 'part-level',
            'branch_name': BRANCH_NAME['part-level'], 'branch_level': '—',
            'attribution_scope': 'part_level_unattributed',
            'age_group': '器物/无穿戴者', 'occasion': '馆藏局部形制研究', 'part': part,
            'part_label': PART_LABELS.get(part, part), 'tier': 'A',
            'tier_scope': 'part_level_research_only',
            'tier_reason': '有原照+像素框+观察的部件级局部形制研究；仅局部形制研究/受限试点，不可归支系/四视图/发布',
            'baseline_research_images': 0, 'baseline_strict_images': 0, 'baseline_publishable_images': 0,
            'baseline_candidate_images': 0, 'research_images': 0, 'strict_images': 0,
            'publishable_images': 0, 'candidate_images': 0,
            'delta_research_images': 0, 'delta_strict_images': 0, 'delta_publishable_images': 0,
            'front_clean': 0, 'side_count': 0, 'back_count': 0, 'multi_view_count': 0, 'oblique_count': 0,
            'detail_count': 0, 'top_count': 0, 'group_count': 0,
            'view_summary': f"器件{fs['items']}/原照{fs['images']}/多视{fs['multi_view_items']}",
            'same_person_same_suit': '物件正反/多视角（非真人同人同套；单视角件不可外推）',
            'form_study_basis': (f"{fs['items']}件/{fs['images']}原照/{fs['observations']}观察/{fs['boxes']}像素框；"
                                 f"多视/正反{fs['multi_view_items']}件；馆卡尺寸{fs['with_card_dims']}件；"
                                 f"batch={','.join(fs['batches'])}；型名={fs['card_types']}"),
            'dimension_ratio_basis': '馆卡长/宽/高（cm）逐件抄录；测点/测量状态/单位/平铺条件未证；绝对尺寸估算0、像素—厘米换算0',
            'literature_sources': '馆藏著录（辅仁中华服饰文化中心/周城型/沙坪型/白族型/大理型）；支系史与旧志见 branch-history/p0；型名≠村籍',
            'pending_items': BRANCH_PENDING['part-level'],
            'source_layers': ','.join(sorted(set(b.split('（')[0] for b in fs['batches']))),
            'source_batches': ','.join(sorted(set(b.split('（')[0] for b in fs['batches']))),
            'basis_paths': ';'.join([
                'atlas-form-pilot/docs/atlas-furen-form-r3h/observations.json',
                'atlas-form-pilot/docs/atlas-garment-study/observations.json',
                'atlas-collection-r7/02-form/proportions/_sources/object-dimensions-2026-12-05.yaml',
                'atlas-evidence-index/docs/atlas-branch-history/literature-by-branch.tsv']),
            'form_items': fs['items'], 'form_images': fs['images'], 'form_observations': fs['observations'],
            'form_boxes': fs['boxes'], 'notes': '部件级未归支系；不计入支系图片总数（避免与r3/dz同图重复计）',
        })
    branch_idx = {b: i for i, b in enumerate(BRANCH_ORDER)}
    tier_idx = {'A': 0, 'B': 1, 'C': 2}
    out_rows.sort(key=lambda r: (
        0 if r['row_kind'] == 'form_study_basis' else 1,
        branch_idx.get(r['branch_id'], 99), tier_idx[r['tier']],
        -r['research_images'], -r['strict_images'],
        AGE_ORDER.index(r['age_group']) if r['age_group'] in AGE_ORDER else 99,
        OCC_ORDER.index(r['occasion']) if r['occasion'] in OCC_ORDER else 99,
        PART_ORDER.index(r['part']) if r['part'] in PART_ORDER else 99,
    ))
    for i, r in enumerate(out_rows, 1):
        r['row_id'] = f"MU-{i:04d}"

    cols = ['row_id', 'row_kind', 'branch_id', 'branch_name', 'branch_level', 'attribution_scope',
            'age_group', 'occasion', 'part', 'part_label', 'tier', 'tier_scope', 'tier_reason',
            'baseline_research_images', 'baseline_strict_images', 'baseline_publishable_images',
            'baseline_candidate_images', 'research_images', 'strict_images', 'publishable_images',
            'candidate_images', 'delta_research_images', 'delta_strict_images', 'delta_publishable_images',
            'front_clean', 'side_count', 'back_count', 'multi_view_count', 'oblique_count', 'detail_count',
            'top_count', 'group_count', 'view_summary', 'same_person_same_suit', 'form_study_basis',
            'dimension_ratio_basis', 'literature_sources', 'pending_items', 'source_layers', 'source_batches',
            'basis_paths', 'form_items', 'form_images', 'form_observations', 'form_boxes', 'notes']
    with open(OUT / 'matrix-update.csv', 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        for r in out_rows:
            w.writerow({k: r.get(k, '') for k in cols})

    ev_rows = [r for r in out_rows if r['row_kind'] == 'evidence_cell']
    fm_rows = [r for r in out_rows if r['row_kind'] == 'form_study_basis']
    # unique counts from cells
    used_uids_r = set(); used_uids_s = set()
    base_uids_r = set(); base_uids_s = set()
    for key, cell in cells.items():
        if len(cell['research']) + len(cell['strict']) + len(cell['publishable']) == 0:
            continue
        used_uids_r |= {r['image_uid'] for r in cell['records'] if r['status'] == 'research'}
        used_uids_s |= {r['image_uid'] for r in cell['records'] if r['status'] == 'strict'}
    for key, cell in base_cells.items():
        if len(cell['research']) + len(cell['strict']) + len(cell['publishable']) == 0:
            continue
        base_uids_r |= {r['image_uid'] for r in cell['records'] if r['status'] == 'research'}
        base_uids_s |= {r['image_uid'] for r in cell['records'] if r['status'] == 'strict'}
    used_uids_c = {r['uid'] for r in records if r['status'] == 'candidate'}
    layer_counts = Counter(r['layer'] for r in records if r['status'] != 'candidate')
    tier_counts = Counter(r['tier'] for r in ev_rows)
    form_tier_counts = Counter(r['tier'] for r in fm_rows)

    # baseline branch tier summary just counts cells/research unique
    base_br_uniq_r = defaultdict(set); base_br_uniq_s = defaultdict(set)
    for (bb, a, o, p), c in base_cells.items():
        base_br_uniq_r[bb] |= {r['image_uid'] for r in c['records'] if r['status'] == 'research'}
        base_br_uniq_s[bb] |= {r['image_uid'] for r in c['records'] if r['status'] == 'strict'}
    branch_summary = []
    for b in BRANCH_ORDER:
        if b == 'part-level':
            continue
        brs = [r for r in ev_rows if r['branch_id'] == b]
        uniq_r = set(); uniq_s = set(); uniq_c = set()
        for (bb, a, o, p), c in cells.items():
            if bb == b:
                uniq_r |= {r['image_uid'] for r in c['records'] if r['status'] == 'research'}
                uniq_s |= {r['image_uid'] for r in c['records'] if r['status'] == 'strict'}
                uniq_c |= c['candidate']
        a_cells = sorted([x for x in brs if x['tier'] == 'A'], key=lambda x: (-x['research_images'], -x['strict_images']))
        top_A = ''
        if a_cells:
            x = a_cells[0]
            top_A = f"{x['age_group']}×{x['occasion']}×{x['part_label']}（{x['row_id']}，研究{x['research_images']}/严格{x['strict_images']}）"
        status = 'A' if a_cells else ('B' if any(x['tier'] == 'B' for x in brs) else 'C')
        branch_summary.append({
            'branch_id': b, 'branch_name': BRANCH_NAME.get(b, b), 'level': BRANCH_LEVEL.get(b, ''),
            'research_unique': len(uniq_r), 'strict_unique': len(uniq_s), 'publishable_unique': 0,
            'candidate_unique': len(uniq_c), 'cells_total': len(brs), 'cells_A': len(a_cells),
            'cells_B': sum(1 for x in brs if x['tier'] == 'B'),
            'cells_C': sum(1 for x in brs if x['tier'] == 'C'),
            'top_tier': status, 'top_A_cell': top_A,
            'baseline_research_unique': len(base_br_uniq_r.get(b, set())),
            'baseline_strict_unique': len(base_br_uniq_s.get(b, set())),
            'literature_direct_core': sum(1 for e in bh_rows if e.get('branch_id') == b and e.get('relation') == 'direct' and e.get('evidence_tier') in ('史料', '志书', '学术', '馆藏', '民间说法')),
            'literature_direct_contemporary': sum(1 for e in bh_rows if e.get('branch_id') == b and e.get('relation') == 'direct' and e.get('evidence_tier') not in ('史料', '志书', '学术', '馆藏', '民间说法')),
            'literature_context': sum(1 for e in bh_rows if e.get('branch_id') == b and e.get('relation') != 'direct'),
            'pending': BRANCH_PENDING.get(b, ''),
        })

    # prior draw-readiness summary for comparison
    prior = {}
    prior_path = WS / 'docs/atlas-draw-readiness/summary.json'
    if prior_path.exists():
        try:
            prior = json.loads(prior_path.read_text(encoding='utf-8'))
        except Exception:
            prior = {}

    # readiness-update.csv
    rcols = ['row_type', 'id', 'label', 'branch_id', 'branch_name', 'part', 'tier', 'items', 'images',
             'observations', 'boxes', 'cells', 'research_unique', 'strict_unique', 'publishable_unique',
             'cells_A', 'cells_B', 'cells_C', 'baseline_value', 'updated_value', 'delta',
             'missing_view_keys', 'unknowns', 'min_evidence', 'basis_paths', 'notes']
    rrows = []
    def add_r(**kw):
        rrows.append({k: kw.get(k, '') for k in rcols})
    # summary rows
    add_r(row_type='summary', id='evidence_cells', label='证据格（支系×年龄×场合×部件）',
          updated_value=len(ev_rows), baseline_value=prior.get('evidence_cell_rows', ''), delta=(len(ev_rows)-prior.get('evidence_cell_rows', len(ev_rows))) if prior else '',
          notes='v2b含round11/texts-r8b/tier-a-supplement；对比 atlas-draw-readiness（r3-r9+存档+texts+补采+婚礼）')
    for t in ('A', 'B', 'C'):
        add_r(row_type='summary', id='tier_'+t, label='证据格分级 '+t, updated_value=tier_counts.get(t, 0),
              baseline_value=(prior.get('tiers_evidence') or {}).get(t, ''),
              delta=(tier_counts.get(t, 0)-(prior.get('tiers_evidence') or {}).get(t, 0)) if prior else '',
              notes='A=可进入局部形制研究/试点（非严格/非可发布/非四视图）；B=可试画缺关键项；C=不可画')
    add_r(row_type='summary', id='unique_research_images', label='研究级唯一画面（readiness矩阵去重）',
          updated_value=len(used_uids_r), baseline_value=prior.get('unique_research_images_in_matrix', ''),
          delta=(len(used_uids_r)-prior.get('unique_research_images_in_matrix', len(used_uids_r))) if prior else '',
          notes='readiness口径按记录uid去重；固定索引口径见baseline-delta.csv（按view_id归并）')
    add_r(row_type='summary', id='unique_strict_images', label='严格唯一画面', updated_value=len(used_uids_s),
          baseline_value=prior.get('unique_strict_images_in_matrix', ''),
          delta=(len(used_uids_s)-prior.get('unique_strict_images_in_matrix', len(used_uids_s))) if prior else '',
          notes='仍仅剑川·金华18张；全部新批次严格净增0')
    add_r(row_type='summary', id='unique_publishable_images', label='可发布唯一画面', updated_value=0,
          baseline_value=prior.get('unique_publishable_images_in_matrix', 0), delta=0,
          notes='全库可发布0；overseas-r8 80条 publishable-candidate 缺publishable=yes/review_ref/肖像复核；texts-r8b 4图版与三批新图均仅内部研究，未计可发布')
    ft = {'items': len(form_entries), 'images': sum(x['images'] for x in form_entries),
          'observations': sum(x['observations'] for x in form_entries),
          'boxes': sum(x['boxes'] for x in form_entries)}
    prior_ft = prior.get('form_total') or {}
    for k in ('items', 'images', 'observations', 'boxes'):
        add_r(row_type='summary', id='form_'+k, label='局部形制研究 '+k, updated_value=ft[k],
              baseline_value=prior_ft.get(k, ''), delta=(ft[k]-prior_ft.get(k, ft[k])) if prior_ft else '',
              notes='含辅仁r3-r3h共177件/254原照 + AF-120/121/122 3件/6原照；branch_claim全空；正式矩阵/严格/可发布增量0')
    # branch rows
    for b in branch_summary:
        add_r(row_type='branch', id=b['branch_id'], label=b['branch_name'], branch_id=b['branch_id'],
              branch_name=b['branch_name'], tier=b['top_tier'], cells=b['cells_total'],
              research_unique=b['research_unique'], strict_unique=b['strict_unique'],
              publishable_unique=b['publishable_unique'], cells_A=b['cells_A'], cells_B=b['cells_B'],
              cells_C=b['cells_C'], baseline_value=b['baseline_research_unique'],
              updated_value=b['research_unique'],
              delta=b['research_unique']-b['baseline_research_unique'],
              notes=(f"level={b['level']}; top_A={b['top_A_cell']}; lit_direct_core={b['literature_direct_core']}; "
                     f"{b['pending']}").strip())
    # form part rows
    for part in PART_ORDER:
        fs = form_part_summary.get(part)
        if not fs:
            continue
        prior_part = (prior.get('form_by_part') or {}).get(part) or {}
        add_r(row_type='form_part', id=part, label=PART_LABELS.get(part, part), part=part, tier='A',
              items=fs['items'], images=fs['images'], observations=fs['observations'], boxes=fs['boxes'],
              baseline_value=prior_part.get('items', ''), updated_value=fs['items'],
              delta=(fs['items']-prior_part.get('items', fs['items'])) if prior_part else '',
              basis_paths=';'.join(f"atlas-form-pilot/docs/{d}/observations.json" for _, d, _ in FORM_LAYERS),
              notes=(f"multi_view_items={fs['multi_view_items']}; with_card_dims={fs['with_card_dims']}; "
                     f"batches={'|'.join(fs['batches'])}; part_level_only未归支系"))
    # form item rows
    for e in form_entries:
        add_r(row_type='form_item', id=e['id'], label=e.get('short_label', ''), part=e['part'], tier='A',
              items=1, images=e['images'], observations=e['observations'], boxes=e['boxes'],
              missing_view_keys='|'.join(e.get('views', [])), unknowns=(e.get('branch_claim', '') or ''),
              basis_paths=e['ref'],
              notes=(f"layer={e['layer']}; accession={e.get('accession','')}; object_class={e.get('object_class','')}; "
                     f"multi_view={e.get('multi_view')}; dims={bool(e.get('dims'))}"))
    # baseline branch rows also? include prior branch top summary in data json
    with open(OUT / 'readiness-update.csv', 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=rcols, extrasaction='ignore')
        w.writeheader()
        for r in rrows:
            w.writerow({k: r.get(k, '') for k in rcols})

    data = {
        'generated_at': DATE,
        'matrix_rows': len(out_rows),
        'evidence_cell_rows': len(ev_rows),
        'form_study_rows': len(fm_rows),
        'tiers_evidence': dict(tier_counts),
        'tiers_form': dict(form_tier_counts),
        'unique_research_images_in_matrix': len(used_uids_r),
        'unique_strict_images_in_matrix': len(used_uids_s),
        'unique_publishable_images_in_matrix': 0,
        'unique_candidate_images_in_cells': len(used_uids_c),
        'baseline_unique_research_images_in_matrix': len(base_uids_r),
        'baseline_unique_strict_images_in_matrix': len(base_uids_s),
        'records_loaded': {
            'research': sum(1 for r in records if r['status'] == 'research'),
            'strict': sum(1 for r in records if r['status'] == 'strict'),
            'candidate': sum(1 for r in records if r['status'] == 'candidate'),
            'by_layer': dict(layer_counts),
        },
        'branch_summary': branch_summary,
        'form_total': ft,
        'form_by_part': form_part_summary,
        'form_items': [{k: v for k, v in x.items() if k not in ('proportions',)} for x in form_entries],
        'stage_inputs': {
            'round_counts': {l: sum(1 for r in records if r['layer'] == l and r['status'] != 'candidate') for l in list(LAYER_INFO)},
            'texts_plates': texts_count,
            'texts_r8_plates': texts_r8_count,
            'texts_r8b_plates': texts_r8b_count,
            'form_layers': [x[0] for x in FORM_LAYERS],
        },
        'prior_draw_readiness': {
            'matrix_rows': prior.get('matrix_rows'), 'evidence_cell_rows': prior.get('evidence_cell_rows'),
            'tiers_evidence': prior.get('tiers_evidence'),
            'unique_research_images_in_matrix': prior.get('unique_research_images_in_matrix'),
            'unique_strict_images_in_matrix': prior.get('unique_strict_images_in_matrix'),
            'form_total': prior.get('form_total'),
        },
        'corrections': [
            'C26 苍洱湾桥镇语境在 atlas-draw-readiness 中被并入 dali-yinqiao；本版改记 dali-yunnan L1 语境并保留 town_context_attributed，待独立支系档证据',
            '本版承接 v2b 快照：仅追加 v2 之后交付的 round11 290、texts-r8b 4、atlas-tier-a-supplement 21；旧账不改',
            'round11 的 24 幅未归支系在 readiness 记 unattributed；tier-a TAS-17 原 branch_id=jianchuan-baqiu（未注乡镇）按县级语境记 jianchuan，不入金华 A 格',
            'texts-r8b 4幅与 texts-r8 5幅同属跨府历史图版，readiness 仅记 dali-yunnan/历史图版/文献语境，不计现代支系严格/可发布',
            'atlas-overseas-r8 92图仍仅并入固定索引，未并入 readiness 矩阵；其80条 publishable-candidate 不改变 publishable=0',
        ],
    }
    (BUILD / 'readiness-data.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('ready matrix-update rows', len(out_rows), 'evidence cells', len(ev_rows), 'form rows', len(fm_rows))
    print('tiers', dict(tier_counts), 'unique research', len(used_uids_r), 'strict', len(used_uids_s))
    print('form totals', ft)

if __name__ == '__main__':
    main()
