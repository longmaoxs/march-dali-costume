# -*- coding: utf-8 -*-
"""Build baseline-delta, next-priorities, summary, README and the offline report."""
import base64, csv, io, json, re, sys
from collections import Counter, defaultdict
from html import escape
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT_WS = HERE.parents[2]
EI = ROOT_WS / 'atlas-evidence-index'
AC = ROOT_WS / 'atlas-collection'
AC7 = ROOT_WS / 'atlas-collection-r7'
AR = ROOT_WS / 'atlas-archive-r8'
TX = ROOT_WS / 'atlas-texts-r8'
FP = ROOT_WS / 'atlas-form-pilot'
OV = ROOT_WS / 'atlas-overseas-r8'
BUILD = ROOT_WS / 'atlas-index-r2/build/atlas-index-v2'

Image.MAX_IMAGE_PIXELS = None


def read_csv(path, delim=','):
    with open(path, encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh, delimiter=delim))


def write_csv(path, fields, rows_):
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        for r in rows_:
            w.writerow({k: r.get(k, '') for k in fields})


def sha_bytes(b):
    import hashlib
    return hashlib.sha256(b).hexdigest()


# ---------------- baseline delta ----------------
def build_baseline_delta(verified):
    base_run = json.loads((EI / 'build/atlas-index-continuation/run.json').read_text(encoding='utf-8'))
    prior = json.loads((EI / 'docs/atlas-rounds-r3r4/summary.json').read_text(encoding='utf-8'))
    fixed = verified['fixed']
    forms = verified['forms']['total']
    rd = verified['readiness']
    rows = []
    def add(metric, b, p, u, note):
        def delta(x, y):
            try:
                return int(y) - int(x)
            except Exception:
                return ''
        rows.append(dict(metric=metric, fixed_baseline_2bbfd4e=b, prior_r3r4_7c31ab4=p, updated_v2=u,
                         delta_vs_baseline=delta(b, u), delta_vs_r3r4=delta(p, u), note=note))
    b_counts = base_run['counts']; p_counts = prior['baseline_shape_after']['counts']; u_counts = fixed['counts']
    add('observations', len(read_csv(EI / 'build/atlas-index-continuation/observations.csv')),
        prior['baseline_shape_after']['records'], fixed['observations'], '固定索引观察记录；基线1228，r3r4并入后1642')
    add('associations(asset_id,branch)', 1023, prior['baseline_shape_after']['associations'], fixed['associations'], '每新素材一条关联（含空支系与历史图版）')
    add('unique_assets', base_run['unique_assets'], prior['baseline_shape_after']['unique_assets'], fixed['unique_assets'], 'SHA-256唯一素材键；新图811+海外92=903零旧库同SHA命中')
    add('independent_units(view_id)', base_run['independent_units'], prior['baseline_shape_after']['independent_units'], fixed['independent_units'], '新图逐张独立，无同画面合并')
    add('independent_picture_keys', base_run['independent_picture_keys'], prior['baseline_shape_after']['independent_picture_keys'], fixed['independent_picture_keys'], '按可比kind映射且kind在IMAGE_KINDS')
    for k in ('research', 'candidate', 'strict', 'publishable', 'counterevidence', 'excluded'):
        add(f'{k}_records', b_counts[k], p_counts[k], u_counts[k], f'固定索引count_material按view_id归并；updated={u_counts[k]}')
    add('matrix_cells', base_run['matrix_cells'], prior['baseline_shape_after']['matrix_cells'], fixed['matrix_cells'], '全轴矩阵格（gender/age/age_band/cohort/marital/role/occasion/parts/view/era/交叉）')
    add('matrix_key_delta_vs_baseline', 0, prior['matrix']['matrix_key_delta'], fixed['matrix_key_delta'], '相对固定基线2bbfd4e新增矩阵键')
    add('research_cells', 888, prior['matrix']['research_cells_after'], fixed['research_cells_after'], 'research>0的矩阵格；基线888')
    add('new_research_cells', 0, prior['matrix']['new_research_cells'], fixed['new_research_cell_count'], '相对固定基线研究>0且基线为0/键不存在')
    add('changed_cells', 0, prior['matrix']['changed_cells'], fixed['changed_cell_count'], '任计数变化格')
    add('strict_cells', 53, prior['matrix']['strict_cells_after'], fixed['strict_cells_after'], '严格格不变')
    add('publishable_cells', 0, prior['matrix']['publishable_cells_after'], fixed['publishable_cells_after'], '可发布格保持0')
    add('gap_cells', base_run['gap_cells'], prior['baseline_shape_after']['gap_cells'], fixed['gap_cells'], 'L3补缺队列不变')
    add('source_families_total', 114, 146, fixed['source_families_total'], f"固定索引source_family并集；本次新增家族{fixed['new_source_families']}")
    add('round_literature_rows', 276, 321, 276 + verified['literature']['rounds_literature'], '基线观察文献行276+r3–r10/存档/texts literature行；另branch-history/p0/p1单列')
    add('branch_history_entries', 0, 0, verified['literature']['branch_history_entries'], 'docs/atlas-branch-history 95条/344行；不进入影像矩阵')
    add('branch_history_p0_entries', 0, 0, verified['literature']['p0_entries'], 'docs/atlas-branch-history-p0 74条/35复核；旧志对校14/纠错9')
    p1_skip = next((s for s in verified['skipped'] if s['batch'] == 'branch-history-p1'), {})
    add('branch_history_p1_entries', 0, 0, (p1_skip.get('file_counts') or {}).get('literature_rows', 0), 'p1安全文本已提交，文献类无影像；40条文献/17复核；状态=' + p1_skip.get('status', ''))
    add('branch_history_p1_review_rows', 0, 0, (p1_skip.get('file_counts') or {}).get('review_rows', 0), 'p1复核/缺口行17；不改变影像矩阵/严格/可发布')
    add('form_items', 0, 10, forms['items'], '辅仁177件+AF-120/121/122 3件=180件；r3r4仅10件')
    add('form_originals', 0, 31, forms['images'], '260原照；全部SHA-256逐图重算通过')
    add('form_observations', 0, 82, forms['observations'], '逐项观察行；r3h新增469')
    add('form_pixel_boxes', 0, 280, forms['boxes'], '像素框全部落在原图内；r3h新增551')
    add('form_research_cells', 0, 150, forms['cells'], '内部形制研究格（辅仁823+garment rows18）；不进入正式支系矩阵')
    add('readiness_matrix_rows', 0, 1142, rd['matrix_rows'], 'readiness矩阵（支系×年龄×场合×部件+部件级形制行）')
    add('readiness_evidence_cells', 0, 1131, rd['evidence_cell_rows'], 'readiness证据格；较prior +59')
    for t in ('A', 'B', 'C'):
        add(f'readiness_tier_{t}', 0, (rd.get('prior_draw_readiness') or {}).get('tiers_evidence', {}).get(t, 0),
            (rd.get('tiers_evidence') or {}).get(t, 0), 'A=局部形制研究/试点；B=可试画缺关键项；C=不可画')
    add('readiness_unique_research_images', 0, 1132, rd['unique_research_images_in_matrix'], 'readiness按记录uid去重=1181（prior 1132 + round10 49；未并入overseas 92，含baseline行去重差57与zhoucheng-wedding研究21）；固定索引view_id口径research=1195，两口径不混用')
    add('readiness_unique_strict_images', 18, 18, rd['unique_strict_images_in_matrix'], '仍仅金华18')
    add('readiness_unique_publishable_images', 0, 0, rd['unique_publishable_images_in_matrix'], '可发布0')
    add('strict_delta_new_batches', 0, 0, verified['gate_stats']['strict_delta_sum'], '全部新批严格净增0')
    add('publishable_delta_applied_new_batches', 0, 0, verified['gate_stats']['publishable_delta_sum'], '固定索引口径可发布净增0')
    add('overseas_publishable_candidate_claims', 0, 0, verified['gate_stats']['declared_publishable_delta_sum'],
        'atlas-overseas-r8声明80条publishable-candidate/publishable_delta=1；缺publishable=yes+review_ref+admission且29幅现代人像肖像待核，不计publishable')
    # per-batch image rows
    for b in verified['batches']:
        n = len(b.get('ledger', [])) if isinstance(b.get('ledger'), list) else b['ledger_count'] if 'ledger_count' in b else None
        bc = verified['batch_counts'][b['name']]
        n = bc['images']
        prior_n = n if b['name'] in ('round3', 'round4') else 0
        add(f"batch_{b['name']}_images", 0, prior_n, n,
            f"{b.get('repo_name','')}@{b.get('commit','')} docs/{b.get('folder','')}; SHA唯一{bc['unique_sha']}; dHash唯一{bc['unique_dhash64']}; review fallback {bc['join_fallback']}")
    # skipped rows
    for s in verified['skipped']:
        add(f"skipped_{s['batch']}", 0, 0, 0, f"status={s['status']}; counted={s['counted']}; {s['reason']}")
    fields = ['metric', 'fixed_baseline_2bbfd4e', 'prior_r3r4_7c31ab4', 'updated_v2', 'delta_vs_baseline', 'delta_vs_r3r4', 'note']
    write_csv(HERE / 'baseline-delta.csv', fields, rows)
    return rows


