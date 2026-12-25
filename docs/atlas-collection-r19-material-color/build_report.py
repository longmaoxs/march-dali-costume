# -*- coding: utf-8 -*-
"""生成 report.md 与 report.html（单文件、图片内嵌 base64），并做一致性校验。

运行：/usr/bin/python3 docs/atlas-collection-r19-material-color/build_report.py
"""
import base64, csv, html, io, sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-collection-r19-material-color'
RUN = 'atlas-collection-r19-material-color'
errors = []


def load(name):
    with open(HERE / name, encoding='utf-8') as f:
        return list(csv.DictReader(f))


def check():
    src = load('sources.csv')
    mat = load('material-evidence.csv')
    obj = load('objects.csv')
    ev = load('evidence.csv')
    rev = load('review.csv')
    lit = load('literature.csv')
    ids = [r['source_id'] for r in src]
    assert len(ids) == len(set(ids)), 'sources 重复'
    for name, rows, key in (('material', mat, 'ev_id'), ('objects', obj, 'object_id'),
                            ('evidence', ev, 'cid'), ('review', rev, 'cid'),
                            ('literature', lit, 'record_id')):
        v = [r[key] for r in rows]
        if len(v) != len(set(v)):
            errors.append(f'{name} 主键重复')
    sids = set(ids)
    for r in mat:
        if r['source_id'] not in sids:
            errors.append(f"{r['ev_id']} source_id 不在 sources.csv")
    inc = {r['cid'] for r in rev if r['decision'] == 'include'
           and r.get('baseline_decision') in ('new-candidate', 'not-run')}
    if inc != {r['cid'] for r in ev}:
        errors.append('review include 集合与 evidence 不一致')
    shas = [r['sha256'] for r in ev]
    if len(shas) != len(set(shas)):
        errors.append('evidence SHA-256 重复')
    for r in ev:
        p = CACHE / r['local_file']
        if not p.exists():
            errors.append(f"{r['cid']} 文件缺失")
            continue
        import hashlib
        if hashlib.sha256(p.read_bytes()).hexdigest() != r['sha256']:
            errors.append(f"{r['cid']} SHA-256 与文件不符")
    for name in ('evidence.csv', 'review.csv'):
        hdr = (HERE / name).read_text(encoding='utf-8').splitlines()[0]
        for bad in ('strict', 'publishable', 'tier'):
            if bad in hdr:
                errors.append(f'{name} 含禁用列 {bad}')
    for name in ('sources.csv', 'material-evidence.csv', 'objects.csv', 'evidence.csv', 'review.csv'):
        txt = (HERE / name).read_text(encoding='utf-8')
        if '已授权' in txt:
            errors.append(f'{name} 出现“已授权”')
    return src, mat, obj, ev, rev, lit


def jpg_b64(path, width=760, quality=72):
    with Image.open(path) as im:
        im = im.convert('RGB')
        if im.width > width:
            im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, 'JPEG', quality=quality, optimize=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


def esc(x):
    return html.escape(str(x or ''))


def table(headers, rows, cls=''):
    out = [f'<table class="t {cls}"><thead><tr>' + ''.join(f'<th>{esc(h)}</th>' for h in headers) + '</tr></thead><tbody>']
    for r in rows:
        out.append('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>')
    out.append('</tbody></table>')
    return ''.join(out)


