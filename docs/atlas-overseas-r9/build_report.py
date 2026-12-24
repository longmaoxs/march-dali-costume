# -*- coding: utf-8 -*-
"""生成海外开放馆藏第九轮单文件嵌图报告。
运行（工作区根目录）：python3 docs/atlas-overseas-r9/build_report.py
原件在忽略目录 evidence/cache/atlas-overseas-r9/originals/；报告内嵌等比显示副本（非原件字节）。
输出：evidence/cache/atlas-overseas-r9/report/atlas-r9-offline.html（单文件，无任何外链）
"""
import base64, csv, html, io, json
from collections import Counter
from datetime import date
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-overseas-r9'
OUT = CACHE / 'report'
DISP = OUT / 'display'
DISP.mkdir(parents=True, exist_ok=True)


def rc(name):
    with (HERE / name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


ev = rc('evidence.csv')
pubs = rc('publishable-candidates.csv')
rev = rc('review.csv')
src = rc('sources.csv')
delta = rc('image-delta.csv')
noted = {r['record_id']: r for r in rev}

net = [r for r in ev if r['dedup_status'] in ('new', 'suspect-near')]
dups = [r for r in ev if r['dedup_status'] in ('dup-sha', 'dup-near')]
bai = [r for r in pubs if r['is_bai'] == '是']
other = [r for r in pubs if r['is_bai'] == '否']
pending = [r for r in pubs if r['is_bai'] == '待核']
hold = [r for r in net if r['publishable'] != '是']

MAXW = 720
JQ = 74


def embed(rel, width=MAXW):
    p = ROOT / rel
    buf = io.BytesIO()
    with Image.open(p) as im:
        im = im.convert('RGB')
        h = int(im.height * width / im.width)
        im.resize((width, max(1, h)), Image.LANCZOS).save(buf, 'JPEG', quality=JQ, optimize=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


def card(r, w=MAXW):
    d = embed(r['file'], w)
    badge = ('<span class="b hold">%s</span>' % html.escape(r['publishable'])) if r['publishable'] != '是' else ''
    eth = html.escape(r['ethnic_group'])
    return f'''<figure class="card">
  <img src="{d}" alt="{html.escape(r['title_orig'][:80])}" loading="lazy">
  <figcaption>
    <div class="meta"><b>{html.escape(r['record_id'])}</b> · {html.escape(r['institution'])} · {eth} {badge}</div>
    <div class="ttl">{html.escape(r['title_orig'][:150])}</div>
    <div class="sub">馆藏/编号：{html.escape(r['collection_id'][:90])} ｜ 年代：{html.escape(r['date_orig'][:70])}</div>
    <div class="sub">摄影/绘者：{html.escape(r['photographer'][:60])} ｜ 许可：{html.escape(r['license'])}</div>
  </figcaption>
</figure>'''


# 分支对照抽样：每个民族取前 2 张
seen = Counter()
samples = []
for r in other + pending:
    k = r['ethnic_group']
    if seen[k] < 2:
        seen[k] += 1
        samples.append(r)

TODAY = date.today().isoformat()
kpi = [
    ('净新', len(net), '第九轮新增，已与第八轮 92 幅及全库固定索引去重'),
    ('可发布候选', len(pubs), '许可清晰、可对外复用；不等于项目严格准入'),
    ('其中白族', len(bai), '白族本支，可计入白族服饰主账'),
    ('其他民族', len(other), '支系对照参照，不计入白族主账'),
    ('族属待核', len(pending), '许可清晰但馆藏未标族属，须核身份'),
    ('待肖像复核', sum(1 for r in net if r['portrait'] == '有（可辨识）'), '现代可辨识人像，单列，不计入可发布'),
    ('仅内部', 6, 'InC 权利未清（白族绣鞋），只比对不发布'),
    ('判重', len(dups), '与旧库字节一致或近同一图，已剔除'),
]

src_rows = ''.join(
    f'<tr><td>{html.escape(s["entry"])}</td><td class="mono">{html.escape(s["endpoint"])}</td>'
    f'<td>{html.escape(s["status"])}</td><td class="mono">{html.escape(s["http"])}</td>'
    f'<td>{html.escape(s["items"])}</td><td>{html.escape(s["limits"])}</td></tr>' for s in src)

delta_rows = ''.join(
    f'<tr><td>{html.escape(d["entry"])}</td><td>{d["attempted"]}</td><td>{d["downloaded"]}</td>'
    f'<td>{d["dup"]}</td><td>{d["netnew"]}</td><td>{d["publishable"]}</td><td>{d["portrait_pending"]}</td>'
    f'<td>{d["research_only"]}</td><td>{html.escape(d["note"])}</td></tr>' for d in delta)

eth_counts = Counter(r['ethnic_group'] for r in net)
eth_rows = ''.join(f'<tr><td>{html.escape(k)}</td><td>{v}</td></td></tr>' for k, v in eth_counts.most_common())

HTML = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>海外开放馆藏第九轮 · 深挖与未覆盖入口（离线单文件）</title>
<style>
:root{{--ink:#1c1a17;--sub:#6b645c;--line:#e2ded6;--bg:#fbfaf7;--card:#fff;--accent:#8c3b2e;--warn:#a8621a;}}
*{{box-sizing:border-box;min-width:0;}}
body{{margin:0;background:var(--bg);color:var(--ink);
 font:15px/1.65 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
 padding:clamp(14px,3vw,40px);}}
.wrap{{max-width:1180px;margin:0 auto;}}
h1{{font-size:clamp(20px,3.4vw,30px);line-height:1.3;margin:0 0 6px;}}
h2{{font-size:clamp(16px,2.4vw,20px);margin:34px 0 12px;padding-bottom:6px;border-bottom:1px solid var(--line);}}
.lead{{color:var(--sub);margin:0 0 18px;}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:14px 0 8px;}}
.kpi{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px;overflow-wrap:anywhere;}}
.kpi .n{{font-size:clamp(22px,4vw,30px);font-weight:700;letter-spacing:-.5px;}}
.kpi .l{{font-weight:600;}}
.kpi .d{{color:var(--sub);font-size:12.5px;}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:14px;}}
.card{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;}}
.card img{{display:block;width:100%;height:auto;}}
.card figcaption{{padding:10px 12px 12px;overflow-wrap:anywhere;}}
.meta{{font-size:12.5px;color:var(--accent);margin-bottom:3px;}}
.ttl{{font-size:13.5px;font-weight:600;margin-bottom:3px;}}
.sub{{font-size:12px;color:var(--sub);}}
.b{{display:inline-block;font-size:11px;padding:1px 6px;border-radius:6px;background:#fdeee9;color:#8c3b2e;}}
.b.hold{{background:#fdf3e3;color:var(--warn);}}
table{{width:100%;border-collapse:collapse;font-size:13px;background:var(--card);}}
th,td{{border-bottom:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top;overflow-wrap:anywhere;}}
th{{background:#f5f2ec;font-weight:600;}}
.mono{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11.5px;}}
.note{{background:#fff8ec;border:1px solid #f0dfc2;border-radius:10px;padding:12px 14px;font-size:13.5px;overflow-wrap:anywhere;}}
.foot{{margin-top:26px;color:var(--sub);font-size:12.5px;}}
</style>
</head>
<body><div class="wrap">
<h1>海外开放馆藏第九轮 · 深挖与未覆盖入口</h1>
<p class="lead">只做深挖与未覆盖入口：Commons 分类树逐层展开（含子分类与旧版留痕）、Europeana→SMVK/EFHA、Wellcome IIIF 逐页。
不改旧账、不推送图片、不联系机构、只用公开无登录来源、不绕墙。生成日期 {TODAY}。</p>

<div class="kpis">
{''.join(f'<div class="kpi"><div class="n">{n}</div><div class="l">{html.escape(l)}</div><div class="d">{html.escape(d)}</div></div>' for l, n, d in kpi)}
</div>

<div class="note"><b>计数口径：</b>严格计入与可发布分开——净新 {len(net)} 幅中，许可清晰可对外复用的可发布候选 {len(pubs)} 条；
现代可辨识人像 {sum(1 for r in net if r["portrait"]=="有（可辨识）")} 条单列待肖像复核，<b>不计入可发布</b>；
InC 权利未清 6 条只作内部比对；GFDL 1 条许可不适配。可发布候选中白族 {len(bai)} 条计入主账，
其余 {len(other)} 条为其他民族（支系对照），{len(pending)} 条族属待核。</div>

<h2>一、白族本支（计入主账）</h2>
<p class="lead">以下 {len(bai)} 条为馆藏明确标注白族（Bai）的实物与织物，许可清晰、无肖像问题。</p>
<div class="grid">{''.join(card(r) for r in bai)}</div>

<h2>二、其他民族与族属待核（支系对照，不计入白族主账）</h2>
<p class="lead">抽样展示 {len(samples)} 条（每民族取前 2）。这批只作形制参照与差异比对，不得当作白族服饰证据引用。</p>
<div class="grid">{''.join(card(r, 560) for r in samples)}</div>

<h2>三、待肖像复核 / 仅内部比对（不进可发布清单）</h2>
<p class="lead">现代可辨识人像需另行确认肖像口径；InC 权利未清件只作内部比对。</p>
<div class="grid">{''.join(card(r, 560) for r in hold)}</div>

<h2>四、入口可达性（第九轮实测）</h2>
<table><tr><th>入口</th><th>端点</th><th>状态</th><th>HTTP</th><th>取回</th><th>限制与说明</th></tr>{src_rows}</table>

<h2>五、本轮增量</h2>
<table><tr><th>入口</th><th>试取</th><th>下载</th><th>判重</th><th>净新</th><th>可发布</th><th>待肖像</th><th>仅内部</th><th>备注</th></tr>{delta_rows}</table>

<h2>六、净新按族属分布</h2>
<table><tr><th>族属标注</th><th>幅</th></tr>{eth_rows}</table>

<p class="foot">本报告为单文件离线件：全部图片以 data URI 内嵌，正文无任何 http(s) 外链、无外部字体/脚本/样式。
原件与中间产物在忽略目录 evidence/cache/atlas-overseas-r9/，未提交、未推送。</p>
</div></body></html>'''

(OUT / 'atlas-r9-offline.html').write_text(HTML, encoding='utf-8')
print('report bytes', (OUT / 'atlas-r9-offline.html').stat().st_size)
print('imgs embedded', 1 + len(bai) + len(samples) + len(hold))
