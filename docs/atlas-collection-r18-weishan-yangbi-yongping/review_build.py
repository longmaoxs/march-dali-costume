# -*- coding: utf-8 -*-
"""逐图复核落盘：读取 dedup-raw.csv + 人工阅图结论，输出 review.csv / evidence.csv / image-delta.csv /
report.md / report.html。仅 A（白族可证）与 B（民族未定，单列）进 evidence.csv。
运行：/usr/bin/python3 docs/atlas-collection-r18-weishan-yangbi-yongping/review_build.py
"""
import csv, html, json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-collection-r18-weishan-yangbi-yongping'
RUN = 'atlas-collection-r18-weishan-yangbi-yongping'

def county_of(s):
    b = (s.get('branch_scope') or '').split('（')[0].strip()
    return b or '（未定位）'


src = {}
with (HERE / 'sources.csv').open(encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f):
        src[r['source_id']] = r

# ---- A：白族可证（逐图人工确认 + 原文族属依据） ----
A = {
    'W25-37': dict(
        county='巍山', village='庙街镇龙于图山（天摩牙寺三公主殿）',
        occasion='接三公主／本主信仰（庙会）',
        caption='三公主殿内三公主塑像，着白族女装，双手合十，两侧立白族少男少女塑像',
        ensemble='红色绣花上衣、白色围腰（前襟彩绣）、披肩彩带、花冠头饰；两侧童像着白族童装',
        age_sex='女性（塑像）／少年男女（塑像）',
        subject_scope='塑像（非生人）',
        ethnic_basis='原文：“上面照片，三公主着白族服饰，双手合十。左右各有一白族少男少女胁持。”并记每年二月十一至十三大理白族群众来此接三公主。',
        grade='A', value='白族女装形制（上衣＋白围腰＋花冠）可作为巍山境内白族服饰的间接物证；塑像形制，非现装实拍'),
    'W25-39': dict(
        county='巍山', village='庙街镇龙于图山（天摩牙寺三公主殿）',
        occasion='接三公主／本主信仰（庙会）',
        caption='三公主殿神龛全景，三公主与驸马塑像并坐，龛前悬“威灵显化”红幡',
        ensemble='三公主塑像着白族女装（红上衣、白围腰），驸马塑像着官服',
        age_sex='女性／男性（塑像）',
        subject_scope='塑像（非生人）',
        ethnic_basis='同页原文记三公主着白族服饰、驸马为细奴逻；殿额为三公主殿。',
        grade='A', value='与 W25-37 同殿另一视角，可见龛位与并坐关系；服饰细节以 W25-37 为准'),
}