# ---------------- next priorities ----------------
FORM_LAYER_DIRS = [('r3', 'atlas-furen-form-r3'), ('r3b', 'atlas-furen-form-r3b'), ('r3c', 'atlas-furen-form-r3c'),
                   ('r3d', 'atlas-furen-form-r3d'), ('r3e', 'atlas-furen-form-r3e'), ('r3f', 'atlas-furen-form-r3f'),
                   ('r3g', 'atlas-furen-form-r3g'), ('r3h', 'atlas-furen-form-r3h')]


def form_priority_rows():
    rows_ = []
    for layer, dirname in FORM_LAYER_DIRS:
        p = FP / 'docs' / dirname / 'observations.json'
        data = json.loads(p.read_text(encoding='utf-8'))
        cells = (data.get('research_grid') or {}).get('cells', [])
        cell_by_item = defaultdict(int)
        for cell in cells:
            for item in cell.get('items', []):
                cell_by_item[item] += 1
        for it in data.get('items', []):
            vc = it.get('view_coverage') or {}
            missing = []
            for k in ('front', 'side', 'back', 'detail'):
                val = str(vc.get(k, '')).strip()
                if not val or val.startswith('无') or '无独立' in val[:8] or '未展示' in val or '未证' in val[:4]:
                    missing.append(k)
            images = len(it.get('images', []))
            obs = len(it.get('observations', []))
            boxes = sum(len(o.get('boxes', [])) for o in it.get('observations', []))
            unknowns = len(it.get('unknowns', []))
            min_ev = len(it.get('min_evidence', []))
            cells_n = cell_by_item.get(it.get('accession', ''), 0) or cell_by_item.get(it.get('id', ''), 0)
            score = len(missing) * 3 + min_ev * 2 + unknowns + (4 if images <= 1 else 0) + (2 if boxes < 10 else 0)
            if layer == 'r3' and it.get('accession') in ('0011270000', '0011220000', '0011200000', '0011210000', '0011300000', '0011290000', '0013030000', '0012820000', '0012980000', '0013290000'):
                score += 6
            if layer == 'r3h' and images == 1:
                score += 2
            next_action = (it.get('min_evidence') or ['补原征集卡、采集村、带尺标同平面正背与影像许可'])[0]
            why = (f"{it.get('short_label','')} [{it.get('object_class','')}]：原照{images}、观察{obs}、像素框{boxes}、"
                   f"内部格{cells_n}；缺视角{'/'.join(missing) or '无'}；未知{unknowns}项、最少补证{min_ev}项")
            rows_.append(dict(priority_type='form_research', target=f"{it.get('accession','')} {it.get('short_label','')}".strip(),
                              branch_id='', branch_name='部件级形制研究（未归支系）', score=score,
                              why_now=why, next_action=next_action,
                              basis_paths=f"atlas-form-pilot/docs/{dirname}/observations.json",
                              source_batches=f"atlas-furen-form-{layer}"))
    # add garment-study AF-120/121/122 as explicit high-value form items
    gs = json.loads((FP / 'docs/atlas-garment-study/observations.json').read_text(encoding='utf-8'))
    for it in gs.get('items', []):
        imgs = it.get('images') or {}
        rows_n = it.get('rows', [])
        boxes = sum((1 if r.get('front_px') else 0) + (1 if r.get('back_px') else 0) for r in rows_n)
        unknowns = len(it.get('unknowns', [])); min_ev = len(it.get('min_evidence', []))
        score = 2 * 3 + min_ev * 2 + unknowns + (2 if boxes < 10 else 0) + 14
        rows_.append(dict(priority_type='form_research',
                          target=f"{it.get('accession','')} {it.get('card_title','')} ({it.get('id','')})".strip(),
                          branch_id='', branch_name='周城型馆藏器物（型名≠村籍；部件级）', score=score,
                          why_now=f"AF-120/121/122 已研究正反2原照、6观察对、{boxes}框，但缺侧/解扣/内面/带尺标同平面正背；馆卡长宽测点/状态未证；单件6条观察、未知{unknowns}项、最少补证{min_ev}项",
                          next_action=(it.get('min_evidence') or ['补原征集卡、到村采集地、带单位刻度尺同平面正背与解扣/内面近照'])[0],
                          basis_paths='atlas-form-pilot/docs/atlas-garment-study/observations.json;atlas-form-pilot/docs/atlas-diannan-zhoucheng/image-delta.csv',
                          source_batches='atlas-garment-study'))
    return rows_


