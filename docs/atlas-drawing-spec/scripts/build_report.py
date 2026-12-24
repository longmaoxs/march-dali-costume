# -*- coding: utf-8 -*-
"""生成单文件离线报告（无图、无脚本、无外链），并输出 verification 用数据。
产出：build/atlas-drawing-spec/report.html 与 build/atlas-drawing-spec/verification-data.json
"""
import csv
import html
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import spec_lib as S      # noqa: E402
import spec_content as C  # noqa: E402
import build_spec as B    # noqa: E402

OUT = HERE.parent                    # docs/atlas-drawing-spec
IDX = OUT.parent                     # docs
WS = IDX.parent                      # atlas-index-r2
BUILD = WS / 'build/atlas-drawing-spec'

CSS = """
:root{--ink:#1c1c1c;--mut:#666;--line:#d8d8d8;--bg:#fbfaf7;--card:#fff;
--ok:#1d7a4f;--blank:#a3342c;--warn:#8a6a1f}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.65 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
.wrap{max-width:1080px;margin:0 auto;padding:28px 20px 64px}
h1{font-size:22px;line-height:1.3;margin:0 0 6px}
h2{font-size:17px;margin:36px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:15px;margin:18px 0 6px}
p{margin:8px 0}
.sub{color:var(--mut);font-size:13px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(112px,1fr));gap:10px;margin:16px 0 4px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px}
.kpi b{display:block;font-size:22px;line-height:1.2}
.kpi span{font-size:12px;color:var(--mut)}
.bar{margin:6px 0}
.bar div{display:flex;align-items:center;gap:8px;font-size:13px;margin:3px 0}
.bar .track{flex:1 1 auto;min-width:60px;height:9px;background:#ece9e2;border-radius:5px;overflow:hidden}
.bar .fill{display:block;height:100%;background:var(--blank);border-radius:4px}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;
padding:14px 16px;margin:14px 0}
.card.draw{border-left:4px solid var(--ok)}
.card.blank{border-left:4px solid var(--blank)}
.t{width:100%;border-collapse:collapse;font-size:13px;margin:8px 0 2px;table-layout:fixed}
.t th,.t td{border-bottom:1px solid #eee;padding:6px 8px;text-align:left;vertical-align:top}
.t th{background:#f4f2ec;font-weight:600}
.tw{overflow-x:auto;max-width:100%}
.ov{min-width:900px}
.dt{min-width:1000px}
.dp{min-width:980px}
.tag{display:inline-block;white-space:nowrap;font-size:12px;padding:1px 7px;border-radius:10px;border:1px solid var(--line)}
.tag.ok{color:var(--ok);border-color:#b9ddc9}
.tag.blank{color:var(--blank);border-color:#e6c2bd}
.tag.sec{color:var(--warn);border-color:#e0d3ae}
.code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px;
overflow-wrap:anywhere;word-break:break-word}
.kv{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:13px;margin:4px 0}
.kv i{color:var(--mut);font-style:normal}
ul{margin:6px 0 6px 20px;padding:0}
li{margin:4px 0}
.note{background:#f5f2ea;border:1px solid #e6dfcc;border-radius:6px;padding:10px 12px;font-size:13px}
.foot{margin-top:36px;color:var(--mut);font-size:12px;border-top:1px solid var(--line);padding-top:10px}
@media (max-width:560px){
 .wrap{padding:18px 14px 48px}
 h1{font-size:19px} h2{font-size:16px}
 .kpi b{font-size:19px}
 .t{font-size:12.5px}
 .tw{border:1px solid #eee;border-radius:6px;padding:0 2px}
}
"""


def e(s):
    return html.escape(str(s if s is not None else ''))


def bars(counter, total_label='项'):
    if not counter:
        return ''
    top = max(counter.values())
    out = ['<div class="bar">']
    for k, v in counter.most_common():
        pct = max(2, int(round(v * 100 / top)))
        out.append('<div><span style="flex:0 0 108px">%s</span>'
                   '<span class="track"><span class="fill" style="width:%d%%"></span></span>'
                   '<span style="flex:0 0 44px;text-align:right">%d %s</span></div>' % (e(k), pct, v, total_label))
    out.append('</div>')
    return ''.join(out)