# ---- B：民族未定／非白族盛装／山区便装劳作（单列，不计白族净新） ----
B_GROUP = [
    # 彝族盛装·节庆舞台与打歌
    (['W01-04'], '巍山小吃节非遗展演', '彝族', '小吃节开幕式舞台群舞，演员着彝族盛装'),
    (['W03-02'], '县庆70周年广场演出', '民族未定', '县庆舞台群舞，服装为演出盛装，未逐图注明族属'),
    (['W06-30'], '火把节（跨县合集）', '彝族', '三名彝族妇女盛装并坐，黑色高头饰与银饰'),
    (['W06-46'], '火把节（跨县合集）', '民族未定', '两名儿童着盛装持三弦，族属未逐图注明'),
    (['W06-48'], '火把节（跨县合集）', '彝族', '院坝内围圈打歌，参与者着彝族盛装'),
    (['W06-72'], '火把节（跨县合集）', '民族未定', '舞台合唱队，白地蓝纹上衣配白色头饰，族属未逐图注明'),
    (['W11-01'], '大仓镇小三家打歌', '彝族', '院坝打歌，男女着彝族盛装起舞'),
    (['W11-03'], '大仓镇小三家打歌', '彝族', '果园内妇女着彝族盛装摘石榴'),
    (['W11-06'], '大仓镇小三家打歌', '彝族', '彝族家庭合影，老幼皆着彝族盛装'),
    (['W12-00'], '庙街镇彝绣传习', '彝族', '彝族绣娘指导儿童刺绣，绣娘着彝族盛装'),
    (['W12-02'], '庙街镇彝绣传习', '彝族', '多名彝族妇女围坐刺绣，着彝族盛装'),
    (['W12-04'], '庙街镇彝绣传习', '彝族', '田间地头刺绣场景，妇女着彝族盛装'),
    (['W15-03'], '巍蒙百年·彝族打歌', '彝族', '院内儿童着彝族童装打歌'),
    (['W20-04'], '巍宝山打歌队', '彝族', '打歌队广场起舞，蓝衣彩绣围腰'),
    (['W20-05'], '巍宝山打歌队', '彝族', '普法活动现场打歌队与群众'),
    (['W22-18'], '巍山火把节', '彝族', '火把场撒松香，参与者着彝族盛装'),
    (['W22-32'], '巍山火把节', '彝族', '拱辰楼前彝族盛装围圈打歌'),
    (['W22-34'], '巍山民俗巡游', '民族未定', '街头民俗巡游，大头娃娃与彩衣队伍'),
    (['W22-46'], '巍山民俗展演', '民族未定', '广场民俗表演，演员着彩衣持械'),
    (['W22-51'], '巍山小吃节长街宴', '彝族', '长街宴现场，服务员着彝族盛装'),
    (['W22-52'], '巍山小吃节舞台', '彝族', '舞台彝族歌舞，演员着彝族盛装'),
    (['W22-53'], '巍山小吃节长街宴', '彝族', '彝族盛装妇女列队于长街宴，红色绣装与银头饰'),
    (['W22-62'], '巍山小吃节舞台', '彝族', '舞台打歌表演，演员着彝族盛装'),
    (['Y02-02'], '漾濞火把节', '彝族', '火把节舞台，演员着彝族盛装歌舞'),
    (['Y03-01'], '阿尼么村歌', '彝族', '歌手与村民合影，着彝族盛装'),
    (['Y03-02'], '阿尼么村歌', '彝族', '女子着彝族盛装立于坡地'),
    (['Y05-06'], '富恒／瓦厂敬老活动', '彝族', '院坝内老人着盛装理发'),
    (['Y05-15'], '富恒／瓦厂敬老活动', '彝族', '老人围坐，戴彝族头饰、披毡'),
    (['Y05-16'], '富恒／瓦厂敬老活动', '彝族', '敬老宴，老人着彝族盛装'),
    (['Y05-17'], '富恒／瓦厂敬老活动', '彝族', '志愿者为盛装老人分餐'),
    (['Y06-03'], '阿尼么村歌', '彝族', '舞台演出，演员着彝族盛装'),
    (['Y06-04'], '阿尼么村歌', '彝族', '四名演员着彝族盛装合影'),
    (['Y06-06'], '阿尼么村歌', '彝族', '舞台群演，白衣彩绣围腰'),
    (['Y06-07'], '阿尼么村歌', '彝族', '舞台群演与男歌手，白衣彩绣围腰'),
    (['Y06-08'], '阿尼么村歌', '彝族', '舞台演出现场'),
    (['Y06-11'], '阿尼么村歌', '彝族', '演员与游客互动，着彝族盛装'),
    (['Y06-13'], '阿尼么村歌', '彝族', '演出海报前群像，着彝族盛装'),
    (['Y08-01'], '漾濞彝族打歌', '彝族', '山坡草地打歌队列'),
    (['Y08-06'], '漾濞彝族打歌', '彝族', '大刀舞队列，白对襟衣黑马褂、绣花围腰'),
    (['Y08-07'], '漾濞彝族打歌', '彝族', '大刀舞对练，彩绣围腰与头饰'),
    (['Y08-09'], '漾濞彝族打歌', '彝族', '围圈打歌俯视'),
    (['Y08-10'], '漾濞彝族打歌', '彝族', '盛装妇女队列，蓝黑长衣配红腰带'),
    (['Y10-01'], '阿尼么村歌（中新网）', '彝族', '舞台群舞，青色演出服'),
    (['Y10-02'], '阿尼么村歌（中新网）', '彝族', '演员与观众互动，着彝族盛装'),
    (['Y16-14'], '阿尼么村寨', '彝族', '两名女子着彝族盛装沿村道行走'),
    (['P08-03'], '厂街乡非遗进校园', '彝族', '彝族打歌传承人与学生合影'),
    (['W25-46'], '天摩牙寺庙会', '民族未定', '庙会化装表演者，彩衣持法器'),
    # 回族
    (['W07-07'], '永建镇回族村日常', '回族', '回族妇女戴白盖头制作食品'),
    (['W07-08'], '永建镇回族村日常', '回族', '回族妇女制作传统食品'),
    # 山区日常与背运劳作（便装，民族未定）
    (['W07-01'], '永建镇山区劳作', '民族未定', '两人推车运送松毛柴草，山区日常搬运'),
    (['W07-04'], '永建镇山区劳作', '民族未定', '果树下摘果的农妇，戴头巾'),
    (['W07-11'], '巍山古城集市', '民族未定', '街边摊位售卖山货禽蛋的妇女，戴竹编斗笠'),
    (['W18-07'], '巍山古城街面', '民族未定', '妇女挑担穿行古城街面，前后箩筐满载'),
    (['W16-01'], '巍山街子（历史）', '民族未定', '牲畜交易市场人群'),
    (['W16-03'], '巍山街子（历史）', '民族未定', '街天街面人流与摊点'),
    (['W13-04'], '永建镇羊皮褂制作', '民族未定', '院落内晾晒、翻检羊皮褂'),
    (['W13-05'], '永建镇羊皮褂制作', '民族未定', '围观羊皮褂制作的人群'),
    (['Y09-03'], '漾濞节庆集市', '民族未定', '集市摊位与人群'),
    (['Y12-06'], '漾江镇核桃采收', '民族未定', '核桃装筐倾倒，采收劳作'),
]

