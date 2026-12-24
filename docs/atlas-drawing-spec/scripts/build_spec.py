# -*- coding: utf-8 -*-
"""渲染四张 CSV 与单文件离线报告。
用法：python3 docs/atlas-drawing-spec/scripts/build_spec.py
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import spec_lib as S      # noqa: E402
import spec_content as C  # noqa: E402

OUT = HERE.parent
DOCS = OUT
IDX = OUT.parent
WS_ROOT = IDX.parent

STATUS_DRAW = '可试画'
STATUS_BLANK = '必须留空'


def q(text):
    return (text or '').replace('\r', ' ').replace('\n', ' ').strip()


def write_csv(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(header)
        for r in rows:
            w.writerow([q(str(r.get(h, ''))) for h in header])
    return len(rows)


def build():
    prof = S.cells_profile()
    by_id = {}
    for c in prof:
        by_id[c['cell_id']] = c

    errors = []
    # 1. 格集合一致
    if set(by_id) != set(C.CELLS):
        errors.append('格集合不一致：profile=%s content=%s' % (sorted(by_id), sorted(C.CELLS)))

    # 2. 锚点必须在格内且为影像
    for cid, spec in C.CELLS.items():
        cell = by_id.get(cid)
        if not cell:
            continue
        ids = {r['record_id']: r for r in cell['records']}
        for it in spec['items']:
            for a in it['anchors']:
                if a not in ids:
                    errors.append('%s %s 锚点不在格内: %s' % (cid, it['item'], a))
                elif ids[a]['kind'] not in S.IMAGE_KINDS:
                    errors.append('%s %s 锚点为非影像: %s (%s)' % (cid, it['item'], a, ids[a]['kind']))
    if errors:
        print('\n'.join(errors))
        raise SystemExit(1)

    # ---------- drawing-tasks.csv ----------
    task_header = [
        'task_id', 'cell_id', 'matrix_row_id', 'branch_id', 'branch_name', 'age_group', 'occasion',
        'matrix_part', 'matrix_part_label', 'draw_item', 'status', 'evidence_mode', 'cell_verdict',
        'anchor_records', 'anchor_count', 'view_cover', 'part_visible_in_photo',
        'pixel_box_own', 'pixel_box_ref', 'proportion_ref', 'color_pattern_basis',
        'blank_fields', 'style_format', 'gate_unmet', 'forbidden_invention',
        'basis_paths', 'status_flag',
    ]
    # matrix_row_id 映射：按 (branch, age, occasion, part) 取 matrix-update 的 A 证据格
    import csv as _csv
    mrows = list(_csv.DictReader(open(IDX / 'atlas-index-v2b/matrix-update.csv', encoding='utf-8')))
    mrow = {}
    for r in mrows:
        if r['tier'] == 'A' and r['row_kind'] == 'evidence_cell':
            mrow[(r['branch_id'], r['age_group'], r['occasion'], r['part'])] = r['row_id']

    tasks = []
    blank_rows = []
    tid = 0
    bid = 0
    for cid in sorted(C.CELLS):
        spec = C.CELLS[cid]
        cell = by_id[cid]
        mr = mrow.get((cell['branch'], cell['age'], cell['occasion'], cell['part']), '')
        for it in spec['items']:
            tid += 1
            task_id = 'DT-%03d' % tid
            ids = {r['record_id']: r for r in cell['records']}
            anchors = it['anchors']
            anchor_str = '; '.join('%s[%s]' % (a, '/'.join(ids[a]['view_tags']) or ids[a]['view']) for a in anchors)
            blank_ids = []
            for (field, kind, reason, unlock) in it['blanks']:
                bid += 1
                blank_ids.append('BF-%03d' % bid)
                blank_rows.append(dict(
                    blank_id='BF-%03d' % bid, cell_id=cid, task_id=task_id, branch_name=cell['branch_name'],
                    age_group=cell['age'], occasion=cell['occasion'], matrix_part=cell['part'],
                    draw_item=it['item'], blank_field=field, blank_kind=kind,
                    must_blank='是' if it['status'] == STATUS_BLANK else '否',
                    reason=reason, evidence_gap='该格无对应锚点照片可见该结构' if it['status'] == STATUS_BLANK else '锚点照片存在但该细项不可见/未测',
                    unlock_condition=unlock,
                    affects='整格（该绘制项整体不成图）' if it['status'] == STATUS_BLANK else '仅该细项（其余可见部分可试画）',
                ))
            gate = spec['gate']
            style = spec.get('layout', C.LAYOUT_FIGURE)
            note = spec.get('layout_note', '')
            tasks.append(dict(
                task_id=task_id, cell_id=cid, matrix_row_id=mr,
                branch_id=cell['branch'], branch_name=cell['branch_name'],
                age_group=cell['age'], occasion=cell['occasion'],
                matrix_part=cell['part'], matrix_part_label=cell['part_label'],
                draw_item=it['item'], status=it['status'],
                evidence_mode=spec['mode'], cell_verdict=spec['verdict'],
                anchor_records=anchor_str, anchor_count=len(anchors),
                view_cover='格内视角：%s（干净视角已剔群像；无严格四视图）' % cell['views_summary'],
                part_visible_in_photo=it['pos'],
                pixel_box_own='无（本格未做逐图部件像素标注）',
                pixel_box_ref=it['ref'],
                proportion_ref=it['prop'],
                color_pattern_basis=spec['color_basis'] + ('｜' + spec['color_basis_extra'] if spec.get('color_basis_extra') else ''),
                blank_fields='; '.join('%s[%s]' % ('BF-%03d' % (bid - len(it['blanks']) + i + 1), f[0]) for i, f in enumerate(it['blanks'])),
                style_format=style + ('｜' + note if note else ''),
                gate_unmet=gate,
                forbidden_invention=spec['forbidden'],
                basis_paths='docs/atlas-index-v2b/matrix-update.csv; docs/atlas-index-v2b/image-ledger.csv; docs/atlas-draw-readiness/readiness.md',
                status_flag='provisional' if spec['mode'] in ('partial_visible', 'object_flat_local') else ('representative' if spec['mode'] == 'composite_verified' else 'not_drawable'),
            ))

    n_tasks = write_csv(OUT / 'drawing-tasks.csv', task_header, tasks)

    blank_header = ['blank_id', 'cell_id', 'task_id', 'branch_name', 'age_group', 'occasion', 'matrix_part',
                    'draw_item', 'blank_field', 'blank_kind', 'must_blank', 'reason', 'evidence_gap',
                    'unlock_condition', 'affects']
    n_blank = write_csv(OUT / 'blank-fields.csv', blank_header, blank_rows)

    # ---------- proportion-refs.csv ----------
    prop_header = ['pr_id', 'cell_id', 'scope', 'object', 'source', 'method', 'reference_points',
                   'values', 'status', 'usable_for', 'limits', 'basis_path']
    prows = []
    for pid, p in sorted(C.PROPS.items(), key=lambda x: int(x[0].split('-')[1])):
        prows.append(dict(pr_id=pid, cell_id=p['cell'], scope=p['scope'], object=p['object'], source=p['source'],
                          method=p['method'], reference_points=p['points'], values=p['values'],
                          status=p['status'], usable_for=p['usable'], limits=p['limits'], basis_path=p['basis']))
    n_prop = write_csv(OUT / 'proportion-refs.csv', prop_header, prows)

    # ---------- sources.csv ----------
    src_header = ['source_id', 'class', 'title', 'path_or_url', 'used_for_cells', 'evidence_tier',
                  'access', 'caveat']
    srows = []

    def add(sid, cls, title, path, used, tier, access, caveat):
        srows.append(dict(source_id=sid, **{'class': cls, 'title': title, 'path_or_url': path,
                                            'used_for_cells': used, 'evidence_tier': tier,
                                            'access': access, 'caveat': caveat}))

    add('S-IDX-01', '索引', 'A 档 25 格固定索引 matrix-update.csv', 'docs/atlas-index-v2b/matrix-update.csv',
        '全部 25 格', 'A（证据格）', '内部', '只读；不得改 tier 与计数')
    add('S-IDX-02', '台账', '影像台账 image-ledger.csv', 'docs/atlas-index-v2b/image-ledger.csv',
        '全部 25 格（原件路径/宽高/许可）', 'A', '内部', '原件在忽略目录，报告不内嵌图')
    add('S-READ-01', '分档', 'A/B/C 绘图准入 readiness.md', 'docs/atlas-draw-readiness/readiness.md',
        '全部 25 格（可画内容/必须留空/style per evidence_mode）', 'A', '内部', '只读')
    add('S-READ-02', '分档', '逐格准入表 readiness.csv', 'docs/atlas-draw-readiness/readiness.csv',
        '25 格分档核对', 'A', '内部', 'branch 级计数与矩阵一致')
    add('S-STD-03', '标准', '03 证据规则', '00-standards/03-evidence.md', '全部', '—', '内部', '')
    add('S-STD-08', '标准', '08 新风格准入', '00-standards/08-styles.md', '版式/风格', '—', '内部', '')
    add('S-STD-12', '标准', '12 照片优先', '00-standards/12-photo-first.md', '全部', '—', '内部', '')
    add('S-STD-13', '标准', '13 比例表', '00-standards/13-proportion-sheet.md', '比例方法', '—', '内部', '')
    add('S-STD-16', '标准', '16 主件四视图', '00-standards/16-three-views.md', '版式/四视图门槛', '—', '内部', '')
    add('S-GARM-01', '形制研究', 'garment-study observations.json（AF-120/121/122 平铺部件框与 W/H）',
        'atlas-form-pilot/docs/atlas-garment-study/observations.json', 'A03/A04/A07/A11', 'A（同支系器物）', '内部',
        '型名≠采集村；尺条不可校准')
    add('S-FUREN-B', '形制研究', '辅仁头饰 observations r3b（头帕/童帽平铺框）',
        'atlas-form-pilot/docs/atlas-furen-form-r3b/observations.json', 'A14/A19/A21 定位法参照', 'B（非本格）', '内部',
        '只作边缘定位法参照，不得当本格形制')
    add('S-FUREN-C', '形制研究', '辅仁上衣/领褂 observations r3c', 'atlas-form-pilot/docs/atlas-furen-form-r3c/observations.json',
        'A15/A16/A22/A23 定位法参照', 'B（非本格）', '内部', '同上；型名与采集村无关')
    add('S-FUREN-G', '形制研究', '辅仁织物 observations r3g', 'atlas-form-pilot/docs/atlas-furen-form-r3g/observations.json',
        'A20 纹样单元定位法参照', 'B（非本格）', '内部', '扎染/条纹土布为其他支系器物')
    add('S-FUREN-H', '形制研究', '辅仁织物 observation 补', 'atlas-form-pilot/docs/atlas-furen-form-r3h/observations.json',
        'A20 参照', 'B（非本格）', '内部', '')
    add('S-ZW', '影像', '周城实婚 Z23 组 figures.tsv', 'atlas-form-pilot/docs/atlas-zhoucheng-wedding/figures.tsv',
        'A01/A02/A05/A06/A08/A09/A10/A12/A13', 'A（同场次实拍）', '仅内部研究（无再分发许可）',
        '同场次非同套全件；双人同框需逐图判主体可见')
    add('S-R4', '影像', '甸南/周城报道 round4 evidence.csv', 'atlas-collection/docs/atlas-collection-round4/evidence.csv',
        'A01/A06/A19', 'C（可在链接涉权）', '仅内部研究', '报道段述可引原文，但报道图不可当馆藏级证据')
    add('S-R7', '影像', '周城新娘/新郎展陈+展演 round7 evidence.csv',
        'atlas-collection-r7/docs/atlas-collection-round7/evidence.csv', 'A02/A06/A08/A09', 'C', '仅内部研究',
        '展演(staged)不得当实婚形制')
    add('S-R8', '影像', '凤羽老年 round8 evidence.csv', 'atlas-collection/docs/atlas-collection-round8/evidence.csv',
        'A14-A18', 'C（原刊未逐图署名）', '仅内部研究', '无逐图题注，人物—图序绑定仅部分成立')
    add('S-BASE', '影像', '基线严格证据 evidence.csv（金华 strict 4 图 / 甸南 strict 侧面等）',
        'atlas-evidence-index/build/atlas-index-continuation/evidence.csv', 'A19/A21-A25', 'A（strict）', '仅内部研究',
        'strict 仅表示照片质量与主体清楚，不含可发布许可')
    add('S-DZ-TXT', '馆卡', '甸南周城型 image-delta.csv（DZ-xi-10 / DZ-yi11-05 等）',
        'atlas-form-pilot/docs/atlas-diannan-zhoucheng/image-delta.csv', 'A20', 'B', '仅内部研究', '俯拍投影')
    add('S-OBJ-DN', '文献物件', '甸南物件尺寸 ODN-HAT-01/02、ODN-SCARF-01（B 级）',
        'atlas-collection-r7/02-form/proportions（经 readiness_core load_dimensions）', 'A19/A20', 'B', '内部',
        '测点未著录；比值不得当人体比例')
    add('S-OBJ-ZC', '馆卡/尺寸', '周城型器物尺寸 OZC-*（含新娘塔形帽 40/15cm，级 C）',
        'atlas-collection-r7/02-form/proportions', 'A01/A03/A04/A07/A11', 'B/C', '内部', '级 C 项不得当锚点比例')
    add('S-LIT', '文献', '支系史文献（MUS-09/MUS-12/MUS-05/MUS-01/MUS-13/CON-15/CON-19/FOL-07/ACG-09/CON-12）',
        'docs/atlas-index-v2b（经 readiness_core load_literature）', '全部 25 格（颜色/纹样原文）', 'B', '内部',
        '只可引原文定「有哪些色/件」，不得补形制、不得补色号')
    add('S-GATE', '门槛', 'gate-checklist.csv', 'docs/atlas-index-v2b/gate-checklist.csv', '全部门槛判定', 'A', '内部', '')
    add('S-NEXT', '优先级', 'next-priorities.csv', 'docs/atlas-index-v2b/next-priorities.csv', 'A21-A25 缺尺寸', 'A', '内部', '')

    n_src = write_csv(OUT / 'sources.csv', src_header, srows)

    # ---------- 统计 ----------
    cell_verdict = {cid: C.CELLS[cid]['verdict'] for cid in C.CELLS}
    drawable_cells = [c for c in cell_verdict if '可试画' in cell_verdict[c]]
    blank_cells = [c for c in cell_verdict if '必须留空' in cell_verdict[c]]
    stats = dict(
        n_cells=len(C.CELLS), n_drawable=len(drawable_cells), n_blank=len(blank_cells),
        drawable=drawable_cells, blank=blank_cells,
        n_tasks=n_tasks, n_blank_rows=n_blank, n_prop=n_prop, n_src=n_src,
        tasks_draw=sum(1 for t in tasks if t['status'] == STATUS_DRAW),
        tasks_blank=sum(1 for t in tasks if t['status'] == STATUS_BLANK),
        blank_kinds=Counter(b['blank_kind'] for b in blank_rows),
        modes=Counter(C.CELLS[c]['mode'] for c in C.CELLS),
        by_branch=Counter(by_id[c]['branch_name'] for c in C.CELLS),
    )
    (WS_ROOT / 'build/atlas-drawing-spec/stats.json').write_text(json.dumps(stats, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(stats, ensure_ascii=False, indent=1))
    return tasks, blank_rows, by_id, stats


if __name__ == '__main__':
    build()
