# -*- coding: utf-8 -*-
"""读 matrix.tsv / sources-index.csv / summary.json 生成 readiness.md 与单文件离线报告（安全文本，无图无外链）。"""
import csv
import json
import html
import hashlib
from pathlib import Path
from collections import Counter, defaultdict
import yaml

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
WS = BASE.parents[1]
ROOT = WS.parent
DATE = '2026-12-20'


def esc(s):
    return html.escape(str(s if s is not None else ''), quote=True)


def read_matrix():
    with open(BASE / 'matrix.tsv', encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t'))


def read_sources():
    with open(BASE / 'sources-index.csv', encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh))


def read_summary():
    return json.loads((BASE / 'summary.json').read_text(encoding='utf-8'))


def row_metrics(row):
    n = int(row['research_images']) + int(row['strict_images'])
    return n


def find_row(rows, keys):
    """keys: list of (branch, age, occ, part); returns list of matching rows."""
    out = []
    for key in keys:
        for r in rows:
            if (r['branch_id'], r['age_group'], r['occasion'], r['part']) == key:
                out.append(r)
                break
    return out


def agg_rows(rs):
    return {
        'rows': rs,
        'ids': '、'.join(r['row_id'] for r in rs),
        'research': sum(int(r['research_images']) for r in rs),
        'strict': sum(int(r['strict_images']) for r in rs),
        'publishable': sum(int(r['publishable_images']) for r in rs),
        'views': '；'.join(f"{r['part_label']} {r['view_summary']}" for r in rs),
        'same': '；'.join(dict.fromkeys(r['same_person_same_suit'] for r in rs if r['same_person_same_suit'])),
        'form': rs[0]['form_study_basis'] if rs else '',
        'dim': '；'.join(dict.fromkeys(r['dimension_ratio_basis'] for r in rs if r['dimension_ratio_basis'])),
        'lit': '；'.join(dict.fromkeys(r['literature_sources'] for r in rs if r['literature_sources'])),
        'pending': '；'.join(dict.fromkeys(r['pending_items'] for r in rs if r['pending_items'])),
        'paths': '；'.join(dict.fromkeys(r['basis_paths'] for r in rs if r['basis_paths'])),
        'tier': rs[0]['tier'] if rs else '-',
        'branch': rs[0]['branch_name'] if rs else '',
        'label': ' / '.join(r['part_label'] for r in rs),
        'age': rs[0]['age_group'] if rs else '',
        'occ': rs[0]['occasion'] if rs else '',
    }


def build_pilots(rows):
    # ranked drawing/局部形制研究 pilot list; A first, then high-value conditional B
    specs = [
        (1, 'A', [('heqing-diannan', '新娘/新妇', '婚礼/婚服', 'head')],
         '甸南新娘头饰（帽盘/帽花/云肩/头饰层）',
         '全库分支归属最强的新娘头饰组合：29张研究级图，正面15/严格侧面2/细节5/俯1/群像5；跨轮4/6/8/9与省博展、彩龙婚礼帖、人民网、杨文焕同人图；可支撑帽盘、帽花、云肩、头饰层的局部形制研究。',
         '仅限可见结构；不得由正面补背面/侧厚；须先补同人同套正/侧/背全身、陈萍征集套藏号/尺标、帽花左右/镜像与授权。'),
        (2, 'A', [('dali-zhoucheng', '新娘/新妇', '婚礼/婚服', 'head'),
                   ('dali-zhoucheng', '新娘/新妇', '婚礼/婚服', 'silver'),
                   ('dali-zhoucheng', '新娘/新妇', '婚礼/婚服', 'outer-robe'),
                   ('dali-zhoucheng', '新娘/新妇', '婚礼/婚服', 'trousers'),
                   ('dali-zhoucheng', '新娘/新妇', '婚礼/婚服', 'shoes')],
         '周城实婚同场新娘（冠/胸镜/红衣/裤口/绣鞋）',
         '周城婚礼专题提供同场同对新娘正/背/侧后连续画面，且叠加2020省博展、2017戴冠访谈、2024开屏等；冠、胸镜、红衣后片、裤口、鞋的局部形制可作试点。',
         '仍缺严格侧面全身、同套四视图、原摄影/采访授权与肖像同意；同组不同阶段（戴冠/结亲/入洞房）不可合成一帧，胸前镜上端被花饰遮挡不得补画。'),
        (3, 'A', [('dali-zhoucheng', '器物/无穿戴者', '展陈/展示', 'shirt'),
                   ('dali-zhoucheng', '器物/无穿戴者', '展陈/展示', 'vest'),
                   ('dali-zhoucheng', '器物/无穿戴者', '展陈/展示', 'outer-robe')],
         '周城型馆藏平铺正反（AF-120上衣/AF-121背心/AF-122长衫）',
         '3件各正反平铺原照+36像素框+18观察对；馆卡尺寸87×107/71.5×61/111.5×122.8cm；同图W/H比1.17/1.14、0.86/0.86、1.14/1.15（±0.01–0.02）。可作平铺器物局部形制研究与正反轮廓对照。',
         '馆卡型名“周城型”≠村籍；非真人/无H；开襟内面、盘扣全数、AF-120尺标校准、AF-122浅色区层属均未证；不得拼成一套或补背面暗部结构。'),
        (4, 'A', [('dali-zhoucheng', '新郎', '婚礼/婚服', 'head'),
                   ('dali-zhoucheng', '新郎', '婚礼/婚服', 'outer-robe'),
                   ('dali-zhoucheng', '新郎', '婚礼/婚服', 'trousers')],
         '周城实婚新郎（西服/包头/裤/鞋）',
         '同组实婚画面提供新郎正面、背面、侧斜；可核对西服正背、背心/衬衣/领带、包头外缘与裤鞋外观；可与新娘同场对照。',
         '仅同组目检绑定、无姓名/年龄/村籍原注；西服非传统服饰主体，包头式样待原注；不得从新郎画面推新娘结构。'),
        (5, 'A', [('eryuan-fengyu', '老年', '日常/劳作', 'head'),
                   ('eryuan-fengyu', '老年', '日常/劳作', 'shirt'),
                   ('eryuan-fengyu', '老年', '日常/劳作', 'vest')],
         '凤羽老年日常（头帕/上衣/领褂，蓝色“凤羽蓝”）',
         '62张凤羽研究图中老年组最厚：头/上衣/领褂各14–16图，正面11–13/斜侧4–5/群像3，另有2025–2026肖像展与合唱团实名线索（78/81/82/88/90岁等）。',
         '不同人物/群像，无同人同套侧背；不得跨人拼H或比例；侧面仅1张且非严格侧面；需补实名-图绑定、摄影师与肖像同意、同人侧背。'),
        (6, 'A', [('jianchuan-jinhua', '老年', '工艺/教学', 'head'),
                   ('jianchuan-jinhua', '老年', '工艺/教学', 'shirt'),
                   ('jianchuan-jinhua', '老年', '工艺/教学', 'vest'),
                   ('jianchuan-jinhua', '老年', '工艺/教学', 'apron'),
                   ('jianchuan-jinhua', '老年', '工艺/教学', 'sash')],
         '剑川金华严格18张（赵怀珠等人物、工艺场景）',
         '全库唯一有严格审核记录的支系：严格18张（人物13/鞋5）已过固定审计；可依既有严格清单做受限局部形制复核与试点。',
         '严格18张仍无可发布授权/肖像同意，可发布=0；角度仅正/斜侧，无严格侧面/背面；非鞋部件与鞋正面/背面缺；严格≠可发布/四视图。'),
        (7, 'A', [('heqing-diannan', '器物/无穿戴者', '展陈/展示', 'textile')],
         '甸南织物/绣片局部（3图，含多视/俯拍）',
         '可作纹样/绣片局部形制定位研究；量小，宜作为辅助而非主线。',
         '器物局部、无穿戴者/村籍；只可研究可见纹样与边缘；缺尺标与出处，不推整件尺寸。'),
        (8, 'B', [('heqing-diannan', '新娘/新妇', '婚礼/婚服', 'shirt'),
                   ('heqing-diannan', '新娘/新妇', '婚礼/婚服', 'vest'),
                   ('heqing-diannan', '新娘/新妇', '婚礼/婚服', 'apron'),
                   ('heqing-diannan', '新娘/新妇', '婚礼/婚服', 'full')],
         '甸南新娘上衣/领褂/围腰/整套（“可试画但缺侧背”最高优先）',
         '研究图14/12/8/9张，正面与斜侧可见层叠、云肩、围腰与帽花关系；但缺严格侧面/背面，故为B。',
         '只可试画正面可见局部；不得补侧背、扣合、系结与固定点；需先补同人同套侧背、高建辉/省博原图与采集村。'),
        (9, 'B', [('binchuan', '未注', '未注', 'head'),
                   ('binchuan', '未注', '未注', 'shirt'),
                   ('binchuan', '未注', '未注', 'vest'),
                   ('binchuan', '未注', '未注', 'trousers'),
                   ('binchuan', '未注', '未注', 'shoes')],
         '宾川萂村白底多视合成/展示（头饰/上衣/领褂/裤/鞋）',
         '萂村9轮净新35图+4/5轮画册/补采，白底正/背/3-4侧多视合成与部件平铺；头饰R13、上衣/领褂R10；形制信息量大。',
         '年龄/场合多为未注，且多视合成为不同配色同版式、非同人同套；逐图无题注；只可试画版式/部件轮廓（B），不得代入人物身份或年龄。'),
        (10, 'B', [('heqing-dianbei', '青年', '未注', 'head')],
         '鹤庆甸北青年头饰（旧登记照正/背/斜侧）',
         '甸北为既有样板支系：头饰8图（正面4/背面2/斜侧2），同图头宽比已有一份实测（1.50H等，基于旧登记照）；可核对正面蓝弧与背面扇面关系。',
         '佩戴严格侧面缺→G1.5 BLOCKED；合同drawable=false；仅可作局部核对，不得出四视图/卡面；需补侧面、场合、围裙垂长与授权。'),
        (11, 'B', [('heqing-diannan', '老年', '工艺/教学', 'head'),
                   ('heqing-diannan', '老年', '工艺/教学', 'apron')],
         '甸南老年/绣娘（正/侧/背多角度但工艺场景）',
         '老年组8图含正面5/侧1/背1/细节1；杨文焕/赵焕珍等同人线索较多，适合先做局部形制与工艺层序研究。',
         '工艺/教学语境，不直接等于日常/礼仪穿着；缺同人同套全身、原图与授权；不得据馆卡用途词给人物定年龄。'),
        (12, 'B', [('dali-haidong', '器物/无穿戴者', '节庆/民俗', 'head'),
                   ('dali-haidong', '器物/无穿戴者', '节庆/民俗', 'vest'),
                   ('dali-haidong', '器物/无穿戴者', '节庆/民俗', 'apron')],
         '大理海东“老年赶会服”展签/展陈（器物）',
         '省博2020展完整文字描述（蓝围巾/黑纱帕/深色右衽长衣/黑滚边/领褂/三须银链/黑素面围腰/直筒裤/绣花鞋）加少量展陈图；可作部件清单核对。',
         '器物/展陈，无真人身份、无藏品号/图录、无严格侧背；仅B，不得将展签用途词当真人年龄。'),
    ]
    out = []
    for rank, tier, keys, title, why, prereq in specs:
        rs = find_row(rows, keys)
        a = agg_rows(rs)
        out.append({'rank': rank, 'tier': tier, 'title': title, 'agg': a, 'why': why, 'prereq': prereq})
    return out