B = {}
for cids, occ, eth, cap in B_GROUP:
    for c in cids:
        B[c] = dict(occasion=occ, ethnic=eth, caption=cap)

rows, missing = [], []
with (CACHE / 'dedup-raw.csv').open(encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f):
        cid = r['cid']
        s = src.get(r['source_id'], {})
        rec = {
            'cid': cid, 'source_id': r['source_id'], 'family_id': r['family_id'],
            'township': r['township'], 'source_page': r['source_page'],
            'local_file': r['local_file'],
            'caption_original': r['alt'].strip(),
            'author': s.get('author', ''), 'media': s.get('publisher', ''),
            'date': s.get('published_at', ''), 'rights': s.get('rights_status', ''),
        }
        if r['decision'] != 'new-candidate':
            rec.update(tier='D', review_include='no',
                       exclusion_reason=('旧库同字节（SHA-256 命中基线）' if r['decision'] == 'old-exact'
                                         else '旧库近似同图（dHash≤6）' if r['decision'] == 'old-near'
                                         else '本轮候选内部同字节')) 
            rec.update(county='', village='', occasion='', caption_review='', ensemble='',
                       age_sex='', subject_scope='', ethnic_basis='', village_basis='',
                       evidence_grade='D', evidence_value='', xref='')
        elif cid in A:
            a = A[cid]
            rec.update(tier='A', review_include='yes', exclusion_reason='',
                       county=a['county'], village=a['village'], occasion=a['occasion'],
                       caption_review=a['caption'], ensemble=a['ensemble'], age_sex=a['age_sex'],
                       subject_scope=a['subject_scope'], ethnic_basis=a['ethnic_basis'],
                       village_basis=a['village'], evidence_grade='A', evidence_value=a['value'],
                       xref='')
        elif cid in B:
            b = B[cid]
            rec.update(tier='B', review_include='yes', exclusion_reason='',
                       county=county_of(s), village=s.get('township', ''),
                       occasion=b['occasion'], caption_review=b['caption'], ensemble='',
                       age_sex='', subject_scope='服饰／场合主体',
                       ethnic_basis=('原文可判为' + b['ethnic'] if b['ethnic'] != '民族未定'
                                     else '原文未逐图注明族属，不能证白族'),
                       village_basis=s.get('township', ''), evidence_grade='B',
                       evidence_value=('非白族（' + b['ethnic'] + '）盛装，作对照与场合参考'
                                       if b['ethnic'] != '民族未定' else '族属未定，作场合与山区日常参考'),
                       xref='')
        else:
            rec.update(tier='C', review_include='no', exclusion_reason='无可辨识服饰主体／版面图标／景物产品',
                       county=county_of(s), village='', occasion='', caption_review='',
                       ensemble='', age_sex='', subject_scope='', ethnic_basis='',
                       village_basis='', evidence_grade='C', evidence_value='', xref='')
        rows.append(rec)