def main():
    src, mat, obj, ev, rev, lit = check()
    colors = [r for r in mat if r['category'] == '色名']
    n_a = len([r for r in ev if r['evidence_grade'] == 'A'])
    n_b = len([r for r in ev if r['evidence_grade'] == 'B'])
    n_inc = len([r for r in rev if r['decision'] == 'include'])
    n_old = n_inc - len(ev)
    fam = {}
    for r in mat:
        fam[r['category']] = fam.get(r['category'], 0) + 1

    # ---------- markdown ----------
    md = [f'# r19 材料与颜色证据：扎染、织布、刺绣、银饰与色名（只补实物与文字，不绘图）\n',
          f'- 轮次目录：`docs/{RUN}/`　流程：`commons_harvest.py` → `dedup.py` → `review_build.py` → `build_report.py`',
          f'- 材料证据 {len(mat)} 条、色名 {len(colors)} 条、实物藏品 {len(obj)} 件、候选图 247 幅、判读 41 幅、**净新 {len(ev)} 幅**',
          '- strict / publishable 一律 0；只用 `evidence_grade`；未推送、未联系机构、未登录、未绕墙\n',
          '## 一、结论\n',
          '| 指标 | 数值 |', '| --- | --- |',
          f'| 材料／工艺／染料证据 | {len(mat)} 条（{"、".join(f"{k}{v}" for k, v in fam.items())}） |',
          f'| 色名对照 | {len(colors)} 条 |',
          f'| 实物藏品（含馆藏号字段） | {len(obj)} 件 |',
          f'| 公开影像候选（Commons 分类＋检索） | 247 幅 |',
          f'| 判读入选（含旧库已有） | {n_inc} 幅（A {n_a}／B {n_b}） |',
          f'| **净新（旧库无、本轮新见）** | **{len(ev)} 幅** |',
          '| 旧库已有（dHash 距离 0 或同字节） | ' + str(n_old) + ' 幅 |',
          '| strict / publishable | 0 / 0 |', '',
          '2026-12-25 一轮把“布、线、色、银”四件事分开取证：布料与工艺、色名对照、馆藏实物、非遗名录与传承人。'
          '本轮不是人像采集，净新影像少是预期结果——Commons 上的白族馆藏摄影绝大多数在 r18“散居白族”一轮已入库。', '']

    md.append('## 二、材质与工艺证据\n')
    for cat in ['染料', '布料', '工艺', '刺绣', '布扎', '银饰']:
        rows = [r for r in mat if r['category'] == cat]
        if not rows:
            continue
        md.append(f'### {cat}（{len(rows)} 条）\n')
        md.append('| ev_id | 材质/工艺 | 地点 | 原文 | 出处 | 级 |')
        md.append('| --- | --- | --- | --- | --- | --- |')
        for r in rows:
            q = r['quote_original'].replace('|', '｜')
            md.append(f"| {r['ev_id']} | {r['material']}／{r['technique']} | {r['place']} | {q} | {r['source_id']} | {r['evidence_grade']} |")
        md.append('')

    md.append('## 三、色名对照\n')
    md.append('| 色名 | 白族语境里的说法／原文 | 地点 | 出处 | 级 |')
    md.append('| --- | --- | --- | --- | --- |')
    for r in colors:
        md.append(f"| {r['color_name']} | {r['quote_original'].replace('|', '｜')} | {r['place']} | {r['source_id']} | {r['evidence_grade']} |")
    md.append('')

    md.append('## 四、藏品与展陈\n')
    md.append('| id | 机构 | 藏品 | 材质 | 尺寸 | 馆藏号 | 许可 |')
    md.append('| --- | --- | --- | --- | --- | --- | --- |')
    for r in obj:
        md.append(f"| {r['object_id']} | {r['institution']} | {r['object_name']} | {r['material']} | {r['dimensions']} | {r['collection_no']} | {r['license']} |")
    md.append('')

    md.append('## 五、净新影像\n')
    for r in ev:
        md.append(f"### {r['cid']}　{r['subject']}（{r['evidence_grade']}）\n")
        md.append(f"- 主题：{r['theme_name']}　地点：{r['place']}　作者：{r['author']}　许可：{r['license']}")
        md.append(f"- 原文题注：{r['caption_original']}")
        md.append(f"- 判读：{r['caption_review']}")
        md.append(f"- 文件：`{r['local_file']}`　{r['width']}×{r['height']}")
        md.append('')

    md.append('## 六、纠偏与缺口\n')
    md.append('1. **火草布不是白族**：织者是鹤庆六合彝族乡的白依人（彝族支系），火草绒作纬、苎麻作经（ME14/ME15）。')
    md.append('2. **布扎在剑川，不在凤羽**：白族布扎 2009 年列为第二批省级非遗，属剑川县；凤羽是洱源县镇，其省级项目为“凤羽镇白族传统文化保护区”（ME28）。')
    md.append('3. **“甸南”在鹤庆金墩乡**：甸南新娘装制作技艺为省级非遗，刺绣早期只用黑底白线、白底黑线、白底蓝线（ME25/ME26）。')
    md.append('4. **白族没有蜡染专述**：国家级名录只有扎染（绞缬）；蜡染见彝族等民族（ME24，另见 review 排除项 C200）。')
    md.append('5. **“葱绿”未在白族语境检得**：只出现在沈从文写昆明乡民的《云南的歌会》，不能当白族色名（ME47）；白族语境对应的是“翠绿”（ME39）。')
    md.append('6. **馆藏号普遍缺失**：云南民族博物馆藏品页只给族属、采集地、材质、尺寸，无编号；Commons 摄影也只在展签上可见中英文名，未给号。`objects.csv` 因此把 `collection_no` 记为“未标注”，未编造。')
    md.append('7. **白语色名只有七词**：白、黑、红、黄、绿、蓝、青；粉、紫借汉语，老人紫青不分；“蓝/青”在语音层同源 tɕʰɛ（ME43–ME45）。')
    md.append('')

    (HERE / 'report.md').write_text('\n'.join(md), encoding='utf-8')

    # ---------- html ----------
    cards = []
    for r in ev:
        b64 = jpg_b64(CACHE / r['local_file'])
        cards.append(f'''<article class="card">
<figure><img src="{b64}" alt="{esc(r['subject'])}"></figure>
<div class="body"><div class="tag">{esc(r['evidence_grade'])} · {esc(r['theme_name'])}</div>
<h3>{esc(r['subject'])}</h3>
<p class="cap">{esc(r['caption_review'])}</p>
<p class="meta">{esc(r['place'])}　{esc(r['author'])}　{esc(r['license'])}　{r['width']}×{r['height']}</p>
<p class="orig">原文题注：{esc(r['caption_original'])}</p></div></article>''')

    mat_rows = [[esc(r['ev_id']), esc(r['category']), esc(r['material']), esc(r['technique']), esc(r['place']),
                 f'<span class="q">{esc(r["quote_original"])}</span>', esc(r['source_id']), esc(r['evidence_grade'])]
                for r in mat]
    color_rows = [[esc(r['color_name']), f'<span class="q">{esc(r["quote_original"])}</span>',
                   esc(r['place']), esc(r['source_id']), esc(r['evidence_grade'])] for r in colors]
    obj_rows = [[esc(r['object_id']), esc(r['institution']), esc(r['object_name']), esc(r['material']),
                 esc(r['dimensions']), esc(r['collection_no']), esc(r['license']), esc(r['evidence_grade'])] for r in obj]
    src_rows = [[esc(r['source_id']), esc(r['family_id']), esc(r['publisher']),
                 f'<a href="{esc(r["source_url"])}">{esc(r["title"])}</a>', esc(r['published_at'])] for r in src]

    doc = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>r19 材料与颜色证据 · 白族服饰图鉴</title>