def build_priorities():
    return [
        (1, '周城新娘/新郎同人同套严格正/侧/背全身 + 原摄影/采访授权 + 周城型AF-120–122征集卡/尺标',
         '周城实婚研究格已证明同场正/背/侧后可读，但缺严格侧面全身与四视图；AF三件为正反平铺但无尺标校准/开襟内面/采集村。',
         'S1/S4/S5/P1/P2：可从A局部试点升严格；冲首张可发布候选。',
         'atlas-form-pilot/docs/atlas-zhoucheng-wedding/；atlas-form-pilot/docs/atlas-garment-study/；atlas-collection-r7/02-form/proportions/；atlas-collection/docs/atlas-collection-round4,5,6,9/evidence.csv'),
        (2, '甸南新娘全套同人正/侧/背全身 + 陈萍征集套藏号/原刊/尺标 + 帽花左右/镜像 + 杨文焕/杨芝雄全套新娘装原图',
         '甸南新娘头饰已是A（R29，正15/侧2），但上衣/领褂/围腰/整套均B（缺严格侧背）；陈萍与县政府尺寸存在14 vs16、3 vs3.5冲突；帽花左右与镜像未定。',
         'S4/S5/P1/P2：把甸南从“头饰A”扩到整套试点。',
         'atlas-collection/docs/atlas-collection-round4,6,8,9/evidence.csv；atlas-evidence-index/docs/atlas-supplements/components.tsv；atlas-collection-r7/02-form/proportions/heqing-diannan/object-ratios.yaml；atlas-form-pilot/docs/atlas-form-pilot/README.md'),
        (3, '凤羽老年同人同套侧/背与实名原注 + 凌峰凤凰帽原刊/原摄影 + 赵小会/杨若前等肖像同意',
         '凤羽62张研究图中老年日常头/上衣/领褂A，但全是不同人物/群像/肖像；侧面仅1张；同人同套缺；凤凰帽原刊多次超时未获。',
         'S4/S5/P1/P2：把凤羽从“多图群像”转为可核个案；提取凤凰帽形制。',
         'atlas-collection/docs/atlas-collection-round5,8,9/evidence.csv；atlas-evidence-index/docs/atlas-branch-history-p0/literature.tsv（BHP0-055–063）'),
        (4, '宾川萂村：画册原摄影/ISBN/授权 + 白底多视合成逐图题注/服装套别/年龄身份 + 童帽同件正背帽口内 + 丧葬/回门逐图身份',
         '宾川120研究图、152格中121B/31C、0A；萂村白底多视合成含正/背/侧但年龄/场合未注，且为不同配色同版式；画册5图仅翻拍。',
         'S2/S4/S5/P1/P2/P4：把“有图无身份”的最大池转为可用；童帽可先做同件多视。',
         'atlas-collection/docs/atlas-collection-round4,5,9/evidence.csv；atlas-collection/docs/atlas-binchuan-wase/evidence-delta.csv；atlas-collection/docs/atlas-collection-round5/publication-info.csv'),
        (5, '云龙关坪/甸南高建辉：m6203原图与展签 + 字勤飞9图逐图题注/同人侧背 + 关坪新娘/老年身份',
         '云龙关坪30研究图39B/12C、0A，字勤飞9图640px无逐图题注；高建辉m6203五幅为不同取景、展签不可辨、260×185预览。',
         'S2/S4/S5：补人物-图绑定与同人侧背；区分甸南/关坪/宾川三河。',
         'atlas-evidence-index/docs/atlas-supplements/components.tsv；atlas-collection/docs/atlas-collection-round4/evidence.csv；atlas-form-pilot/docs/atlas-diannan-zhoucheng/image-delta.csv'),
        (6, '剑川金华：严格18张授权/肖像同意 + 非鞋部件/人物背面 + 省博金华新娘服藏品号/高清图 + 日常女装',
         '金华是全库唯一严格18支系，但可发布仍0；严格图仅正/斜侧，鞋5张、人物13张，缺背面与非鞋部件；省博展仅标题/描述无藏品号。',
         'P1/P2/P3/P5：全库最接近打破“可发布0”的支系；先补权利与肖像。',
         'atlas-evidence-index/docs/atlas-rounds-r3r4/gate-checklist.csv；atlas-evidence-index/build/atlas-index-continuation/evidence.csv；atlas-evidence-index/docs/atlas-branch-history-p0/review.csv（R-P0-3）'),
        (7, '大理海东/上关/双廊：省博2020展藏品号与图录 + 王秉秀盛装同人侧背 + 上关镇/上关村原展签 + 鱼尾帽/7米包头实物',
         '海东7图仅2格B、上关/双廊27图43B/23C；上关镇/喜洲上关村并存；王秉秀7帧均为绘画日常装；省博展签无藏品号。',
         'S2/S5/P4：解决上关归属歧义，补海东老年赶会服实物与王秉秀盛装。',
         'atlas-collection/docs/atlas-collection-round6,7,8,9/evidence.csv；atlas-collection/docs/atlas-collection-round7/evidence.csv；atlas-collection-r7/docs/atlas-geography-check/village-branch.tsv；atlas-collection-r7/docs/atlas-attribution-fix/corrections.tsv'),
        (8, '洱源邓川/右所：邓川镇本镇日常单图 + 《洱源县民族宗教志》1960s邓川少女头饰内页 + 阿吉慧异体核实 + 鼓钉帽/鱼尾帽实物',
         '邓川镇本镇单图0，仅右所镇4图；史志库付费目录可见；阿吉慧/阿杰慧/阿吉会是否同一人未证；鼓钉帽/鱼尾帽仅文字。',
         'S2/S5：补齐洱源坝区空白支系；解决人物异体与镇/村归属。',
         'atlas-collection/docs/atlas-collection-round6/evidence.csv；atlas-collection-r7/docs/atlas-geography-check/README.md（GEO-14/15）；atlas-evidence-index/docs/atlas-branch-history-p0/review.csv（R-P1-5）'),
        (9, '云龙黑布帕：撤回/核证“二丈四尺/未婚不露顶/婚后露顶/红绳分盘/银双尖簪” + 云龙县志/宝丰/旧州/盐井志 + 云龙文化馆实物',
         '黑布帕仅3研究图，旧引E-L010原页404且摘记实为关坪；公开无原文；旧卡字段应降未证或撤回。',
         'S2：先防止未证数字进入形制参数；再补实物与原文。',
         'atlas-evidence-index/docs/atlas-branch-history-p0/review.csv（R-P0-2）；atlas-evidence-index/docs/atlas-branch-history-p0/gaps-update.md；atlas-collection-r7/02-form/components/head/head-yunlong-heibupa.yaml'),
        (10, '兰坪拉玛人：第二村/年龄段实物与照片 + 和春武《白族拉玛人服饰图鉴》公开页 + 拉玛人馆藏（区分民博4104勒墨人）+ 张岳芳同人背面全身',
         '兰坪9研究图12B/3C、0A；赵佳敏全文仅石登乡一个田野点；张岳芳4图仅半身同人；4104馆卡标勒墨人非拉玛人。',
         'S2/S4/S5/P4：全州最薄支系之一；补第二点即可形成比较。',
         'atlas-evidence-index/docs/atlas-branch-history-p0/review.csv（R-P0-1）；atlas-collection/docs/atlas-collection-round7,8/evidence.csv；atlas-collection-r7/docs/atlas-attribution-fix/README.md（T2）'),
        (11, '剑川三河/九河/沙溪：三河兔耳帽/山花服实物或老照片 + 九河实物尺寸与“12条布/册首巾/搿角子”关系 + 石宝山歌会长期公开页',
         '三河6图、沙溪20图（9图来自48h预览页）、九河6图均0A；三河与九河相似性缺实证；张娟论文全文未获。',
         'S2/S5：区分三河/九河/金华/沙溪，补实物与长期出处。',
         'atlas-collection/docs/atlas-collection-round9/evidence.csv；atlas-evidence-index/docs/atlas-branch-history-p0/review.csv（R-P1-7/8/10）；atlas-evidence-index/docs/atlas-branch-history/next-batch-search.csv'),
        (12, '保山阿石寨/鹤庆六合中江：阿石寨日常与7米白/黑布包头实物 + 六合白族妇女装原刊（与白依人火草衣分开）+ 中江独立材料',
         '阿石寨仅1研究图1C（2018会议1图+瓦窑三寨语境）；六合/中江1图1C；公开服饰影像为彝族白依人火草衣；“三道海贝”误属。',
         'S2：补两个空白支系；防止白依人火草衣误入白族。',
         'atlas-collection-r7/docs/atlas-geography-check/village-branch.tsv（GEO-08/09/49）；atlas-collection-r7/docs/atlas-attribution-fix/README.md（T4/T5）；atlas-evidence-index/docs/atlas-branch-history-p0/review.csv（R-P1-10）'),
        (13, '喜洲本村/彩龙甸南婚礼：喜洲村本村单图/馆藏 + 彩龙作者姓名/村籍/摄影者/授权/逐图题注/回门新妇实穿',
         '喜洲本村1研究图1C，芸作归周城村；彩龙18图文本补录但无授权、姓名、村籍、背面；回门/新妇仅文本与图序。',
         'S2/P1/P2：解决喜洲/周城/芸作分层与甸南婚礼身份/授权。',
         'atlas-collection-r7/docs/atlas-geography-check/village-branch.tsv（GEO-16）；atlas-collection-r7/docs/atlas-attribution-fix/README.md（T5/T6）；atlas-collection/docs/atlas-collection-round5/caption-updates.csv'),
        (14, '辅仁/省博/民博/北服馆藏总目：征集卡（采集村/征集人/日期/年代/尺寸测点）+ 无watermark原图/带尺标正背 + 再分发许可',
         '128件局部形制研究全部branch_claim空、型名≠村籍、馆卡尺寸测点/状态未证；省博2020展7支无藏品号；大理州博28套未逐套；北服404/维护。',
         'S2/S3/S7/P1/P4：解锁全部形制研究的支系归属与绘图参数。',
         'atlas-form-pilot/docs/atlas-furen-form-r3g/README.md；atlas-form-pilot/docs/atlas-garment-study/README.md；atlas-collection-r7/docs/atlas-collection-round7/README.md；atlas-evidence-index/docs/atlas-branch-history-p0/review.csv（R-P1-11）'),
        (15, '缺失身份/场合类别：婚礼双方实名+回门实穿+丧葬逐图身份+具名少年男/少女同人正侧背与监护人同意；并补康熙《鹤庆府志》、白语“鼎吉顶”记音、《张胜温画卷》高清/研究图录、Gao et al. 色值表等历史文献',
         '全库同人同套正/侧/背全身=0；丧葬仅宾川萂村组图无逐图身份；回门仅文本；具名未成年人无图/同意；历史文献仍有原书/全文/记音缺口。',
         'S4/S5/P2；历史研究仅作语境与色彩/材质上限，不可直接生图。',
         'atlas-evidence-index/docs/atlas-rounds-r3r4/gate-checklist.csv；atlas-evidence-index/docs/atlas-branch-history-p0/gaps-update.md；atlas-evidence-index/docs/atlas-branch-history/gaps-and-next-search.md；atlas-texts-r8/docs/atlas-texts-r8/README.md'),
    ]