head = ['cid', 'source_id', 'family_id', 'township', 'source_page', 'local_file', 'tier',
        'review_include', 'exclusion_reason', 'caption_original', 'caption_review', 'author',
        'media', 'date', 'village', 'village_basis', 'ethnic_basis', 'occasion', 'ensemble',
        'age_sex', 'subject_scope', 'rights', 'evidence_grade', 'evidence_value', 'xref']
with (HERE / 'review.csv').open('w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=head, lineterminator='\n')
    w.writeheader()
    for r in rows:
        w.writerow({k: r.get(k, '') for k in head})

with (CACHE / 'dedup-raw.csv').open(encoding='utf-8', newline='') as f:
    meta = {r['cid']: r for r in csv.DictReader(f)}

ev_head = ['cid', 'evidence_grade', 'county', 'branch', 'source_id', 'family_id', 'township',
           'village', 'village_basis', 'occasion', 'media', 'author', 'date',
           'caption_original', 'caption_review', 'ensemble', 'age_sex', 'subject_scope',
           'ethnic_basis', 'rights', 'evidence_value', 'local_file', 'source_page',
           'sha256', 'dhash64', 'width', 'height', 'bytes', 'xref']
ev = []
for r in rows:
    if r['review_include'] != 'yes':
        continue
    m = meta[r['cid']]
    ev.append({
        'cid': r['cid'], 'evidence_grade': r['evidence_grade'], 'county': r['county'],
        'branch': r['county'], 'source_id': r['source_id'], 'family_id': r['family_id'],
        'township': r['township'], 'village': r['village'], 'village_basis': r['village_basis'],
        'occasion': r['occasion'], 'media': r['media'], 'author': r['author'], 'date': r['date'],
        'caption_original': r['caption_original'], 'caption_review': r['caption_review'],
        'ensemble': r['ensemble'], 'age_sex': r['age_sex'], 'subject_scope': r['subject_scope'],
        'ethnic_basis': r['ethnic_basis'], 'rights': r['rights'], 'evidence_value': r['evidence_value'],
        'local_file': 'evidence/cache/%s/%s' % (RUN, m['local_file']),
        'source_page': r['source_page'], 'sha256': m['sha256'], 'dhash64': m['dhash64'],
        'width': m['width'], 'height': m['height'], 'bytes': m['bytes'], 'xref': r['xref'],
    })
with (HERE / 'evidence.csv').open('w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=ev_head, lineterminator='\n')
    w.writeheader()
    w.writerows(ev)

# image-delta 按 县×乡镇
agg = defaultdict(lambda: dict(a=0, b=0, c=0, d=0, total=0))
for r in rows:
    key = (r['county'] or '（未定位）', r['township'] or '')
    a = agg[(r['county'] or '（未定位）', r['township'] or '')]
    a['total'] += 1
    a[r['evidence_grade'].lower()] += 1
with (HERE / 'image-delta.csv').open('w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['county', 'township', 'candidates', 'a_new', 'b_unset', 'c_excluded', 'd_duplicates'])
    for (county, township), a in sorted(agg.items()):
        w.writerow([county, township, a['total'], a['a'], a['b'], a['c'], a['d']])

cnt = Counter(r['evidence_grade'] for r in rows)
print('review rows', len(rows), dict(cnt))
print('evidence rows', len(ev))
