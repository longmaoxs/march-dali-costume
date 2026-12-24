# -*- coding: utf-8 -*-
"""生成 r13 单文件离线报告（图片内嵌 base64），并做表间一致性与哈希校验。
运行：/usr/bin/python3 docs/atlas-collection-r13-yunlong-lanping/build_report.py
原件在 Git 忽略目录 evidence/cache/atlas-collection-r13-yunlong-lanping/；
报告只写入该忽略目录的 report/ 下。返回码非 0 表示校验失败。
"""
import base64, csv, hashlib, html, io, json, sys
from collections import Counter, OrderedDict
from datetime import date
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-collection-r13-yunlong-lanping'
OUT = CACHE / 'report'
OUT.mkdir(parents=True, exist_ok=True)


def read_csv(name):
    with (HERE / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


ev = read_csv('evidence.csv')
lit = read_csv('literature.csv')
src = read_csv('sources.csv')
rev = read_csv('review.csv')
dd = read_csv('dedup.csv')
delta = read_csv('image-delta.csv')

errors, notes = [], []

# ---- 一致性 ----
if len({r['cid'] for r in ev}) != len(ev):
    errors.append('evidence.csv cid 非唯一')
if len({r['record_id'] for r in lit}) != len(lit):
    errors.append('literature.csv record_id 非唯一')
if len({r['source_id'] for r in src}) != len(src):
    errors.append('sources.csv source_id 非唯一')
ev_cids = {r['cid'] for r in ev}
for r in lit:
    if r['family_id'] not in {s['family_id'] for s in src}:
        errors.append(f"literature {r['record_id']} family_id 未在 sources.csv")
for r in ev:
    if r['source_id'] not in {s['source_id'] for s in src}:
        errors.append(f"evidence {r['cid']} source_id 未在 sources.csv")
if {r['cid'] for r in dd} != {r['cid'] for r in rev}:
    errors.append('dedup.csv 与 review.csv 的 cid 集合不一致')
A = [r for r in ev if r['tier'] == 'A']
if len(A) != len({r['sha256'] for r in A}):
    errors.append('A 级净新图存在重复 SHA-256')

# ---- 逐图校验与内嵌 ----
def thumb(path, box=1000, q=82):
    with Image.open(path) as im:
        im = im.convert('RGB')
        im.thumbnail((box, box), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, 'JPEG', quality=q, optimize=True)
        return buf.getvalue()

cards, decoded, embed_bytes = [], 0, 0
for r in sorted(A, key=lambda x: (x['branch'] if 'branch' in x else '', x['source_id'], x['cid'])):
    p = CACHE / r['local_file']
    try:
        raw = p.read_bytes()
        if hashlib.sha256(raw).hexdigest() != r['sha256']:
            errors.append(f"{r['cid']} 原件 SHA-256 与 evidence.csv 不符")
        b = thumb(p)
        if Image.open(io.BytesIO(b)).size[0] < 200:
            errors.append(f"{r['cid']} 缩略图解码异常")
        decoded += 1
        embed_bytes += len(b)
        uri = 'data:image/jpeg;base64,' + base64.b64encode(b).decode()
    except Exception as e:
        errors.append(f"{r['cid']} 原件读取失败 {e}")
        continue
    cards.append((r, uri))

# ---- 覆盖统计 ----
COVER = OrderedDict([
    ('云龙', ['云龙县城（梨花节会场）', '云龙县城（年俗）', '诺邓镇天池村（梨花周会场）', '诺邓镇诺邓村', '长新乡大达村/箐干坪', '长新乡', '宝丰乡', '关坪乡', '白石镇', '漕涧镇']),
    ('兰坪', ['金顶街道', '通甸镇', '啦井镇', '营盘镇', '石登乡', '中排乡（拉玛人聚居乡）',
              '河西乡共兴村（那马人聚居村）', '兰坪县（拉玛人聚居区，未逐村）']),
])
RULES = [('漕涧', '漕涧镇'), ('白石', '白石镇'), ('关坪', '关坪乡'), ('大达', '长新乡大达村/箐干坪'), ('长新', '长新乡'),
         ('宝丰', '宝丰乡'), ('天池', '诺邓镇天池村（梨花周会场）'), ('诺邓', '诺邓镇诺邓村'), ('云龙县城', '云龙县城（梨花节会场）'),
         ('金顶', '金顶街道'), ('通甸', '通甸镇'), ('啦井', '啦井镇'), ('营盘', '营盘镇'),
         ('石登', '石登乡'), ('中排', '中排乡（拉玛人聚居乡）'), ('河西', '河西乡共兴村（那马人聚居村）'),
         ('拉玛人聚居区', '兰坪县（拉玛人聚居区，未逐村）')]

ALIAS = {'云龙县城': '云龙县城（年俗）'}

def bucket(tw):
    if tw in ALIAS:
        return ALIAS[tw]
    for k, v in RULES:
        if k in tw:
            return v
    return tw

cnt = Counter(bucket(r['township']) for r in A)
rows_delta = []
for branch, tps in COVER.items():
    for tw in tps:
        rows_delta.append((branch, tw, cnt.get(tw, 0)))
zero = [f'{b}·{t}' for b, t, n in rows_delta if n == 0]

tier = Counter(r['tier'] for r in rev)
total_candidates = len(rev)

def esc(s):
    return html.escape(str(s or ''))

def table(rows, cols, headers=None):
    h = '<table><thead><tr>' + ''.join(f'<th>{esc(headers.get(c, c))}</th>' for c in cols) + '</tr></thead><tbody>'
    for r in rows:
        h += '<tr>' + ''.join(f'<td>{esc(r.get(c, ""))}</td>' for c in cols) + '</tr>'
    return h + '</tbody></table>'

card_html = ''
for r, uri in cards:
    card_html += f'''
    <figure class="card">
      <div class="ph"><img src="{uri}" alt="{esc(r['caption_review'])}" loading="lazy"></div>
      <figcaption>
        <b>{esc(r['caption_review'])}</b>
        <div class="meta">{esc(r['branch'])} · {esc(r['township'])}</div>
        <div class="kv"><span>媒体</span><em>{esc(r['media'])}</em></div>
        <div class="kv"><span>作者</span><em>{esc(r['author'])}</em></div>
        <div class="kv"><span>日期</span><em>{esc(r['date'])}</em></div>
        <div class="kv"><span>村籍依据</span><em>{esc(r['village_basis'])}</em></div>
        <div class="kv"><span>授权</span><em>{esc(r['rights'])}</em></div>
        <div class="kv"><span>原图注</span><em>{esc(r['caption_original'])}</em></div>
        <div class="kv"><span>编号</span><em>{esc(r['cid'])} · {esc(r['width'])}×{esc(r['height'])}</em></div>
      </figcaption>
    </figure>'''

delta_rows = table([{'b': b, 't': t, 'n': n} for b, t, n in rows_delta], ['b', 't', 'n'],
                   {'b': '县', 't': '镇/村/场合', 'n': '本轮净新（A）'})
src_rows = table(src, ['source_id', 'source_layer', 'publisher', 'author', 'title', 'published_at', 'township', 'access', 'rights_status'],
                 {'source_id': '来源号', 'source_layer': '层级', 'publisher': '发布方', 'author': '作者',
                  'title': '标题', 'published_at': '日期', 'township': '镇/村', 'access': '访问', 'rights_status': '授权'})
lit_rows = table(lit, ['record_id', 'branch', 'township', 'title', 'publisher', 'year', 'quote'],
                 {'record_id': '编号', 'branch': '县', 'township': '镇/村', 'title': '文献/页面',
                  'publisher': '发布方', 'year': '年份', 'quote': '关键原文'})

status = 'PASS' if not errors else 'FAIL'
size_mb = 0

html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>云龙·兰坪白族服饰公开图文采集 r13</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:#f6f5f2;color:#1d1d1f;font:15px/1.65 -apple-system,"PingFang SC","Songti SC",serif}}
main{{max-width:1280px;width:100%;margin:0 auto;padding:22px}}
h1{{font-size:26px;margin:0 0 6px;letter-spacing:.5px}}
h2{{font-size:19px;margin:34px 0 12px;padding-bottom:6px;border-bottom:1px solid #d8d4c9}}
.sub{{color:#6b6459;font-size:13px}}
.hero{{background:#fff;border:1px solid #e3dfd4;border-radius:10px;padding:18px 20px;margin-top:14px}}
.kpis{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:14px}}
.kpi{{background:#fff;border:1px solid #e3dfd4;border-radius:9px;padding:12px 14px}}
.kpi b{{display:block;font-size:24px;line-height:1.2}}
.kpi span{{font-size:12px;color:#6b6459}}
.note{{background:#fdf6e6;border:1px solid #eeddb3;border-radius:9px;padding:12px 14px;font-size:13px;margin-top:12px}}
.warn{{background:#fdeeee;border:1px solid #e9c4c4;border-radius:9px;padding:12px 14px;font-size:13px;margin-top:12px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px}}
.card{{margin:0;background:#fff;border:1px solid #e3dfd4;border-radius:10px;overflow:hidden;display:flex;flex-direction:column}}
.ph{{background:#eee;display:flex;align-items:center;justify-content:center;aspect-ratio:4/3;overflow:hidden}}
.ph img{{width:100%;height:100%;object-fit:cover}}
figcaption{{padding:10px 12px 12px;font-size:12.5px}}
figcaption b{{font-size:13.5px;display:block;margin-bottom:4px}}
.meta{{color:#8a7f6d;margin-bottom:6px}}
.kv{{display:grid;grid-template-columns:64px minmax(0,1fr);gap:6px;border-top:1px dashed #eceae2;padding:3px 0}}
.kv span{{color:#8a7f6d}}
.kv em{{font-style:normal;word-break:break-all}}
table{{width:100%;border-collapse:collapse;background:#fff;font-size:12.5px}}
th,td{{border:1px solid #e6e2d8;padding:6px 8px;text-align:left;vertical-align:top;word-break:break-all}}
th{{background:#f1efe8;position:sticky;top:0}}
.tw{{overflow:auto;max-height:520px;border-radius:8px}}
.ok{{color:#1f6f43;font-weight:600}} .bad{{color:#a12a2a;font-weight:600}}
@media(max-width:640px){{
 main{{padding:12px}} h1{{font-size:21px}} h2{{font-size:17px}}
 .kpis{{grid-template-columns:repeat(2,minmax(0,1fr))}}
 .grid{{grid-template-columns:1fr}}
 .ph{{aspect-ratio:16/10}}
 .kv{{grid-template-columns:56px minmax(0,1fr)}}
}}
</style></head><body><main>
<h1>云龙·兰坪白族服饰公开图文采集 r13</h1>
<div class="sub">范围：云龙县长新、关坪、白石、宝丰、诺邓、漕涧；兰坪县金顶、通甸、啦井、营盘、石登，含拉玛人、那马人聚居村与二月会、拜日旺、腊八节、开益、罗古箐端午等场合。仅公开无登录来源；只计净新；图片仅存 Git 忽略目录。</div>

<div class="hero">
<div class="kpis">
 <div class="kpi"><b>{total_candidates}</b><span>候选图（下载成功）</span></div>
 <div class="kpi"><b>{tier['A']}</b><span>A 级净新（白族服饰证据明确）</span></div>
 <div class="kpi"><b>{tier['D']}</b><span>旧库重复（SHA/dHash 命中）</span></div>
 <div class="kpi"><b>0</b><span>严格可发布（全部未授权）</span></div>
</div>
<div class="note">净新只取 A 级：画面有白族服饰主体，且来源文本或形制能支撑“白族”判断；B 级 {tier['B']} 幅为同场多族或族别未逐图注明，仅作场合参考、<b>不计净新</b>；C 级 {tier['C']} 幅无服饰主体或为版面元素。族属与支系一律按原文写，缺则写缺，不推断。</div>
<div class="warn">授权状态：全部为媒体/政府/个人版权图，均未取得授权，<b>严格可发布为 0</b>。本报告仅作形制核对与二次授权前的内部证据，不推送、不联系机构、不登录、不绕墙。</div>
</div>

<h2>一、覆盖率（本轮净新）</h2>
<div class="tw">{delta_rows}</div>
<div class="note">本轮仍为 0 的镇/村：{esc('、'.join(zero))}。其中关坪乡旧库已收 36 幅同源图（本轮 16 幅 SHA 精确命中、20 幅 dHash 近似），故“净新 0”不等于“无资料”；白石、漕涧、通甸、啦井在本轮公开无登录检索中未获白族服饰主体图，通甸仅见普米族情人节与多族端午场景。</div>

<h2>二、A 级净新图版（{len(cards)} 幅，逐图登记）</h2>
<div class="grid">{card_html}</div>

<h2>三、来源清单（{len(src)} 个来源页）</h2>
<div class="tw">{src_rows}</div>

<h2>四、文献与原文依据（{len(lit)} 条）</h2>
<div class="tw">{lit_rows}</div>

<h2>五、核验</h2>
<div class="tw"><table><tbody>
<tr><th>构建校验</th><td><span class="{'ok' if status == 'PASS' else 'bad'}">{status}</span>（{len(errors)} 项错误）</td></tr>
<tr><th>内嵌图解码</th><td>{decoded}/{len(A)} 幅解码成功，内嵌 {embed_bytes // 1024} KB</td></tr>
<tr><th>候选/净新/重复</th><td>{total_candidates} / {tier['A']} / {tier['D']}</td></tr>
<tr><th>离线</th><td>单文件，无外链 CSS/JS/字体；图片为 data URI</td></tr>
<tr><th>生成日期</th><td>{date.today().isoformat()}</td></tr>
</tbody></table></div>
<div class="sub" style="margin-top:10px">错误明细：{esc('；'.join(errors) if errors else '无')}</div>
</main></body></html>'''

rep = OUT / 'atlas-r13-yunlong-lanping-report.html'
rep.write_text(html_doc, encoding='utf-8')
size_mb = rep.stat().st_size / 1024 / 1024
print(f'report -> {rep} {size_mb:.2f} MB')
print(f'A={tier["A"]} B={tier["B"]} C={tier["C"]} D={tier["D"]} total={total_candidates}')
print('zero:', zero)
print('errors:', errors if errors else 'none')
sys.exit(0 if not errors else 1)