LABELS = [('front', '正面'), ('back', '背面'), ('side', '侧面'), ('oblique', '斜侧'),
          ('detail', '局部特写'), ('top', '俯拍'), ('multi', '多视'), ('group', '群像')]


def layer_structure(va):
    parts = []
    for key, label in LABELS:
        n = va.get(key, 0)
        if label == '群像':
            parts.append('群像 %d 张（已剔出干净视角）' % n)
        else:
            parts.append('%s %s' % (label, ('%d 张' % n) if n else '缺'))
    known = {k for k, _ in LABELS}
    for k, n in va.items():
        if k not in known:
            parts.append('%s %d 张' % (k, n))
    return '；'.join(parts)


def main():
    tasks = list(csv.DictReader(open(OUT / 'drawing-tasks.csv', encoding='utf-8')))
    blanks = list(csv.DictReader(open(OUT / 'blank-fields.csv', encoding='utf-8')))
    props = list(csv.DictReader(open(OUT / 'proportion-refs.csv', encoding='utf-8')))
    srcs = list(csv.DictReader(open(OUT / 'sources.csv', encoding='utf-8')))
    stats = json.loads((BUILD / 'stats.json').read_text(encoding='utf-8'))
    prof = {c['cell_id']: c for c in S.cells_profile()}

    tasks_by_cell = {}
    for t in tasks:
        tasks_by_cell.setdefault(t['cell_id'], []).append(t)
    blanks_by_cell = {}
    for b in blanks:
        blanks_by_cell.setdefault(b['cell_id'], []).append(b)

    h = []
    A = h.append
    A('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">')
    A('<meta name="viewport" content="width=device-width,initial-scale=1">')
    A('<title>大理白族服饰图鉴 · A 档 25 格绘图任务书与留空清单</title>')
    A('<style>%s</style></head><body><div class="wrap">' % CSS)
    A('<h1>A 档 25 格 · 绘图任务书与留空清单</h1>')
    A('<p class="sub">依据 <span class="code">docs/atlas-index-v2b</span> 固定索引（A 档证据格 25 个）与 '
      '<span class="code">docs/atlas-draw-readiness</span> 的 A/B/C 绘图准入分档逐格撰写。'
      '本报告只写任务书与留空项，<b>不画图、不改动旧索引、不嵌入任何照片</b>；原照留在忽略目录，报告为纯文本离线件。</p>')

    A('<div class="kpis">')
    for num, lab in [(stats['n_cells'], 'A 档格（总）'), (stats['n_drawable'], '可试画格'),
                     (stats['n_blank'], '必须留空格'), (stats['n_tasks'], '绘制任务行'),
                     (stats['n_blank_rows'], '留空字段'), (stats['n_prop'], '比例参照条'),
                     (stats['n_src'], '来源登记')]:
        A('<div class="kpi"><b>%s</b><span>%s</span></div>' % (num, lab))
    A('</div>')

    A('<div class="note"><b>口径三条</b><br>'
      '1) 「可试画」= 该绘制项至少在一张锚点照片上真实可见，且能看到布怎么叠、边怎么翻；<br>'
      '2) 「必须留空」= 该格无锚点照片可见该结构，或只有馆卡/文献/报道文字提到；<b>文字不得替代照片</b>（12 号规范）；<br>'
      '3) 不得以外观补写：看不出的一律留空，不画中性替代、不按「常理应该是」补层数、补背面、补颜色。</div>')

    A('<h2>一、留空原因分布</h2>')
    A('<p class="sub">共 %d 条留空字段。占比条以最大类为满格。</p>' % stats['n_blank_rows'])
    A(bars(Counter(stats['blank_kinds']), '条'))
    A('<p class="sub">另一维：按格计，必须留空的整格为 %s（%s）。其余格的留空为「细项级」——'
      '可见主体可试画，被遮/未测的细项逐条留空。</p>' % (len(stats['blank']), '、'.join(stats['blank'])))

    A('<h2>二、25 格一览</h2>')
    A('<p class="sub">顺序按索引固定顺序：周城 13 → 凤羽 5 → 甸南 2 → 金华 5。图层结构列只统计干净视角（群像已单列剔出）。</p>')
    A('<div class="tw"><table class="t ov">'
      '<colgroup><col style="width:58px"><col style="width:104px"><col style="width:58px">'
      '<col style="width:66px"><col style="width:100px"><col style="width:122px">'
      '<col style="width:106px"><col style="width:250px"><col style="width:46px"></colgroup>'
      '<tr><th>格</th><th>支系</th><th>年龄</th><th>场合</th><th>部件</th>'
      '<th>判定</th><th>准入模式</th><th>图层结构</th><th>任务行</th></tr>')
    for cid in sorted(C.CELLS):
        cell = prof[cid]
        sp = C.CELLS[cid]
        cls = 'ok' if '可试画' in sp['verdict'] else 'blank'
        A('<tr><td class="code">%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td>'
          '<td><span class="tag %s">%s</span></td><td class="code">%s</td><td>%s</td><td>%d</td></tr>' % (
              cid, e(cell['branch_name']), e(cell['age']), e(cell['occasion']),
              e(cell['part_label']), cls, e(sp['verdict']), e(sp['mode']),
              e(layer_structure(cell['views_all'])), len(tasks_by_cell.get(cid, []))))
    A('</table></div>')

    A('<h2>三、逐格任务书</h2>')
    for cid in sorted(C.CELLS):
        cell = prof[cid]
        sp = C.CELLS[cid]
        cls = 'draw' if '可试画' in sp['verdict'] else 'blank'
        A('<div class="card %s">' % cls)
        A('<h3><span class="code">%s</span> · %s / %s / %s · %s</h3>' % (
            cid, e(cell['branch_name']), e(cell['age']), e(cell['occasion']), e(cell['part_label'])))
        A('<div class="kv"><span><i>判定</i> %s</span><span><i>准入</i> <span class="code">%s</span></span>'
          '<span><i>矩阵行</i> <span class="code">%s</span></span></div>' % (
              e(sp['verdict']), e(sp['mode']), e(tasks_by_cell.get(cid, [{}])[0].get('matrix_row_id', ''))))
        A('<p><b>为什么这样判：</b>%s</p>' % e(sp['reason']))
        A('<p><b>图层结构：</b>%s</p>' % e(layer_structure(cell['views_all'])))
        A('<p><b>颜色与纹样原文依据：</b>%s%s</p>' % (
            e(sp['color_basis']), ('<br><b>补注：</b>' + e(sp['color_basis_extra'])) if sp.get('color_basis_extra') else ''))
        A('<div class="tw"><table class="t dt">'
          '<colgroup><col style="width:84px"><col style="width:64px"><col style="width:172px">'
          '<col style="width:216px"><col style="width:220px"><col style="width:82px"><col style="width:162px"></colgroup>'
          '<tr><th>绘制项</th><th>状态</th><th>锚点（记录 id[视角]）</th>'
          '<th>在照片里的可见位置</th><th>本格像素框 / 形制参照框</th><th>比例参照</th><th>留空字段</th></tr>')
        for t in tasks_by_cell.get(cid, []):
            tag = 'ok' if t['status'] == '可试画' else 'blank'
            row_blanks = [b for b in blanks_by_cell.get(cid, []) if b['task_id'] == t['task_id']]
            bl = '<br>'.join('· %s <i>(%s)</i>' % (e(b['blank_field']), e(b['blank_kind'])) for b in row_blanks) or '无'
            A('<tr><td>%s</td><td><span class="tag %s">%s</span></td><td class="code">%s</td><td>%s</td>'
              '<td><b>本格：</b>%s<br><b>参照：</b>%s</td><td class="code">%s</td><td>%s</td></tr>' % (
                  e(t['draw_item']), tag, e(t['status']), e(t['anchor_records']) or '—', e(t['part_visible_in_photo']),
                  e(t['pixel_box_own']), e(t['pixel_box_ref']), e(t['proportion_ref']), bl))
        A('</table></div>')
        A('<p><b>绘图风格与版式：</b>%s</p>' % e(sp['layout'] + ('｜' + sp['layout_note'] if sp.get('layout_note') else '')))
        A('<p><b>进入正式绘制的门槛未满足项：</b>%s</p>' % e(sp['gate']))
        A('<p><b>禁止补写：</b>%s</p>' % e(sp['forbidden']))
        A('</div>')

    A('<h2>四、比例参照（proportion-refs.csv）</h2>')
    A('<p class="sub">H 定义一律取头宽（两耳外缘）；只允同图同框量到主件，禁跨照片拼比值（13 号规范）。'
      '已测者为像素长宽比或馆卡 cm，未测者只登记方法与所需参考点。</p>')
    A('<div class="tw"><table class="t dp">'
      '<colgroup><col style="width:56px"><col style="width:66px"><col style="width:210px">'
      '<col style="width:280px"><col style="width:150px"><col style="width:90px"><col style="width:200px"></colgroup>'
      '<tr><th>id</th><th>适用格</th><th>参照对象</th><th>方法/所需参考点</th>'
      '<th>数值</th><th>状态</th><th>可用层级与限制</th></tr>')
    for p in props:
        A('<tr><td class="code">%s</td><td class="code">%s</td><td>%s</td><td>%s<br><b>参考点：</b>%s</td>'
          '<td>%s</td><td>%s</td><td>%s<br><b>限制：</b>%s</td></tr>' % (
              e(p['pr_id']), e(p['cell_id']), e(p['object']), e(p['method']), e(p['reference_points']),
              e(p['values']), e(p['status']), e(p['usable_for']), e(p['limits'])))
    A('</table></div>')

    A('<h2>五、来源登记（sources.csv）</h2>')
    A('<div class="tw"><table class="t dp">'
      '<colgroup><col style="width:78px"><col style="width:66px"><col style="width:250px">'
      '<col style="width:300px"><col style="width:120px"><col style="width:150px"></colgroup>'
      '<tr><th>id</th><th>类别</th><th>来源</th><th>路径</th>'
      '<th>用于</th><th>层级/许可</th></tr>')
    for s in srcs:
        A('<tr><td class="code">%s</td><td>%s</td><td>%s</td><td class="code">%s</td><td class="code">%s</td>'
          '<td>%s<br>%s</td></tr>' % (e(s['source_id']), e(s['class']), e(s['title']), e(s['path_or_url']),
                                       e(s['used_for_cells']), e(s['evidence_tier']), e(s['access'])))
    A('</table></div>')

    A('<h2>六、本报告不做什么</h2>')
    A('<ul>'
      '<li>不画任何图，也不产出可发布的成图；绘图执行在后续放行后另行启动。</li>'
      '<li>不内嵌、不外链任何照片或图版：报告为纯文本离线件，原照仅留在忽略目录。</li>'
      '<li>不改动 <span class="code">docs/atlas-index-v2b</span> 与 <span class="code">docs/atlas-draw-readiness</span> 的任何既有文件。</li>'
      '<li>不把 A 档画成「严格/可发布/四视图齐」：A 档只表示可进入局部形制研究与绘图试点。</li>'
      '</ul>')
    A('<p class="foot">生成脚本：<span class="code">docs/atlas-drawing-spec/scripts/build_report.py</span>；'
      '离线验收：<span class="code">docs/atlas-drawing-spec/scripts/run_offline.sh</span>（1280 / 390 双视口、断网、禁缓存）。'
      ' 本页无图片、无脚本、无外链。</p>')
    A('</div></body></html>')

    doc = '\n'.join(h)
    (OUT / 'report.html').write_text(doc, encoding='utf-8')
    vd = dict(cells=len(C.CELLS), drawable=len(stats['drawable']), blank=len(stats['blank']),
              tasks=len(tasks), blank_fields=len(blanks), props=len(props), sources=len(srcs),
              blank_kinds=dict(Counter(stats['blank_kinds'])), html_bytes=len(doc.encode('utf-8')))
    (BUILD / 'verification-data.json').write_text(json.dumps(vd, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(vd, ensure_ascii=False)[:400])


if __name__ == '__main__':
    main()