def build_findings(summary, rows):
    ev = [r for r in rows if r['row_kind'] == 'evidence_cell']
    fm = [r for r in rows if r['row_kind'] == 'form_study_basis']
    A_ev = [r for r in ev if r['tier'] == 'A']
    return [
        ('可发布=0、严格=18仅金华', '全库可发布净增/存量均为0；严格18张全部在剑川·金华（人物13/鞋类5，固定审计），其余支系严格=0。所有A档只到“局部形制研究/试点”，不能出正式四视图/卡面/发布。'),
        ('A档高度集中', f'证据格A档仅{len(A_ev)}格，集中在周城({sum(1 for r in A_ev if r["branch_id"]=="dali-zhoucheng")})、凤羽({sum(1 for r in A_ev if r["branch_id"]=="eryuan-fengyu")})、金华({sum(1 for r in A_ev if r["branch_id"]=="jianchuan-jinhua")})、甸南({sum(1 for r in A_ev if r["branch_id"]=="heqing-diannan")})；另有部件级形制格{len(fm)}格（未归支系）。其余支系/层级无A。'),
        ('研究级总盘', f'研究级图片{summary["unique_research_images_in_matrix"]}张+严格{summary["unique_strict_images_in_matrix"]}张=可用研究底图{summary["unique_research_images_in_matrix"]+summary["unique_strict_images_in_matrix"]}张；基线候选567条（索引口径526单位，分支记录口径周城119/甸北120/甸南114/未归214）。'),
        ('局部形制研究与像素框', f'辅仁r3–r3g 125件+AF-120/121/122 3件=128件/{summary["form_total"]["images"]}原照/{summary["form_total"]["observations"]}观察/{summary["form_total"]["boxes"]}像素框；全部branch_claim空，馆卡型名（周城型/沙坪型/白族型/大理型）≠村籍。'),
        ('可核尺寸与比例边界', '馆卡/文献物件cm尺寸128件（测点/测量状态未证）；甸南9条物件内比；周城型3件平铺W/H比；甸北1份旧登记照H比（头宽1.50H等，侧面缺、围裙垂长缺）。全库无完整同人同图H+四视图比例；绝对尺寸估算0、像素—厘米换算0。'),
        ('正/侧/背与同人同套', '全库无同人同套正/侧/背全身四视图。最接近：周城实婚同场新娘/新郎正/背/侧后（非同套全件）、甸南新娘多来源代表集（好侧但无同人背面）、凤羽老年不同人物群像、金华严格单幅。S5仍未过。'),
        ('最大“有图无身份/场合”池', '宾川120研究图（萂村9轮净新35+童帽14等）却A=0/B=121/C=31；云龙关坪30图B=39/C=12；上关/双廊27图B=43/C=23；银桥/湾桥/凤仪36图B=42/C=4；多数缺逐图年龄/场合/题注，可试画但缺关键项。'),
        ('空白/极薄支系', '喜洲本村(1图1C)、六合/中江(1图1C)、阿石寨(1图1C)、漾濞(1图1C)、祥云(1图1C)、弥渡(2图1C)、巍山(3图4C)、黑布帕(3图3C)、腊坪(2图7C)、其他县(0)等不足以进入局部形制研究。'),
        ('文献/史料可用范围', 'atlas-branch-history 95条（核心68+当代27；344行；34/35有直接条目）；branch-history-p0 74条（旧志对校14、纠错9）；texts-r8 17条+5幅公有领域图版。文献只作历史语境/色彩材质上限与找图线索，不能直接生成现代支系裁片或比例；待证项见下。'),
        ('地名/归属核对与待决项', 'atlas-geography-check 50项：确认35/部分7/更正5/存疑2/未找到1；关键：甸南=金墩乡片区(非乡镇)、六合/中江拆档、彩龙=平台非村、荛村未找到疑萂村误写、上关镇/喜洲上关村并存、4104勒墨人部分确认、喜洲/周城/芸作分层。待决项见 readiness.md 第9节。'),
    ]


