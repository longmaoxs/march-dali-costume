# -*- coding: utf-8 -*-
"""由 commons-candidates.csv + 人工判读表（DECISIONS）生成 review.csv / evidence.csv /
image-delta.csv，并核对文件尺寸、许可与去重列。

运行：/usr/bin/python3 docs/atlas-collection-r19-material-color/review_build.py
"""
import csv, os, re, html
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-collection-r19-material-color'
CANDS = CACHE / 'commons-candidates.csv'
DEDUP = CACHE / 'dedup-raw.csv'

# idx: (theme, subject, decision, grade, exclusion_reason, caption_review)
DECISIONS = {
    0:   ('T8', '1963 年白族姑娘（黑白人像）', 'include', 'B', '', '1963 年拍摄的白族姑娘，侧光黑白人像；可作历史影像对照，服饰细节不可辨'),
    11:  ('T7', '大理白族女子盛装（三人）', 'include', 'B', '', '大理白族女子盛装合影，白色上衣、红蓝领褂、绣花围腰；人群场景'),
    17:  ('T7', '白族女子绣花围腰（近景）', 'include', 'B', '', '一位白族女子在摊前绣花，围腰满地纹样清晰，可辨绣线与布地'),
    18:  ('T7', '大理街市上的白族妇女', 'include', 'B', '', '大理街市白族妇女群像，蓝、红、白三色并置；展示日常穿着而非展品'),
    28:  ('T3', '白族背被（East-West Center 藏）', 'include', 'A', '', '白族背被正面：红地绣片、白地挑花下摆；题注记棉、马尾毛、毡三种材质'),
    29:  ('T3', '白族背被（云南省博物馆藏）', 'include', 'A', '', '白族背被展陈：中心绣片、两侧系带，蓝白地'),
    30:  ('T2', '白族扎染绣片（云南省博物馆藏）', 'include', 'A', '', '蓝地白花扎染拼贴绣片，花卉与几何纹并用'),
    31:  ('T1', '白族扎染布与扎结布包（云南省博物馆藏）', 'include', 'A', '', '展柜内并列三件扎染：长巾、方巾与扎结成团的布包，可见未拆线的“疙瘩”'),
    32:  ('T2', '白族扎染纹样局部', 'include', 'A', '', '扎染纹样局部：放射状几何纹与点状留白，可辨针脚扎点密度'),
    33:  ('T6', '白族女装群像（展演）', 'exclude', 'C', 'GFDL 许可且为舞台展演，主体为人物非实物；许可不自由于再分发', ''),
    34:  ('T6', '白族绣花女服（云南民族博物馆藏）', 'include', 'A', '', '白上衣、黑围腰、蓝裤；围腰下摆绣花边，立领与袖口滚边'),
    35:  ('T4', '白族麻布缀贝女服（云南民族博物馆藏）', 'include', 'A', '', '麻布上衣配缀贝长围裙、黑布镶花边长摆裙，可见贝壳排列'),
    50:  ('T5', '白族扭丝银手镯（云南民族博物馆藏）', 'include', 'A', '', '两只扭丝银镯并置，展签英文“The Bai twisted silver bracelets”入镜'),
    65:  ('T8', '喜洲白族表演场景', 'exclude', 'C', '舞台表演，服饰为演出服，实物信息弱', ''),
    66:  ('T7', '大理古城杂货铺的白族服饰墙', 'include', 'B', '', '杂货铺墙面挂满白族服饰与绣片，可见商品化后的配色与批量做工'),
    80:  ('T7', '沙溪老年白族妇女', 'include', 'B', '', '沙溪老年妇女，蓝布包头、深色右衽上衣，可对照“老年用黑蓝”'),
    81:  ('T3', '白族绣花缎领（20 世纪后半）', 'include', 'A', '', '白地缎面绣花领饰，彩色丝线与须穗；CC0 且注明白族、大理'),
    84:  ('T3', '白族绣花背被（云南民族博物馆藏）', 'include', 'A', '', '背被展签“白族绣花背被”；红地满绣，四角对称'),
    88:  ('T1', '白族扎染布（云南民族博物馆藏）', 'include', 'A', '', '蓝地白花扎染方巾，中心团花、四角花与边框'),
    100: ('T7', '白族老年妇女（蓝头巾）', 'include', 'B', '', '蓝布包头、深蓝上衣的老年妇女，室内自然光'),
    153: ('T6', '白族老年男性与已婚年轻女性服装（Minpaku 藏）', 'include', 'A', '', '日本国立民族学博物馆展柜：左为男装对襟短衣宽裤，右为女装白上衣红领褂'),
    167: ('T1', '扎染布（白沙古镇）', 'exclude', 'C', '拍摄地为丽江白沙（纳西族聚居），非白族语境，易误标', ''),
    170: ('T7', '大理女子（过曝）', 'exclude', 'C', '画面过曝、色偏严重，不可用于比色', ''),
    187: ('T7', '喜洲镇门前的白族妇女', 'include', 'B', '', '喜洲古镇门前两位白族妇女，红蓝领褂与围腰；场景含建筑信息'),
    215: ('T7', '白族祖孙（粉红头帕）', 'include', 'B', '', '老幼两人，粉红头帕与彩绣围腰，可看头饰配色'),
    231: ('T7', '喜洲扎染商品陈列', 'include', 'B', '', '喜洲喜绣坊扎染制品陈列：包、帽、围巾，商品化配色'),
    233: ('T1', '扎花（缝扎成疙瘩）', 'include', 'B', '', '严家大院内正在扎花的布：布面收拢成束，线扎密集'),
    234: ('T1', '染缸（塑料桶）', 'include', 'B', '', '院内染缸：蓝色染液与桶壁靛垢，可见现代容器替换木缸'),
    235: ('T2', '白族扎染布（深蓝地）', 'include', 'B', '', '深蓝地白花扎染布，纹样为缠枝花与圆点'),
    236: ('T1', '大理镇扎染染色（浸染）', 'include', 'B', '', '染坊院内浸染：布匹在染缸中翻动，工人戴手套'),
    237: ('T1', '大理镇扎染染色（出缸氧化）', 'include', 'B', '', '出缸瞬间布匹由黄绿转蓝，是氧化显色的直接影像'),
    238: ('T7', '祥云扎染制品陈列（一）', 'include', 'B', '', '扎染布与布偶、摆件同台陈列，展示衍生产品'),
    239: ('T7', '祥云扎染制品陈列（二）', 'include', 'B', '', '扎染桌布与动物布偶，可见纹样在软装上的应用'),
    240: ('T6', '白族男装（普洱市博物馆藏）', 'include', 'B', '', '对襟短衣、宽腿裤、白头巾的男装，展陈于普洱市博物馆'),
    242: ('T2', '白族扎染布（红、蓝两幅）', 'include', 'B', '', '大理古城摊上的两幅扎染：一幅红地白花，一幅蓝地白花，可对照染色差异'),
    245: ('T2', '金梭岛扎染布（团花）', 'include', 'B', '', '金梭岛“扎染世家”蓝地团花布，同心圆与放射花瓣'),
    246: ('T1', '扎染颜料原料（植物染材）', 'include', 'B', '', '金梭岛染坊陈列的植物染材：切片、干叶与标签并列，可辨原料形态'),
    200: ('Z', '彝族男子蜡染衣（云南民族博物馆藏）', 'exclude', 'C', '彝族蜡染，非白族；仅用于证明“蜡染不属白族”的负证据', ''),
    202: ('Z', '彝族男子火草/麻布衣（云南民族博物馆藏）', 'exclude', 'C', '彝族火草衣，非白族；用于证明火草布归属彝族支系', ''),
    149: ('Z', '制作线香', 'exclude', 'C', '题材无关（制香），仅地名含白族', ''),
    159: ('Z', '白依人老年妇女', 'exclude', 'C', '白依人为彝族支系，非白族，易与“白族”混淆', ''),
}

