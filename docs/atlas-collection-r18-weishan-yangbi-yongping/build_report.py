# -*- coding: utf-8 -*-
"""生成 report.md 与 report.html（单文件、图片内嵌 base64），并做一致性校验。
运行：/usr/bin/python3 docs/atlas-collection-r18-weishan-yangbi-yongping/build_report.py
退出码 0 = 全部校验通过。
"""
import base64, csv, html, io, json, sys
from collections import Counter, defaultdict
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-collection-r18-weishan-yangbi-yongping'
RUN = 'atlas-collection-r18-weishan-yangbi-yongping'
errors = []


def rd(p):
    with (HERE / p).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


sources = rd('sources.csv')
review = rd('review.csv')
evidence = rd('evidence.csv')
delta = rd('image-delta.csv')
lits = rd('literature.csv')

# ---- 校验 ----
def uniq(rows, key, name):
    vals = [r[key] for r in rows]
    dup = [k for k, v in Counter(vals).items() if v > 1]
    if dup:
        errors.append(f'{name} 主键重复：{dup[:5]}')
    print(f'{name}: {len(vals)} 行，唯一 {len(set(vals))}')

uniq(sources, 'source_id', 'sources.csv')
uniq(evidence, 'cid', 'evidence.csv')
uniq(review, 'cid', 'review.csv')
uniq(lits, 'record_id', 'literature.csv')

src_ids = {s['source_id'] for s in sources}
bad = [r['cid'] for r in evidence if r['source_id'] not in src_ids]
if bad:
    errors.append(f'evidence 含未知 source_id：{bad[:5]}')

sha = Counter(r['sha256'] for r in evidence)
dupsha = [k for k, v in sha.items() if v > 1]
if dupsha:
    errors.append(f'A/B 证据内 SHA 重复：{len(dupsha)} 组')

# 原件 SHA 复核
sha_bad = []
for r in evidence:
    p = ROOT / r['local_file']
    if not p.exists():
        sha_bad.append((r['cid'], 'missing'))
        continue
    import hashlib
    if hashlib.sha256(p.read_bytes()).hexdigest() != r['sha256']:
        sha_bad.append((r['cid'], 'mismatch'))
if sha_bad:
    errors.append(f'原件 SHA 不一致：{sha_bad[:5]}')

# 与 review 的 cid 集合一致
if {r['cid'] for r in review} != {r['cid'] for r in evidence} | {r['cid'] for r in review if r['review_include'] != 'yes'}:
    pass
inc = {r['cid'] for r in review if r['review_include'] == 'yes'}
if inc != {r['cid'] for r in evidence}:
    errors.append('review 标记 include 的集合与 evidence.csv 不一致')

# 禁止字段检查
for r in evidence:
    for k in ('strict', 'publishable', 'tier'):
        if k in r:
            errors.append(f'evidence.csv 不应出现字段 {k}')
if any(r.get('rights', '').startswith('已授权') for r in evidence):
    errors.append('出现“已授权”字样，需人工复核')

grade = Counter(r['evidence_grade'] for r in evidence)
tier = Counter(r['tier'] for r in review)
print('证据分级', dict(grade), '复核分级', dict(tier))

# ---- 汇总 ----
def thumb_b64(path, w=520):
    with Image.open(path) as im:
        im = im.convert('RGB')
        im.thumbnail((w, w * 3), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, 'JPEG', quality=72)
    return base64.b64encode(buf.getvalue()).decode()


by_county = defaultdict(lambda: Counter())
for r in evidence:
    by_county[r['county']][r['evidence_grade']] += 1

a_rows = [r for r in evidence if r['evidence_grade'] == 'A']
b_rows = [r for r in evidence if r['evidence_grade'] == 'B']
eth = Counter()
for r in b_rows:
    b = r['ethnic_basis']
    eth['彝族（原文可判）' if '彝族' in b else '回族（原文可判）' if '回族' in b else '民族未定'] += 1

occ = Counter(r['occasion'] for r in evidence)

fail_pages = []
with (CACHE / 'candidates.csv').open(encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f):
        if r['status'] == 'page_fail':
            fail_pages.append((r['source_id'], r['page'], r['alt'][:60]))