def build_md(summary, rows, sources, pilots, priorities, findings):
    ev = [r for r in rows if r['row_kind'] == 'evidence_cell']
    fm = [r for r in rows if r['row_kind'] == 'form_study_basis']
    A_ev = [r for r in ev if r['tier'] == 'A']
    tiers_ev = Counter(r['tier'] for r in ev)
    branch_sum = summary['branch_summary']
    branch_sum_sorted = sorted(branch_sum, key=lambda b: ({'A': 0, 'B': 1, 'C': 2}.get(b['top_tier'], 3), -b['research_unique'], b['branch_name']))
    lines = []
    w = lines.append
    w('# 绘图前证据就绪度总表（atlas-draw-readiness）')
    w('')
    w(f'{DATE}。独立交付目录 `docs/atlas-draw-readiness/`；只读各工作区已有成果与台账，不改旧账、不推送图片、不联网、不联系机构。')
    w('')
    w('## 1. 结论摘要')
    w('')
    w(f'- **可发布 = 0**：全库研究级/严格/可发布三分口径中，严格仅 **{summary["unique_strict_images_in_matrix"]}** 张（全部在剑川·金华），可发布 **0**；r3–r9、存档、texts、补采、婚礼批次严格/可发布净增均为 0。')
    w(f'- **A/B/C（证据格）**：A **{tiers_ev.get("A",0)}** / B **{tiers_ev.get("B",0)}** / C **{tiers_ev.get("C",0)}**（共 {len(ev)} 格）；另有 **{len(fm)}** 个部件级形制格全部为 A（仅局部形制研究，未归支系）。')
    w(f'- **研究级底图**：研究 {summary["unique_research_images_in_matrix"]} 张 + 严格 {summary["unique_strict_images_in_matrix"]} 张 = **{summary["unique_research_images_in_matrix"]+summary["unique_strict_images_in_matrix"]}** 张；基线候选 567 条（索引口径 526 单位）。')
    w(f'- **像素框形制依据**：{summary["form_total"]["items"]} 件 / {summary["form_total"]["images"]} 原照 / {summary["form_total"]["observations"]} 观察 / **{summary["form_total"]["boxes"]} 像素框**；`branch_claim` 全空。')
    w(f'- **文献/来源索引**：{summary["sources_total"]} 条（branch-history 95、p0 74、texts 文献17、历史图版5、台账/分析25、形制研究8）；旧志对校14条、纠错9处。')
    w('- **边界**：A 仅“可进入局部形制研究/绘图试点”，不等于严格/可发布/完整四视图；任何未见视角、隐藏结构、人体比例均不得补画。')
    w('')
    w('## 2. 交付物与复跑')
    w('')
    w('| 文件 | 说明 |')
    w('|---|---|')
    w('| `matrix.tsv` | 总表：{0} 行（证据格 {1} + 部件级形制格 {2}），{3} 列；按支系×年龄×场合×部件列出研究/严格/可发布/候选、正侧背多视、同人同套、形制/像素框、尺寸/比例、文献、待证项、依据路径。 |'.format(len(rows), len(ev), len(fm), 39))
    w('| `sources-index.csv` | 来源索引 224 行：台账/形制/历史文献/图版/分析，含只读路径、URL 纯文本、证据层级、可用范围与限制。 |')
    w('| `readiness.md` | 本文件：结论、分级规则、A档清单、支系汇总、试点与补证排序、待决项、复跑。 |')
    w('| `offline-report.html` | 单文件离线报告（安全文本，无图片/外链/外部资源），支持搜索与按档/支系/部件筛选；1280/390 双视口断网验收回执见 `offline-qa.json`。 |')
    w('| `scripts/` | `build_dataset.py`（只读旧账重建 matrix/sources/summary）、`build_report.py`（本文件+HTML+manifest）、`verify.py`、`offline_qa.js`、`run_offline_qa.sh`、`run.sh`。 |')
    w('| `summary.json` `verification.json` `offline-qa.json` `build-manifest.json` | 汇总、结构/离线校验、双视口断网回执、产物哈希清单。 |')
    w('')
    w('```sh')
    w('cd /Users/louis/orca/workspaces/march-dali-costume/atlas-collection-r7')
    w('python3 docs/atlas-draw-readiness/scripts/build_dataset.py')
    w('python3 docs/atlas-draw-readiness/scripts/build_report.py')
    w('python3 docs/atlas-draw-readiness/scripts/verify.py')
    w('sh docs/atlas-draw-readiness/scripts/run_offline_qa.sh')
    w('# 或一键：sh docs/atlas-draw-readiness/scripts/run.sh --offline')
    w('```')
    w('')
    w('## 3. 分级规则（A/B/C）')
    w('')
    w('- **A（可进入局部形制研究/绘图试点）**：分支归属为 L3 村/片区级；研究级+严格图 ≥2 且覆盖“正面+侧/背/多视”或“多视+任一正/侧/背”，或严格 ≥2 且覆盖至少两类视角；年龄/身份档明确（非未注/女未注/群像）；场合非未注，且非工艺/舞台/肖像/历史图版语境（严格≥2 例外）；群像数不超过非群像可见图；不含州域通用层/未归支系。部件级形制格另按“有原照+像素框+观察”为 A，但 `attribution_scope=part_level_unattributed`。')
    w('- **B（可试画但缺关键项）**：有研究级图且有单人/单件可见结构，但缺侧/背/多视角、或年龄/场合未注、或群像占比高、或仅展开到县域/州域/工艺/舞台/肖像/历史图版语境。只可试画可见局部，不得补未见结构。')
    w('- **C（不可画）**：无研究级图，或只有群像/语境/不可用视角；未归支系保留观察但不入正式矩阵。')
    w('- **规范化说明**：支系、年龄/身份、场合、部件均由台账原字段按关键词归并（`age`/`age_band`/`role`/`person_or_object`/`caption`，`occasion`/`role`/`caption`，`parts`/`components`/`visible`），不据外观推断；`quote` 不用于身份/场合归并；同图跨部件重复计数（汇总按唯一画面去重：研究1132/严格18）。')
    w('')
    w('## 4. 关键结论')
    w('')
    for i, (t, d) in enumerate(findings, 1):
        w(f'{i}. **{t}**：{d}')
    w('')
    w('## 5. A档证据格与部件级形制格')
    w('')
    w('### 5.1 A档证据格（分支归属）')
    w('')
    w('| row_id | 支系 | 年龄/身份 | 场合 | 部件 | 研究 | 严格 | 视角覆盖 | 归属口径 | 同人同套 | 依据要点 |')
    w('|---|---|---|---|---|---:|---:|---|---|---|---|')
    for r in A_ev:
        w(f"| {r['row_id']} | {r['branch_name']} | {r['age_group']} | {r['occasion']} | {r['part_label']} | {r['research_images']} | {r['strict_images']} | {r['view_summary']} | {r['attribution_scope']} | {r['same_person_same_suit']} | {r['tier_reason']} |")
    w('')
    w('### 5.2 部件级形制格（未归支系；仅局部形制研究）')
    w('')
    w('| row_id | 部件 | 件数 | 原照 | 观察 | 像素框 | 型名/批次 |')
    w('|---|---|---:|---:|---:|---:|---|')
    for r in fm:
        w(f"| {r['row_id']} | {r['part_label']} | {r['form_items']} | {r['form_images']} | {r['form_observations']} | {r['form_boxes']} | {r['form_study_basis'][:160]} |")
    w('')
    w('## 6. 支系就绪度汇总（36档：35支系档+未归支系）')
    w('')
    w('| 支系 | 层级 | 研究图(唯一) | 严格 | 可发布 | 候选 | 格A/B/C | 文献直核/当代/语境 | 最高档 | A档首选格 | 待证要点 |')
    w('|---|---|---:|---:|---:|---:|---|---:|---|---|---|')
    for b in branch_sum_sorted:
        w(f"| {b['branch_name']} (`{b['branch_id']}`) | {b['level']} | {b['research_unique']} | {b['strict_unique']} | {b['publishable_unique']} | {b['candidate_unique']} | {b['cells_A']}/{b['cells_B']}/{b['cells_C']} | {b['literature_direct_core']}/{b['literature_direct_contemporary']}/{b['literature_context']} | {b['top_tier']} | {b['top_A_cell'] or '—'} | {b['pending'][:120]} |")
    w('')
    w('## 7. 绘图试点排序（局部形制研究/试点，非发布）')
    w('')
    for p in pilots:
        a = p['agg']
        w(f"### {p['rank']}. {p['title']}（{p['tier']}）")
        w(f"- **矩阵行**：{a['ids'] or '—'}；部件行研究合计 {a['research']}（同图可跨部件重复） / 严格 {a['strict']} / 可发布 {a['publishable']}；视角：{a['views']}。")
        w(f"- **理由**：{p['why']}")
        w(f"- **前置/禁推**：{p['prereq']}")
        w(f"- **依据路径**：{a['paths']}")
        w('')
    w('## 8. 下一批高价值补证排序')
    w('')
    w('| 序 | 补证目标 | 为什么（依据） | 预计解锁门禁 | 依据路径 |')
    w('|---:|---|---|---|---|')
    for rank, target, why, gate, path in priorities:
        w(f'| {rank} | {target} | {why} | {gate} | {path} |')
    w('')
    w('## 9. 待决项与未决归属')
    w('')
    w('- **上关**：省博2020“上关鱼尾帽金花服”只写“上关”，上关镇（原江尾镇）与喜洲镇上关村并存，原展签/图录/藏品卡待补。')
    w('- **云南民族博物馆4104**：馆卡“白族支系勒墨人”+“云南兰坪”与拉玛/那马分布冲突；改标部分确认，待征集卡/分类依据/馆藏号/采集村。')
    w('- **六合/中江**：六合彝族乡公开影像为彝族支系白依人火草衣；中江今属龙开口镇中江村委会；白族六合妇女装仅王文铭2005检索摘要/转帖。')
    w('- **喜洲/周城/芸作**：芸作银绣坊在周城村（9位绣娘均周城村民）；喜洲本村无独立服饰单图/馆藏；“喜洲小院”镇级表述不放大。')
    w('- **邓川/右所**：邓川镇本镇日常单图0；右所镇团结村城西自然村4图；阿吉慧/阿杰慧/阿吉会异体未证；《洱源县民族宗教志》1960s头饰内页付费未取。')
    w('- **黑布帕**：“二丈四尺/露顶/银双尖簪”公开无原文，旧引E-L010原页404且摘记实为关坪；建议撤回或降未证，不入绘图参数。')
    w('- **荛村**：公开检索无“荛村”；旧账均作“萂村”；只列疑误不写成已证村名。')
    w('- **甸南**：非乡镇；官方《甸南刺绣》落在金墩乡（片区）；彩龙社区为平台非村；杨文焕=金墩乡化龙村、杨芝雄=银河村赵家登。')
    w('- **沙坪型/周城型/白族型/大理型**：均为馆卡型名，村籍/采集地未证；不得据型名归村或拼套。')
    w('- **史志原书/全文**：康熙《鹤庆府志》、康熙/乾隆《剑川州志》、《洱源县民族宗教志》、《剑川县民族宗教志》、《巍山/祥云/弥渡县志》、《白族社会历史调查》西山段、张娟/高子涵/杨浩来/王文铭/陈万桃/李胤霖/Gao et al.等全文或图版未获。')
    w('- **在制/未交付目录**：本次检查时 atlas-collection 另有未交付的 `docs/atlas-collection-round10/`、atlas-form-pilot 另有未交付的 `docs/atlas-furen-form-r3h/`（均不在本次指定读取范围），未纳入本表；`atlas-overseas-r8` 仅有 `evidence/cache/atlas-overseas-r8/` 采集缓存（Commons/HPC/Wellcome 原件与清单），尚未交付 docs/ 安全文本与台账，未纳入本表计数，待其交付后可按同一脚本并入。')
    w('- **未决的授权/肖像**：全部研究图片均 internal-only；摄影再分发许可、肖像同意（未成年人需监护人）均未核，可发布=0。')
    w('')
    w('## 10. 纳入的只读来源与依据路径')
    w('')
    w('- 台账：`atlas-evidence-index/build/atlas-index-continuation/evidence.csv`（基线）；`atlas-collection/docs/atlas-collection-round{3,4,5,6,8,9}/evidence.csv`；`atlas-collection-r7/docs/atlas-collection-round7/evidence.csv`；`atlas-archive-r8/docs/atlas-collection-archive/evidence.csv`；`atlas-texts-r8/docs/atlas-texts-r8/plates.csv`；`atlas-form-pilot/docs/atlas-diannan-zhoucheng/image-delta.csv`；`atlas-collection/docs/atlas-binchuan-wase/evidence-delta.csv`；`atlas-form-pilot/docs/atlas-zhoucheng-wedding/figures.tsv`。')
    w('- 形制/像素框：`atlas-form-pilot/docs/atlas-furen-form-r3..r3g/observations.json`、`atlas-garment-study/observations.json`；`atlas-evidence-index/docs/atlas-supplements/components.tsv`；`atlas-collection-r7/02-form/proportions/`、`02-form/drawing/contracts/`、`02-form/components/`。')
    w('- 文献/史料：`atlas-evidence-index/docs/atlas-branch-history/`、`atlas-branch-history-p0/`、`atlas-rounds-r3r4/`、`atlas-texts-r8/`；逐条见 `sources-index.csv`。')
    w('- 地理/归属：`atlas-collection-r7/docs/atlas-geography-check/`、`atlas-attribution-fix/`。')
    w('- 逐条来源与限制见 `sources-index.csv`（{0} 行）。'.format(len(sources)))
    w('')
    w('## 11. 边界与复跑')
    w('')
    w('- 本目录仅安全文本，不含图片字节；所有图片原件/缓存仍在各工作区 Git 忽略目录，未推送、未上传。')
    w('- 旧账均只读，未修改 round3–9、geography-check、attribution-fix、form-pilot、evidence-index、texts/archive 等目录。')
    w('- 断网双视口验收见 `offline-qa.json`（1280/390；无外链/无图片/无外部资源/无横向溢出/搜索与筛选交互）。')
    w('')
    return '\n'.join(lines) + '\n'