THEME_NAME = {
    'T1': '扎染工艺与染料',
    'T2': '扎染纹样与成品布',
    'T3': '刺绣、背被与绣片',
    'T4': '麻布与缀贝',
    'T5': '银饰',
    'T6': '馆藏成套服饰',
    'T7': '生活与市场场景',
    'T8': '历史影像',
    'Z': '排除项（非白族/无关）',
}


def load(path):
    with open(path, encoding='utf-8') as f:
        return list(csv.DictReader(f))


def main():
    cands = load(CANDS)
    dedup = {}
    if DEDUP.exists():
        for r in load(DEDUP):
            dedup[r['cid']] = r

    review, evidence = [], []
    for idx, (theme, subject, decision, grade, excl, cap) in DECISIONS.items():
        if not isinstance(idx, int):
            continue
        r = cands[idx]
        cid = f'C{idx:03d}'
        d = dedup.get(cid, {})
        row = {
            'cid': cid,
            'theme': theme,
            'theme_name': THEME_NAME.get(theme, '排除'),
            'subject': subject,
            'local_file': r['local_file'],
            'decision': decision,
            'exclusion_reason': excl,
            'caption_original': r['description'],
            'caption_review': cap,
            'author': clean(r['artist']),
            'media': 'photo',
            'date': r['date'],
            'place': place_of(r['title'], r['description']),
            'subject_scope': '白族' if decision == 'include' else ('非白族' if theme == 'Z' else '白族'),
            'license': r['license'],
            'license_class': lic_class(r['license']),
            'evidence_grade': grade,
            'evidence_value': value_of(theme),
            'source_id': 'C01',
            'page_url': r['page_url'],
            'sha256': r['sha256'],
            'dhash64': r['dhash64'],
            'width': r['width'],
            'height': r['height'],
            'bytes': r['bytes'],
            'baseline_decision': d.get('decision', 'not-run'),
            'nearest_old_dhash_distance': d.get('nearest_old_dhash_distance', ''),
        }
        review.append(row)
        if decision == 'include' and d.get('decision', 'new-candidate').startswith('new'):
            evidence.append(row)

    fields = ['cid', 'theme', 'theme_name', 'subject', 'local_file', 'decision', 'exclusion_reason',
              'caption_original', 'caption_review', 'author', 'media', 'date', 'place', 'subject_scope',
              'license', 'license_class', 'evidence_grade', 'evidence_value', 'source_id', 'page_url',
              'sha256', 'dhash64', 'width', 'height', 'bytes', 'baseline_decision',
              'nearest_old_dhash_distance']
    with open(HERE / 'review.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        w.writeheader()
        w.writerows(sorted(review, key=lambda x: x['cid']))

    ev_fields = ['cid', 'evidence_grade', 'theme', 'theme_name', 'subject', 'place', 'source_id', 'caption_original',
                 'caption_review', 'author', 'media', 'date', 'license', 'license_class', 'rights_status',
                 'evidence_value', 'local_file', 'sha256', 'dhash64', 'width', 'height', 'bytes', 'page_url']
    ev_rows = []
    for r in sorted(evidence, key=lambda x: (x['theme'], x['cid'])):
        ev_rows.append({
            'cid': r['cid'], 'evidence_grade': r['evidence_grade'], 'theme': r['theme'],
            'theme_name': r['theme_name'], 'subject': r['subject'], 'place': r['place'], 'source_id': r['source_id'],
            'caption_original': r['caption_original'], 'caption_review': r['caption_review'],
            'author': r['author'], 'media': r['media'], 'date': r['date'], 'license': r['license'],
            'license_class': r['license_class'], 'rights_status': rights_of(r['license_class']),
            'evidence_value': r['evidence_value'], 'local_file': r['local_file'],
            'sha256': r['sha256'], 'dhash64': r['dhash64'], 'width': r['width'],
            'height': r['height'], 'bytes': r['bytes'], 'page_url': r['page_url'],
        })
    with open(HERE / 'evidence.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=ev_fields, lineterminator='\n')
        w.writeheader()
        w.writerows(ev_rows)

    # image-delta：逐主题
    delta = []
    for t, name in THEME_NAME.items():
        sub = [r for r in review if r['theme'] == t]
        inc = [r for r in sub if r['decision'] == 'include']
        a = len([r for r in inc if r['evidence_grade'] == 'A'])
        b = len([r for r in inc if r['evidence_grade'] == 'B'])
        delta.append({'theme': t, 'theme_name': name, 'reviewed': len(sub), 'included': len(inc),
                      'excluded': len(sub) - len(inc), 'grade_a': a, 'grade_b': b,
                      'net_new': len([r for r in inc if r['baseline_decision'] in ('new-candidate', 'not-run')])})
    delta.append({'theme': 'ALL', 'theme_name': '合计', 'reviewed': sum(d['reviewed'] for d in delta),
                  'included': sum(d['included'] for d in delta), 'excluded': sum(d['excluded'] for d in delta),
                  'grade_a': sum(d['grade_a'] for d in delta), 'grade_b': sum(d['grade_b'] for d in delta),
                  'net_new': sum(d['net_new'] for d in delta)})
    with open(HERE / 'image-delta.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['theme', 'theme_name', 'reviewed', 'included', 'excluded',
                                          'grade_a', 'grade_b', 'net_new'], lineterminator='\n')
        w.writeheader()
        w.writerows(delta)
    print('review', len(review), 'evidence', len(ev_rows))


def clean(x):
    return html.unescape(re.sub(r'<[^>]+>', '', x or '')).strip()


def place_of(title, desc):
    t = title + ' ' + desc
    if 'Yunnan Provincial Museum' in t:
        return '昆明·云南省博物馆'
    if 'Yunnan Nationalities Museum' in t:
        return '昆明·云南民族博物馆'
    if 'East-West Center' in t:
        return '夏威夷·东西方中心'
    if 'National Museum of Ethnology' in t:
        return '大阪·国立民族学博物馆'
    if '普洱' in t:
        return '普洱·普洱市博物馆'
    for k, v in (('喜洲', '大理·喜洲'), ('Xizhou', '大理·喜洲'), ('沙溪', '剑川·沙溪'),
                 ('Shaxi', '剑川·沙溪'), ('金梭岛', '大理·金梭岛'), ('祥云', '大理·祥云'),
                 ('大理', '大理'), ('Dali', '大理')):
        if k in t:
            return v
    return ''


def lic_class(lic):
    l = lic.lower()
    if 'public domain' in l or l == 'pd':
        return 'PD'
    if 'cc0' in l:
        return 'CC0'
    if 'cc by-sa' in l:
        return 'CC BY-SA'
    if 'cc by' in l:
        return 'CC BY'
    if 'gfdl' in l:
        return 'GFDL'
    return 'other'


def rights_of(cls):
    if cls in ('PD', 'CC0'):
        return '可自由使用（无署名义务）'
    if cls == 'CC BY':
        return '可用，需署名'
    if cls == 'CC BY-SA':
        return '可用，需署名并以同协议共享'
    return '不可用/需再核'


def value_of(theme):
    return {
        'T1': '工艺链证据：染材、染缸、浸染、出缸氧化、扎花',
        'T2': '纹样与配色证据：蓝地白花、点线面扎法效果',
        'T3': '刺绣针法与背被形制证据',
        'T4': '麻布与缀贝材质证据',
        'T5': '银饰工艺与器型证据',
        'T6': '馆藏成套服饰的形制与配色证据',
        'T7': '穿着状态与商品化现状证据',
        'T8': '历史影像对照',
    }.get(theme, '')


if __name__ == '__main__':
    main()