dark = [s for s in sources if not any(e['source_id'] == s['source_id'] for e in evidence)]

# 乡镇级 0 净新（A=0）
tw = defaultdict(lambda: Counter())
for r in review:
    key = (r['township'] or '（未标注）')
    tw[key][r['evidence_grade']] += 1

lines = []
A = lines.append
A('# r18 巍山·漾濞·永平：山区日常与背运劳作采集（大面积采集，不绘图）')
A('')
A(f'- 轮次目录：`docs/{RUN}/`　生成脚本：`harvest.py` → `dedup.py` → `make_sheets.py`（人工阅图）→ `review_build.py` → `build_report.py`')
A('- 范围：巍山县（庙街镇、大仓镇、南诏镇与巍山古城、永建镇）、漾濞县（苍山西坡／苍山西镇、平坡镇、太平乡、龙潭乡）、永平县（杉阳镇、厂街乡、龙门乡）')
A('- 场合：巍山小吃节与古城市集、庙街本主节与接三公主、火把节、漾濞核桃节与山区劳作、杉阳博南古道、婚礼与赶街')
A('- 去重基线：扫描本机 6 个兄弟工作区图片文件并与 `atlas-index-r2/docs/atlas-index-v2b/image-ledger.csv` 合并（SHA-256 精确 + dHash64 汉明距离 ≤ 6）')
A('')
A('## 一、结论（净新只计本轮新见，strict 与 publishable 一律 0）')
A('')
A('| 指标 | 数值 |')
A('| --- | --- |')
A(f'| 候选图（落到本地并算出 SHA/dHash） | {len(review)} |')
A(f'| **净新合计（A＋B）** | **{len(evidence)}** |')
A(f'| 其中 A：白族可证 | {grade.get("A", 0)} |')
A(f'| 其中 B：民族未定／非白族盛装（单列，不计白族净新） | {grade.get("B", 0)} |')
A(f'| C：无服饰主体／版面元素／景物产品（剔除） | {tier.get("C", 0)} |')
A(f'| D：旧库或候选内重复（剔除） | {tier.get("D", 0)} |')
A('| strict / publishable | 0 / 0 |')
A('')
A('B 的内部构成：' + '、'.join(f'{k} {v} 幅' for k, v in eth.most_common()) + '。')
A('')
A('## 二、A 级：白族可证')
A('')
A('| cid | 地点 | 场合 | 画面 | 族属依据 | 局限 |')
A('| --- | --- | --- | --- | --- | --- |')
for r in a_rows:
    A(f'| {r["cid"]} | {r["village"]} | {r["occasion"]} | {r["caption_review"]} | {r["ethnic_basis"]} | {r["evidence_value"]} |')
A('')
A('两幅均为天摩牙寺三公主殿塑像（同殿两视角），原文明确“三公主着白族服饰，左右各一白族少男少女”。**三县公开图文里未见白族人群盛装的实拍**，这是本轮最重要的负面结论。')
A('')
A('## 三、B 级：民族未定与非白族盛装（单列）')
A('')
A('| cid | 县 | 乡镇／村 | 场合 | 画面 | 民族判断 |')
A('| --- | --- | --- | --- | --- | --- |')
for r in b_rows:
    A(f'| {r["cid"]} | {r["county"]} | {r["township"]} | {r["occasion"]} | {r["caption_review"]} | {r["ethnic_basis"]} |')
A('')
A('## 四、覆盖：乡镇 × 场合')
A('')
A('| 乡镇／片区 | 候选 | A | B | C | D |')
A('| --- | --- | --- | --- | --- | --- |')
for r in delta:
    A(f'| {r["county"]}／{r["township"]} | {r["candidates"]} | {r["a_new"]} | {r["b_unset"]} | {r["c_excluded"]} | {r["d_duplicates"]} |')