def html_table(headers, rows, cls='', table_id=''):
    h = ''.join(f'<th>{esc(x)}</th>' for x in headers)
    trs = []
    for row in rows:
        trs.append('<tr>' + ''.join(f'<td>{esc(x)}</td>' for x in row) + '</tr>')
    idattr = f' id="{esc(table_id)}"' if table_id else ''
    return f'<div class="tablewrap"><table class="{cls}"{idattr}><thead><tr>{h}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>'


def build_html(summary, rows, sources, pilots, priorities, findings):
    ev = [r for r in rows if r['row_kind'] == 'evidence_cell']
    fm = [r for r in rows if r['row_kind'] == 'form_study_basis']
    tiers_total = Counter(r['tier'] for r in rows)
    tiers_ev = Counter(r['tier'] for r in ev)
    branch_sum = summary['branch_summary']
    branch_sorted = sorted(branch_sum, key=lambda b: ({'A': 0, 'B': 1, 'C': 2}.get(b['top_tier'], 3), -b['research_unique'], b['branch_name']))

    # tiers cards
    tier_cards = f'''
    <div class="grid cards">
      <div class="card tier-card tier-A"><h3>A 可进入局部形制研究/绘图试点</h3><div class="big">{tiers_total.get('A',0)}</div><p>证据格 {tiers_ev.get('A',0)} + 部件级形制格 {tiers_total.get('A',0)-tiers_ev.get('A',0)}。仅限已见结构；不等于严格/可发布/四视图。</p></div>
      <div class="card tier-card tier-B"><h3>B 可试画但缺关键项</h3><div class="big">{tiers_total.get('B',0)}</div><p>有可见结构，但缺侧/背/多视角、年龄/场合原注、或群像占比高。</p></div>
      <div class="card tier-card tier-C"><h3>C 不可画</h3><div class="big">{tiers_total.get('C',0)}</div><p>无研究级图，或只有群像/语境/不可用视角；未归支系不入正式矩阵。</p></div>
    </div>'''

    stat_cards = f'''
    <div class="grid cards">
      <div class="card"><h3>研究级底图</h3><div class="big">{summary["unique_research_images_in_matrix"]}</div><p>+ 严格 {summary["unique_strict_images_in_matrix"]} = {summary["unique_research_images_in_matrix"]+summary["unique_strict_images_in_matrix"]} 张（同图多部件按唯一画面去重）</p></div>
      <div class="card"><h3>严格 / 可发布</h3><div class="big">18 / 0</div><p>严格18全在金华；可发布全库0；r3–9/存档/texts/补采/婚礼净增 0/0</p></div>
      <div class="card"><h3>局部形制/像素框</h3><div class="big">{summary["form_total"]["boxes"]}</div><p>{summary["form_total"]["items"]}件/{summary["form_total"]["images"]}原照/{summary["form_total"]["observations"]}观察；branch_claim全空</p></div>
      <div class="card"><h3>来源索引</h3><div class="big">{summary["sources_total"]}</div><p>branch-history 95 / p0 74 / texts文献17 / 图版5 / 台账分析25 / 形制8</p></div>
    </div>'''

    findings_html = ''.join(f'<li class="finding"><strong>{esc(t)}</strong>：{esc(d)}</li>' for t, d in findings)

    # A rows table
    A_headers = ['row_id', '支系', '年龄/身份', '场合', '部件', '研究', '严格', '视角覆盖', '归属口径', '同人同套', '依据要点']
    A_rows = [[r['row_id'], r['branch_name'], r['age_group'], r['occasion'], r['part_label'], r['research_images'],
               r['strict_images'], r['view_summary'], r['attribution_scope'], r['same_person_same_suit'], r['tier_reason']] for r in ev if r['tier'] == 'A']
    A_table = html_table(A_headers, A_rows, cls='a-table', table_id='a-evidence')

    fm_headers = ['row_id', '部件', '件数', '原照', '观察', '像素框', '型名/批次']
    fm_rows = [[r['row_id'], r['part_label'], r['form_items'], r['form_images'], r['form_observations'], r['form_boxes'], r['form_study_basis'][:220]] for r in fm]
    fm_table = html_table(fm_headers, fm_rows, cls='form-table', table_id='form-parts')

    # form items table
    fi_headers = ['件号', '批次', '登记号', '名称', '器类', '馆卡型名', '原照', '观察', '像素框', '视角', '馆卡尺寸', '依据']
    fi_rows = []
    for it in summary['form_items']:
        dims = it.get('dims') or {}
        dim_txt = ''
        if dims:
            dim_txt = f"长{dims.get('length_cm','')} 宽{dims.get('width_cm','')} 高{dims.get('height_cm','')} {dims.get('unit','')}"
        fi_rows.append([it.get('id', ''), it.get('layer', ''), it.get('accession', ''), it.get('short_label', ''),
                        it.get('object_class', ''), it.get('card_type_name', ''), it.get('images', ''),
                        it.get('observations', ''), it.get('boxes', ''), ','.join(it.get('views', [])), dim_txt, it.get('ref', '')])
    fi_table = html_table(fi_headers, fi_rows, cls='form-items-table', table_id='form-items')

    # branch table
    b_headers = ['支系', '层级', '研究图(唯一)', '严格', '可发布', '候选', '格A/B/C', '文献直核/当代/语境', '最高档', 'A档首选格', '待证要点']
    b_rows = [[f"{b['branch_name']} ({b['branch_id']})", b['level'], b['research_unique'], b['strict_unique'], b['publishable_unique'],
               b['candidate_unique'], f"{b['cells_A']}/{b['cells_B']}/{b['cells_C']}", f"{b['literature_direct_core']}/{b['literature_direct_contemporary']}/{b['literature_context']}",
               b['top_tier'], b['top_A_cell'] or '—', b['pending'][:180]] for b in branch_sorted]
    branch_table = html_table(b_headers, b_rows, cls='branch-table', table_id='branch-summary')

    # pilots
    pilot_html = []
    for p in pilots:
        a = p['agg']
        pilot_html.append(f'''<div class="card pilot-card">
          <div class="pilot-head"><span class="rank">#{p['rank']}</span><span class="badge badge-{p['tier']}">{p['tier']}</span> <strong>{esc(p['title'])}</strong></div>
          <p class="meta">矩阵行：{esc(a['ids'] or '—')} ｜ 部件行研究合计 {a['research']}（同图可跨部件重复） / 严格 {a['strict']} / 可发布 {a['publishable']}</p>
          <p><strong>理由：</strong>{esc(p['why'])}</p>
          <p><strong>前置/禁推：</strong>{esc(p['prereq'])}</p>
          <p class="path"><strong>路径：</strong>{esc(a['paths'])}</p>
        </div>''')
    pilots_html = '\n'.join(pilot_html)

    pri_rows = [[rank, target, why, gate, path] for rank, target, why, gate, path in priorities]
    pri_table = html_table(['序', '补证目标', '为什么（依据）', '预计解锁门禁', '依据路径'], pri_rows, cls='priority-table', table_id='priorities')

    # full matrix table
    m_headers = ['row_id', '类型', '支系', '年龄/身份', '场合', '部件', '档', '研究', '严格', '可发布', '候选',
                 '正/侧/背/多视/群', '同人同套', '形制/像素框依据', '尺寸/比例（未证标注）', '文献/史料', '待证项', '依据路径']
    m_rows = []
    for r in rows:
        m_rows.append(
            f'<tr class="matrix-row" data-tier="{esc(r["tier"])}" data-branch="{esc(r["branch_id"])}" data-part="{esc(r["part"])}">'
            + ''.join(f'<td>{esc(x)}</td>' for x in [
                r['row_id'], r['row_kind'], r['branch_name'], r['age_group'], r['occasion'], r['part_label'], r['tier'],
                r['research_images'], r['strict_images'], r['publishable_images'], r['candidate_images'],
                r['view_summary'], r['same_person_same_suit'], r['form_study_basis'], r['dimension_ratio_basis'],
                r['literature_sources'], r['pending_items'], r['basis_paths']
            ]) + '</tr>')
    matrix_table = '<div class="tablewrap"><table id="matrix" class="matrix-table"><thead><tr>' + \
                   ''.join(f'<th>{esc(h)}</th>' for h in m_headers) + '</tr></thead><tbody>' + ''.join(m_rows) + '</tbody></table></div>'

    # sources table
    s_headers = ['source_id', '类别', '标题', '作者/机构', '年份', '支系/范围', '层级', '可用范围', '限制/待证', '只读路径', 'URL（纯文本）']
    s_rows = [[s['source_id'], s['source_class'], s['title'], s['author_or_issuer'], s['year'], s['branch_scope'],
               s['evidence_tier'], s['usable_for'][:260], s['caveats'][:260], s['locator_or_path'], s['url'][:260]] for s in sources]
    sources_table = html_table(s_headers, s_rows, cls='sources-table', table_id='sources')

    # dimension summary tables from yaml
    dim_path = WS / '02-form/proportions/_sources/object-dimensions-2026-12-05.yaml'
    dims = yaml.safe_load(dim_path.read_text(encoding='utf-8'))
    dim_rows = []
    for branch, body in (dims.get('branches') or {}).items():
        for it in body.get('items', []):
            vals = it.get('values_cm')
            if isinstance(vals, dict):
                vals_txt = '，'.join(f"{k}={v}" for k, v in vals.items())
            elif isinstance(vals, list):
                vals_txt = '×'.join(str(x) for x in vals)
            else:
                vals_txt = str(vals)
            dim_rows.append([branch, it.get('id', ''), it.get('object', ''), vals_txt, it.get('grade', ''),
                             it.get('source', ''), it.get('limits', '')])
    dim_table = html_table(['支系', 'ID', '物件', '尺寸/数值(cm)', '等级', '出处', '限制/未证'], dim_rows, cls='dims-table', table_id='dims')

    ratios = yaml.safe_load((WS / '02-form/proportions/heqing-diannan/object-ratios.yaml').read_text(encoding='utf-8'))
    ratio_rows = [[r.get('id', ''), r.get('object', ''), r.get('relation', ''),
                   f"{r.get('values', {}).get('numerator_cm')}:{r.get('values', {}).get('denominator_cm')}={r.get('values', {}).get('ratio')}",
                   r.get('interpretation', '')] for r in ratios.get('ratios', [])]
    ratio_table = html_table(['ID', '物件', '关系', '比值', '解释/限制（非人体H）'], ratio_rows, cls='ratios-table', table_id='ratios')

    pb = yaml.safe_load((WS / '02-form/proportions/P-heqing-dianbei-girl.yaml').read_text(encoding='utf-8'))
    md_rows_pb = [[m.get('key', ''), m.get('name', ''), f"{m.get('ratio')}H", f"{m.get('min')}–{m.get('max')}", m.get('from', ''), m.get('note', '')] for m in pb.get('measures', [])]
    pb_table = html_table(['key', '名称', '比值', '范围', '来源图', '备注'], md_rows_pb, cls='pb-table', table_id='pb-measures')

    # pilot / priority counts
    pilot_count = len(pilots)

    css = '''
:root{--ink:#1e1e1c;--muted:#5b5a55;--paper:#f7f6f2;--card:#fff;--line:#d8d4c8;--a:#1f6f4a;--b:#9a6b12;--c:#8a2f2f;--accent:#2f4f6f}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{background:var(--paper);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;line-height:1.55;font-size:14px}
.wrap{max-width:1240px;margin:0 auto;padding:18px 14px 60px}
h1{font-size:24px;line-height:1.25;margin:8px 0 6px}
h2{font-size:18px;margin:30px 0 10px;border-left:4px solid var(--accent);padding-left:8px}
h3{font-size:15px;margin:14px 0 6px}
p{margin:6px 0}
.lead{color:var(--muted);font-size:13px}
.grid{display:grid;gap:10px}
.cards{grid-template-columns:repeat(auto-fit,minmax(220px,1fr));margin:12px 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 13px;min-width:0;overflow-wrap:anywhere}
.card h3{margin:0 0 4px;font-size:13px;color:var(--muted);font-weight:600}
.big{font-size:28px;font-weight:700;line-height:1.1;margin:2px 0 4px}
.tier-A{border-top:4px solid var(--a)} .tier-B{border-top:4px solid var(--b)} .tier-C{border-top:4px solid var(--c)}
.badge{display:inline-block;border-radius:4px;padding:1px 6px;font-size:12px;font-weight:700;color:#fff}
.badge-A{background:var(--a)} .badge-B{background:var(--b)} .badge-C{background:var(--c)}
.badge-NA{background:#666}
ol.findings{padding-left:20px;margin:8px 0}
ol.findings li{margin:6px 0}
.tablewrap{width:100%;max-width:100%;overflow-x:auto;border:1px solid var(--line);border-radius:6px;background:#fff;margin:8px 0 14px}
table{border-collapse:collapse;width:100%;font-size:12px}
th,td{border-bottom:1px solid #ece9df;padding:5px 7px;text-align:left;vertical-align:top}
th{background:#efede5;position:sticky;top:0;z-index:1;white-space:nowrap}
td{overflow-wrap:anywhere;word-break:break-word}
.matrix-table{min-width:1600px}
.sources-table{min-width:1400px}
.branch-table{min-width:1250px}
.a-table{min-width:1250px}
.form-table{min-width:900px}
.form-items-table{min-width:1100px}
.dims-table{min-width:900px}
.ratios-table{min-width:760px}
.priority-table{min-width:1100px}
.pb-table{min-width:900px}
.controls{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0}
.controls input,.controls select{font:inherit;padding:6px 8px;border:1px solid var(--line);border-radius:6px;background:#fff;max-width:100%}
.controls input{flex:1 1 200px;min-width:0}
button{font:inherit;padding:6px 11px;border:1px solid var(--line);border-radius:6px;background:#fff;cursor:pointer}
button.active{outline:2px solid var(--accent);font-weight:700}
.count{font-size:12px;color:var(--muted)}
.pilot-card{margin:8px 0}
.pilot-head{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.rank{font-weight:700;color:var(--accent)}
.meta{font-size:12px;color:var(--muted)}
.path{font-size:11px;color:var(--muted);overflow-wrap:anywhere}
code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:12px;background:#efede5;padding:1px 4px;border-radius:3px;overflow-wrap:anywhere}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#efede5;padding:10px;border-radius:6px;font-size:12px}
.small{font-size:12px;color:var(--muted)}
.hidden{display:none}
@media (max-width:640px){.wrap{padding:12px 10px 50px}h1{font-size:20px}h2{font-size:16px}.big{font-size:24px}table{font-size:11px}th,td{padding:4px 5px}}
'''
    js = r'''
(function(){
  const rows = Array.from(document.querySelectorAll('#matrix tbody tr.matrix-row'));
  const q = document.getElementById('q');
  const branchSel = document.getElementById('branchFilter');
  const partSel = document.getElementById('partFilter');
  const countEl = document.getElementById('matrix-visible-count');
  const tierBtns = Array.from(document.querySelectorAll('[data-tier-filter]'));
  let tier = 'ALL';
  function apply(){
    const term = (q && q.value || '').trim().toLowerCase();
    const br = branchSel ? branchSel.value : '';
    const pt = partSel ? partSel.value : '';
    let vis = 0;
    for (const tr of rows){
      const okTier = tier === 'ALL' || tr.getAttribute('data-tier') === tier;
      const okBr = !br || tr.getAttribute('data-branch') === br;
      const okPt = !pt || tr.getAttribute('data-part') === pt;
      const okTerm = !term || tr.textContent.toLowerCase().indexOf(term) >= 0;
      const show = okTier && okBr && okPt && okTerm;
      tr.classList.toggle('hidden', !show);
      if (show) vis++;
    }
    if (countEl) countEl.textContent = String(vis);
  }
  if (q) q.addEventListener('input', apply);
  if (branchSel) branchSel.addEventListener('change', apply);
  if (partSel) partSel.addEventListener('change', apply);
  for (const b of tierBtns){
    b.addEventListener('click', function(){
      tier = b.getAttribute('data-tier-filter');
      for (const x of tierBtns) x.classList.toggle('active', x === b);
      apply();
    });
  }
  apply();
})();
'''
    body = f'''
<div class="wrap">
  <h1>绘图前证据就绪度总表 · atlas-draw-readiness</h1>
  <p class="lead">{DATE} ｜ 只读旧账、不改旧账、不推送图片、不联网 ｜ 覆盖 35 支系档 + 未归支系 + 11 个部件级形制格 ｜ 报告为单文件安全文本（无图片/无外链/无外部资源）</p>
  {stat_cards}
  {tier_cards}
  <h2 id="findings">1. 关键结论</h2>
  <ol class="findings">{findings_html}</ol>
  <h2 id="method">2. 分级规则与口径</h2>
  <div class="card">
    <p><strong>A（可进入局部形制研究/绘图试点）</strong>：L3 支系；研究+严格≥2，覆盖“正面+侧/背/多视”或“多视+任一正/侧/背”，或严格≥2且覆盖两类视角；年龄/身份明确、场合非未注且非工艺/舞台/肖像/历史图版（严格≥2例外）；群像不占多数；不含州域通用层/未归支系。部件级形制格按原照+像素框+观察为A，但仅部件级未归支系。</p>
    <p><strong>B（可试画但缺关键项）</strong>：有研究级图且有单人/单件可见结构，但缺侧/背/多视、或年龄/场合未注、或群像占比高、或仅县域/州域/工艺/舞台/肖像/历史图版语境。</p>
    <p><strong>C（不可画）</strong>：无研究级图，或只有群像/语境/不可用视角；未归支系不入正式矩阵。</p>
    <p><strong>规范化</strong>：年龄/身份与场合只从原字段（age/age_band/role/person_or_object/caption/occasion）按关键词归并，不据外观推断、不用 quote 归并；部件按原字段拆分为 head/shirt/vest/apron/… 等；同图跨部件重复计数，唯一画面在汇总去重（研究1132/严格18）。</p>
  </div>
  <h2 id="tiers">3. A档证据格（分支归属）</h2>
  <p class="small">共 {len(A_rows)} 格；全部只到局部形制研究/试点，严格/可发布均为 0（或严格已有但可发布0）。</p>
  {A_table}
  <h2 id="form">4. 已有局部形制研究与像素框依据</h2>
  <p>辅仁 r3–r3g 125 件 + AF-120/121/122 3 件 = <strong>{summary['form_total']['items']} 件 / {summary['form_total']['images']} 原照 / {summary['form_total']['observations']} 观察 / {summary['form_total']['boxes']} 像素框</strong>；<code>branch_claim</code> 全空；馆卡型名（周城型/沙坪型/白族型/大理型）≠村籍。</p>
  {fm_table}
  <h3>逐件形制研究清单（{len(fi_rows)} 件）</h3>
  {fi_table}
  <h2 id="dims">5. 可核尺寸与比例（未证逐项标注）</h2>
  <p class="small">物件尺寸来自馆卡/文献（cm），不是人体 H；馆卡测点、测量状态、平铺/展开条件均未著录；绝对尺寸估算=0、像素—厘米换算=0。周城型 AF-120/121/122 另有同图平铺投影 W/H 比，不是实物尺寸。</p>
  <h3>5.1 r7 物件尺寸参考（{len(dim_rows)} 项）</h3>
  {dim_table}
  <h3>5.2 甸南物件内比（{len(ratio_rows)} 条；非穿戴人体比例）</h3>
  {ratio_table}
  <h3>5.3 甸北少女同图头宽比（measured；基于旧登记照 E-P009/E-P012/E-P013；侧面缺）</h3>
  {pb_table}
  <h2 id="branches">6. 支系就绪度汇总（36档）</h2>
  {branch_table}
  <h2 id="pilots">7. 绘图试点排序（局部形制研究/试点，非发布）</h2>
  <p class="small">共 {pilot_count} 项：前 7 项为 A 档；其后为高价值 B 档条件试点，均须遵守“仅可见局部、禁补未见视角/隐藏结构/人体比例”。</p>
  {pilots_html}
  <h2 id="priorities">8. 下一批高价值补证排序</h2>
  {pri_table}
  <h2 id="matrix-section">9. 总表（matrix.tsv 全量 {len(rows)} 行）</h2>
  <div class="controls">
    <input id="q" type="search" placeholder="搜索支系/年龄/场合/部件/待证项/路径…" aria-label="搜索总表">
    <select id="branchFilter" aria-label="按支系筛选"><option value="">全部支系</option>{''.join(f'<option value="{esc(b["branch_id"])}">{esc(b["branch_name"])}</option>' for b in branch_sorted)}</select>
    <select id="partFilter" aria-label="按部件筛选"><option value="">全部部件</option>{''.join(f'<option value="{esc(p)}">{esc(lbl)}</option>' for p, lbl in summary['part_labels'].items())}</select>
    <button type="button" data-tier-filter="ALL" class="active">全部</button>
    <button type="button" data-tier-filter="A">A</button>
    <button type="button" data-tier-filter="B">B</button>
    <button type="button" data-tier-filter="C">C</button>
    <span class="count">可见 <strong id="matrix-visible-count">{len(rows)}</strong> / {len(rows)} 行</span>
  </div>
  {matrix_table}
  <h2 id="sources">10. 来源索引（sources-index.csv {len(sources)} 行）</h2>
  {sources_table}
  <h2 id="pending">11. 待决项与边界</h2>
  <div class="card">
    <p>上关镇/喜洲上关村歧义；云南民族博物馆4104“勒墨人/兰坪”部分确认；六合/中江拆档（白依人火草衣勿混）；喜洲/周城/芸作分层；邓川本镇单图0；黑布帕“二丈四尺”无原文建议撤回；荛村未找到疑萂村误写；甸南=金墩乡片区（非乡镇）；沙坪型/周城型等型名≠村籍；康熙《鹤庆府志》等原书/全文未获；atlas-overseas-r8 本次仅有缓存无交付 docs，未纳入；全部图片 internal-only、可发布0。</p>
    <p>旧账只读：round3–9、geography-check、attribution-fix、form-pilot、evidence-index、texts/archive 未修改。图片原件与缓存仍在各工作区忽略目录，未推送、未上传。</p>
  </div>
  <h2 id="repro">12. 复跑</h2>
  <pre>cd /Users/louis/orca/workspaces/march-dali-costume/atlas-collection-r7
python3 docs/atlas-draw-readiness/scripts/build_dataset.py
python3 docs/atlas-draw-readiness/scripts/build_report.py
python3 docs/atlas-draw-readiness/scripts/verify.py
sh docs/atlas-draw-readiness/scripts/run_offline_qa.sh</pre>
</div>
<script>{js}</script>
'''
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>绘图前证据就绪度总表 · atlas-draw-readiness</title>
<style>{css}</style>
</head>
<body>
{body}
</body>
</html>
'''


def main():
    rows = read_matrix()
    sources = read_sources()
    summary = read_summary()
    pilots = build_pilots(rows)
    priorities = build_priorities()
    findings = build_findings(summary, rows)
    md = build_md(summary, rows, sources, pilots, priorities, findings)
    (BASE / 'readiness.md').write_text(md, encoding='utf-8')
    html_text = build_html(summary, rows, sources, pilots, priorities, findings)
    (BASE / 'offline-report.html').write_text(html_text, encoding='utf-8')
    # manifest (hashes of generated files excluding manifest)
    files = ['matrix.tsv', 'sources-index.csv', 'summary.json', 'readiness.md', 'offline-report.html']
    manifest = {'generated_at': DATE, 'files': {}}
    for f in files:
        p = BASE / f
        manifest['files'][f] = {'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
    manifest['counts'] = {
        'matrix_rows': len(rows),
        'evidence_cells': sum(1 for r in rows if r['row_kind'] == 'evidence_cell'),
        'form_study_rows': sum(1 for r in rows if r['row_kind'] == 'form_study_basis'),
        'sources': len(sources),
        'tiers': dict(Counter(r['tier'] for r in rows)),
        'tiers_evidence': dict(Counter(r['tier'] for r in rows if r['row_kind'] == 'evidence_cell')),
        'pilots': len(pilots),
        'priorities': len(priorities),
        'findings': len(findings),
    }
    (BASE / 'build-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('wrote readiness.md', len(md), 'chars; offline-report.html', len(html_text), 'chars; sources', len(sources), 'rows', len(rows))


if __name__ == '__main__':
    main()