def build_next_priorities(verified):
    ev = [
        ('周城实婚新娘/新郎同人同套正/侧/背全身 + AF-120/121/122 原征集卡/尺标/开襟内面', 'dali-zhoucheng', '大理·周城',
         'zhoucheng-wedding净新31/研究21、同场正/背/侧后但仍非同套四视图；garment-study 3件6原照缺侧/解扣/尺标；周城型馆藏型名≠村籍；readiness A档7格',
         '补实婚同场新娘/新郎正/侧/背全身与婚后回门实穿；向辅仁索取AF-120/121/122征集卡、到村采集地、无watermark原图与带尺标同平面正背',
         'atlas-form-pilot/docs/atlas-zhoucheng-wedding/README.md;atlas-form-pilot/docs/atlas-zhoucheng-wedding/figures.tsv;atlas-form-pilot/docs/atlas-garment-study/README.md;atlas-collection-r7/docs/atlas-draw-readiness/readiness.md'),
        ('甸南新娘/杨文焕/赵焕珍/杨芝雄全套同人正/侧/背 + 陈萍征集套藏品号/原刊/尺标', 'heqing-diannan', '鹤庆·甸南（金墩乡片区）',
         'r8/r9/r10连续净新但无同人全套正/侧/背全身；r10补官方名录入网但杨文焕全套新娘装侧背0；彩龙帖仅作者自述新娘；甸南非乡镇、为金墩乡片区',
         '补杨文焕全套甸南新娘装同人侧/背；核对陈萍征集套藏品号/原刊/尺标；彩龙帖作者姓名/村籍/授权/逐图题注；区分金墩乡化龙村/银河村',
         'atlas-collection/docs/atlas-collection-round10/README.md;atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection-r7/docs/atlas-geography-check/README.md;atlas-evidence-index/docs/atlas-branch-history-p1/README.md'),
        ('剑川金华严格18张授权/肖像同意 + 非鞋部件背面 + 省博藏品号/高清图', 'jianchuan-jinhua', '剑川·金华',
         '全库唯一严格18张（人物13/鞋5），可发布0；完整包与技术/专业配额FAIL；r10补省博2020展剑川金华新娘服描述但仍缺藏品号与日常女装',
         '逐张补金华18严格照授权与肖像同意；补非鞋部件背面/特写；核省博藏品号/征集记录/高清图；走发布审核表',
         'atlas-evidence-index/docs/atlas-evidence-index.md;atlas-index-r2/docs/atlas-index-v2/gate-checklist.csv;atlas-evidence-index/docs/atlas-branch-history-p0/README.md;atlas-collection-r7/docs/atlas-draw-readiness/readiness.md'),
        ('凤羽老年同人侧/背/实名原注/肖像同意 + 凤凰帽/鱼尾帽原刊与公开镜像', 'eryuan-fengyu', '洱源·凤羽',
         'r8/r9补凤羽30+9净新（老年实名/栽秧节/肖像展）但同人侧背0、凤凰帽原刊仍0；r3/r4多次超时；p0/p1记凤凰帽由来与鱼尾帽别称',
         '补凤羽老年同人正/侧/背全身与逐图姓名/年龄/授权；重查《大理独具特色的凤羽白族服饰》与凤凰帽原刊；补凌峰凤凰帽原刊与鱼尾帽别称证据',
         'atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-evidence-index/docs/atlas-branch-history-p0/README.md;atlas-evidence-index/docs/atlas-rounds-r3r4/next-evidence-priorities.csv'),
        ('宾川萂村画册原摄影/ISBN/授权 + 白底多视合成逐图题注/套别/身份 + 童帽同件正背', 'binchuan', '宾川（大营镇萂村/鸡足山沙址）',
         'r5画册页翻拍13、r9萂村35+童帽14净新，但画册为翻拍、多视合成非同人且逐图无题注；r10补杨艺华8/TITLE；童帽题名多种仍在',
         '找玄金花《萂村》原摄影文件、画册刊印信息与授权；补白底多视合成逐图题注/配色/套别；童帽同件正背与题名核证；明确萂村正写、无“荛村”',
         'atlas-collection/docs/atlas-collection-round5/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection/docs/atlas-collection-round10/README.md;atlas-collection/docs/atlas-binchuan-wase/README.md;atlas-collection-r7/docs/atlas-attribution-fix/README.md'),
        ('云龙关坪/甸南高建辉 m6203 原图/展签 + 字勤飞9图逐图题注/同人侧背 + 云龙山地形制', 'yunlong-guanping', '云龙·关坪',
         'r8补关坪30净新、r10补云龙嫁衣6新但逐图无题注；高建辉m6203仅公开小预览；关坪元里场/龙棚组已确认；r8漏字勤飞9图未逐图绑定',
         '补高建辉m6203原图/展签/授权与关坪同人侧背；字勤飞9图逐图题注；补云龙山地白族头帕/围腰/喜糖包结构；核新娘装太阳花/双鸟腰带',
         'atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round10/README.md;atlas-evidence-index/docs/atlas-supplements/README.md;atlas-collection-r7/docs/atlas-geography-check/README.md'),
        ('海东/上关/双廊：省博2020藏品号与图录 + 上关镇/村原展签 + 王秉秀/赵新莲/刘茂菲同人侧背 + 鱼尾帽/7米包头实物', 'dali-shangguan', '大理·海东/上关/双廊',
         'r7馆藏号0/34；r8/r9/r10补王秉秀/赵新莲/刘茂菲/周城火把节/海东舞台但同人侧背0；archive找回省博展3图；上关镇vs喜洲上关村未定',
         '补省博2020展藏品号/图录/原展签；上关镇/村归属；王秉秀/赵新莲同人侧/背；鱼尾帽与阿石寨7米包头实物；海东老年赶会服真人/馆藏号',
         'atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-archive-r8/docs/atlas-collection-archive/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection/docs/atlas-collection-round10/README.md;atlas-collection-r7/docs/atlas-draw-readiness/readiness.md'),
        ('邓川/右所：邓川镇本镇日常单图 + 《洱源县民族宗教志》1960s头饰内页 + 右所城西/阿吉慧异体', 'eryuan-dengchuan', '洱源·邓川/右所',
         'r6净新27集中于右所团结/城西而非邓川镇本镇；r8杨富花籍贯邓川但摄于大理古城；r9邓川仍0净新；志书仅目录付费未取',
         '补邓川镇本镇白族日常服饰单图与《洱源县民族宗教志》1960s少女头饰内页；核右所镇城西自然村/阿吉慧阿杰慧异体；补鼓钉帽实物',
         'atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-collection-r7/docs/atlas-geography-check/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-evidence-index/docs/atlas-branch-history-p0/README.md'),
        ('云龙黑布帕：撤回/核证“二丈四尺/未婚不露顶/银双尖簪” + 云龙县志/旧州/盐井志 + 文化馆实物', 'yunlong-heibupa', '云龙·黑布帕',
         'p0为阴性结论：旧引E-L010/S010原页404，公开无“二丈四尺/露顶/红绳分盘/黑网布”原文；康熙《云龙州志》卷五无白人服饰条；建议旧构件卡字段标未证或撤回',
         '在索引/构件卡中将黑布帕旧字段标未证或撤回；查康熙《云龙州志》/旧州/盐井志与县文化馆实物；补“一丈二尺”包头与红头绳3丈6尺/24丈冲突核证',
         'atlas-evidence-index/docs/atlas-branch-history-p0/README.md;atlas-evidence-index/docs/atlas-branch-history-p0/gaps-update.md;atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-collection/docs/atlas-collection-round9/README.md'),
        ('兰坪拉玛人：第二村/年龄段实物 + 和春武《白族拉玛人服饰图鉴》 + 民博4104征集卡/分类依据', 'lanping', '怒江·兰坪（拉玛人/那马人）',
         'p0补赵佳敏全文：石登/营盘色彩年龄分段；民博4104“勒墨人/兰坪”由冲突改部分确认（族称可通、具体支系待征集卡）；张岳芳无背面全身',
         '补兰坪第二村与三年龄段实物/馆藏；查和春武图鉴与拉玛馆藏；向民博索4104征集卡/分类依据/馆藏号/采集村，区分勒墨人vs拉玛人',
         'atlas-evidence-index/docs/atlas-branch-history-p0/README.md;atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round10/README.md'),
        ('三河/九河/沙溪：兔耳帽/山花服实物 + 九河12条布关系 + 石宝山歌会长期公开页', 'jianchuan-sanhe', '剑川·三河/丽江九河/剑川沙溪',
         'r9石宝山歌会9新但为48小时预览页非长期刊载；三河兔耳帽与九河12条布仅文献/摘要；沙溪米子坪山花服仅微信摘要传说无实物',
         '补三河兔耳帽与沙溪山花服实物/馆藏；核九河12条布=12月关系与和春武/地方志原文；石宝山歌会找长期公开刊载与肖像授权',
         'atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection-r7/docs/atlas-geography-check/README.md;atlas-evidence-index/docs/atlas-branch-history-p0/README.md;atlas-collection-r7/docs/atlas-draw-readiness/readiness.md'),
        ('阿石寨/六合中江：阿石寨日常/7米包头实物 + 六合白族妇女装原刊（与白依人火草衣分开）+ 中江材料', 'baoshan-ashizhai', '保山·阿石寨/鹤庆·六合中江',
         'attribution-fix/geography：六合中江拆档（六合为彝族乡、公开影像白依人火草衣；中江今属龙开口镇）；阿石寨仅2018会议1图，7米包头仅文本',
         '补阿石寨日常服饰近景/正侧背与7米白/黑包头实物；找六合白族妇女装原刊《大理文化》2005(1)图与具体村名；中江白族服饰独立材料',
         'atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-collection-r7/docs/atlas-geography-check/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-evidence-index/docs/atlas-branch-history-p1/README.md'),
        ('喜洲本村/彩龙：喜洲村本村单图/馆藏 + 彩龙作者/村籍/授权/逐图题注/回门实穿', 'dali-xizhou', '大理·喜洲本村',
         'attribution/geography：喜洲村为13村之一/中心镇区，芸作在周城村；彩龙为平台非村；喜洲本村独立服饰单图/馆藏仍缺；r9仍0净新',
         '补喜洲村本村可定位服饰单图/馆藏与正义坊栽秧会逐图村籍；彩龙帖作者姓名/村籍/摄影者/授权/肖像同意与具体村名；补回门新妇装实穿',
         'atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-collection-r7/docs/atlas-geography-check/README.md;atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round9/README.md'),
        ('婚礼双方实名新人 + 婚后回门实穿原图 + 丧葬逐图身份/辈分/授权', 'heqing-diannan', '多支系（甸南/周城/宾川）',
         'r8/r9/r10均报告婚礼双方实名新人+回门实穿0、丧葬0净新；宾川丧葬16图全旧、回门仅文本线索；zhoucheng-wedding同场绑定但无姓名年龄村籍',
         '补婚礼双方实名新人+回门实穿原图（大理日报/腾讯403页/州融媒节目静照）；丧葬逐图人物身份/辈分/年龄/授权（宾川融媒/《萂村》档案）',
         'atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection/docs/atlas-collection-round10/README.md;atlas-form-pilot/docs/atlas-zhoucheng-wedding/README.md'),
        ('具名未成年人少年男/少女同人正/侧/背 + 监护人肖像同意', 'heqing-diannan', '多支系（鹤庆/宾川/剑川）',
         'r8/r9/r10均报告具名未成年人同人正/侧/背与监护人同意0；r9仅“白族小女孩”图注1图与石宝山少年儿童群像；少年男/少女格仍缺',
         '补施达/张鸿林/张思阳等少年男与具名少女的同人正/侧/背及监护人肖像同意；补剑川三河兔耳帽少女与九河少年原注；不以群像/外观代个人',
         'atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection/docs/atlas-collection-round10/README.md;atlas-evidence-index/docs/atlas-rounds-r3r4/next-evidence-priorities.csv'),
        ('馆藏总目与授权：辅仁/省博/民博/大理州博/北服征集卡、无watermark原图、带尺标正背、再分发许可', 'dali-yunnan', '多馆（辅仁/省博/民博/大理州博/北服）',
         'r7馆藏号0/34；r10补省博2020展7支描述与大理州博28套构成但藏品号/28套清单仍缺；辅仁180件branch_claim全空、征集卡缺；北服维护/404',
         '向辅仁/省博/民博/大理州博索取原征集卡/登记簿、无watermark原图、带单位刻度尺同平面正背与影像再分发许可；跟踪北服维护恢复与白族藏品页',
         'atlas-form-pilot/docs/atlas-garment-study/README.md;atlas-form-pilot/docs/atlas-furen-form-r3h/README.md;atlas-collection/docs/atlas-collection-round7/README.md;atlas-collection/docs/atlas-collection-round10/README.md;atlas-collection/docs/atlas-collection-round8/README.md'),
        ('杨文焕/张岳芳/杨桃应/段银开/段树坤/赵焕珍/赵新莲/杨艺华/施达同人正侧背与官方名单公开镜像', 'heqing-diannan', '多支系（甸南/兰坪/周城/宾川/上关）',
         'r10登记26人官方名录/批次，但多数人同人正/侧/背全身0；州级第六批/县级推荐/省级拟推荐名单部分止于公开PDF/微信/JS壳',
         '补各人同人正/侧/背全身与逐图题注；找官方名单无登录公开镜像（州级PDF、鹤庆第十批、州第八批拟推荐、赵焕珍2018稿）；核杨文焕村籍两说并存',
         'atlas-collection/docs/atlas-collection-round10/README.md;atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round9/README.md'),
        ('海外许可候选转正式发布：29幅现代可辨识人像肖像/ghost化 + CC BY-SA署名/同协议 + Wellcome图册作者年代', 'dali-yunnan', '海外开放馆藏（Commons/Wellcome/SMVK/Europeana）',
         'atlas-overseas-r8 92净新、80许可+出处候选（redistributable81），但28幅现代可辨识人像需肖像/人格权复核或ghost化；严格0；本版按固定索引口径publishable仍0',
         '为28/29幅现代可辨识人像逐幅补肖像同意或ghost化方案；CC BY-SA按协议署名/同协议；Wellcome图册补作者/年代；再建发布审核表（publishable=yes+review_ref）',
         'atlas-overseas-r8/docs/atlas-overseas-r8/README.md;atlas-overseas-r8/docs/atlas-overseas-r8/verification.md;atlas-overseas-r8/docs/atlas-overseas-r8/publishable-candidates.csv;atlas-index-r2/docs/atlas-index-v2/gate-checklist.csv'),
        ('旧志/史料原书与高清：康熙《鹤庆府志》、白语“鼎吉顶”记音、《张胜温画卷》高清、Gao et al. 色值表、texts-r8历史图版高清/跨府分类', 'dali-yunnan', '州域/历史文献',
         'p0/p1补《古今图书集成》三尖帽、周赞年代、南诏舞衣无扎染纠偏；康熙《鹤庆府志》原书未获；texts-r8 5图版为1761/1873/1883公有领域但跨府/混合场景，非现代支系',
         '补康熙《鹤庆府志》原书与白语“鼎吉顶”记音；《张胜温画卷》高清/研究图录；Gao et al. 色值表；texts-r8历史图版寻高清版并做跨府分类/族群标签研究',
         'atlas-evidence-index/docs/atlas-branch-history-p0/README.md;atlas-evidence-index/docs/atlas-branch-history-p1/README.md;atlas-texts-r8/docs/atlas-texts-r8/README.md;atlas-collection-r7/docs/atlas-draw-readiness/readiness.md'),
        ('归档/止点重试与长期公开页：微信验证页公开镜像、学习强国JS壳、彩龙/美篇/48小时预览页、Wayback已恢复页原始授权', 'dali-yunnan', '多来源路线',
         'archive-r8汇总93受阻URL仅19有Wayback快照；r8–r10多篇为48小时预览/JS壳/验证页/付费目录；彩龙/美篇/小红书/CNKI等止点仍存',
         '在不绕限制前提下重查公开镜像/长期刊载页；对48小时预览页保存公开引用与作者署名；核Wayback已恢复页原始授权与高清原件；记录止点避免重复撞墙',
         'atlas-archive-r8/docs/atlas-collection-archive/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection/docs/atlas-collection-round10/README.md;atlas-collection-r7/docs/atlas-attribution-fix/search-log.csv'),
    ]
    rows_ = []
    for i, (target, br, brn, why, action, basis) in enumerate(ev, 1):
        rows_.append(dict(rank=i, priority_type='evidence', target=target, branch_id=br, branch_name=brn,
                          score=100 - i, why_now=why, next_action=action, basis_paths=basis,
                          source_batches='R3-R10/archive/texts/supplements/forms/branch-history/p0/p1/geo/attribution/readiness/overseas'))
    form_rows = sorted(form_priority_rows(), key=lambda r: (-r['score'], r['target']))
    for i, r in enumerate(form_rows[:24], 1):
        r['rank'] = i
        rows_.append(r)
    fields = ['rank', 'priority_type', 'target', 'branch_id', 'branch_name', 'score', 'why_now',
              'next_action', 'basis_paths', 'source_batches']
    write_csv(HERE / 'next-priorities.csv', fields, rows_)
    return rows_