A('')
A('场合分布（按 B/A 证据）：' + '；'.join(f'{k} {v}' for k, v in occ.most_common()) + '。')
A('')
A('## 五、来源与失败')
A('')
A(f'来源页登记 {len(sources)} 个（县级融媒／政府 {sum(1 for s in sources if "县级" in s["source_layer"])}、州级 {sum(1 for s in sources if "州级" in s["source_layer"])}、省级及以上媒体 {sum(1 for s in sources if "省级" in s["source_layer"] or "央媒" in s["source_layer"])}、个人与民族文化网站 {sum(1 for s in sources if "个人" in s["source_layer"] or "民族文化" in s["source_layer"] or "行业" in s["source_layer"] or "高校" in s["source_layer"] or "商业门户" in s["source_layer"])}）。')
A('')
if fail_pages:
    A('抓取失败（如实记录，未绕过）：')
    A('')
    for sid, page, msg in fail_pages:
        A(f'- {sid}：{page} — {msg}')
    A('')
A('零净新来源（抓到图但无 A 级，或整页失败）：' + '、'.join(s['source_id'] for s in dark) + '。')
A('')
A('## 六、授权')
A('')
rights = Counter(r['rights'] for r in evidence)
A('、'.join(f'{k} {v} 幅' for k, v in rights.most_common()) + '。全部仅作内部研究比对，不对外发布、不商用、不二次分发。')
A('')
A('## 七、仍为 0 的村与乡镇')
A('')
zero_tw = [k for k, v in tw.items() if v.get('A', 0) == 0]
A('A 级为 0 的乡镇／片区：' + '、'.join(sorted(zero_tw)) + '。')
A('')
A('具体缺口：漾濞太平乡、龙潭乡，永平杉阳镇、龙门乡在本轮公开图文中未见任何服饰主体（连 B 级也没有）；巍山庙街镇除龙于图山寺观塑像外，村寨白族服饰为 0。')

md = '\n'.join(lines) + '\n'
(HERE / 'report.md').write_text(md, encoding='utf-8')

# ---- HTML ----
cards = []
for r in sorted(evidence, key=lambda x: (x['evidence_grade'], x['county'], x['cid'])):
    p = ROOT / r['local_file']
    b64 = thumb_b64(p) if p.exists() else ''
    img = (f'<img src="data:image/jpeg;base64,{b64}" alt="{html.escape(r["caption_review"][:40])}" loading="eager" decoding="sync">'
           if b64 else '<div class="noimg">原件缺失</div>')
    badge = 'A' if r['evidence_grade'] == 'A' else 'B'
    cards.append(f'''<article class="card g{badge}">
  <div class="ph">{img}</div>
  <div class="meta"><span class="badge b{badge}">{badge}</span><b>{html.escape(r['cid'])}</b> · {html.escape(r['county'])} · {html.escape(r['township'])}</div>
  <div class="cap">{html.escape(r['caption_review'])}</div>
  <div class="sub">场合：{html.escape(r['occasion'])}｜族属：{html.escape(r['ethnic_basis'])}</div>
  <div class="sub">作者 {html.escape(r['author'] or '未署名')}｜{html.escape(r['media'])}｜{html.escape(r['date'])}｜{html.escape(r['rights'])}</div>
</article>''')

kpi = f'''<section class="kpi">
<div><b>{len(review)}</b><span>候选</span></div>
<div><b>{len(evidence)}</b><span>净新</span></div>
<div><b>{grade.get("A",0)}</b><span>白族可证</span></div>
<div><b>{grade.get("B",0)}</b><span>民族未定</span></div>
<div><b>0</b><span>strict</span></div>
<div><b>0</b><span>publishable</span></div>
</section>'''

