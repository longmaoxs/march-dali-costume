# -*- coding: utf-8 -*-
"""生成影像四表：evidence.csv / dedup.csv / review.csv / image-delta.csv。

数据来源：
  evidence/cache/atlas-collection-r20-textile-objects/images/   ← SMVK（Europeana 直链下载）
  evidence/cache/atlas-collection-r20-textile-objects/commons/  ← Commons 1280 缩略图
去重基线：evidence/cache/atlas-collection-r19-material-color/baseline.json
          （SHA-256 精确命中；dHash64 汉明距离 ≤6 视为重复/近重复）

运行：python3 docs/atlas-collection-r20-textile-objects/build_imagery.py
"""
import csv, hashlib, json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = 'atlas-collection-r20-textile-objects'
CACHE = ROOT / 'evidence/cache' / RUN
BASELINE = ROOT / 'evidence/cache/atlas-collection-r19-material-color/baseline.json'

# (local_file, object_id, theme, theme_name, subject, part, grade, license, license_class,
#  page_url, caption_zh, institution)
ROWS = [
    # --- SMVK / Europeana（CC0）---
    ('images/2012.02.0001.jpg', 'OB01', 'T2', '扎染纹样与成品布',
     '白族扎染方巾（中心团花）', '整幅', 'A', 'CC0 1.0', 'CC0',
     'https://www.europeana.eu/item/91608/SMVK_VKM_objekt_2403125',
     '中心团花＋边框连续纹，蓝白二色', 'SMVK'),
    ('images/2012.02.0002.jpg', 'OB02', 'T2', '扎染纹样与成品布',
     '白族扎染方巾（满地小团花）', '整幅', 'A', 'CC0 1.0', 'CC0',
     'https://www.europeana.eu/item/91608/SMVK_VKM_objekt_2403126',
     '满地圆形小团花＋边带', 'SMVK'),
    ('images/1986.16.0001.jpg', 'OB03', 'T3', '刺绣/围腰/袖口细节',
     '蓝色斜襟上衣（袖口织带与左襟贴花）', '袖口、左襟', 'B', 'CC0 1.0', 'CC0',
     'https://www.europeana.eu/item/91619/SMVK_EM_objekt_1219630',
     '袖口红黑白织带，左襟黑青贴花＋粉色织带', 'SMVK'),
    ('images/1986.16.0003.jpg', 'OB04', 'T3', '刺绣/围腰/袖口细节',
     '黑绒围腰（下缘平绣花边）', '围腰', 'B', 'CC0 1.0', 'CC0',
     'https://www.europeana.eu/item/91619/SMVK_EM_objekt_1219578',
     '下缘宽花边：平绣折枝花＋两层几何织带；主体素黑绒', 'SMVK'),
    ('images/1986.16.0004_alt.jpg', 'OB05', 'T3', '刺绣/围腰/袖口细节',
     '挑花头带（正面绒绣、背面格布流苏）', '头饰', 'B', 'CC0 1.0', 'CC0',
     'https://www.europeana.eu/item/91619/SMVK_EM_objekt_1219557',
     '正面粉绿绒绣（rya），背面红蓝格稀织布＋白流苏', 'SMVK'),
    ('images/1986.16.0008_alt2.jpg', 'OB06', 'T3', '刺绣/围腰/袖口细节',
     '方形满绣荷包（平绣＋三角坠）', '荷包', 'B', 'CC0 1.0', 'CC0',
     'https://www.europeana.eu/item/91619/SMVK_EM_objekt_1219561',
     '正面满绣红粉黑绿，三枚三角绣坠；背面白地机绣', 'SMVK'),
    # --- 云南省博物馆（PD）---
    ('commons/0012.jpg', 'OB15', 'T2', '扎染纹样与成品布', '白族扎染布（一）', '整幅',
     'A', 'Public domain', 'PD',
     'https://commons.wikimedia.org/wiki/File:Bai_fabric,_tie-dyed_-_Yunnan_Provincial_Museum_-_DSC02211.JPG',
     '深蓝地白花，折枝花簇＋几何带', '云南省博物馆'),
    ('commons/0013.jpg', 'OB16', 'T2', '扎染纹样与成品布', '白族扎染布（二，展柜全景）', '整幅／成衣',
     'A', 'Public domain', 'PD',
     'https://commons.wikimedia.org/wiki/File:Bai_fabric,_tie-dyed_-_Yunnan_Provincial_Museum_-_DSC02212.JPG',
     '展柜内扎染衣、包、方巾并置', '云南省博物馆'),
    ('commons/0014.jpg', 'OB17', 'T2', '扎染纹样与成品布', '白族扎染布（三，色晕细节）', '局部',
     'A', 'Public domain', 'PD',
     'https://commons.wikimedia.org/wiki/File:Bai_fabric,_tie-dyed_-_Yunnan_Provincial_Museum_-_DSC02213.JPG',
     '绳纹与同心圆点阵，可见扎结与冰裂', '云南省博物馆'),
    ('commons/0011.jpg', 'OB14', 'T3', '刺绣/围腰/袖口细节', '白族背孩带', '背被',
     'A', 'Public domain', 'PD',
     'https://commons.wikimedia.org/wiki/File:Bai_child_carrier_-_Yunnan_Provincial_Museum_-_DSC02169.JPG',
     '黑地彩绣，中心团花＋八瓣对称', '云南省博物馆'),
    # --- 云南民族博物馆（PD）---
    ('commons/0016.jpg', 'OB18', 'T3', '刺绣/围腰/袖口细节', '白族绣花女服', '上衣、围腰、袖口',
     'A', 'Public domain', 'PD',
     'https://commons.wikimedia.org/wiki/File:Bai_woman_embroidered_clothes_-_Yunnan_Nationalities_Museum_-_DSC04341.JPG',
     '立领、袖口彩条、黑围腰、蓝裤', '云南民族博物馆'),
    ('commons/0017.jpg', 'OB19', 'T3', '刺绣/围腰/袖口细节', '白族麻布贝壳饰女服', '上衣、前襟',
     'A', 'Public domain', 'PD',
     'https://commons.wikimedia.org/wiki/File:Bai_woman_hemp%2C_shell-ornamented_clothes_-_Yunnan_Nationalities_Museum_-_DSC04339.JPG',
     '麻布地，贝壳缀饰成行', '云南民族博物馆'),
    ('commons/0060.jpg', 'OB22', 'T3', '刺绣/围腰/袖口细节', '白族绣花背被', '背被绣片',
     'A', 'Public domain', 'PD',
     'https://commons.wikimedia.org/wiki/File:Fabric_-_Yunnan_Nationalities_Museum_-_DSC04141.JPG',
     '红地团花＋菱形格填花', '云南民族博物馆'),
    ('commons/0064.jpg', 'OB23', 'T2', '扎染纹样与成品布', '白族扎染方巾', '整幅',
     'A', 'Public domain', 'PD',
     'https://commons.wikimedia.org/wiki/File:Fabric_-_Yunnan_Nationalities_Museum_-_DSC04145.JPG',
     '中心团花＋四角蝶形＋卷草边框', '云南民族博物馆'),
    ('commons/0035.jpg', 'OB20', 'T5', '银饰成形与佩戴', '白族扭丝银手镯', '手镯',
     'A', 'Public domain', 'PD',
     'https://commons.wikimedia.org/wiki/File:Bracelet_-_Yunnan_Nationalities_Museum_-_DSC04192.JPG',
     '扭丝麻花状，四只成对；展签“白族扭丝银手镯”', '云南民族博物馆'),
    # --- 其他馆藏 ---
    ('commons/0010.jpg', 'OB13', 'T3', '刺绣/围腰/袖口细节', '白族背婴带', '背被',
     'A', 'CC0 1.0', 'CC0',
     'https://commons.wikimedia.org/wiki/File:Bai_baby_carrier_from_Yunnan,_China,_East-West_Center.JPG',
     '红地满绣团花，中袋彩色几何织锦', 'East-West Center'),
    ('commons/0058.jpg', 'OB21', 'T3', '刺绣/围腰/袖口细节', '白族绣花缎领（领花）', '领',
     'A', 'CC0 1.0', 'CC0',
     'https://commons.wikimedia.org/wiki/File:Embroidered_satin_collar.jpg',
     '如意云头式圆领，五瓣相连，彩绣花卉＋三色流苏', '私人藏品（Commons）'),
    ('commons/0120.jpg', 'OB24', 'T3', '刺绣/围腰/袖口细节', '白族老男装与已婚青年女装', '成套',
     'A', 'CC BY-SA 3.0', 'CC-BY-SA',
     'https://commons.wikimedia.org/wiki/File:National_Museum_of_Ethnology,_Osaka_-_Costumes_of_old_man_and_married_young_woman_-_Bai_people_in_China_-_Collected_in_2001.jpg',
     '男装青蓝对襟长裤；女装白上衣＋红黑坎肩＋绣花头饰', '国立民族学博物馆（大阪）'),
    ('commons/0204.jpg', 'OB25', 'T3', '刺绣/围腰/袖口细节', '白族男装（展陈）', '整体',
     'B', 'CC BY-SA 4.0', 'CC-BY-SA',
     'https://commons.wikimedia.org/wiki/File:普洱市博物馆-序厅-白族男装.jpg',
     '白长袍、黑坎肩、彩绣胸襟，头缠白巾', '普洱市博物馆'),
    # --- 工艺现场（T1）---
    ('commons/0198.jpg', '', 'T1', '扎染工艺全流程', '喜洲染缸（浸染）', '染缸',
     'C', 'CC BY-SA 4.0', 'CC-BY-SA',
     'https://commons.wikimedia.org/wiki/File:大理喜洲扎染染缸.jpg',
     '严家大院内的染缸与操作者（现代作坊）', '现场（喜洲）'),
    ('commons/0200.jpg', '', 'T1', '扎染工艺全流程', '白族扎染染色（01）', '染色',
     'C', 'CC BY-SA 2.0', 'CC-BY-SA',
     'https://commons.wikimedia.org/wiki/File:大理白族扎染染色_01.jpg',
     '晾架前作业，可见挂布', '现场（大理镇）'),
    ('commons/0201.jpg', '', 'T1', '扎染工艺全流程', '白族扎染染色（02）', '晾晒',
     'C', 'CC BY-SA 2.0', 'CC-BY-SA',
     'https://commons.wikimedia.org/wiki/File:大理白族扎染染色_02.jpg',
     '棚下晾挂的扎染布与操作者', '现场（大理镇）'),
    ('commons/0207.jpg', '', 'T1', '扎染工艺全流程', '扎染染料原料', '染料',
     'C', 'CC BY-SA 4.0', 'CC-BY-SA',
     'https://commons.wikimedia.org/wiki/File:金梭岛-扎染世家-扎染颜料原料.jpg',
     '盘中植物／矿物染料样本并列，下方有手写标签（字迹不可辨）', '现场（金梭岛）'),
    ('commons/0197.jpg', '', 'T1', '扎染工艺全流程', '喜洲扎染成品陈列', '成品',
     'C', 'CC BY-SA 4.0', 'CC-BY-SA',
     'https://commons.wikimedia.org/wiki/File:大理喜洲扎染.jpg',
     '扎染布垂挂陈列', '现场（喜洲·严家大院）'),
    ('commons/0196.jpg', '', 'T1', '扎染工艺全流程', '各种扎染工艺品', '成品',
     'C', 'CC BY-SA 4.0', 'CC-BY-SA',
     'https://commons.wikimedia.org/wiki/File:各种扎染工艺品.jpg',
     '喜洲喜绣坊内扎染成品与半成品', '现场（喜洲）'),
    ('commons/0199.jpg', '', 'T2', '扎染纹样与成品布', '白族扎染布（现场）', '整幅',
     'C', 'CC BY-SA 2.0', 'CC-BY-SA',
     'https://commons.wikimedia.org/wiki/File:大理白族扎染布.jpg',
     '蓝白扎染布悬挂，可见重复团花', '现场（大理）'),
    ('commons/0205.jpg', '', 'T2', '扎染纹样与成品布', '白族扎染布（大理古城）', '整幅',
     'C', 'CC BY 2.0', 'CC-BY',
     'https://commons.wikimedia.org/wiki/File:白族扎染.jpg',
     '扎染布成排悬挂', '现场（大理古城）'),
    ('commons/0206.jpg', '', 'T2', '扎染纹样与成品布', '金梭岛扎染世家的扎染布', '整幅',
     'C', 'CC BY-SA 4.0', 'CC-BY-SA',
     'https://commons.wikimedia.org/wiki/File:金梭岛-扎染世家-扎染布.jpg',
     '大幅蓝白扎染布', '现场（金梭岛）'),
    ('commons/0202.jpg', '', 'T2', '扎染纹样与成品布', '扎染工艺品（祥云 1）', '成品',
     'C', 'CC BY-SA 4.0', 'CC-BY-SA',
     'https://commons.wikimedia.org/wiki/File:扎染工艺品-大理祥云_1.jpg',
     '祥云一带的扎染成品', '现场（祥云）'),
    ('commons/0203.jpg', '', 'T2', '扎染纹样与成品布', '扎染工艺品（祥云 2）', '成品',
     'C', 'CC BY-SA 4.0', 'CC-BY-SA',
     'https://commons.wikimedia.org/wiki/File:扎染工艺品-大理祥云_2.jpg',
     '祥云一带的扎染成品（另一角度）', '现场（祥云）'),
]


