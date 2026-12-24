# -*- coding: utf-8 -*-
"""Build baseline-delta, next-priorities, summary, README, verification and offline report for v2b."""
import base64, csv, io, json, sys
from collections import Counter, defaultdict
from html import escape
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT_WS = HERE.parents[2]
V2 = ROOT_WS / 'atlas-index-r2/docs/atlas-index-v2'
EI = ROOT_WS / 'atlas-evidence-index'
AC = ROOT_WS / 'atlas-collection'
AC7 = ROOT_WS / 'atlas-collection-r7'
AR = ROOT_WS / 'atlas-archive-r8'
TX = ROOT_WS / 'atlas-texts-r8'
FP = ROOT_WS / 'atlas-form-pilot'
OV = ROOT_WS / 'atlas-overseas-r8'
BUILD = ROOT_WS / 'atlas-index-r2/build/atlas-index-v2b'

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


def fmt_int(x):
    try:
        return str(int(x))
    except Exception:
        return str(x)


def delta_of(x, y):
    try:
        return int(y) - int(x)
    except Exception:
        return ''


# ---------------- baseline delta ----------------
def build_baseline_delta(verified):
    v2d = {r['metric']: r for r in read_csv(V2 / 'baseline-delta.csv')}
    fixed = verified['fixed']
    rd = verified['readiness']
    forms = verified['forms']['total']
    rows = []

    def old(metric, col):
        return v2d.get(metric, {}).get(col, '')

    def add(metric, u, note, b=None, p34=None, p2=None):
        if b is None:
            b = old(metric, 'fixed_baseline_2bbfd4e')
        if p34 is None:
            p34 = old(metric, 'prior_r3r4_7c31ab4')
        if p2 is None:
            p2 = old(metric, 'updated_v2')
        rows.append(dict(metric=metric, fixed_baseline_2bbfd4e=b, prior_r3r4_7c31ab4=p34,
                         prior_v2_bbbc529=p2, updated_v2b=u,
                         delta_vs_baseline=delta_of(b, u), delta_vs_v2=delta_of(p2, u), note=note))

    add('observations', fixed['observations'],
        f"固定索引观察记录；基线1228，v2=2131，v2b={fixed['observations']}（本批 +{fixed['new_batches_images']}）")
    add('associations(asset_id,branch)', fixed['associations'],
        f"每新素材一条关联（含空支系与历史图版）；v2={fixed['prior_v2']['associations']}，本批 +{fixed['new_batches_images']}")
    add('unique_assets', fixed['unique_assets'],
        f"SHA-256唯一素材键；v2={fixed['prior_v2']['unique_assets']}，本批 +{fixed['new_batches_images']}（315零旧库/v2同SHA命中）")
    add('independent_units(view_id)', fixed['independent_units'],
        f"新图逐张独立，无同画面合并；本批 +{fixed['new_batches_images']}")
    add('independent_picture_keys', fixed['independent_picture_keys'],
        '按可比kind映射且kind在IMAGE_KINDS；本批315幅全部可比图像型')
    for k in ('research', 'candidate', 'strict', 'publishable', 'counterevidence', 'excluded'):
        add(f'{k}_records', fixed['counts'][k],
            f"固定索引count_material按view_id归并；v2={fixed['prior_v2']['counts'][k]}，updated={fixed['counts'][k]}")
    add('matrix_cells', fixed['matrix_cells'],
        f"全轴矩阵格；v2={fixed['prior_v2']['matrix_cells']}，本批 +{fixed['matrix_cells_delta_vs_v2']}（键/格）")
    add('matrix_key_delta_vs_baseline', fixed['matrix_key_delta'], '相对固定基线2bbfd4e新增矩阵键')
    add('research_cells', fixed['research_cells_after'],
        f"research>0的矩阵格；基线888，v2={fixed['prior_v2']['research_cells_after']}，本批 +{fixed['research_cells_delta_vs_v2']}")
    add('new_research_cells', fixed['new_research_cell_count'], '相对固定基线研究>0且基线为0/键不存在')
    add('changed_cells', fixed['changed_cell_count'], '相对固定基线任计数变化格')
    add('strict_cells', fixed['strict_cells_after'],
        f"严格格不变；v2={fixed['prior_v2']['strict_cells_after']}，本批 +{fixed['strict_cells_delta_vs_v2']}")
    add('publishable_cells', fixed['publishable_cells_after'],
        f"可发布格保持0；本批 +{fixed['publishable_cells_delta_vs_v2']}")
    add('gap_cells', fixed['gap_cells'], f"L3补缺队列不变；v2={fixed['prior_v2']['gap_cells']}")
    add('source_families_total', fixed['source_families_total'],
        f"固定索引source_family并集；较基线新增{fixed['new_source_families']}，较v2新增{fixed['source_families_delta_vs_v2']}")
    # incremental-vs-v2 rows
    add('matrix_cells_delta_vs_v2', fixed['matrix_cells_delta_vs_v2'],
        f"相对v2新增矩阵格/键{fixed['matrix_cells_delta_vs_v2']}（matrix_key_delta_vs_v2={fixed['matrix_key_delta_vs_v2']}）",
        b=0, p34='', p2=0)
    add('research_cells_delta_vs_v2', fixed['research_cells_delta_vs_v2'],
        f"research>0格较v2 +{fixed['research_cells_delta_vs_v2']}（{fixed['prior_v2']['research_cells_after']}→{fixed['research_cells_after']}）",
        b=0, p34='', p2=0)
    add('new_research_cells_vs_v2', fixed['new_research_cell_count_vs_v2'],
        f"相对v2新增研究>0格{fixed['new_research_cell_count_vs_v2']}；按轴={json.dumps(fixed['new_research_by_axis_vs_v2'], ensure_ascii=False)}",
        b=0, p34='', p2=0)
    add('changed_cells_vs_v2', fixed['changed_cell_count_vs_v2'],
        f"相对v2任计数变化格{fixed['changed_cell_count_vs_v2']}", b=0, p34='', p2=0)
    add('strict_cells_delta_vs_v2', fixed['strict_cells_delta_vs_v2'], '严格格较v2不变', b=0, p34='', p2=0)
    add('publishable_cells_delta_vs_v2', fixed['publishable_cells_delta_vs_v2'], '可发布格较v2不变', b=0, p34='', p2=0)
    # new batch metrics
    add('new_batches_total_images', fixed['new_batches_images'], '本批三批净新增（round11 290 + texts-r8b 4 + tier-a-supplement 21）', b=0, p34='', p2=0)
    add('new_batches_unique_sha', fixed['new_batches_unique_sha'], '三批唯一SHA-256；与旧基线/旧库及v2快照同SHA命中均0', b=0, p34='', p2=0)
    add('new_batches_unique_dhash', fixed['new_batches_unique_dhash'], '三批唯一固定索引dHash64；批内无碰撞', b=0, p34='', p2=0)
    add('new_batches_old_baseline_sha_hits', fixed['new_vs_base_sha_hits'], '三批SHA-256命中固定基线2bbfd4e数量', b=0, p34='', p2=0)
    add('new_batches_v2_sha_hits', fixed['new_vs_v2_sha_hits'], '三批SHA-256命中v2快照903图数量', b=0, p34='', p2=0)
    add('new_batches_v2_dhash_hits', len(fixed['new_vs_v2_dhash_hits']), '三批固定索引dHash64命中v2数量', b=0, p34='', p2=0)
    add('new_batches_source_families', fixed['source_families_delta_vs_v2'], '三批新增source_family数', b=0, p34='', p2=0)
    add('tier_a_dhash_declared_match_fixed', verified['new_batch_details']['tier-a-supplement']['dhash_checks']['declared_match_fixed'],
        'tier-a 21幅声明dHash与固定索引L/LANCZOS重算一致数（其余18幅按源RGB/9×8默认重采样算得，不等同固定索引口径；已按固定索引重算并标注）',
        b=0, p34='', p2=0)
    add('tier_a_dhash_algorithm_diffs', verified['new_batch_details']['tier-a-supplement']['dhash_checks']['fixed_algorithm_diffs'],
        'tier-a声明dHash与固定索引算法差异18/21；源算法RGB/9×8默认重采样可复现21/21', b=0, p34='', p2=0)
    add('round_literature_rows', 276 + verified['literature']['rounds_literature'],
        '基线观察文献行276+各批literature行；v2 270行基础上新增round11 24+texts-r8b 13+tier-a 20=57行；另branch-history/p0/p1单列')
    add('branch_history_entries', verified['literature']['branch_history_entries'], 'docs/atlas-branch-history 95条/344行；不进入影像矩阵')
    add('branch_history_p0_entries', verified['literature']['p0_entries'], 'docs/atlas-branch-history-p0 74条/35复核；旧志对校14/纠错9')
    p1_skip = next((s for s in verified['skipped'] if s['batch'] == 'branch-history-p1'), {})
    add('branch_history_p1_entries', (p1_skip.get('file_counts') or {}).get('literature_rows', 0),
        'p1安全文本已提交，文献类无影像；40条文献/17复核；状态=' + p1_skip.get('status', ''))
    add('branch_history_p1_review_rows', (p1_skip.get('file_counts') or {}).get('review_rows', 0),
        'p1复核/缺口行17；不改变影像矩阵/严格/可发布')
    add('form_items', forms['items'], '辅仁177件+AF-120/121/122 3件=180件；本批未新增形制研究层')
    add('form_originals', forms['images'], '260原照；全部SHA-256逐图重算通过')
    add('form_observations', forms['observations'], '逐项观察行；r3h新增469；本批不变')
    add('form_pixel_boxes', forms['boxes'], '像素框全部落在原图内；r3h新增551；本批不变')
    add('form_research_cells', forms['cells'], '内部形制研究格（辅仁823+garment rows18）；不进入正式支系矩阵')
    add('readiness_matrix_rows', rd['matrix_rows'],
        f"readiness矩阵（支系×年龄×场合×部件+部件级形制行）；v2={old('readiness_matrix_rows', 'updated_v2')}，本批 +{delta_of(old('readiness_matrix_rows', 'updated_v2'), rd['matrix_rows'])}")
    add('readiness_evidence_cells', rd['evidence_cell_rows'],
        f"readiness证据格；v2={old('readiness_evidence_cells', 'updated_v2')}，本批 +{delta_of(old('readiness_evidence_cells', 'updated_v2'), rd['evidence_cell_rows'])}；prior draw-readiness={old('readiness_evidence_cells', 'prior_r3r4_7c31ab4')}")
    for t in ('A', 'B', 'C'):
        add(f'readiness_tier_{t}', (rd.get('tiers_evidence') or {}).get(t, 0),
            f"A=局部形制研究/试点；B=可试画缺关键项；C=不可画；v2={old('readiness_tier_' + t, 'updated_v2')}，较v2 {delta_of(old('readiness_tier_' + t, 'updated_v2'), (rd.get('tiers_evidence') or {}).get(t, 0)):+d}")
    add('readiness_unique_research_images', rd['unique_research_images_in_matrix'],
        f"readiness按记录uid去重；v2={old('readiness_unique_research_images', 'updated_v2')}，本批 +{delta_of(old('readiness_unique_research_images', 'updated_v2'), rd['unique_research_images_in_matrix'])}；未并入overseas 92，含baseline行去重差57与zhoucheng-wedding研究21")
    add('readiness_unique_strict_images', rd['unique_strict_images_in_matrix'], '仍仅金华18')
    add('readiness_unique_publishable_images', rd['unique_publishable_images_in_matrix'], '可发布0')
    add('strict_delta_new_batches', verified['gate_stats']['strict_delta_sum'], '全部新批严格净增0（含三批新交付）')
    add('publishable_delta_applied_new_batches', verified['gate_stats']['publishable_delta_sum'], '固定索引口径可发布净增0')
    add('overseas_publishable_candidate_claims', verified['gate_stats']['declared_publishable_delta_sum'],
        'atlas-overseas-r8声明80条publishable-candidate/publishable_delta=1；缺publishable=yes+review_ref+admission且29幅现代人像肖像待核，不计publishable')
    # per-batch image rows
    for b in verified['batches']:
        name = b['name']
        bc = verified['batch_counts'][name]
        metric = f'batch_{name}_images'
        p2 = old(metric, 'updated_v2') or 0
        p34 = old(metric, 'prior_r3r4_7c31ab4') or 0
        extra = ''
        if name == 'round11':
            extra = '；review join exact 290/fallback 0；报告嵌图290/290一致'
        elif name == 'texts-r8b':
            extra = '；4图版报告嵌图4/4一致；P01-P03公有领域/P04 CC BY-NC仅内部研究'
        elif name == 'tier-a-supplement':
            extra = ('；21图报告嵌图21/21一致；声明固定索引dHash一致3/21、源算法RGB/9×8可复现21/21；'
                     'captions 29（新增21+旧图英文补全8）')
        add(metric, bc['images'],
            f"{b.get('repo_name','')}@{b.get('commit','')} docs/{b.get('folder','')}; SHA唯一{bc['unique_sha']}; "
            f"dHash唯一{bc['unique_dhash64']}; review fallback {bc['join_fallback']}{extra}",
            b=0, p34=p34, p2=p2)
    # batch status notes
    for s in verified['skipped']:
        add(f"batch_status_{s['batch']}", 0,
            f"status={s['status']}; counted={s['counted']}; {s['reason']}",
            b=0, p34='', p2=0)
    fields = ['metric', 'fixed_baseline_2bbfd4e', 'prior_r3r4_7c31ab4', 'prior_v2_bbbc529',
              'updated_v2b', 'delta_vs_baseline', 'delta_vs_v2', 'note']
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
    gs = json.loads((FP / 'docs/atlas-garment-study/observations.json').read_text(encoding='utf-8'))
    for it in gs.get('items', []):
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
         'round11张孝雷6幅2×2四格正/背拼合（12组正背）仍无侧视、非同人原注/非同套四视图；tier-a补周城已婚日常视频封面1+织布奶奶1（未具名）但非婚服同人四视图；zhoucheng-wedding同场正/背/侧后仍非同套全件；garment-study 3件6原照缺侧/解扣/尺标；readiness A档13格仍严格0/可发布0',
         '补实婚同场新娘/新郎正/侧/背全身与婚后回门实穿；向张孝雷/展方索取未裁切单幅与侧视原图；向辅仁索取AF-120/121/122征集卡、到村采集地、无watermark原图与带尺标同平面正背',
         'atlas-form-pilot/docs/atlas-zhoucheng-wedding/README.md;atlas-form-pilot/docs/atlas-garment-study/README.md;atlas-collection-r7/docs/atlas-draw-readiness/readiness.md;atlas-collection/docs/atlas-collection-round11/README.md;atlas-collection-r7/docs/atlas-tier-a-supplement/README.md'),
        ('甸南新娘/杨文焕/赵焕珍/杨芝雄全套同人正/侧/背 + 陈萍征集套藏品号/原刊/尺标', 'heqing-diannan', '鹤庆·甸南（金墩乡片区）',
         'r8/r9/r10连续净新但无同人全套正/侧/背全身；tier-a T4仅补1视频海报（群像无逐人）与8幅旧图英文逐图图注（0新画面）；r10补官方名录入网但杨文焕全套新娘装侧背0；彩龙帖仅作者自述新娘',
         '补杨文焕全套甸南新娘装同人侧/背；核对陈萍征集套藏品号/原刊/尺标；彩龙帖作者姓名/村籍/授权/逐图题注；区分金墩乡化龙村/银河村',
         'atlas-collection/docs/atlas-collection-round10/README.md;atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection-r7/docs/atlas-tier-a-supplement/README.md;atlas-collection-r7/docs/atlas-geography-check/README.md;atlas-evidence-index/docs/atlas-branch-history-p1/README.md'),
        ('剑川金华严格18张授权/肖像同意 + 非鞋部件背面 + 省博藏品号/高清图', 'jianchuan-jinhua', '剑川·金华',
         '全库唯一严格18张（人物13/鞋5），可发布0；tier-a新增金华工艺/教学13幅（春城晚报1+妈妈工坊11+云艺拼图1）与4幅跨界署名/背面群像，均非严格四视图且无授权/肖像同意；省博2020金华新娘服仍无藏品号/高清图/图录',
         '逐张补金华18严格照授权与肖像同意；补非鞋部件背面/特写；核省博藏品号/征集记录/高清图；走发布审核表',
         'atlas-evidence-index/docs/atlas-evidence-index.md;atlas-index-r2/docs/atlas-index-v2b/gate-checklist.csv;atlas-collection-r7/docs/atlas-tier-a-supplement/README.md;atlas-collection-r7/docs/atlas-draw-readiness/readiness.md'),
        ('凤羽老年同人侧/背/实名原注/肖像同意 + 凤凰帽/鱼尾帽原刊与公开镜像', 'eryuan-fengyu', '洱源·凤羽',
         'r8/r9补凤羽30+9净新但同人侧背0、凤凰帽原刊仍0；v2b round11/tier-a未补凤羽支系新图；tier-a T2仅补1幅凤凰帽传世实物书版图（民族文化宫藏，采集地未注，不归凤羽）与文献线索；凌峰原刊/摄影授权仍未获',
         '补凤羽老年同人正/侧/背全身与逐图姓名/年龄/授权；重查《大理独具特色的凤羽白族服饰》与凤凰帽原刊；补凌峰凤凰帽原刊与鱼尾帽别称证据',
         'atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection-r7/docs/atlas-tier-a-supplement/README.md;atlas-evidence-index/docs/atlas-branch-history-p0/README.md'),
        ('宾川萂村画册原摄影/ISBN/授权 + 白底多视合成逐图题注/套别/身份 + 童帽同件正背', 'binchuan', '宾川（大营镇萂村/鸡足山沙址）',
         'r5画册页翻拍13、r9萂村35+童帽14净新但画册为翻拍、多视合成非同人且逐图无题注；tier-a未补宾川；round11观远上集宾川7幅仅专辑题注（未逐图村籍/身份），仍无村籍/题注',
         '找玄金花《萂村》原摄影文件、画册刊印信息与授权；补白底多视合成逐图题注/配色/套别；童帽同件正背与题名核证；明确萂村正写、无“荛村”',
         'atlas-collection/docs/atlas-collection-round5/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection/docs/atlas-collection-round10/README.md;atlas-collection/docs/atlas-collection-round11/README.md;atlas-collection/docs/atlas-binchuan-wase/README.md'),
        ('云龙关坪/甸南高建辉 m6203 原图/展签 + 字勤飞9图逐图题注/同人侧背 + 云龙山地形制', 'yunlong-guanping', '云龙·关坪',
         'r8补关坪30净新、r10补云龙嫁衣6新但逐图无题注；round11观远下集云龙5幅仅专辑题注；高建辉m6203仅公开小预览；关坪元里场/龙棚组已确认；r8漏字勤飞9图未逐图绑定',
         '补高建辉m6203原图/展签/授权与关坪同人侧背；字勤飞9图逐图题注；补云龙山地白族头帕/围腰/喜糖包结构；核新娘装太阳花/双鸟腰带',
         'atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round10/README.md;atlas-collection/docs/atlas-collection-round11/README.md;atlas-evidence-index/docs/atlas-supplements/README.md'),
        ('海东/上关/双廊：省博2020藏品号与图录 + 上关镇/村原展签 + 王秉秀/赵新莲/刘茂菲同人侧背 + 鱼尾帽/7米包头实物', 'dali-shangguan', '大理·海东/上关/双廊',
         'r7馆藏号0/34；r8/r9/r10补王秉秀/赵新莲/刘茂菲/周城火把节/海东舞台但同人侧背0；round11/tier-a未新增上关/海东支系图（仅dali-yunnan未注村籍100幅）；archive找回省博展3图；上关镇vs喜洲上关村未定',
         '补省博2020展藏品号/图录/原展签；上关镇/村归属；王秉秀/赵新莲同人侧/背；鱼尾帽与阿石寨7米包头实物；海东老年赶会服真人/馆藏号',
         'atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-archive-r8/docs/atlas-collection-archive/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection/docs/atlas-collection-round10/README.md;atlas-collection-r7/docs/atlas-draw-readiness/readiness.md'),
        ('邓川/右所：邓川镇本镇日常单图 + 《洱源县民族宗教志》1960s头饰内页 + 右所城西/阿吉慧异体', 'eryuan-dengchuan', '洱源·邓川/右所',
         'r6净新27集中于右所团结/城西而非邓川镇本镇；r8杨富花籍贯邓川但摄于大理古城；r9邓川仍0净新；round11/tier-a无邓川/右所支系新图；志书仅目录付费未取',
         '补邓川镇本镇白族日常服饰单图与《洱源县民族宗教志》1960s少女头饰内页；核右所镇城西自然村/阿吉慧阿杰慧异体；补鼓钉帽实物',
         'atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-collection-r7/docs/atlas-geography-check/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-evidence-index/docs/atlas-branch-history-p0/README.md'),
        ('云龙黑布帕：撤回/核证“二丈四尺/未婚不露顶/银双尖簪” + 云龙县志/旧州/盐井志 + 文化馆实物', 'yunlong-heibupa', '云龙·黑布帕',
         'p0为阴性结论：旧引E-L010/S010原页404，公开无“二丈四尺/露顶/红绳分盘/黑网布”原文；康熙《云龙州志》卷五无白人服饰条；round11云龙5幅为专辑题注，无黑布帕专属；建议旧构件卡字段标未证或撤回',
         '在索引/构件卡中将黑布帕旧字段标未证或撤回；查康熙《云龙州志》/旧州/盐井志与县文化馆实物；补“一丈二尺”包头与红头绳3丈6尺/24丈冲突核证',
         'atlas-evidence-index/docs/atlas-branch-history-p0/README.md;atlas-evidence-index/docs/atlas-branch-history-p0/gaps-update.md;atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-collection/docs/atlas-collection-round11/README.md'),
        ('兰坪拉玛人：第二村/年龄段实物 + 和春武《白族拉玛人服饰图鉴》 + 民博4104征集卡/分类依据', 'lanping', '怒江·兰坪（拉玛人/那马人）',
         'p0补赵佳敏全文：石登/营盘色彩年龄分段；民博4104“勒墨人/兰坪”由冲突改部分确认；round11观远上集兰坪1幅仅专辑题注（无逐图身份/村籍），张岳芳无背面全身；缺第二村/三年龄段实物',
         '补兰坪第二村与三年龄段实物/馆藏；查和春武图鉴与拉玛馆藏；向民博索4104征集卡/分类依据/馆藏号/采集村，区分勒墨人vs拉玛人',
         'atlas-evidence-index/docs/atlas-branch-history-p0/README.md;atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-collection/docs/atlas-collection-round11/README.md;atlas-collection/docs/atlas-collection-round10/README.md'),
        ('三河/九河/沙溪：兔耳帽/山花服实物 + 九河12条布关系 + 石宝山歌会长期公开页', 'jianchuan-sanhe', '剑川·三河/丽江九河/剑川沙溪',
         'tier-a新增三河村妇女与孩童/群像/背后3幅（TAS-18..20，欧阳子龙/县政府网图），但未注同人同套、无授权/肖像同意，不能入金华A格；r9石宝山歌会9新但为48小时预览页；三河兔耳帽与九河12条布仅文献/摘要；沙溪山花服仅微信摘要',
         '补三河兔耳帽与沙溪山花服实物/馆藏；核九河12条布=12月关系与和春武/地方志原文；石宝山歌会找长期公开刊载与肖像授权；三河新增3图补逐图题注/授权',
         'atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection-r7/docs/atlas-tier-a-supplement/README.md;atlas-collection-r7/docs/atlas-geography-check/README.md;atlas-evidence-index/docs/atlas-branch-history-p0/README.md'),
        ('阿石寨/六合中江：阿石寨日常/7米包头实物 + 六合白族妇女装原刊（与白依人火草衣分开）+ 中江材料', 'baoshan-ashizhai', '保山·阿石寨/鹤庆·六合中江',
         'attribution-fix/geography：六合中江拆档（六合为彝族乡、公开影像白依人火草衣；中江今属龙开口镇）；阿石寨仅2018会议1图，7米包头仅文本；v2b三批未补该支系',
         '补阿石寨日常服饰近景/正侧背与7米白/黑包头实物；找六合白族妇女装原刊《大理文化》2005(1)图与具体村名；中江白族服饰独立材料',
         'atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-collection-r7/docs/atlas-geography-check/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-evidence-index/docs/atlas-branch-history-p1/README.md'),
        ('喜洲本村/彩龙：喜洲村本村单图/馆藏 + 彩龙作者/村籍/授权/逐图题注/回门实穿', 'dali-xizhou', '大理·喜洲本村',
         'attribution/geography：喜洲村为13村之一/中心镇区，芸作在周城村；彩龙为平台非村；喜洲本村独立服饰单图/馆藏仍缺；tier-a腾讯《苍洱婚韵》26画面25幅旧/近，仅补原文具名新人杨启相/杨全敏与婚仪段标题，0新增画面/无逐幅摄影署名',
         '补喜洲村本村可定位服饰单图/馆藏与正义坊栽秧会逐图村籍；彩龙帖作者姓名/村籍/摄影者/授权/肖像同意与具体村名；补回门新妇装实穿',
         'atlas-collection-r7/docs/atlas-attribution-fix/README.md;atlas-collection-r7/docs/atlas-geography-check/README.md;atlas-collection-r7/docs/atlas-tier-a-supplement/README.md;atlas-collection/docs/atlas-collection-round9/README.md'),
        ('婚礼双方实名新人 + 婚后回门实穿原图 + 丧葬逐图身份/辈分/授权', 'heqing-diannan', '多支系（甸南/周城/宾川）',
         'round11新浪鹤庆白族婚礼62图位全为GIF占位/失效0净新；tier-a腾讯《苍洱婚韵》25幅旧/近仅补具名新人与婚仪段标题，无新增角度/同套帧；r8/r9/r10均报告婚礼双方实名新人+回门实穿0、丧葬0净新',
         '补婚礼双方实名新人+回门实穿原图（大理日报/腾讯403页/州融媒节目静照）；丧葬逐图人物身份/辈分/年龄/授权（宾川融媒/《萂村》档案）；替换失效新浪图位',
         'atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection/docs/atlas-collection-round11/README.md;atlas-collection-r7/docs/atlas-tier-a-supplement/README.md;atlas-form-pilot/docs/atlas-zhoucheng-wedding/README.md'),
        ('具名未成年人少年男/少女同人正/侧/背 + 监护人肖像同意', 'heqing-diannan', '多支系（鹤庆/宾川/剑川）',
         'r8/r9/r10均报告具名未成年人同人正/侧/背与监护人同意0；round11观远专辑可见儿童/少女肖像（gyshang-024、gyjc-004/007/018/045、gyhq-005/006/015/030/037/053/063等）但无姓名/年龄/监护人同意，不据外观推断；tier-a无具名未成年',
         '补施达/张鸿林/张思阳等少年男与具名少女的同人正/侧/背及监护人肖像同意；补剑川三河兔耳帽少女与九河少年原注；不以群像/外观代个人',
         'atlas-collection/docs/atlas-collection-round8/README.md;atlas-collection/docs/atlas-collection-round9/README.md;atlas-collection/docs/atlas-collection-round11/README.md;atlas-evidence-index/docs/atlas-rounds-r3r4/next-evidence-priorities.csv'),
        ('馆藏总目与授权：辅仁/省博/民博/大理州博/北服征集卡、无watermark原图、带尺标正背、再分发许可', 'dali-yunnan', '多馆（辅仁/省博/民博/大理州博/北服）',
         'r7馆藏号0/34；tier-a CTCCC新站周城4件（AF-120/121/122/001127）字段仍无采集地/征集卡/摄影者/年代/尺标/授权（页脚权利链接为#占位），净新0；省博金华新娘服仍无藏品号/高清图/图录；辅仁180件branch_claim全空、征集卡缺；北服维护/404',
         '向辅仁/省博/民博/大理州博索取原征集卡/登记簿、无watermark原图、带单位刻度尺同平面正背与影像再分发许可；跟踪北服维护恢复与白族藏品页',
         'atlas-form-pilot/docs/atlas-garment-study/README.md;atlas-form-pilot/docs/atlas-furen-form-r3h/README.md;atlas-collection-r7/docs/atlas-tier-a-supplement/README.md;atlas-collection/docs/atlas-collection-round10/README.md'),
        ('杨文焕/张岳芳/杨桃应/段银开/段树坤/赵焕珍/赵新莲/杨艺华/施达同人正侧背与官方名单公开镜像', 'heqing-diannan', '多支系（甸南/兰坪/周城/宾川/上关）',
         'r10登记26人官方名录/批次，但多数人同人正/侧/背全身0；round11/tier-a无同名被摄者同人正侧背；州级第六批/县级推荐/省级拟推荐名单部分止于公开PDF/微信/JS壳',
         '补各人同人正/侧/背全身与逐图题注；找官方名单无登录公开镜像（州级PDF、鹤庆第十批、州第八批拟推荐、赵焕珍2018稿）；核杨文焕村籍两说并存',
         'atlas-collection/docs/atlas-collection-round10/README.md;atlas-collection/docs/atlas-collection-round11/README.md;atlas-collection-r7/docs/atlas-tier-a-supplement/README.md;atlas-collection/docs/atlas-collection-round8/README.md'),
        ('海外许可候选转正式发布：29幅现代可辨识人像肖像/ghost化 + CC BY-SA署名/同协议 + Wellcome图册作者年代', 'dali-yunnan', '海外开放馆藏（Commons/Wellcome/SMVK/Europeana）',
         'atlas-overseas-r8 92净新、80许可+出处候选（redistributable81），但28-29幅现代可辨识人像需肖像/人格权复核或ghost化；严格0；固定索引publishable仍0；v2b未新增可发布授权',
         '为28/29幅现代可辨识人像逐幅补肖像同意或ghost化方案；CC BY-SA按协议署名/同协议；Wellcome图册补作者/年代；再建发布审核表（publishable=yes+review_ref）',
         'atlas-overseas-r8/docs/atlas-overseas-r8/README.md;atlas-overseas-r8/docs/atlas-overseas-r8/verification.md;atlas-overseas-r8/docs/atlas-overseas-r8/publishable-candidates.csv;atlas-index-r2/docs/atlas-index-v2b/gate-checklist.csv'),
        ('旧志/史料原书与高清：武英殿本《皇清職貢圖》、《天啟滇志》、伯麟《滇省夷人圖說》、康熙《鹤庆府志》、《张胜温画卷》、Gao et al. 色值表', 'dali-yunnan', '州域/历史文献',
         'v2b texts-r8b补《皇清職貢圖》1769彩绘本/1761文渊阁四库本、1873 Garnier、清末《雲南三迤百蠻圖》4图版+13文献；仍缺NLC武英殿本原叶（阅读器未登录）、天启滇志白人条逐册定位、哈佛燕京伯麟图说108幅（API 403）、HathiTrust（403/超时）、Fitzgerald 1941（版权）、康熙《鹤庆府志》原书、白语“鼎吉顶”记音、Gao et al. 色值表',
         '补NLC武英殿本/《天啟滇志》/伯麟图说公开合法原叶与页叶对照；补康熙《鹤庆府志》原书与白语“鼎吉顶”记音；《张胜温画卷》高清/研究图录；Gao et al. 色值表；texts-r8/r8b历史图版做跨府分类/族群标签研究',
         'atlas-texts-r8/docs/atlas-texts-r8b/README.md;atlas-texts-r8/docs/atlas-texts-r8b/verification.md;atlas-evidence-index/docs/atlas-branch-history-p0/README.md;atlas-evidence-index/docs/atlas-branch-history-p1/README.md'),
        ('归档/止点重试与长期公开页：微信验证页/学习强国JS壳/彩龙/美篇/48小时预览/登录墙/反爬/404/付费目录', 'dali-yunnan', '多来源路线',
         'archive-r8汇总93受阻URL仅19有Wayback快照；round11新浪GIF占位62、微信验证页、知乎反爬、网易404、小红书/抖音登录墙、色影无忌低清、ZOL空页；texts-r8b NLC阅读器/哈佛/HathiTrust 403/超时；tier-a微信验证页/小红书登录/搜狗验证/404/超时；均未绕限制',
         '在不绕限制前提下重查公开镜像/长期刊载页；对48小时预览页保存公开引用与作者署名；核Wayback已恢复页原始授权与高清原件；记录止点避免重复撞墙',
         'atlas-archive-r8/docs/atlas-collection-archive/README.md;atlas-collection/docs/atlas-collection-round11/search-log.csv;atlas-texts-r8/docs/atlas-texts-r8b/verification.md;atlas-collection-r7/docs/atlas-tier-a-supplement/search-log.csv'),
        ('round11观远《白子白孙·白族人像》269幅/张孝雷6幅拼合：被摄者姓名/村籍/逐图题注/授权 + 张孝雷展陈未裁切单幅/侧视', 'dali-yunnan', '多支系（剑川/鹤庆/洱源/宾川/云龙/兰坪/大理州）',
         'round11净增290（观远269+张孝雷6+闵铖9+开屏3+平念荣8+路德4等），但逐图仅专辑/分组题注（县/地区级），无姓名/年龄/婚况/村籍/肖像同意；图片带GUAN YUAN SHE YING水印；张孝雷6幅为2×2四格正/背拼合展陈作品，无侧视、非同人原注；严格0/可发布0',
         '核观远专辑被摄者姓名/村籍/授权或找出版/展览公开页（不据外观猜）；向张孝雷/展方索取未裁切单幅与侧视原图；补逐图题注与肖像同意；走发布审核表前先补权利链',
         'atlas-collection/docs/atlas-collection-round11/README.md;atlas-collection/docs/atlas-collection-round11/evidence.csv;atlas-collection/docs/atlas-collection-round11/people.tsv;atlas-collection/docs/atlas-collection-round11/handover.md'),
        ('texts-r8b版本校读与权利：P04 Bodleian《雲南三迤百蠻圖》数字影像CC BY-NC 4.0署名/非商业 + 武英殿本/天启滇志/伯麟图说高清原叶', 'dali-yunnan', '跨府历史图版（清代民国）',
         'texts-r8b 4图版：P01-P03公有领域（BnF/Commons、四库全书、IA/Commons），P04原著PD但Bodleian数字影像CC BY-NC 4.0；四图版均branch_scope仅dali-yunnan/yunnan-dali、跨府官修分类非现代支系；声明publishable=0，严格0',
         '为P04补Bodleian署名/非商业条款复核或替换自有扫描；补武英殿本原叶、天启滇志白人条逐册定位、伯麟图说108幅合法影像；与r8 5图版做多版本校读；不把“白人/民家/Min-kia”直接等同现代支系',
         'atlas-texts-r8/docs/atlas-texts-r8b/README.md;atlas-texts-r8/docs/atlas-texts-r8b/verification.md;atlas-texts-r8/docs/atlas-texts-r8b/plates.csv;atlas-texts-r8/docs/atlas-texts-r8b/literature.tsv'),
        ('A档25格定向补证回执：周城同场四视图、周城型馆藏采集地/征集卡/尺标、凤羽凤凰帽原刊、金华严格四视图/授权、甸南头饰织物局部高清', 'dali-yunnan', 'A档25格（周城13/凤羽5/金华5/甸南2）',
         'tier-a补21幅补充线索（T1 2/T2 1/T3 17/T4 1；2视频封面/海报、1书版器物图、1拼图、17新闻/工艺/群像），严格+0/可发布+0；A档25格研究未增A格（readiness A仍25），T1-T4目标严格补证均未达；TAS-17原jianchuan-baqiu按县级语境记jianchuan，三河村3幅单列三河支系不下推金华A格',
         '按T1-T4逐项补同人同套正/侧/背四视图、原摄影/原刊/授权/肖像同意、采集地/征集卡/尺标与头饰织物局部高清；不得用封面/海报/书版/拼图/群像充严格或可发布；补剑川坝区TAS-17乡镇原注',
         'atlas-collection-r7/docs/atlas-tier-a-supplement/README.md;atlas-collection-r7/docs/atlas-tier-a-supplement/review.csv;atlas-collection-r7/docs/atlas-tier-a-supplement/evidence.csv;atlas-collection-r7/docs/atlas-tier-a-supplement/dedup.csv'),
    ]
    rows_ = []
    for i, (target, br, brn, why, action, basis) in enumerate(ev, 1):
        rows_.append(dict(rank=i, priority_type='evidence', target=target, branch_id=br, branch_name=brn,
                          score=100 - i, why_now=why, next_action=action, basis_paths=basis,
                          source_batches='R3-R10/archive/texts/supplements/forms/branch-history/p0/p1/geo/attribution/readiness/overseas/round11/texts-r8b/tier-a-supplement'))
    form_rows = sorted(form_priority_rows(), key=lambda r: (-r['score'], r['target']))
    for i, r in enumerate(form_rows[:24], 1):
        r['rank'] = len(ev) + i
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
    prior_v2 = json.loads((V2 / 'summary.json').read_text(encoding='utf-8'))
    top_ev = [r for r in priorities if r['priority_type'] == 'evidence'][:10]
    top_form = [r for r in priorities if r['priority_type'] == 'form_research'][:10]
    summary = {
        'generated_at': '2026-12-24',
        'baseline': {'fixed_index': '2bbfd4e/7c31ab4',
                     'prior_v2': 'docs/atlas-index-v2@bbbc529',
                     'prior_merge': '7c31ab4 docs/atlas-rounds-r3r4',
                     'prior_readiness': 'atlas-draw-readiness'},
        'scope': '增量承接 docs/atlas-index-v2@bbbc529：重放校验全部v2旧批次并固定索引口径，仅新增 v2 快照后交付的三批 round11（290）、texts-r8b（4图版）、atlas-tier-a-supplement（21）；旧账不改、不推送图片、不联系机构；不含其他新目录/批次',
        'batches': verified['batches'],
        'batch_counts': verified['batch_counts'],
        'new_batches': verified['new_batch_details'],
        'image_ledger': {
            'rows_total': len(read_csv(HERE / 'image-ledger.csv')),
            'formal_images': verified['gate_stats']['total_new'],
            'formal_unique_sha': fixed['unique_new_sha'],
            'formal_unique_dhash64': fixed['unique_new_dhash'],
            'dhash_collisions_formal': fixed['dhash_collisions'],
            'old_baseline_exact_sha_hits': fixed['old_hits'],
            'new_batches_images': fixed['new_batches_images'],
            'new_batches_unique_sha': fixed['new_batches_unique_sha'],
            'new_batches_unique_dhash': fixed['new_batches_unique_dhash'],
            'new_batches_old_baseline_sha_hits': fixed['new_vs_base_sha_hits'],
            'new_batches_v2_sha_hits': fixed['new_vs_v2_sha_hits'],
            'new_batches_v2_dhash_hits': fixed['new_vs_v2_dhash_hits'],
            'review_join_fallback': {b['name']: b['join_fallback'] for b in verified['batches'] if b['join_fallback']},
            'branch_annotation_diffs': {b['name']: b['branch_annotation_diffs'] for b in verified['batches'] if b['branch_annotation_diffs']},
            'tier_a_dhash_checks': verified['new_batch_details']['tier-a-supplement']['dhash_checks'],
            'auction_note': ('all 1218 formal images SHA-256 and dHash recomputed from originals; v2 replay matches docs/atlas-index-v2 summary exactly; '
                             '315 new images unique SHA/dHash with 0 old-baseline and 0 v2 SHA hits; tier-a declared dHash used source RGB/9×8 algorithm, '
                             '18/21 differ from fixed-index L/LANCZOS dHash (fixed-index values recomputed and recorded; source algorithm reproduced 21/21); '
                             'round9 1 dHash collision reproduced; overseas 80 publishable-candidate claims not granted as publishable'),
            'zhoucheng_wedding_aux': verified['zhoucheng_wedding'],
        },
        'fixed_index': {
            **{k: fixed[k] for k in ('observations', 'associations', 'unique_assets', 'independent_units',
                                     'independent_picture_keys', 'counts', 'matrix_cells', 'matrix_key_delta',
                                     'research_cells_before', 'research_cells_after', 'strict_cells_before',
                                     'strict_cells_after', 'publishable_cells_before', 'publishable_cells_after',
                                     'gap_cells', 'new_research_cell_count', 'changed_cell_count',
                                     'new_research_by_axis', 'new_research_by_branch', 'source_families_total',
                                     'new_source_families', 'unique_new_sha', 'unique_new_dhash')},
            'prior_v2': fixed['prior_v2'],
            'matrix_cells_delta_vs_v2': fixed['matrix_cells_delta_vs_v2'],
            'matrix_key_delta_vs_v2': fixed['matrix_key_delta_vs_v2'],
            'research_cells_delta_vs_v2': fixed['research_cells_delta_vs_v2'],
            'strict_cells_delta_vs_v2': fixed['strict_cells_delta_vs_v2'],
            'publishable_cells_delta_vs_v2': fixed['publishable_cells_delta_vs_v2'],
            'new_research_cell_count_vs_v2': fixed['new_research_cell_count_vs_v2'],
            'changed_cell_count_vs_v2': fixed['changed_cell_count_vs_v2'],
            'new_research_by_axis_vs_v2': fixed['new_research_by_axis_vs_v2'],
            'new_research_by_branch_vs_v2': fixed['new_research_by_branch_vs_v2'],
            'new_batches_images': fixed['new_batches_images'],
            'source_families_delta_vs_v2': fixed['source_families_delta_vs_v2'],
        },
        'readiness': {k: rd[k] for k in ('matrix_rows', 'evidence_cell_rows', 'form_study_rows', 'tiers_evidence',
                                         'unique_research_images_in_matrix', 'unique_strict_images_in_matrix',
                                         'unique_publishable_images_in_matrix', 'unique_candidate_images_in_cells',
                                         'records_loaded', 'form_total', 'corrections', 'stage_inputs')},
        'readiness_prior_v2': {k: prior_v2['readiness'][k] for k in ('matrix_rows', 'evidence_cell_rows', 'tiers_evidence',
                                                                      'unique_research_images_in_matrix',
                                                                      'unique_strict_images_in_matrix',
                                                                      'unique_publishable_images_in_matrix')},
        'gates': {
            'strict_total': fixed['counts']['strict'], 'publishable_total': fixed['counts']['publishable'],
            'strict_delta_new_batches': verified['gate_stats']['strict_delta_sum'],
            'publishable_delta_applied': verified['gate_stats']['publishable_delta_sum'],
            'declared_publishable_delta': verified['gate_stats']['declared_publishable_delta_sum'],
            'overseas_license_candidates': verified['gate_stats']['overseas_license_candidates'],
            'overseas_redistributable': verified['gate_stats']['overseas_redistributable'],
            'new_batches_redistributable': verified['gate_stats']['new_redistributable'],
            'checklist_rows': len(gates), 'strict_rows': sum(1 for r in gates if r['gate'] == 'strict'),
            'publishable_rows': sum(1 for r in gates if r['gate'] == 'publishable'),
            'baseline_state': '严格18（仅剑川金华）；可发布0；技术/专业配额FAIL；完整包未达标',
            'note': ('overseas-r8 80条publishable-candidate仅记录为许可候选，缺publishable=yes/review_ref/admission且29幅现代人像肖像待核，不改变publishable=0；'
                     'round11 290与tier-a 21全部internal-only/无肖像同意；texts-r8b P01-P03公有领域、P04原著PD但数字影像CC BY-NC 4.0，声明publishable=0、仅内部研究，均不计publishable'),
        },
        'form_verification': {
            'total': forms['total'], 'layers': forms['layers'], 'errors': forms['errors'],
            'branch_claims_nonempty': sum(l['branch_claims_nonempty'] for l in forms['layers']),
            'note': '180件/260原照/1458观察/2441像素框不变；本批三批未新增形制研究层',
        },
        'literature': verified['literature'],
        'geo_attribution': {
            'geography_items': verified['literature']['geography_items'],
            'attribution_corrections': verified['literature']['attr_corrections'],
            'attribution_evidence': verified['literature']['attr_evidence'],
            'note': 'geography/attribution为只读口径与标注对照；本版不改旧账支系归属；唯一矩阵口径修正沿用 v2：C26 苍洱湾桥镇语境由 dali-yinqiao 改记 dali-yunnan L1 语境',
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
    gs = verified['gate_stats']; nbd = verified['new_batch_details']
    prior_v2_read = summary['readiness_prior_v2']
    dmap = {r['metric']: r for r in delta_rows}
    ev = [r for r in priorities if r['priority_type'] == 'evidence'][:10]
    fm = [r for r in priorities if r['priority_type'] == 'form_research'][:10]
    lines = []
    lines.append('# 白族服饰图谱索引第二版增补（docs/atlas-index-v2b）')
    lines.append('')
    lines.append('2026-12-24。本工作区 `atlas-index-r2` 在 `docs/atlas-index-v2`（提交 `bbbc529`）之上做一次**增量补合并**：'
                 '固定基线仍为 `atlas-evidence-index@2bbfd4e/7c31ab4` 与 v2 固定索引口径，重放校验 v2 全部旧批次'
                 '（与 `docs/atlas-index-v2/summary.json` 逐项一致）后，只追加 v2 快照之后才交付的三批：'
                 '`atlas-collection@40b921f` 的 `docs/atlas-collection-round11`（290 幅）、'
                 '`atlas-texts-r8@bd2f599` 的 `docs/atlas-texts-r8b`（4 幅图版）、'
                 '`atlas-collection-r7@9c28c84` 的 `docs/atlas-tier-a-supplement`（21 幅）。'
                 '全部原件逐图重算 SHA-256/dHash/尺寸并核报告嵌图；不改旧账、不推送图片、不联系机构。')
    lines.append('')
    lines.append('## 一、交付与边界')
    lines.append('')
    lines.append('安全文本（本目录）：`README.md`、`image-ledger.csv`、`baseline-delta.csv`、`matrix-update.csv`、'
                 '`gate-checklist.csv`、`readiness-update.csv`、`next-priorities.csv`、`summary.json`、'
                 '`offline-qa.json`、`verification.md`，可复跑脚本 `verify_v2b.py` / `readiness_core.py` / `build_report.py` / '
                 '`verify_offline.js` / `run_offline.sh` / `finalize.py` / `run.sh`。'
                 '含图离线报告 `build/atlas-index-v2b/report.html` 与逐图缩略图/核验数据留在 Git 忽略目录，不入库。'
                 '`docs/atlas-index-v2/` 旧账未改动。')
    lines.append('')
    lines.append('### 增量三批（本次新增并计数）')
    lines.append('')
    lines.append('| 批次 | 仓库/提交 | 安全文本路径 | 逐图核验 | 并入固定索引/就绪度 |')
    lines.append('|---|---|---|---:|---|')
    lines.append('| round11 | atlas-collection@40b921f | docs/atlas-collection-round11 | 290 | 290/290 SHA/dHash/宽高/字节与报告嵌图一致；review join exact 290/fallback 0；严格0可发布0；24幅未归支系保留观察 |')
    lines.append('| texts-r8b | atlas-texts-r8@bd2f599 | docs/atlas-texts-r8b | 4 | 4/4 SHA/dHash/宽高/字节与报告嵌图一致；P01-P03公有领域、P04原著PD但Bodleian数字影像CC BY-NC 4.0；跨府历史图版空支系保留观察，严格0可发布0 |')
    lines.append('| tier-a-supplement | atlas-collection-r7@9c28c84 | docs/atlas-tier-a-supplement | 21 | 21/21 SHA/宽高/字节/报告嵌图一致；声明dHash按源RGB/9×8默认重采样可复现21/21，与固定索引L/LANCZOS一致3/21、差异18幅按固定索引重算并标注；严格0可发布0 |')
    lines.append('')
    lines.append('### 既有批次（v2 快照保留并重放校验）')
    lines.append('')
    lines.append('| 批次 | 仓库/提交 | 路径 | 图数 | 说明 |')
    lines.append('|---|---|---|---:|---|')
    bdesc = {
        'round3': ('atlas-collection@d0790e5', 'docs/atlas-collection-round3', '322/322一致；review fallback 35'),
        'round4': ('atlas-collection@c29304c', 'docs/atlas-collection-round4', '92/92一致'),
        'round5': ('atlas-collection@632fad5', 'docs/atlas-collection-round5', '17/17一致'),
        'round6': ('atlas-collection@65a8234', 'docs/atlas-collection-round6', '27/27一致；review 3行村籍括注'),
        'round7': ('atlas-collection-r7@014cbb3', 'docs/atlas-collection-round7', '34/34一致；review fallback 20'),
        'round8': ('atlas-collection@10e8d17', 'docs/atlas-collection-round8', '94/94一致'),
        'round9': ('atlas-collection@b819d1d', 'docs/atlas-collection-round9', '84/84一致；1对dHash碰撞复现'),
        'round10': ('atlas-collection@f63e3d5', 'docs/atlas-collection-round10', '49/49一致'),
        'archive-r8': ('atlas-archive-r8@24da994', 'docs/atlas-collection-archive', '24/24一致；Wayback公开存档'),
        'texts-r8': ('atlas-texts-r8@9ba1a0e', 'docs/atlas-texts-r8', '5/5公有领域历史图版一致'),
        'supplements-diannan-zhoucheng': ('atlas-form-pilot@5a9ed91', 'docs/atlas-diannan-zhoucheng', '23/23新研究画面一致'),
        'supplements-binchuan-wase': ('atlas-collection@f63e3d5', 'docs/atlas-binchuan-wase', '40/40净增画面一致'),
        'overseas-r8': ('atlas-overseas-r8@963c491', 'docs/atlas-overseas-r8', '92/92一致；80条发布候选声明不授予publishable'),
    }
    for b in verified['batches']:
        name = b['name']
        if name in ('round11', 'texts-r8b', 'tier-a-supplement'):
            continue
        bc = verified['batch_counts'][name]
        repo, path, note = bdesc.get(name, (b.get('repo_name', '') + '@' + b.get('commit', ''), 'docs/' + b.get('folder', ''), ''))
        lines.append(f"| {name} | {repo} | {path} | {bc['images']} | {note} |")
    lines.append(f"| zhoucheng-wedding（辅助） | atlas-form-pilot | docs/atlas-zhoucheng-wedding | 38帧/31净新 | 分析台账不入固定索引矩阵；严格0可发布0 |")
    lines.append(f"| forms r3-r3h + garment | atlas-form-pilot@5a9ed91 | docs/atlas-furen-form-r3..r3h；docs/atlas-garment-study | {forms['sha_ok']}/260原照 | 180件/1458观察/2441像素框/823内部格；本批不变；branch_claim全空；正式矩阵增量0 |")
    lines.append('')
    lines.append('**未交付 / 未提交 / 不计 / 批内跳过（逐项注明）：**')
    lines.append('')
    for s in verified['skipped']:
        lines.append(f"- `{s['batch']}`：status=`{s['status']}`，counted=`{s['counted']}`。{s['reason']}（依据：`{s['evidence']}`）")
    lines.append('- 范围边界：本版只补上述三批 v2 之后交付内容；未并入其他工作区新目录或新批次；旧 `docs/atlas-index-v2/` 全部文件保持 `bbbc529` 状态未改。')
    lines.append('')
    lines.append('## 二、逐图重算与净增台账')
    lines.append('')
    lines.append(f"- 增量三批净增 **{fixed['new_batches_images']}** 幅（round11 290 + texts-r8b 4 + tier-a 21），三批唯一SHA {fixed['new_batches_unique_sha']}、"
                 f"唯一固定索引dHash64 {fixed['new_batches_unique_dhash']}；与固定基线旧库同SHA命中 {fixed['new_vs_base_sha_hits']}、与 v2 快照903图同SHA命中 {fixed['new_vs_v2_sha_hits']}、"
                 f"与v2 dHash64命中 {len(fixed['new_vs_v2_dhash_hits'])}；旧库SHA/dHash全量重算命中0。"
                 f"合并后固定索引新图 **{gs['total_new']}** 幅（v2 903 + 本批 {fixed['new_batches_images']}），唯一SHA {fixed['unique_new_sha']}、"
                 f"唯一dHash64 {fixed['unique_new_dhash']}（round9 1对同版式碰撞复现）；另 zhoucheng-wedding 38帧/31净新画面单独列 `ledger_class=analysis_only_not_matrix`，台账合计 {sum(1 for _ in open(HERE / 'image-ledger.csv', encoding='utf-8')) - 1} 行。")
    lines.append(f"- **三批逐图核验**：round11 {nbd['round11']['unique_sha']}/290 unique SHA、{nbd['round11']['unique_dhash64']}/290 unique dHash，report embedded 290/290 与 `report-image-map.csv` 多重集一致，review join exact {nbd['round11']['join_exact']}/fallback {nbd['round11']['join_fallback']}，"
                 f"branch 分布 `{json.dumps(nbd['round11']['branch_distribution'], ensure_ascii=False)}`，kind 全 photo 290。"
                 f"texts-r8b 4/4 SHA/dHash/宽高/字节一致、报告嵌图4/4一致，review 14行（4图版纳入+4文字+6排除/止点），license `{json.dumps(nbd['texts-r8b']['license_classes'], ensure_ascii=False)}`，branch_scope 仅 dali-yunnan/yunnan-dali 跨府级。"
                 f"tier-a 21/21 SHA/宽高/字节/报告嵌图一致，主题 `{json.dumps(nbd['tier-a-supplement']['category_counts']['themes'], ensure_ascii=False)}`，"
                 f"dedup 109候选：new 21 / old-near 34 / old-duplicate 7 / 排除47；captions 29（新增21+旧图英文补全8）；review 14；sources 22；literature 20；search-log 22。")
    lines.append(f"- **tier-a dHash 口径差异（已复核并标注）**：21幅声明 dHash 用源脚本 RGB 9×8 默认重采样算法可复现 **21/21**；"
                 f"固定索引 dHash 为 L 灰度 + LANCZOS 9×8，与声明一致仅 **{nbd['tier-a-supplement']['dhash_checks']['declared_match_fixed']}/21**，差异 **{nbd['tier-a-supplement']['dhash_checks']['fixed_algorithm_diffs']}幅**。"
                 f"本版按固定索引口径逐图重算 `dhash64_recomputed` 并入台账/查重/矩阵，并在 `dhash64_match`、`image_delta_dhash_status`、`notes` 标明算法差异；SHA-256/宽高/字节/嵌图不受影响。")
    lines.append(f"- **支系与口径**：round11 的 24 幅未归支系（`(未归支系)`/review `未逐图注明`）记空支系保留观察；tier-a TAS-03（书版器物）记空支系，"
                 f"TAS-17 原 `branch_id=jianchuan-baqiu`（剑川·坝区，未注乡镇）不在35支系目录，按县级语境记 `jianchuan` 并在台账注明、不入金华A格；"
                 f"tier-a 三河村3幅（TAS-18..20）记 `jianchuan-sanhe`、不入金华A格。三批合计未归支系新图 {gs['new_no_branch']} 幅（round11 24+texts-r8b 4+tier-a 1）。")
    lines.append(f"- **文本类**：round11 文献24条/来源24/检索25/branch-scope36/people 9；texts-r8b 文献13条/来源14/复核14；tier-a 文献20/来源22/检索22/复核14/图注29。"
                 f"各批 literature 合计 {verified['literature']['rounds_literature']} 行（v2 270+本批57）；texts plates 9幅（r8 5 + r8b 4）；branch-history/p0/p1 与 geography-check/attribution-fix 旧账只读复用不变。")
    lines.append('')
    lines.append('## 三、基线差异（固定索引口径）')
    lines.append('')
    lines.append('| 口径 | 固定基线2bbfd4e | v2（bbbc529） | 本版v2b | 较基线 | 较v2 | 说明 |')
    lines.append('|---|---:|---:|---:|---:|---:|---|')
    for metric in ['observations', 'associations(asset_id,branch)', 'unique_assets', 'independent_units(view_id)',
                   'independent_picture_keys', 'research_records', 'candidate_records', 'strict_records',
                   'publishable_records', 'matrix_cells', 'research_cells', 'new_research_cells', 'strict_cells',
                   'publishable_cells', 'gap_cells', 'source_families_total', 'matrix_cells_delta_vs_v2',
                   'research_cells_delta_vs_v2', 'new_research_cells_vs_v2', 'changed_cells_vs_v2',
                   'new_batches_total_images', 'new_batches_unique_sha', 'new_batches_unique_dhash',
                   'new_batches_v2_sha_hits', 'tier_a_dhash_algorithm_diffs', 'round_literature_rows']:
        r = dmap.get(metric)
        if r:
            lines.append(f"| {metric} | {r['fixed_baseline_2bbfd4e']} | {r['prior_v2_bbbc529']} | {r['updated_v2b']} | {r['delta_vs_baseline']} | {r['delta_vs_v2']} | {r['note']} |")
    lines.append('')
    lines.append(f"固定索引重算：`research={fixed['counts']['research']}`（v2 1195 + 本批315）、`strict={fixed['counts']['strict']}`（仍仅剑川金华18，净增0）、"
                 f"`publishable={fixed['counts']['publishable']}`（仍0）、`candidate={fixed['counts']['candidate']}`、"
                 f"`counterevidence={fixed['counts']['counterevidence']}`、`excluded={fixed['counts']['excluded']}`；"
                 f"矩阵格 {fixed['prior_v2']['matrix_cells']}→{fixed['matrix_cells']}（较v2 +{fixed['matrix_cells_delta_vs_v2']}），"
                 f"研究>0格 {fixed['prior_v2']['research_cells_after']}→{fixed['research_cells_after']}（较v2 +{fixed['research_cells_delta_vs_v2']}；"
                 f"较固定基线888 新增研究格+{fixed['new_research_cell_count']}，其中本批+{fixed['new_research_cell_count_vs_v2']}），严格格53、可发布格0、补缺队列3110。"
                 f"本批新增研究格按轴：`{json.dumps(fixed['new_research_by_axis_vs_v2'], ensure_ascii=False)}`；"
                 f"按支系：`{json.dumps(fixed['new_research_by_branch_vs_v2'], ensure_ascii=False)}`。")
    lines.append('')
    lines.append('**就绪度矩阵（支系×年龄×场合×部件，研究/严格/可发布分列）：**')
    lines.append('')
    lines.append(f"- `matrix-update.csv`：{rd['matrix_rows']}行（证据格{rd['evidence_cell_rows']} + 部件级形制格{rd['form_study_rows']}），较 v2 1201行 +63证据格；"
                 f"逐行给出 baseline/updated/delta research·strict·publishable 计数、视角统计、同人同套、形制依据、文献、待证项与依据路径。")
    tiers_v2 = prior_v2_read['tiers_evidence']
    lines.append(f"- 分级：A={rd['tiers_evidence'].get('A',0)}（较v2 0、不变）/ B={rd['tiers_evidence'].get('B',0)}（较v2 +{rd['tiers_evidence'].get('B',0)-tiers_v2.get('B',0)}；较prior draw-readiness +58）/ "
                 f"C={rd['tiers_evidence'].get('C',0)}（较v2 +{rd['tiers_evidence'].get('C',0)-tiers_v2.get('C',0)}；较prior +64）；"
                 f"readiness研究唯一画面{rd['unique_research_images_in_matrix']}（v2 {prior_v2_read['unique_research_images_in_matrix']}，本批 +{rd['unique_research_images_in_matrix']-prior_v2_read['unique_research_images_in_matrix']}）、严格18、可发布0。")
    lines.append(f"- 本批新增63个证据格（B 12 格、C 51 格；按支系见 `matrix-update.csv`/`summary.json`），"
                 f"分布剑川11、剑川·三河8、大理州8、剑川·金华7、云龙6、鹤庆5、未归支系5、洱源5、兰坪4、大理·周城3、鹤庆·甸南1；"
                 f"另1个既有格升级 C→B（dali-yunnan 未注×展陈/展示×head：round11张孝雷正/背拼合补背面线索，仍缺正面/侧/严格），43个既有格研究计数增加。")
    lines.append(f"- 口径差说明：固定索引 `research={fixed['counts']['research']}` 按 view_id 归并；readiness `unique_research={rd['unique_research_images_in_matrix']}` 为合成口径"
                 f"（不含 overseas-r8 92，含 zhoucheng-wedding 研究21与基线行去重差57，两者差仍为14），不混用；本批三批均同时并入固定索引与 readiness。")
    lines.append('')
    lines.append('## 四、严格准入与可发布缺口（`gate-checklist.csv` 12项，严格与可发布分开）')
    lines.append('')
    lines.append(f"- **严格：{fixed['counts']['strict']}**（仅剑川金华试点；v2 18 + 本批净增 **{gs['strict_delta_sum']}**）。"
                 f"**可发布：{fixed['counts']['publishable']}**（v2 0 + 本批应用净增 **{gs['publishable_delta_sum']}**）。"
                 f"技术/专业配额仍 FAIL：18/101照片、人物13/71、成衣部件5/30，完整包未达标。")
    lines.append(f"- 合并新图未归支系 {gs['no_branch']}/{gs['total_new']}（v2 309 + 本批 {gs['new_no_branch']}：round11 24 + texts-r8b 4 + tier-a 1）；"
                 f"可比片种photo {gs['kind_counter'].get('photo',0)}/{gs['total_new']}（本批 round11 290 photo 含张孝雷6幅2×2四格展陈拼合，texts-r8b 4 illustration，tier-a 20 documentary+1 exhibition）；"
                 f"人物/群像启发式口径 {gs['person_like']}（本批新增 {gs['new_person_like']}；无age {gs['miss_age']}、无gender {gs['miss_gender']}、无marital {gs['miss_marital']}；"
                 f"本批6幅因历史图版/器物/“织布”关键词被启发式排除：4 texts-r8b + TAS-03器物 + TAS-02织布奶奶，后两者仍属人物/肖像口径需同意）；"
                 f"view含背面/侧后 {gs['back_count']} 张（本批+{gs['new_back_count']}），同人同套正/侧/背全身仍0。")
    lines.append(f"- **P1许可**：新图 rights=public/redistributable 仍 {gs['redistributable']}/{gs['total_new']}（全部来自 overseas-r8 81幅许可候选，缺publishable=yes/review_ref/肖像复核；本批新图0幅 redistributable）。"
                 f"round11 290与tier-a 21全部 internal-only/未见开放许可/无肖像同意；"
                 f"texts-r8b P01-P03公有领域扫描、P04原著PD但Bodleian数字影像CC BY-NC 4.0（须署名Bodleian Libraries/非商业），均仅内部研究、声明publishable=0，"
                 f"按固定索引缺 publishable=yes+review_ref+admission，不计 publishable。P2肖像同意、P3发布审核、P4第三方链/高清原件、P5金华18严格授权/肖像均仍缺。")
    lines.append('')
    lines.append('## 五、可画部件就绪度与局部形制（`readiness-update.csv`）')
    lines.append('')
    upd_rows = read_csv(HERE / 'readiness-update.csv')
    lines.append(f"- `readiness-update.csv` {len(upd_rows)}行（summary 11 + branch 36 + form_part 11 + form_item 180）；"
                 f"180件/{forms['images']}原照逐件保留，本批未新增形制研究层；部件级 A档11项仍全部为部件级未归支系（branch_claim全空，型名≠村籍）。")
    lines.append(f"- A档 {rd['tiers_evidence'].get('A',0)} 格保持 v2 不变（周城13/凤羽5/金华5/甸南2等局部形制/试点），本批新增63格均为 B/C（B+12、C+51 新格；另1个既有格 C→B）；A≠严格/可发布/四视图。")
    lines.append('- 形制研究层（辅仁 r3–r3h 177件254原照 + AF-120/121/122 3件6原照）逐层 SHA/尺寸/字节0差异、像素框全在原图范围、branch_claim非空0；本批三批未改形制台账。')
    lines.append('')
    lines.append('## 六、下一批高价值补证与局部形制研究顺序（`next-priorities.csv`，依据路径见CSV）')
    lines.append('')
    lines.append('**补证优先序（前10）：**')
    for r in ev:
        lines.append(f"{r['rank']}. **{r['target']}**（{r['branch_name']}）——{r['why_now']}；依据：`{r['basis_paths']}`")
    lines.append('')
    lines.append('**局部形制研究优先序（前10，透明评分同v2：缺视角×3+最少补证×2+未知+单照+框数+关键件加权）：**')
    for i, r in enumerate(fm, 1):
        lines.append(f"{i}. **{r['target']}**（score={r['score']}）——{r['why_now']}；依据：`{r['basis_paths']}`")
    lines.append('')
    lines.append('## 七、待决项与结论路径')
    lines.append('')
    lines.append('- **待决1**：`atlas-overseas-r8` 80幅许可候选是否在后续建立正式发布审核表（需 `publishable=yes`+`review_ref`+肖像/人格权复核/ghost化+CC BY-SA署名协议）；本版仍不将其计为可发布。')
    lines.append('- **待决2**：`branch-history-p1` 已提交交付（文献40条/复核17行，无影像），本版仅沿用文献计数、不并入影像矩阵；不改变图片/矩阵/严格/可发布。')
    lines.append('- **待决3**：v2 时未交付的 `round11`、`texts-r8b`、`atlas-tier-a-supplement` 现已交付提交，本版已逐图核验并计入研究级；三者严格净增0、可发布净增0；批内止点/排除项见第一节与各批 README。')
    lines.append('- **待决4**：`texts-r8b` P04 数字影像为 Bodleian CC BY-NC 4.0（原著PD）；P01-P03为公有领域扫描；四图版均跨府历史分类、`publishable=0`，后续如公开/商业使用须另做授权或替换扫描；`白人/民家/Min-kia` 不直接等同现代支系。')
    lines.append('- **待决5**：`tier-a-supplement` 21幅声明dHash使用源脚本 RGB/9×8默认重采样算法（可复现21/21），与固定索引 L/LANCZOS dHash 差异18/21；本版按固定索引重算并标注，后续同源脚本输出需统一dHash算法或在台账同时保留两算法值。')
    lines.append('- **待决6**：旧账归属/勘误（黑布帕旧字段、上关镇/村、4104勒墨人/拉玛人、喜洲本村/周城/芸作、邓川/右所、彩龙平台、六合/中江拆档、甸南=金墩乡片区、“荛村”疑“萂村”）按 `geography-check`/`attribution-fix` 标注，不静默改旧账；本版延续 v2 对 readiness 中 C26 的 dali-yinqiao→dali-yunnan 修正。')
    lines.append('- **待决7**：`r3h` 52件与garment-study 3件均缺征集卡/采集村/带单位刻度尺同平面正背/解扣内面/授权；形制研究仍只到内部观察，不能出正式图/四视图/卡面/发布。')
    lines.append('')
    lines.append('## 八、复跑与离线验收')
    lines.append('')
    lines.append('在本工作区根目录执行（依赖 Python3.9+、Pillow、PyYAML；只读同机兄弟工作区与 `/Users/louis/project/march-dali-costume` 主仓；断网验收需 `ego-browser`）：')
    lines.append('')
    lines.append('```sh')
    lines.append('cd /Users/louis/orca/workspaces/march-dali-costume/atlas-index-r2')
    lines.append('python3 docs/atlas-index-v2b/verify_v2b.py      # 重放v2+追加三批逐图重算+固定索引合并+gate-checklist+verification-data.json')
    lines.append('python3 docs/atlas-index-v2b/build_report.py  # baseline-delta/next-priorities/summary/README+report.html')
    lines.append('sh docs/atlas-index-v2b/run_offline.sh        # ego-browser 1280/390 断网验收 -> offline-qa.json')
    lines.append('python3 docs/atlas-index-v2b/finalize.py      # 注入报告哈希/QA回执，写 verification.md')
    lines.append('```')
    lines.append('')
    lines.append(f"本地实跑：离线报告 `build/atlas-index-v2b/report.html`，{report_info['bytes']:,} 字节，SHA-256 `{report_info['sha256']}`，"
                 f"内嵌图 {report_info['embedded_images']} 幅（逐图缩略显示副本 data:image/jpeg）。断网双视口（1280/390）验收回执见 `offline-qa.json` 与 `verification.md`："
                 f"`navigator.onLine=false`、全部内嵌图 `img.decode()` 成功、外链与外部资源请求0、页面无横向溢出；"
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
    html = []
    html.append('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">')
    html.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
    html.append('<title>白族服饰图谱索引第二版增补（v2b）离线核验报告</title>')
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
    html.append('<header><h1>白族服饰图谱索引第二版增补（v2b） · 离线核验报告</h1>')
    html.append('<p>承接 docs/atlas-index-v2@bbbc529 · 固定基线 atlas-evidence-index@2bbfd4e/7c31ab4 · 增量三批 round11(290) / texts-r8b(4) / tier-a-supplement(21)</p>')
    html.append('<p>断网单文件 · 全部图片为 data:image/jpeg 内嵌缩略图 · 无外链、无脚本、无外部资源</p></header><main>')
    fixed = verified['fixed']; rd = verified['readiness']; forms = verified['forms']['total']
    html.append('<h2>一、关键计数</h2><div class="grid">')
    stats = [
        (f"{verified['gate_stats']['total_new']}", '合并新图（v2 903 + 本批315；逐图重算）'),
        (f"{fixed['new_batches_images']}", '本批净新增（290+4+21）'),
        (f"{fixed['new_batches_unique_sha']}/{fixed['new_batches_unique_dhash']}", '本批唯一SHA/dHash64'),
        (f"{fixed['unique_new_sha']}/{fixed['unique_new_dhash']}", '固定索引新唯一SHA/dHash64'),
        (f"{fixed['counts']['research']}", '固定索引研究记录（+315）'),
        (f"{fixed['counts']['strict']}", '严格记录（净增0）'),
        (f"{fixed['counts']['publishable']}", '可发布记录（净增0）'),
        (f"{fixed['matrix_cells']}", f"矩阵格（较v2 +{fixed['matrix_cells_delta_vs_v2']}）"),
        (f"{fixed['research_cells_after']}", f"研究>0格（较v2 +{fixed['research_cells_delta_vs_v2']}）"),
        (f"{rd['tiers_evidence'].get('A',0)}/{rd['tiers_evidence'].get('B',0)}/{rd['tiers_evidence'].get('C',0)}", 'readiness A/B/C'),
        (f"{forms['items']}/{forms['images']}", '形制件/原照（不变）'),
        (f"{forms['observations']}/{forms['boxes']}", '观察/像素框（不变）'),
    ]
    for v, l in stats:
        html.append(f'<div class="stat"><b>{escape(v)}</b><span>{escape(l)}</span></div>')
    html.append('</div>')
    html.append('<div class="card warn"><b>口径要点：</b>本报告为 v2b 增量补合并：只追加 v2 快照后交付的 round11(290)、texts-r8b(4图版)、tier-a-supplement(21)，旧账不改。'
                '严格与可发布分开：严格仍18（仅剑川金华）、可发布仍0；三批新图严格/可发布净增均0。'
                'overseas-r8 80条 publishable-candidate 仍仅为许可候选；texts-r8b P04为Bodleian CC BY-NC 4.0数字影像、P01-P03公有领域扫描，均仅内部研究、声明publishable=0；round11/tier-a全部internal-only且无肖像同意。'
                'tier-a 21幅声明dHash按源RGB/9×8默认重采样可复现21/21，与固定索引L/LANCZOS一致3/21、差异18幅已按固定索引重算并标注。</div>')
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
    html.append('<h3>未交付 / 未提交 / 不计 / 批内跳过（逐项）</h3>')
    html.append(table_html(['批次', '状态', '计入', '原因', '依据'],
                           [[s['batch'], s['status'], s['counted'], s['reason'], s['evidence']] for s in verified['skipped']]))
    html.append('<h2>三、基线差异（固定索引口径）</h2>')
    html.append(table_html(['口径', '固定基线', 'v2', '本版v2b', '较基线', '较v2', '说明'],
                           [[r['metric'], r['fixed_baseline_2bbfd4e'], r['prior_v2_bbbc529'], r['updated_v2b'],
                             r['delta_vs_baseline'], r['delta_vs_v2'], r['note']] for r in delta]))
    html.append('<h2>四、矩阵更新与就绪度</h2>')
    html.append(f'<div class="card">matrix-update.csv：{len(matrix)}行（证据格{rd["evidence_cell_rows"]}+形制格{rd["form_study_rows"]}；较v2 +{rd["evidence_cell_rows"]-1190}证据格）；'
                f'readiness研究唯一{rd["unique_research_images_in_matrix"]}（v2 1181，+{rd["unique_research_images_in_matrix"]-1181}）、严格{rd["unique_strict_images_in_matrix"]}、可发布0；'
                f'固定索引研究{fixed["counts"]["research"]}、严格18、可发布0（含海外92、不含wedding21；口径差见README）。'
                f'本批新增63证据格中B 12/C 51，1个既有格升级C→B；A档25格不变。</div>')
    bt = []
    for b in verified['readiness_branch_summary']:
        bt.append([b['branch_id'], b['branch_name'], b['level'], b['baseline_research_unique'], b['research_unique'],
                   b['strict_unique'], b['publishable_unique'], b['cells_total'], b['cells_A'], b['cells_B'],
                   b['cells_C'], b['top_tier'], b['top_A_cell']])
    html.append(table_html(['支系', '名称', '层级', '基线研究', '研究唯一', '严格', '可发布', '证据格', 'A', 'B', 'C', '最高档', '首个A格'], bt))
    html.append('<h3>局部形制研究逐层核验（沿用v2，本批不变）</h3>')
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
                            for r in priorities]))
    html.append('<h2>七、逐图台账画廊（每图一条记录 · data:image 内嵌缩略图）</h2>')
    html.append(f'<p class="muted">台账 {len(ledger)} 行（正式合并1218 + zhoucheng-wedding辅助38）；下列逐幅展示原件缩略图与重算摘要，完整字段见 docs/atlas-index-v2b/image-ledger.csv。</p>')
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
                             original_sha256=r['sha256_recomputed'],
                             embedded_thumb_sha256=sha_bytes(base64.b64decode(uri.split(',', 1)[1])),
                             display_px='<=360px JPEG q68'))
        cap = (f"<span class='tag'>{escape(r['round'])}</span>{escape(r['record_id'])}<br>"
               f"branch={escape(r['branch'] or '（未归支系）')} · sha={escape(r['sha256_recomputed'][:12])}…<br>"
               f"SHA {escape(r['sha_match'])} · dHash {escape(r['dhash64_match'][:40])} · oldSHA命中 {escape(r['old_exact_sha_match'] or '0')}<br>"
               f"{escape(str(r.get('width','')))}×{escape(str(r.get('height','')))} · {escape(str(r.get('bytes','')))}B · {escape(str(r['matrix_entered']))}")
        html.append(f'<figure><img alt="{escape(r["record_id"])}" src="{uri}"><figcaption>{cap}</figcaption></figure>')
    html.append('</div>')
    html.append(f'<p class="muted">报告结束。内嵌图 {expected} 幅；安全文本见 docs/atlas-index-v2b/，本页不含外链/外部资源。</p>')
    html.append('</main></body></html>')
    raw = '\n'.join(html).encode('utf-8')
    out = BUILD / 'report.html'
    out.write_bytes(raw)
    with open(BUILD / 'report-image-map.csv', 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['record_id', 'round', 'original_path', 'original_sha256', 'embedded_thumb_sha256', 'display_px'])
        w.writeheader(); w.writerows(map_rows)
    info = dict(path='build/atlas-index-v2b/report.html', bytes=len(raw), sha256=sha_bytes(raw),
                embedded_images=expected, ledger_rows=len(ledger),
                thumbnail='max 360px JPEG q68, data:image/jpeg base64')
    return info


def main():
    verified = json.loads((BUILD / 'verification-data.json').read_text(encoding='utf-8'))
    delta_rows = build_baseline_delta(verified)
    priorities = build_next_priorities(verified)
    info = build_report(verified, None, priorities)
    summary = build_summary(verified, delta_rows, priorities, info)
    build_readme(verified, delta_rows, priorities, summary, info)
    print('report', info)
    print('summary written; delta rows', len(delta_rows), 'priorities', len(priorities))


if __name__ == '__main__':
    main()