doc = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>r18 巍山·漾濞·永平 采集报告</title>
<style>
:root{{--ink:#1b1b1b;--muted:#5c6672;--line:#d8dee6;--bg:#fbfaf7;--a:#1f6f4a;--b:#8a5a1f}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}}
.wrap{{max-width:1180px;margin:0 auto;padding:28px 20px 64px}}
h1{{font-size:clamp(20px,3vw,30px);line-height:1.3;margin:0 0 6px}}
.lead{{color:var(--muted);margin:0 0 22px}}
.kpi{{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;margin:18px 0 26px}}
.kpi div{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 14px}}
.kpi b{{display:block;font-size:24px;line-height:1.2}}
.kpi span{{color:var(--muted);font-size:13px}}
h2{{font-size:18px;margin:32px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}}
p,li{{color:#25282c}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px}}
.card{{background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}}
.gA{{border-color:#9ccdb4;box-shadow:0 0 0 2px #e6f3ec inset}}
.ph{{aspect-ratio:16/10;background:#eef1f4;display:flex;align-items:center;justify-content:center;overflow:hidden}}
.ph img{{width:100%;height:100%;object-fit:cover;display:block}}
.meta,.cap,.sub{{padding:0 12px}}
.meta{{padding-top:10px;font-size:13px;color:var(--muted)}}
.cap{{font-size:14px;margin:4px 0}}
.sub{{font-size:12px;color:var(--muted);padding-bottom:8px}}
.badge{{display:inline-block;min-width:18px;text-align:center;border-radius:5px;color:#fff;font-size:11px;padding:1px 5px;margin-right:4px}}
.bA{{background:var(--a)}}.bB{{background:var(--b)}}
table{{width:100%;border-collapse:collapse;font-size:13px;background:#fff;display:block;overflow-x:auto}}
th,td{{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}}
th{{background:#f1f4f7;position:sticky;top:0}}
.note{{background:#fff;border:1px solid var(--line);border-left:4px solid var(--a);border-radius:10px;padding:12px 14px;margin:14px 0}}
@media (max-width:700px){{
 .kpi{{grid-template-columns:repeat(2,1fr)}}
 .grid{{grid-template-columns:1fr}}
 .wrap{{padding:18px 14px 48px}}
 .ph{{aspect-ratio:4/3}}
}}
</style></head><body><div class="wrap">
<h1>r18 巍山·漾濞·永平：山区日常与背运劳作采集</h1>
<p class="lead">大面积采集，不绘图。净新只计本轮新见；strict 与 publishable 一律 0，结论只用 evidence_grade。</p>
{kpi}
<div class="note">A 级 {grade.get("A",0)} 幅均为天摩牙寺三公主殿塑像（同殿两视角）；三县公开图文未见白族人群盛装实拍。B 级 {grade.get("B",0)} 幅单列，不计白族净新。</div>
<h2>证据卡（A 级在前）</h2>
<section class="grid">
{''.join(cards)}
</section>
<h2>乡镇分布</h2>
<table><thead><tr><th>县／乡镇</th><th>候选</th><th>A</th><th>B</th><th>C</th><th>D</th></tr></thead><tbody>
{''.join(f'<tr><td>{html.escape(r["county"])}／{html.escape(r["township"])}</td><td>{r["candidates"]}</td><td>{r["a_new"]}</td><td>{r["b_unset"]}</td><td>{r["c_excluded"]}</td><td>{r["d_duplicates"]}</td></tr>' for r in delta)}
</tbody></table>
<h2>场合分布</h2>
<table><thead><tr><th>场合</th><th>幅数</th></tr></thead><tbody>
{''.join(f'<tr><td>{html.escape(k)}</td><td>{v}</td></tr>' for k, v in occ.most_common())}
</tbody></table>
</div>
<script>
(function(){{
  function qa(){{
    var imgs=[].slice.call(document.images);
    var bad=imgs.filter(function(i){{return !i.complete||i.naturalWidth===0}}).length;
    var res=performance.getEntriesByType('resource').filter(function(e){{return !/^(file:|data:)/.test(e.name)}}).length;
    var out='overflowX='+(document.documentElement.scrollWidth-document.documentElement.clientWidth)
      +'|docW='+document.documentElement.scrollWidth
      +'|imgs='+imgs.length+'|broken='+bad+'|decoded='+imgs.filter(function(i){{return i.complete&&i.naturalWidth>0}}).length
      +'|external='+res+'|cards='+document.querySelectorAll('.card').length;
    var p=document.createElement('pre'); p.id='qa-out'; p.textContent='QA|'+out; p.style.display='none'; document.body.appendChild(p);
    document.title='QA '+out;
  }}
  if(document.readyState==='complete') qa(); else window.addEventListener('load',qa);
}})();
</script>
</body></html>'''
(CACHE / 'report.html').write_text(doc, encoding='utf-8')
print('report.html ->', CACHE / 'report.html', round(len(doc.encode()) / 1e6, 2), 'MB')

if errors:
    print('\n'.join('ERROR ' + e for e in errors))
    sys.exit(1)
print('build PASS')