def dhash(im):
    im = im.convert('L').resize((9, 8), Image.Resampling.LANCZOS)
    px = list(im.getdata())
    b = 0
    for r in range(8):
        for c in range(8):
            b = (b << 1) | (1 if px[r * 9 + c] > px[r * 9 + c + 1] else 0)
    return f'{b:016x}'


def ham(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count('1')


def main():
    B = json.loads(BASELINE.read_text(encoding='utf-8'))
    bsh, bdh = set(B['sha']), B['dhash']
    bdh_keys = list(bdh)

    ev, dd, rv = [], [], []
    themes = {}
    seen_sha, seen_dh = {}, {}

    for i, r in enumerate(ROWS, 1):
        (lf, oid, th, thn, subj, part, grade, lic, lclass, page, cap, inst) = r
        p = CACHE / lf
        im = Image.open(p)
        w, h = im.size
        dh = dhash(im)
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        eid = f'EV{i:02d}'

        # 基线比对
        if sha in bsh:
            bdec, nn = 'baseline-sha', ''
        else:
            best = min(bdh_keys, key=lambda k: ham(k, dh))
            dist = ham(best, dh)
            if dist <= 6:
                bdec, nn = f'baseline-dhash', f'{best}({dist})'
            else:
                bdec, nn = 'new-candidate', f'nearest {best}({dist})'
        intra = seen_sha.get(sha) or ('dhash:' + str(seen_dh.get(dh)) if dh in seen_dh else '')
        seen_sha[sha] = eid
        seen_dh[dh] = eid
        net = 'yes' if bdec == 'new-candidate' and not intra else 'no'

        ev.append(dict(ev_id=eid, object_id=oid, theme=th, theme_name=thn,
                       local_file=lf, institution=inst, subject=subj, part=part,
                       caption_zh=cap, license=lic, license_class=lclass,
                       page_url=page, width=w, height=h, bytes=p.stat().st_size,
                       sha256=sha, dhash64=dh, evidence_grade=grade,
                       baseline_decision=bdec, nearest=nn, net_new=net))
        dd.append(dict(candidate_id=eid, object_id=oid, local_file=lf, sha256=sha,
                       dhash64=dh, baseline_loaded='yes',
                       baseline_sha_hit='yes' if sha in bsh else 'no',
                       baseline_dhash_decision=bdec, nearest_baseline=nn,
                       intra_round_dup=intra or 'no', decision='include', note=''))
        rv.append(dict(cid=eid, theme=th, theme_name=thn, object_id=oid, local_file=lf,
                       decision='include', exclusion_reason='', subject=subj, part=part,
                       institution=inst, license=lic, license_class=lclass,
                       evidence_grade=grade, baseline_decision=bdec, net_new=net,
                       page_url=page, sha256=sha, dhash64=dh))

        st = themes.setdefault(th, dict(theme=th, theme_name=thn, reviewed=0, included=0,
                                        excluded=0, grade_a=0, grade_b=0, grade_c=0,
                                        net_new=0))
        st['reviewed'] += 1
        st['included'] += 1
        st['net_new'] += 1 if net == 'yes' else 0
        st['grade_' + grade.lower()] = st.get('grade_' + grade.lower(), 0) + 1

    # 排除项：SONS 鞋履（In Copyright，无图）
    for k in range(7, 13):
        rv.append(dict(cid=f'OB{k:02d}', theme='T9', theme_name='鞋履（仅元数据）',
                       object_id=f'OB{k:02d}', local_file='', decision='exclude',
                       exclusion_reason='In Copyright（InC）：只用元数据，不下载不使用图片',
                       subject='白族鞋履', part='鞋', institution='Shoes or no shoes',
                       license='In Copyright', license_class='InC', evidence_grade='B',
                       baseline_decision='not-applicable', net_new='no', page_url='',
                       sha256='', dhash64=''))

    def w(name, rows):
        with (HERE / name).open('w', encoding='utf-8', newline='') as f:
            wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n')
            wr.writeheader()
            wr.writerows(rows)
        print(name, len(rows))

    w('evidence.csv', ev)
    w('dedup.csv', dd)
    w('review.csv', rv)

    delta = list(themes.values())
    tot = dict(theme='TOTAL', theme_name='合计', reviewed=sum(d['reviewed'] for d in delta),
               included=sum(d['included'] for d in delta),
               excluded=len([r for r in rv if r['decision'] == 'exclude']),
               grade_a=sum(d['grade_a'] for d in delta),
               grade_b=sum(d['grade_b'] for d in delta),
               grade_c=sum(d['grade_c'] for d in delta),
               net_new=sum(d['net_new'] for d in delta))
    delta.append(tot)
    w('image-delta.csv', delta)
    print('NET NEW', tot['net_new'], 'of', tot['included'])


if __name__ == '__main__':
    main()