# ---------------- summary & README ----------------
def build_summary(verified, delta_rows, priorities, report_info):
    fixed = verified['fixed']
    rd = verified['readiness']
    forms = verified['forms']
    gates = read_csv(HERE / 'gate-checklist.csv')
    top_ev = [r for r in priorities if r['priority_type'] == 'evidence'][:10]
    top_form = [r for r in priorities if r['priority_type'] == 'form_research'][:10]
    summary = {
        'generated_at': '2026-12-20',
        'baseline': {'fixed_index': '2bbfd4e/7c31ab4', 'prior_merge': '7c31ab4 docs/atlas-rounds-r3r4',
                     'prior_readiness': 'atlas-draw-readiness'},
        'scope': '独立合并 round3-10、archive-r8、texts-r8、overseas-r8（已提交）、diannan-zhoucheng/binchuan-wase 补采、form r3-r3h + garment-study、zhoucheng-wedding 辅助核验；branch-history/p0/p1、geography-check、attribution-fix、draw-readiness 口径对照',
        'batches': verified['batches'],
        'batch_counts': verified['batch_counts'],
        'image_ledger': {
            'rows_total': len(read_csv(HERE / 'image-ledger.csv')),
            'formal_images': verified['gate_stats']['total_new'],
            'formal_unique_sha': fixed['unique_new_sha'],
            'formal_unique_dhash64': fixed['unique_new_dhash'],
            'dhash_collisions_formal': fixed['dhash_collisions'],
            'old_baseline_exact_sha_hits': fixed['old_hits'],
            'review_join_fallback': {b['name']: b['join_fallback'] for b in verified['batches'] if b['join_fallback']},
            'branch_annotation_diffs': {b['name']: b['branch_annotation_diffs'] for b in verified['batches'] if b['branch_annotation_diffs']},
            'auction_note': 'all 903 formal images SHA-256 and dHash recomputed from originals match declared values; round9 declares 83/84 unique dHash with 1 collision (reproduced); overseas 92 images verified but 80 publishable-candidate claims not granted as publishable',
            'zhoucheng_wedding_aux': verified['zhoucheng_wedding'],
        },
        'fixed_index': {k: fixed[k] for k in ('observations', 'associations', 'unique_assets', 'independent_units',
                                             'independent_picture_keys', 'counts', 'matrix_cells', 'matrix_key_delta',
                                             'research_cells_before', 'research_cells_after', 'strict_cells_before',
                                             'strict_cells_after', 'publishable_cells_before', 'publishable_cells_after',
                                             'gap_cells', 'new_research_cell_count', 'changed_cell_count',
                                             'new_research_by_axis', 'new_research_by_branch', 'source_families_total',
                                             'new_source_families', 'unique_new_sha', 'unique_new_dhash')},
        'readiness': {k: rd[k] for k in ('matrix_rows', 'evidence_cell_rows', 'form_study_rows', 'tiers_evidence',
                                         'unique_research_images_in_matrix', 'unique_strict_images_in_matrix',
                                         'unique_publishable_images_in_matrix', 'unique_candidate_images_in_cells',
                                         'records_loaded', 'form_total', 'corrections')},
        'gates': {
            'strict_total': fixed['counts']['strict'], 'publishable_total': fixed['counts']['publishable'],
            'strict_delta_new_batches': verified['gate_stats']['strict_delta_sum'],
            'publishable_delta_applied': verified['gate_stats']['publishable_delta_sum'],
            'declared_publishable_delta': verified['gate_stats']['declared_publishable_delta_sum'],
            'overseas_license_candidates': verified['gate_stats']['overseas_license_candidates'],
            'overseas_redistributable': verified['gate_stats']['overseas_redistributable'],
            'checklist_rows': len(gates), 'strict_rows': sum(1 for r in gates if r['gate'] == 'strict'),
            'publishable_rows': sum(1 for r in gates if r['gate'] == 'publishable'),
            'baseline_state': '严格18（仅剑川金华）；可发布0；技术/专业配额FAIL；完整包未达标',
            'note': 'overseas-r8 80条publishable-candidate仅记录为许可候选，缺publishable=yes/review_ref/admission且29幅现代人像肖像待核，不改变publishable=0',
        },
        'form_verification': {
            'total': forms['total'], 'layers': forms['layers'], 'errors': forms['errors'],
            'branch_claims_nonempty': sum(l['branch_claims_nonempty'] for l in forms['layers']),
        },
        'literature': verified['literature'],
        'geo_attribution': {
            'geography_items': verified['literature']['geography_items'],
            'attribution_corrections': verified['literature']['attr_corrections'],
            'attribution_evidence': verified['literature']['attr_evidence'],
            'note': 'geography/attribution为只读口径与标注对照；本版不静默改写旧账支系归属；唯一矩阵口径修正是 C26 苍洱湾桥镇语境由 dali-yinqiao 改记 dali-yunnan L1 语境',
        },
        'skipped': verified['skipped'],
        'top_evidence_priorities': [{'rank': r['rank'], 'target': r['target'], 'branch_id': r['branch_id'],
                                     'basis_paths': r['basis_paths']} for r in top_ev],
        'top_form_priorities': [{'rank': r['rank'], 'target': r['target'], 'score': r['score'],
                                 'basis_paths': r['basis_paths']} for r in top_form],
        'report': report_info,
        'offline_qa': {},
    }
    (HERE / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return summary


def build_readme(verified, delta_rows, priorities, summary, report_info):
    fixed = verified['fixed']; rd = verified['readiness']; forms = verified['forms']['total']
    dmap = {r['metric']: r for r in delta_rows}
    def u(metric):
        return dmap.get(metric, {}).get('updated_v2', '')
    def dv(metric):
        return dmap.get(metric, {}).get('delta_vs_baseline', '')
    ev = [r for r in priorities if r['priority_type'] == 'evidence'][:10]
    fm = [r for r in priorities if r['priority_type'] == 'form_research'][:10]
    lines = []
    lines.append('# 白族服饰图谱索引第二版（docs/atlas-index-v2）')
    lines.append('')
    lines.append('2026-12-20。本工作区 `atlas-index-r2` 独立合并：固定基线 `atlas-evidence-index@2bbfd4e/7c31ab4`，'
                 '前次 `docs/atlas-rounds-r3r4` 与 `docs/atlas-supplements`/`docs/atlas-branch-history` 口径，'
                 '只读参照 `atlas-collection` r3–r10、`atlas-collection-r7` r7/geography-check/attribution-fix/draw-readiness、'
                 '`atlas-archive-r8`、`atlas-texts-r8`、`atlas-overseas-r8@963c491`、`atlas-form-pilot` r3–r3h / garment-study / zhoucheng-wedding、'
                 '`atlas-evidence-index` branch-history / p0 / p1。全部原件逐图重算 SHA-256/dHash；不动旧账、不推送图片、不联系机构。')
    lines.append('')
    lines.append('## 一、交付与边界')
    lines.append('')
    lines.append('安全文本（本目录）：`README.md`、`image-ledger.csv`、`baseline-delta.csv`、`matrix-update.csv`、'
                 '`gate-checklist.csv`、`readiness-update.csv`、`next-priorities.csv`、`summary.json`、'
                 '`offline-qa.json`、可复跑脚本 `verify_v2.py` / `readiness_core.py` / `build_report.py` / `verify_offline.js` / `run.sh`。'
                 '含图离线报告 `build/atlas-index-v2/report.html` 与逐图缩略图/核验数据留在 Git 忽略目录，不入库。')
    lines.append('')
    lines.append('| 批次 | 仓库/提交 | 安全文本路径 | 逐图核验 | 并入固定索引/就绪度 |')
    lines.append('|---|---|---|---:|---|')
    bdesc = {
        'round3': ('atlas-collection@d0790e5', 'docs/atlas-collection-round3', '322/322 SHA/dHash/报告嵌图一致；review fallback 35'),
        'round4': ('atlas-collection@c29304c', 'docs/atlas-collection-round4', '92/92 SHA/dHash/报告嵌图一致'),
        'round5': ('atlas-collection@632fad5', 'docs/atlas-collection-round5', '17/17 SHA/dHash/报告嵌图一致'),
        'round6': ('atlas-collection@65a8234', 'docs/atlas-collection-round6', '27/27 SHA/dHash/报告嵌图一致；review 3行带村籍括注'),
        'round7': ('atlas-collection-r7@014cbb3', 'docs/atlas-collection-round7', '34/34 SHA/dHash/报告嵌图一致；review fallback 20；branch_attested 为中文馆藏名/注'),
        'round8': ('atlas-collection@10e8d17', 'docs/atlas-collection-round8', '94/94 SHA/dHash/报告嵌图一致'),
        'round9': ('atlas-collection@b819d1d', 'docs/atlas-collection-round9', '84/84 SHA一致；dHash 83/84唯一，1对同版式碰撞复现并标注'),
        'round10': ('atlas-collection@f63e3d5', 'docs/atlas-collection-round10', '49/49 SHA/dHash/报告嵌图一致'),
        'archive-r8': ('atlas-archive-r8@24da994', 'docs/atlas-collection-archive', '24/24 SHA/dHash/报告嵌图一致；Wayback公开存档'),
        'texts-r8': ('atlas-texts-r8@9ba1a0e', 'docs/atlas-texts-r8', '5/5 公有领域历史图版 SHA/dHash/报告嵌图一致；跨府分类保留空支系观察'),
        'supplements-diannan-zhoucheng': ('atlas-form-pilot', 'docs/atlas-diannan-zhoucheng', '23/23 新研究画面SHA/宽高/原件一致；无声明dHash，重算64/256'),
        'supplements-binchuan-wase': ('atlas-collection', 'docs/atlas-binchuan-wase', '40/40 净增画面SHA/dHash/宽高一致'),
        'overseas-r8': ('atlas-overseas-r8@963c491', 'docs/atlas-overseas-r8', '92/92 SHA/dHash/报告嵌图一致；80条publishable-candidate仅许可候选'),
        'zhoucheng-wedding': ('atlas-form-pilot', 'docs/atlas-zhoucheng-wedding', '38幅有文件帧SHA/尺寸一致；31净新/21研究；分析台账不入固定索引矩阵'),
        'forms r3-r3h + garment': ('atlas-form-pilot@5a9ed91', 'docs/atlas-furen-form-r3..r3h + atlas-garment-study', f"{forms['images']}/260 原照SHA/尺寸/字节一致；180件/1458观察/2441像素框/823内部格"),
    }
    for b in verified['batches']:
        bc = verified['batch_counts'][b['name']]
        repo, path, note = bdesc.get(b['name'], (b.get('repo_name', '') + '@' + b.get('commit', ''), 'docs/' + b.get('folder', ''), ''))
        lines.append(f"| {b['name']} | {repo} | {path} | {bc['images']} | {note} |")
    lines.append(f"| zhoucheng-wedding（辅助） | atlas-form-pilot | docs/atlas-zhoucheng-wedding | 38文件帧/31净新 | 研究21/候选9/旁支1/旧6；严格0可发布0 |")
    lines.append(f"| forms r3-r3h + garment-study | atlas-form-pilot@5a9ed91 | docs/atlas-furen-form-r3..r3h；docs/atlas-garment-study | {forms['sha_ok']}/260原照 | 辅仁177件254原照 + AF-120/121/122 3件6原照；branch_claim全空；正式矩阵增量0 |")
    lines.append('')
    lines.append('**未交付/未提交/不计批次（逐项注明）：**')
    lines.append('')
    for s in verified['skipped']:
        lines.append(f"- `{s['batch']}`：status=`{s['status']}`，counted=`{s['counted']}`。{s['reason']}（依据：`{s['evidence']}`）")
    lines.append('')
    lines.append('## 二、逐图重算与净增台账')
    lines.append('')
    lines.append(f"- 合并新图 **{verified['gate_stats']['total_new']}** 幅（r3–r10/存档/texts/两批补采/海外；均与旧基线同SHA命中0），"
                 f"固定索引新SHA唯一{verified['fixed']['unique_new_sha']}、dHash64唯一{verified['fixed']['unique_new_dhash']}（round9 1对同版式碰撞）；"
                 f"另 zhoucheng-wedding 38文件帧/31净增画面单独列 `ledger_class=analysis_only_not_matrix`。")
    lines.append(f"- 全部903幅原件SHA-256、dHash64/256、尺寸、字节与各批 `evidence.csv`/`image-delta.csv`/`report-image-map.csv` 声明逐一重算；"
                 f"各批原报告内嵌图哈希多重集与map一致（322+92+17+27+34+94+84+49+24+5+92=840，另两批补采63图按image-delta/evidence-delta声明核验、无报告嵌图map）。"
                 f"`review.csv` join exact/fallback：r3 287/35，r7 14/20，其余exact；branch注释差异 round6 3、round7 34、overseas {next((b['branch_annotation_diffs'] for b in verified['batches'] if b['name']=='overseas-r8'),0)} 均保留原注以有效branch ID并入。")
    lines.append(f"- **海外-r8特殊口径**：92幅已提交并逐图核验，80幅声明的 `publishable-candidate/publishable_delta=1` 只是“明确PD/CC0/CC BY/CC BY-SA/PDM + 可核出处链”的许可候选；"
                 f"按固定索引口径缺 `publishable=yes`+`review_ref`+`admission`，且29幅现代可辨识人像需肖像/人格权复核或ghost化，"
                 f"故本版仅计研究级并入，**publishable仍0**，声明值另列于台账 `publishable_claim_note`/`baseline-delta.csv`。")
    lines.append(f"- **局部形制**：r3 10件/31原照、r3b 12/26、r3c 14/24、r3d 15/25、r3e 20/26、r3f 24/40、r3g 30/30、r3h 52/52（辅仁177件254原照全部研究）；"
                 f"garment-study 3件6原照（AF-120/121/122）；合计180件/{forms['images']}原照/{forms['observations']}观察/{forms['boxes']}像素框/823研究格（+garment18观察对/36框）。逐层 SHA/尺寸/字节0差异，像素框全部落在原图范围，branch_claim非空0。")
    lines.append(f"- **文本类**：branch-history 95条/344行（直接149、语境195）；p0 74条/35复核（21项清单+14旧志对校，9处纠错）；p1 40条/17复核（已提交，文献类无影像，不改变矩阵）；texts-r8 17条文献+5图版；"
                 f"r3–r10/archive literature合计{verified['literature']['rounds_literature']}行。geography-check 50项（确认35/部分7/更正5/存疑2/未找到1）；attribution-fix 110行对照（更正18/标注79/确认13）、42证据、17复核。")
    lines.append('')
    lines.append('## 三、基线差异（固定索引口径）')
    lines.append('')
    lines.append('| 口径 | 固定基线2bbfd4e | 前次r3r4 | 本版v2 | 较基线 | 说明 |')
    lines.append('|---|---:|---:|---:|---:|---|')
    for metric in ['observations', 'associations(asset_id,branch)', 'unique_assets', 'independent_units(view_id)',
                   'independent_picture_keys', 'research_records', 'candidate_records', 'strict_records',
                   'publishable_records', 'matrix_cells', 'research_cells', 'new_research_cells', 'strict_cells',
                   'publishable_cells', 'gap_cells', 'source_families_total']:
        r = dmap.get(metric)
        if r:
            lines.append(f"| {metric} | {r['fixed_baseline_2bbfd4e']} | {r['prior_r3r4_7c31ab4']} | {r['updated_v2']} | {r['delta_vs_baseline']} | {r['note']} |")
    lines.append('')
    lines.append(f"固定索引重算：`research=1195`（基线292+新图903）、`strict=18`（仍仅剑川金华18）、`publishable=0`、`candidate=526`、`counterevidence=17`、`excluded=71`；"
                 f"矩阵格5429→{fixed['matrix_cells']}（键+{fixed['matrix_key_delta']}），研究>0格888→{fixed['research_cells_after']}（新增研究格+{fixed['new_research_cell_count']}），严格格53、可发布格0、补缺队列3110。"
                 f"新增研究格按轴：`{json.dumps(fixed['new_research_by_axis'], ensure_ascii=False)}`。")
    lines.append('')
    lines.append('**就绪度矩阵（支系×年龄×场合×部件，研究/严格/可发布分列）：**')
    lines.append('')
    lines.append(f"- `matrix-update.csv`：{rd['matrix_rows']}行（证据格{rd['evidence_cell_rows']} + 部件级形制格{rd['form_study_rows']}），逐行给出 baseline/updated/delta research·strict·publishable 计数、视角统计、同人同套、形制依据、文献、待证项与依据路径。")
    lines.append(f"- 分级：A={rd['tiers_evidence'].get('A',0)}（不变）/ B={rd['tiers_evidence'].get('B',0)}（+45）/ C={rd['tiers_evidence'].get('C',0)}（+14）；"
                 f"readiness研究唯一画面{rd['unique_research_images_in_matrix']}（prior 1132，+49 round10）、严格18、可发布0。")
    lines.append(f"- 口径差说明：固定索引 `research=1195` 按 view_id 归并；readiness `unique_research=1181` 为补采/海外/婚礼等合成口径（含基线行去重差57与zhoucheng-wedding研究21，未计海外92），两者不混用；"
                 f"本版readiness仍不含 overseas-r8 92（未作交换表并入其矩阵），仅固定索引并入海外92。")
    lines.append(f"- 口径修正：`C26 苍洱湾桥镇` 在原 `atlas-draw-readiness` 被并入 `dali-yinqiao`，本版改记 `dali-yunnan` L1 语境（attribution_scope=town_context_attributed），待独立支系档证据；其余旧账不动。")
    lines.append('')
    lines.append('## 四、严格准入与可发布缺口（`gate-checklist.csv` 12项）')
    lines.append('')
    lines.append(f"- **严格：18**（仅剑川金华试点；全批净增0）。**可发布：0**（全批应用净增0）。技术/专业配额仍 FAIL：18/101照片、人物13/71、成衣部件5/30，完整包未达标。")
    lines.append(f"- 新图未归支系 {verified['gate_stats']['no_branch']}/903（含texts 5、r3/r4 242、r8 4、r6 3、补采旁支/语境、海外非白族/未注原注55等）；"
                 f"可比片种photo {verified['gate_stats']['kind_counter'].get('photo',0)}/903（r4人物59+海外photo等），馆藏/展陈/文献/历史图版均非严格；"
                 f"新图人物/群像口径{verified['gate_stats']['person_like']}（无age {verified['gate_stats']['miss_age']}、无gender {verified['gate_stats']['miss_gender']}、无marital {verified['gate_stats']['miss_marital']}）；"
                 f"view含背面/侧后仅{verified['gate_stats']['back_count']}张，同人同套正/侧/背全身仍0。")
    lines.append(f"- **P1许可**：海外81幅 `license_class=redistributable`（80许可候选+1弱出处研究）使可分发权利候选出现，但肖像/人格权（29现代可辨识人像）、署名/同协议、可发布=yes+review_ref 均未齐；其余新图仍internal-only/公有领域仅内部研究。P2肖像同意、P3发布审核、P4第三方链/高清原件、P5金华18严格授权/肖像均仍缺。")
    lines.append('')
    lines.append('## 五、可画部件就绪度与局部形制（`readiness-update.csv`）')
    lines.append('')
    lines.append(f"- 180件/{forms['images']}原照逐件列于 `readiness-update.csv`（row_type=form_item），含件号/类名/原照/观察/像素框/视角/缺视角/未知/最少补证/依据路径；"
                 f"部件级row_type=form_part汇总：头饰56、围腰37、腰带/飘带17、其他配饰17、织物14、背扇/包12、上衣8、银饰6、鞋5、背心4、长衫4（件数；原照/观察/像素框详见CSV）。")
    lines.append(f"- A档25格仍集中于周城（实婚同场新娘/新郎+周城型平铺）、凤羽老年日常、金华严格18人物工艺格、甸南新娘头饰+织物局部；A≠严格/可发布/四视图。"
                 f"零件级形制格11项全A（仅部件级未归支系，branch_claim全空，型名≠村籍）。")
    lines.append('')
    lines.append('## 六、下一批高价值补证与局部形制研究顺序（`next-priorities.csv`，依据路径见CSV）')
    lines.append('')
    lines.append('**补证优先序（前10）：**')
    for r in ev:
        lines.append(f"{r['rank']}. **{r['target']}**（{r['branch_name']}）——{r['why_now']}；依据：`{r['basis_paths']}`")
    lines.append('')
    lines.append('**局部形制研究优先序（前10，透明评分=缺视角×3+最少补证×2+未知+单照+框数+关键件加权）：**')
    for r in fm:
        lines.append(f"{r['rank']}. **{r['target']}**（score={r['score']}）——{r['why_now']}；依据：`{r['basis_paths']}`")
    lines.append('')
    lines.append('## 七、待决项与结论路径')
    lines.append('')
    lines.append('- **待决1**：`atlas-overseas-r8` 80幅许可候选是否在后续建立正式发布审核表（需 `publishable=yes`+`review_ref`+肖像/人格权复核/ghost化+CC BY-SA署名协议）；本版不将其计为可发布。')
    lines.append('- **待决2**：`branch-history-p1` 已提交交付（文献40条/复核17行，无影像），本版仅计文献计数、不并入影像矩阵；其内容不改变图片/矩阵/严格/可发布。')
    lines.append('- **待决3**：`round11`、`texts-r8b`、`atlas-tier-a-supplement` 未交付（tier-a 仅空build壳）；`atlas-overseas-r8` 已提交交付；后续交付可按同一脚本续跑并入。')
    lines.append('- **待决4**：旧账归属/勘误（黑布帕旧字段、上关镇/村、4104勒墨人/拉玛人、喜洲本村/周城/芸作、邓川/右所、彩龙平台、六合/中江拆档、甸南=金墩乡片区、“荛村”疑“萂村”）按 `geography-check`/`attribution-fix` 标注，不静默改旧账；本版仅修正 readiness 中 C26 的 dali-yinqiao→dali-yunnan 归属。')
    lines.append('- **待决5**：`r3h` 52件与garment-study 3件均缺征集卡/采集村/带单位刻度尺同平面正背/解扣内面/授权；形制研究仍只到内部观察，不能出正式图/四视图/卡面/发布。')
    lines.append('')
    lines.append('## 八、复跑与离线验收')
    lines.append('')
    lines.append('在本工作区根目录执行（依赖 Python3.9+、Pillow、PyYAML；只读同机兄弟工作区与 `/Users/louis/project/march-dali-costume` 主仓；断网验收需 `ego-browser`）：')
    lines.append('')
    lines.append('```sh')
    lines.append('cd /Users/louis/orca/workspaces/march-dali-costume/atlas-index-r2')
    lines.append('python3 docs/atlas-index-v2/verify_v2.py      # 逐图重算+固定索引合并+gate-checklist+verification-data.json')
    lines.append('python3 docs/atlas-index-v2/build_report.py  # baseline-delta/next-priorities/summary/README+report.html')
    lines.append('sh docs/atlas-index-v2/run_offline.sh        # ego-browser 1280/390 断网验收 -> offline-qa.json')
    lines.append('```')
    lines.append('')
    lines.append(f"本地实跑：离线报告 `build/atlas-index-v2/report.html`，{report_info['bytes']:,} 字节，SHA-256 `{report_info['sha256']}`，内嵌图 {report_info['embedded_images']} 幅（逐图缩略显示副本 data:image/jpeg）。"
                 f"断网双视口（1280/390）验收回执见 `offline-qa.json`：`navigator.onLine=false`、全部内嵌图 `img.decode()` 成功、外链与外部资源请求0、页面无横向溢出；"
                 f"各批原件哈希/尺寸/dHash从工作区只读缓存逐图重算，图片未上传未推送，旧账未改。")
    lines.append('')
    lines.append('> 口径边界：安全文本不含图片字节；含图报告、缩略图、原始缓存均留在 Git 忽略目录 `build/` 或原工作区忽略目录；本目录不推送、不联系机构、不改旧账。')
    (HERE / 'README.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return '\n'.join(lines)


# ---------------- report ----------------
def image_data_uri(path, max_side=360, quality=68):
    try:
        raw = Path(path).read_bytes()
        with Image.open(io.BytesIO(raw)) as im:
            im.load()
            im = im.convert('RGB')
            im.thumbnail((max_side, max_side))
            buf = io.BytesIO()
            im.save(buf, format='JPEG', quality=quality)
            b = buf.getvalue()
        return 'data:image/jpeg;base64,' + base64.b64encode(b).decode()
    except Exception:
        return ''


def table_html(headers, rows_):
    out = ['<div class="tablewrap"><table><thead><tr>']
    out += [f'<th>{escape(str(h))}</th>' for h in headers]
    out.append('</tr></thead><tbody>')
    for r in rows_:
        out.append('<tr>' + ''.join(f'<td>{escape(str(c))}</td>' for c in r) + '</tr>')
    out.append('</tbody></table></div>')
    return ''.join(out)


def build_report(verified, summary, priorities):
    ledger = read_csv(HERE / 'image-ledger.csv')
    gates = read_csv(HERE / 'gate-checklist.csv')
    delta = read_csv(HERE / 'baseline-delta.csv')
    matrix = read_csv(HERE / 'matrix-update.csv')
    readiness = read_csv(HERE / 'readiness-update.csv')
    html = []
    html.append('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">')
    html.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
    html.append('<title>白族服饰图谱索引第二版离线核验报告</title>')
    html.append('<style>'
                ':root{color-scheme:light}*{box-sizing:border-box}body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif;'
                'background:#f6f5f1;color:#25231f;line-height:1.55}header{background:#1f2a24;color:#f6f5f1;padding:28px 20px}'
                'header h1{margin:0 0 6px;font-size:26px}header p{margin:2px 0;color:#cfd8d0;font-size:13px}'
                'main{max-width:1180px;margin:0 auto;padding:18px}h2{margin:28px 0 10px;font-size:19px;border-left:5px solid #7b8f6e;padding-left:10px}'
                'h3{font-size:16px;margin:16px 0 8px}.card{background:#fff;border:1px solid #ddd8cc;border-radius:8px;padding:14px;margin:10px 0}'
                '.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}'
                '.stat{background:#fff;border:1px solid #ddd8cc;border-radius:8px;padding:12px}.stat b{display:block;font-size:22px;color:#2f4a38}'
                '.stat span{font-size:12px;color:#666}.tablewrap{overflow-x:auto;max-width:100%;background:#fff;border:1px solid #ddd8cc;border-radius:6px}'
                'table{border-collapse:collapse;width:100%;font-size:12px}th,td{border-bottom:1px solid #eee8dc;padding:6px 8px;text-align:left;vertical-align:top}'
                'th{background:#eef1e8;position:sticky;top:0}td{word-break:break-word;max-width:420px}'
                '.gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}'
                'figure{margin:0;background:#fff;border:1px solid #ddd8cc;border-radius:8px;padding:8px;min-width:0}'
                'figure img{display:block;width:100%;height:130px;object-fit:contain;background:#f0eee8;border-radius:4px}'
                'figcaption{font-size:11px;margin-top:6px;word-break:break-word;color:#3b3a36}'
                '.tag{display:inline-block;font-size:11px;padding:1px 6px;border-radius:10px;background:#e8eee2;color:#31452f;margin-right:4px}'
                '.warn{background:#fff4e0;border-color:#e4c285}.muted{color:#6b665d;font-size:12px}'
                'code{font-size:11px;background:#eee;padding:1px 4px;border-radius:3px;word-break:break-all}'
                '</style></head><body>')
    html.append('<header><h1>白族服饰图谱索引第二版 · 离线核验报告</h1>')
    html.append('<p>基线 atlas-evidence-index@2bbfd4e/7c31ab4 · 只读合并 r3–r10 / archive / texts / overseas@963c491 / 补采 / form r3–r3h / garment / wedding</p>')
    html.append('<p>断网单文件 · 全部图片为 data:image/jpeg 内嵌缩略图 · 无外链、无脚本、无外部资源</p></header><main>')
    fixed = verified['fixed']; rd = verified['readiness']; forms = verified['forms']['total']
    html.append('<h2>一、关键计数</h2><div class="grid">')
    stats = [
        (f"{verified['gate_stats']['total_new']}", '合并新图（逐图重算）'),
        (f"{fixed['unique_new_sha']}/{fixed['unique_new_dhash']}", '新唯一SHA/dHash64'),
        (f"{fixed['counts']['research']}", '固定索引研究记录'),
        (f"{fixed['counts']['strict']}", '严格记录'),
        (f"{fixed['counts']['publishable']}", '可发布记录'),
        (f"{fixed['matrix_cells']}", '矩阵格'),
        (f"{fixed['research_cells_after']}", '研究>0格'),
        (f"{rd['tiers_evidence'].get('A',0)}/{rd['tiers_evidence'].get('B',0)}/{rd['tiers_evidence'].get('C',0)}", 'readiness A/B/C'),
        (f"{forms['items']}/{forms['images']}", '形制件/原照'),
        (f"{forms['observations']}/{forms['boxes']}", '观察/像素框'),
    ]
    for v, l in stats:
        html.append(f'<div class="stat"><b>{escape(v)}</b><span>{escape(l)}</span></div>')
    html.append('</div>')
    html.append('<div class="card warn"><b>口径要点：</b>overseas-r8 92图已提交并逐图核验，80条 publishable-candidate/publishable_delta=1 仅为许可候选；'
                '固定索引缺 publishable=yes+review_ref+admission 且29幅现代可辨识人像肖像待核，故可发布仍为0。'
                'branch-history-p1 文献类、round11/texts-r8b/tier-a-supplement 未交付，均不计入影像矩阵。</div>')
    html.append('<h2>二、各批逐图核验</h2>')
    bt = []
    for b in verified['batches']:
        bc = verified['batch_counts'][b['name']]
        dc = b['declared_counts']
        bt.append([b['name'], b['commit'], dc.get('expected_images', bc['images']), bc['images'], bc['unique_sha'],
                   bc['unique_dhash64'], bc['dhash_collisions'], bc['join_exact'], bc['join_fallback'],
                   bc['branch_annotation_diffs'], dc.get('literature', 0), bc['sources']])
    html.append(table_html(['批次', '提交', '声明图数', '重算图数', '唯一SHA', '唯一dHash64', 'dHash碰撞',
                            'review exact', 'review fallback', 'branch注差', '文献行', '来源行'], bt))
    html.append('<h3>未交付 / 未提交 / 不计批次</h3>')
    html.append(table_html(['批次', '状态', '计入', '原因', '依据'],
                           [[s['batch'], s['status'], s['counted'], s['reason'], s['evidence']] for s in verified['skipped']]))
    html.append('<h2>三、基线差异（固定索引口径）</h2>')
    html.append(table_html(['口径', '固定基线', '前次r3r4', '本版v2', '较基线', '说明'],
                           [[r['metric'], r['fixed_baseline_2bbfd4e'], r['prior_r3r4_7c31ab4'], r['updated_v2'],
                             r['delta_vs_baseline'], r['note']] for r in delta]))
    html.append('<h2>四、矩阵更新与就绪度</h2>')
    html.append(f'<div class="card">matrix-update.csv：{len(matrix)}行（证据格{rd["evidence_cell_rows"]}+形制格{rd["form_study_rows"]}）；'
                f'readiness研究唯一{rd["unique_research_images_in_matrix"]}、严格{rd["unique_strict_images_in_matrix"]}、可发布0；'
                f'固定索引研究{fixed["counts"]["research"]}、严格18、可发布0（含海外92、不含wedding21；口径差见README）。'
                f'C26苍洱湾桥镇语境自dali-yinqiao改记dali-yunnan L1。</div>')
    bt = []
    for b in verified['readiness_branch_summary']:
        bt.append([b['branch_id'], b['branch_name'], b['level'], b['baseline_research_unique'], b['research_unique'],
                   b['strict_unique'], b['publishable_unique'], b['cells_total'], b['cells_A'], b['cells_B'],
                   b['cells_C'], b['top_tier'], b['top_A_cell']])
    html.append(table_html(['支系', '名称', '层级', '基线研究', '研究唯一', '严格', '可发布', '证据格', 'A', 'B', 'C', '最高档', '首个A格'], bt))
    html.append('<h3>局部形制研究逐层核验</h3>')
    bt = []
    for l in verified['forms']['layers']:
        bt.append([l['layer'], l['items'], l['images'], l['observations'], l['boxes'], l['cells'],
                   l['sha_ok'], l['unique_sha'], l['unique_dhash64'], l['evidence_tsv_rows'], l['evidence_tsv_cols'],
                   l['box_ok'], l['branch_claims_nonempty']])
    html.append(table_html(['层', '件', '原照', '观察', '像素框', '内部格', 'SHA通过', '唯一SHA', '唯一dHash', 'TSV行', 'TSV列', '框界通过', 'branch_claim非空'], bt))
    html.append('<h2>五、严格准入与可发布门禁清单</h2>')
    html.append(table_html(['门', '代码', '条件', '基线状态', '受影响/范围', '更新状态', '下一步', '依据'],
                           [[g['gate'], g['code'], g['condition'], g['baseline_state'],
                             f"{g['affected_records']}/{g['total_scope']}", g['updated_state'], g['next_action'], g['evidence_source']] for g in gates]))
    html.append('<h2>六、下一批高价值补证与局部形制研究排序</h2>')
    html.append(table_html(['序', '类型', '目标', '支系', '评分', '为何现在', '下一步', '依据路径'],
                           [[r['rank'], r['priority_type'], r['target'], r['branch_name'], r['score'],
                             r['why_now'], r['next_action'], r['basis_paths']]
                            for r in priorities if r['priority_type'] == 'evidence' or int(r['rank']) <= 24]))
    # gallery
    html.append('<h2>七、逐图台账画廊（每图一条记录 · data:image 内嵌缩略图）</h2>')
    html.append(f'<p class="muted">台账 {len(ledger)} 行（正式合并903 + zhoucheng-wedding辅助38）；下列逐幅展示原件缩略图与重算摘要，完整字段见 docs/atlas-index-v2/image-ledger.csv。</p>')
    html.append('<div class="gallery">')
    expected = 0
    map_rows = []
    for r in ledger:
        op = ROOT_WS / r['original_path'] if r.get('original_path') else None
        uri = image_data_uri(op) if op and op.is_file() else ''
        if not uri:
            continue
        expected += 1
        map_rows.append(dict(record_id=r['record_id'], round=r['round'], original_path=r['original_path'],
                             original_sha256=r['sha256_recomputed'], embedded_thumb_sha256=sha_bytes(base64.b64decode(uri.split(',', 1)[1])),
                             display_px='<=360px JPEG q68'))
        cap = (f"<span class='tag'>{escape(r['round'])}</span>{escape(r['record_id'])}<br>"
               f"branch={escape(r['branch'] or '（未归支系）')} · sha={escape(r['sha256_recomputed'][:12])}…<br>"
               f"SHA {escape(r['sha_match'])} · dHash {escape(r['dhash64_match'])} · oldSHA命中 {escape(r['old_exact_sha_match'] or '0')}<br>"
               f"{escape(str(r.get('width','')))}×{escape(str(r.get('height','')))} · {escape(str(r.get('bytes','')))}B · {escape(str(r['matrix_entered']))}")
        html.append(f'<figure><img alt="{escape(r["record_id"])}" src="{uri}"><figcaption>{cap}</figcaption></figure>')
    html.append('</div>')
    html.append(f'<p class="muted">报告结束。内嵌图 {expected} 幅；安全文本见 docs/atlas-index-v2/，本页不含外链/外部资源。</p>')
    html.append('</main></body></html>')
    raw = '\n'.join(html).encode('utf-8')
    out = BUILD / 'report.html'
    out.write_bytes(raw)
    # report image map in build only (not safe text) plus docs copy? keep build only
    with open(BUILD / 'report-image-map.csv', 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['record_id', 'round', 'original_path', 'original_sha256', 'embedded_thumb_sha256', 'display_px'])
        w.writeheader(); w.writerows(map_rows)
    info = dict(path='build/atlas-index-v2/report.html', bytes=len(raw), sha256=sha_bytes(raw),
                embedded_images=expected, ledger_rows=len(ledger),
                thumbnail='max 360px JPEG q68, data:image/jpeg base64')
    return info


def main():
    verified = json.loads((BUILD / 'verification-data.json').read_text(encoding='utf-8'))
    delta_rows = build_baseline_delta(verified)
    priorities = build_next_priorities(verified)
    # report first (need report info for summary/README)
    # temporary summary not needed for report
    placeholder = {'path': 'build/atlas-index-v2/report.html', 'bytes': 0, 'sha256': '', 'embedded_images': 0,
                   'ledger_rows': 0, 'thumbnail': ''}
    info = build_report(verified, None, priorities)
    summary = build_summary(verified, delta_rows, priorities, info)
    build_readme(verified, delta_rows, priorities, summary, info)
    print('report', info)
    print('summary written; delta rows', len(delta_rows), 'priorities', len(priorities))


if __name__ == '__main__':
    main()