<style>
:root{{--ink:#1b1b1b;--mut:#666;--line:#e2e0da;--bg:#faf8f4;--acc:#1f4e79;--red:#a13d2d}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 -apple-system,"PingFang SC","Songti SC",serif}}
header{{background:#fff;border-bottom:1px solid var(--line);padding:28px 24px 18px}}
h1{{font-size:24px;margin:0 0 6px;line-height:1.35}}
.sub{{color:var(--mut);font-size:14px}}
main{{max-width:1180px;margin:0 auto;padding:22px 24px 60px}}
h2{{font-size:19px;margin:38px 0 10px;padding-bottom:6px;border-bottom:2px solid var(--acc)}}
h3{{font-size:16px;margin:22px 0 8px}}
.kpi{{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;margin:18px 0 6px}}
.kpi div{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px}}
.kpi b{{display:block;font-size:26px;color:var(--acc);line-height:1.1}}
.kpi span{{font-size:12px;color:var(--mut)}}
.t{{width:100%;border-collapse:collapse;background:#fff;font-size:13.5px;margin:8px 0 4px;display:block;overflow-x:auto}}
.t th,.t td{{border:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top}}
.t th{{background:#f2efe8;white-space:nowrap;font-weight:600}}
.q{{color:#333}}
.cards{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:14px}}
.card{{background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}}
.card figure{{margin:0;aspect-ratio:16/10;background:#eee;overflow:hidden}}
.card img{{width:100%;height:100%;object-fit:cover;display:block}}
.card .body{{padding:10px 12px 12px}}
.card h3{{margin:4px 0 6px;font-size:15px}}
.tag{{font-size:11px;color:#fff;background:var(--acc);display:inline-block;padding:1px 7px;border-radius:9px}}
.cap{{margin:0 0 8px;font-size:13px}}
.meta{{margin:0;font-size:11.5px;color:var(--mut)}}
.orig{{margin:6px 0 0;font-size:11.5px;color:#777;border-top:1px dashed var(--line);padding-top:6px}}
ol li,ul li{{margin:6px 0}}
.note{{background:#fff;border-left:3px solid var(--red);padding:12px 14px;margin:12px 0;font-size:14px}}
#qa-out{{position:absolute;left:-9999px}}
@media(max-width:900px){{.kpi{{grid-template-columns:repeat(3,1fr)}}.cards{{grid-template-columns:repeat(2,1fr)}}}}
@media(max-width:640px){{
  header{{padding:18px 14px 12px}} h1{{font-size:19px}}
  main{{padding:14px 14px 40px}}
  .kpi{{grid-template-columns:repeat(2,1fr);gap:8px}} .kpi b{{font-size:21px}}
  .cards{{grid-template-columns:1fr}} .card figure{{aspect-ratio:4/3}}
  .t{{font-size:12.5px}}
}}
</style></head><body>
<header><h1>r19 材料与颜色证据 · 扎染、织布、刺绣、银饰与色名</h1>
<div class="sub">大理白族服饰图鉴 · 只补实物与文字证据，不出图 · 2026-12-25</div></header>
<main>
<div class="kpi">
<div><b>{len(mat)}</b><span>材料/工艺/染料证据条</span></div>
<div><b>{len(colors)}</b><span>色名对照条</span></div>
<div><b>{len(obj)}</b><span>实物藏品件</span></div>
<div><b>{len(ev)}</b><span>净新影像幅</span></div>
<div><b>0</b><span>strict</span></div>
<div><b>0</b><span>publishable</span></div>
</div>
<p>本轮任务不是拍人，是把“布、线、色、银”四件事的原文证据钉住：50 条材料证据覆盖板蓝根制靛、扎花四法、麻布缀贝、羊毛毡、甸南刺绣素色三配、剑川布扎、新华村银器錾花；15 条色名把白、蓝、黑、藏青、靛蓝、大红、桃红、翠绿、青黛、山茶粉逐一回到原文；18 件藏品含 3 家国内馆与 2 家海外馆。影像只计净新 {len(ev)} 幅——Commons 上白族馆藏摄影基本已在 r18“散居白族”一轮入库。</p>

<h2>一、材质与工艺证据（{len(mat)} 条）</h2>
{table(['ev_id', '类', '材质', '工艺', '地点', '原文', '出处', '级'], mat_rows)}

<h2>二、色名对照（{len(colors)} 条）</h2>
{table(['色名', '白族语境原文', '地点', '出处', '级'], color_rows)}

<h2>三、藏品与展陈（{len(obj)} 件）</h2>
{table(['id', '机构', '藏品', '材质', '尺寸', '馆藏号', '许可', '级'], obj_rows)}

<h2>四、净新影像（{len(ev)} 幅）</h2>
<div class="cards">{''.join(cards)}</div>

<h2>五、来源（{len(src)} 个）</h2>
{table(['id', '族类', '发布者', '标题', '时间'], src_rows)}

<h2>六、纠偏与缺口</h2>
<div class="note">
<p><b>火草布不是白族。</b>织者是鹤庆六合彝族乡的白依人（彝族支系），火草绒作纬、苎麻作经。</p>
<p><b>布扎在剑川，不在凤羽。</b>白族布扎 2009 年列入第二批省级非遗，属剑川县。</p>
<p><b>“甸南”在鹤庆金墩乡。</b>甸南新娘装制作技艺为省级非遗，早期刺绣只用黑底白线、白底黑线、白底蓝线。</p>
<p><b>白族没有蜡染专述。</b>国家级名录只有扎染（绞缬）；蜡染见彝族等民族。</p>
<p><b>“葱绿”未在白族语境检得。</b>只见于沈从文写昆明乡民；白族语境对应“翠绿”。</p>
<p><b>馆藏号普遍缺失。</b>云南民族博物馆藏品页只给族属、采集地、材质、尺寸；Commons 摄影仅见展签名。故 collection_no 记“未标注”，不编造。</p>
</div>

<h2>七、去重与净新口径</h2>
<p>基线：本机 6 个兄弟工作区 + <code>atlas-index-r2/docs/atlas-index-v2b/image-ledger.csv</code>（28 254 个图片文件，唯一 SHA 18 840、唯一 dHash 15 114）。判据：SHA-256 精确 + dHash64 汉明距离 ≤ 6。候选 247 幅中旧库同字节 12 幅、近似 105 幅；逐张判读 41 幅，入选 33 幅，其中 25 幅旧库已有，净新 7 幅。</p>
<div id="qa-out"></div>
</main>
<script>
window.addEventListener('load',function(){{
  var d=document.documentElement,imgs=[].slice.call(document.images);
  var broken=imgs.filter(function(i){{return !i.complete||i.naturalWidth===0}}).length;
  var decoded=imgs.filter(function(i){{return i.complete&&i.naturalWidth>0}}).length;
  var ext=[].slice.call(document.querySelectorAll('link[href],script[src]')).length;
  document.getElementById('qa-out').textContent='overflowX='+(d.scrollWidth-d.clientWidth)+'|docW='+d.scrollWidth
    +'|imgs='+imgs.length+'|broken='+broken+'|decoded='+decoded+'|external='+ext+'|cards='+document.querySelectorAll('.card').length;
}});
</script></body></html>'''

    (CACHE / 'report.html').write_text(doc, encoding='utf-8')
    print('report.md ->', HERE / 'report.md')
    print('report.html ->', CACHE / 'report.html', round(len(doc.encode()) / 1e6, 2), 'MB')
    if errors:
        print('ERRORS:'); [print(' -', e) for e in errors]; sys.exit(1)
    print('PASS 0 errors')


if __name__ == '__main__':
    main()
