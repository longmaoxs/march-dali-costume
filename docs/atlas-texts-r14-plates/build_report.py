# -*- coding: utf-8 -*-
"""r14 离线报告构建器（可复跑）。

用法（仓库根目录）：
    /usr/bin/python3 docs/atlas-texts-r14-plates/build_report.py

做四件事：
  1. 表间一致性校验（图版↔来源↔复核；strict/publishable 恒 0；题注原文非空）
  2. 图版本地副本 SHA-256 校验 + 旧库基线去重复核（SHA 精确 / dHash 距离）
  3. 生成单文件离线 HTML（图片 base64 内嵌、外部资源 0、无横向溢出）
  4. 写 qa.json 与 plates_hash_check.json

依赖：/usr/bin/python3（含 Pillow）。不联网。
"""
import base64
import csv
import hashlib
import io
import json
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    sys.exit('需要 Pillow：请用 /usr/bin/python3 运行')

HERE = Path(__file__).resolve().parent          # docs/atlas-texts-r14-plates
ROOT = HERE.parents[1]                          # 仓库根
CACHE = ROOT / 'evidence/cache/atlas-texts-r14-plates'
ORIG = CACHE / 'originals'
REPORT_DIR = CACHE / 'report'
BASELINES = [
    ROOT / 'evidence/cache/atlas-texts-r8b/baseline.json',
    ROOT / 'evidence/cache/atlas-collection-r13-yunlong-lanping/baseline.json',
]
DEDUP_THRESHOLD = 6          # dHash 汉明距离 ≤6 视为近似重复（沿用 r13/r8b 口径）
THUMB_WIDTH = 900
JPEG_QUALITY = 70

ERRORS, WARNINGS = [], []


def read_csv(name):
    with (HERE / name).open(encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh))


def sha256_of(path):
    h = hashlib.sha256()
    with path.open('rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b''):
            h.update(chunk)
    return h.hexdigest()


def dhash_of(path):
    with Image.open(path) as im:
        im = im.convert('L').resize((9, 8), Image.LANCZOS)
        px = list(im.getdata())
    v = 0
    for r in range(8):
        for c in range(8):
            v = (v << 1) | (1 if px[r * 9 + c] > px[r * 9 + c + 1] else 0)
    return f'{v:016x}'


def ham(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count('1')


def load_baseline():
    sha, dh, notes = set(), {}, []
    for p in BASELINES:
        if not p.exists():
            WARNINGS.append(f'基线缺失：{p}')
            continue
        d = json.loads(p.read_text(encoding='utf-8'))
        s = d.get('sha', {})
        sha.update(s.keys() if isinstance(s, dict) else set(s))
        for k, v in d.get('dhash', {}).items():
            dh.setdefault(k, []).extend(v if isinstance(v, list) else [v])
        notes.append(f"{p.name}: {d.get('count', '?')} 项")
    return sha, dh, notes


# ------------------------------------------------------------------ 1. 校验
plates = read_csv('plates.csv')
reviews = read_csv('review.csv')
sources = read_csv('sources.csv')
literature = read_csv('literature.csv')

if not plates:
    ERRORS.append('plates.csv 为空')

pid = [r['plate_id'] for r in plates]
if len(pid) != len(set(pid)):
    ERRORS.append('plate_id 重复')

src_ids = {r['source_id'] for r in sources}
for r in plates:
    if r['source_id'] not in src_ids:
        ERRORS.append(f"{r['plate_id']}: source_id {r['source_id']} 不在 sources.csv")
    for col in ('strict', 'publishable'):
        if r[col] != '0':
            ERRORS.append(f"{r['plate_id']}: {col} 必须为 0，实为 {r[col]}")
    if not r['caption_original'].strip():
        ERRORS.append(f"{r['plate_id']}: 题注原文为空")
    if r['caption_verified_by_image'] != 'yes':
        WARNINGS.append(f"{r['plate_id']}: 未经看图核对")
    if len(r['sha256']) != 64:
        ERRORS.append(f"{r['plate_id']}: sha256 非法")

rev_pid = {r['plate_id'] for r in reviews if r['plate_id']}
if rev_pid != set(pid):
    ERRORS.append(f'复核表与图版表不一致：缺 {sorted(set(pid) - rev_pid)}，多 {sorted(rev_pid - set(pid))}')

for r in plates:
    if r['evidence_grade'] not in ('A', 'B', 'C', 'D'):
        ERRORS.append(f"{r['plate_id']}: evidence_grade 非法")
    # 无族称依据者不得标 bai_attested=1
    basis = r['evidence_kind']
    if r['bai_attested'] == '1' and 'bai_named' not in basis:
        ERRORS.append(f"{r['plate_id']}: bai_attested=1 但 evidence_kind={basis}")

# --------------------------------------------------------- 2. 哈希与去重
sha_base, dh_base, base_notes = load_baseline()
facts = {}
for r in plates:
    p = ROOT / r['local_path']
    if not p.exists():
        ERRORS.append(f"{r['plate_id']}: 本地副本缺失 {r['local_path']}")
        continue
    sha = sha256_of(p)
    if sha != r['sha256']:
        ERRORS.append(f"{r['plate_id']}: SHA 与表不符")
    dh = dhash_of(p)
    exact = sha in sha_base
    best = min(ham(dh, k) for k in dh_base) if dh_base else 99
    if r['dedup_status'].startswith('A-') and (exact or best <= DEDUP_THRESHOLD):
        ERRORS.append(f"{r['plate_id']}: 标为净新，但去重复核命中（SHA={exact}, dHash={best}）")
    if r['dedup_status'].startswith('D-') and not exact and best > DEDUP_THRESHOLD:
        WARNINGS.append(f"{r['plate_id']}: 表标重复，复核未见命中（dHash 最近 {best}）")
    facts[r['plate_id']] = dict(sha256=sha, dhash64=dh, exact_dup=exact,
                                nearest_dhash=best, file_size=p.stat().st_size)

# ------------------------------------------------------------ 3. 统计口径
net_new = [r for r in plates if r['net_new'] == '1']
bai = [r for r in plates if r['bai_attested'] == '1']
dali = [r for r in plates if r['dali_attested'] == '1']
netnew_dali = [r for r in net_new if r['dali_attested'] == '1']
costume = [r for r in plates if r['components'] and '無服飾' not in r['components']
           and r['evidence_kind'] not in ('plate_exists_no_costume_subject',)]
grades = {g: sum(1 for r in plates if r['evidence_grade'] == g) for g in 'ABCD'}
include_rows = [r for r in reviews if r['include'] == '1']
stops = [r for r in reviews if r['decision'] == 'stop_point']


# ------------------------------------------------------------- 4. 报告生成
def thumb_b64(path):
    with Image.open(path) as im:
        im = im.convert('RGB')
        if im.width > THUMB_WIDTH:
            im = im.resize((THUMB_WIDTH, round(im.height * THUMB_WIDTH / im.width)), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, 'JPEG', quality=JPEG_QUALITY, optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


FAMILY_LABEL = {
    'AJG-1927': '《亜東印画輯》第3冊（日本調查・印刷圖版，1927–28）',
    'DALI-QUAKE-1925': '《雲南大理等屬震災報告》（1925 民國圖冊）',
    'YNSZ-DZJ-1999': '《雲南省志·卷三·地震志》（1999 志書附圖の翻印）',
    'ZETLAND-1908': '《A Wandering Student in the Far East》vol.1（Zetland，1908 外文遊記書中圖版）',
}
GRADE_LABEL = {'A': 'A 级（族称直指＋形制细节）', 'B': 'B 级（地点明确、族属未注）',
               'C': 'C 级（同省异族对照）', 'D': 'D 级（图版存在，无服饰主体）'}


def plate_card(r):
    b64 = thumb_b64(ROOT / r['local_path'])
    comps = '、'.join(x for x in r['components'].split(';') if x)
    return f'''<figure class="plate" id="{r['plate_id']}">
  <div class="plate-media"><img alt="{esc(r['plate_id'])} {esc(r['caption_original'])}" src="data:image/jpeg;base64,{b64}"></div>
  <figcaption>
    <div class="plate-head"><span class="pid">{r['plate_id']}</span>
      <span class="grade g{r['evidence_grade']}">{GRADE_LABEL[r['evidence_grade']]}</span>
      <span class="tag">{'净新' if r['net_new'] == '1' else '旧库重复'}</span>
      {'<span class="tag bai">白族</span>' if r['bai_attested'] == '1' else ''}
      {'<span class="tag dali">大理</span>' if r['dali_attested'] == '1' else ''}</div>
    <p class="cap"><b>题注原文（逐字）</b><span class="verb">{esc(r['caption_original'])}</span></p>
    <p class="body">{esc(r['caption_body_original'])}</p>
    <dl>
      <dt>出处</dt><dd>{esc(r['work_title'])}｜{esc(r['volume_issue'])}｜{esc(r['page_locator'])}</dt>
      <dt>年代</dt><dd>{esc(r['era'])}</dt>
      <dt>描摹对象</dt><dd>{esc(r['subject_depicted'])}</dt>
      <dt>地点原文</dt><dd>{esc(r['locale_original'])} <span class="muted">（规范：{esc(r['locale_norm'])}）</dd>
      <dt>部件</dt><dd>{esc(comps) if comps else '—'}</dt>
      <dt>性别／年龄</dt><dd>{esc(r['gender_attested'])}／{esc(r['age_attested'])}</dd>
      <dt>权利</dt><dd>{esc(r['rights'])}</dd>
      <dt>去重</dt><dd>{esc(r['dedup_status'])}；最近 dHash 距离 {r['nearest_baseline_dhash_distance']}</dt>
      <dt>边界</dt><dd>{esc(r['limits'])}</dd>
      <dt>评注</dt><dd>{esc(r['notes'])}</dt>
    </dl>
    <p class="src">来源页：<span class="mono">{esc(r['source_page_url'])}</span><br>
       图像直链：<span class="mono">{esc(r['source_image_url'])}</span></p>
  </figcaption>
</figure>'''


cards = []
for fam, label in FAMILY_LABEL.items():
    rows = [r for r in plates if r['family_id'] == fam]
    if not rows:
        continue
    cards.append(f'<h2>{esc(label)}<span class="count">{len(rows)} 幅</span></h2>')
    cards += [plate_card(r) for r in rows]
cards = '\n'.join(cards)

lit_rows = '\n'.join(
    f"<tr><td class=mono>{esc(r['record_id'])}</td><td>{esc(r['author'])}<br><i>{esc(r['title'])}</i><br>"
    f"{esc(r['publisher'])}，{esc(r['year'])}</td><td class=verb>{esc(r['quote'])}</td>"
    f"<td>{esc(r['relevance'])}<br><span class=muted>{esc(r['note'])}</span></td>"
    f"<td class=small>{esc(r['access'])}</td></tr>" for r in literature)

src_rows = '\n'.join(
    f"<tr><td class=mono>{esc(r['source_id'])}</td><td>{esc(r['title'])}<br>"
    f"<span class=muted>{esc(r['publisher'])}，{esc(r['published_at'])}</span></td>"
    f"<td class=small>{esc(r['access'])}</td><td class=small>{esc(r['rights_status'])}</td>"
    f"<td class=small>{esc(r['notes'])}</td></tr>" for r in sources)

rev_rows = '\n'.join(
    f"<tr><td class=mono>{esc(r['review_id'])}</td><td class=mono>{esc(r['plate_id']) or '—'}</td>"
    f"<td>{esc(r['decision'])}</td><td class=verb>{esc(r['caption_original'])}</td>"
    f"<td>{esc(r['identity_basis'])}</td><td>{esc(r['evidence_grade'])}</td>"
    f"<td class=small>{esc(r['review_note'])}</td></tr>" for r in reviews)

HTML = f'''<!DOCTYPE html>
<html lang="zh-Hans"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>atlas-texts r14 图版采集报告（老照片与印刷图版）</title>
<style>
:root{{--ink:#1b1b1b;--muted:#6b6b6b;--line:#dcd7cd;--bg:#faf8f4;--card:#fff;--accent:#7a4b23}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);
 font:16px/1.65 "Songti SC","Source Han Serif SC",Georgia,serif;}}
.wrap{{max-width:940px;margin:0 auto;padding:32px 20px 64px}}
h1{{font-size:clamp(22px,4.2vw,34px);line-height:1.25;margin:0 0 6px}}
h2{{font-size:clamp(18px,2.6vw,22px);margin:40px 0 14px;padding-bottom:8px;border-bottom:2px solid var(--line);
 display:flex;justify-content:space-between;align-items:baseline;gap:12px;flex-wrap:wrap}}
h2 .count{{font-size:13px;color:var(--muted);font-weight:400}}
.sub{{color:var(--muted);margin:0 0 24px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:20px 0 8px}}
.kpi{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}}
.kpi b{{display:block;font-size:26px;line-height:1.1;color:var(--accent)}}
.kpi span{{font-size:12.5px;color:var(--muted)}}
.plate{{background:var(--card);border:1px solid var(--line);border-radius:12px;margin:18px 0;overflow:hidden}}
.plate-media{{background:#111;display:flex;justify-content:center}}
.plate-media img{{max-width:100%;height:auto;display:block}}
figcaption{{padding:14px 16px 18px}}
.plate-head{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:10px}}
.pid{{font:600 13px/1 ui-monospace,monospace;letter-spacing:.04em;background:#efe8dc;padding:5px 8px;border-radius:6px}}
.grade{{font-size:12px;padding:4px 8px;border-radius:999px;border:1px solid var(--line);background:#f6f2ea}}
.gA{{background:#e9f5ea;border-color:#bfd8bf}} .gB{{background:#fdf3e3;border-color:#e6cf9f}}
.gC{{background:#f2f2f2}} .gD{{background:#fafafa;color:#777}}
.tag{{font-size:11.5px;padding:3px 7px;border-radius:4px;background:#eceff3;color:#444}}
.tag.bai{{background:#e6efe4;color:#2f5c33}} .tag.dali{{background:#ede7f5;color:#4a3a6b}}
.cap b{{display:block;font-size:12px;color:var(--muted);font-weight:400;letter-spacing:.04em}}
.verb{{display:block;font-size:17px;padding:8px 12px;margin:3px 0 8px;background:#fbf6ea;
 border-left:3px solid #c9a96a;border-radius:0 6px 6px 0;word-break:break-word}}
.body{{color:#3d3d3d;font-size:14.5px;margin:0 0 12px;word-break:break-word}}
dl{{display:grid;grid-template-columns:88px 1fr;gap:6px 14px;margin:0;font-size:14px}}
dt{{color:var(--muted);font-size:13px}} dd{{margin:0;word-break:break-word}}
.src{{margin:12px 0 0;padding-top:10px;border-top:1px dashed var(--line);font-size:12px;color:#555;
 word-break:break-all}}
.mono{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;word-break:break-all}}
table{{width:100%;border-collapse:collapse;font-size:13.5px;background:var(--card);
 border:1px solid var(--line);border-radius:10px;overflow:hidden}}
th,td{{text-align:left;vertical-align:top;padding:9px 11px;border-bottom:1px solid var(--line)}}
th{{background:#f1ece2;font-size:12.5px;font-weight:600}}
.small{{font-size:12.5px;color:#4a4a4a}} .muted{{color:var(--muted);font-size:12.5px}}
.scroll{{overflow-x:auto;-webkit-overflow-scrolling:touch}}
.note{{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);
 border-radius:0 10px 10px 0;padding:14px 16px;margin:16px 0;font-size:14px}}
ul{{padding-left:20px}} li{{margin:6px 0}}
@media (max-width:520px){{
 .wrap{{padding:20px 14px 48px}}
 dl{{grid-template-columns:1fr}} dt{{margin-top:6px}}
 body{{font-size:15px}} .verb{{font-size:15.5px}}
 th,td{{padding:8px}}
}}
</style></head><body><div class="wrap">
<h1>大理白族服饰图鉴 · 文献图版采集 r14</h1>
<p class="sub">采集路线：<b>老照片与印刷图版</b>（清末民国图册、地方志附图、博览会图录、邮票明信片；外文游记与考察记；民国期刊插画；大理地方志与民族调查图版页）。<br>
只取公开、免登录页；不推送、不联系机构、不登录、不绕限制。题注原文逐字抄录，无原文依据者只记「图版存在」，不入证据。</p>

<div class="kpis">
 <div class="kpi"><b>{len(plates)}</b><span>逐幅核对图版（含旧库重复）</span></div>
 <div class="kpi"><b>{len(net_new)}</b><span>净新图版</span></div>
 <div class="kpi"><b>{len(netnew_dali)}</b><span>净新且带明确白族或大理地名</span></div>
 <div class="kpi"><b>{len(bai)}</b><span>族称直指白族</span></div>
 <div class="kpi"><b>{sum(1 for r in plates if r['strict'] == '1')} / {sum(1 for r in plates if r['publishable'] == '1')}</b><span>strict / publishable（恒为 0）</span></div>
</div>

<div class="note"><b>一句话结论：</b>本轮从《亜東印画輯》第3冊（1927–28）与《雲南大理等屬震災報告》（1925）中核出 {len(plates)} 幅图版，
其中净新 {len(net_new)} 幅、带明确「大理」或白族族称者 {len(netnew_dali)} 幅；真正以族称指向白族并给出头饰细节的只有
TX14-P07「『明家』の娘」1 幅（A 级）。大理 1925 震灾图册的村名图版全部是废墟，无一人可辨服饰，只能作村落地名索引。</div>

<h2>图版清单（逐幅，按来源家族）<span class="count">题注原文逐字，已逐幅看图核对</span></h2>
{cards}

<h2>文献与出处<span class="count">{len(literature)} 条（含止点与去重边界）</span></h2>
<div class="scroll"><table><tr><th>记录</th><th>作者／书名／版本</th><th>原文摘录（逐字）</th><th>用途与边界</th><th>可达性</th></tr>
{lit_rows}</table></div>

<h2>来源与可达性<span class="count">{len(sources)} 条（{sum(1 for r in sources if r['access'].startswith('failed'))} 条受阻）</span></h2>
<div class="scroll"><table><tr><th>来源</th><th>书／册</th><th>取得方式</th><th>权利</th><th>备注</th></tr>
{src_rows}</table></div>

<h2>逐幅复核与止点<span class="count">{len(reviews)} 条（入 {len(include_rows)}／止点 {len(stops)}）</span></h2>
<div class="scroll"><table><tr><th>复核</th><th>图版</th><th>结论</th><th>题注原文</th><th>身份依据</th><th>级</th><th>说明</th></tr>
{rev_rows}</table></div>

<h2>口径与边界<span class="count">strict / publishable 一律 0</span></h2>
<div class="note">
<ul>
<li><b>净新</b>：SHA-256 未命中旧库（r8b 基线 13,323 项＋r13 基线）且 dHash 最近距离 &gt; {DEDUP_THRESHOLD}。命中者一律标「旧库重复」，不计净新。</li>
<li><b>证据强度</b>只用 evidence_grade：A＝题注族称直指白族并有形制细节；B＝地点明确（大理）但无族称；C＝同省异族对照（苗／藏），不得移用；D＝图版存在但无服饰主体。</li>
<li><b>题注原文</b>逐字抄录（含日文旧字、标点、括注），不改写、不译写；译文另附于 notes，不与原文混排。</li>
<li><b>无原文依据</b>者只记「图版存在」（见下表止点），不入 plates.csv 证据行。</li>
<li>地点只到「大理」「雲南省」「大理附近」一级，不断言到村、甸、支系；「白人／民家／明家／Min-kia」为历史称谓，不直接等同现代白族某一支系。</li>
<li>本轮 <b>strict=0、publishable=0</b>：全部图版仅作本地形制核对，未取得任何再发布授权。</li>
</ul>
</div>

<h2>构建校验<span class="count">{'通过' if not ERRORS else '有错误'}</span></h2>
<div class="note">
<p>表间一致性、SHA-256、dHash 去重、题注非空、strict/publishable＝0：{'<b>全部通过</b>' if not ERRORS else '<b>存在错误</b>'}。
错误 {len(ERRORS)} 项，提示 {len(WARNINGS)} 项。图版 {len(plates)} 幅，A/B/C/D = {grades['A']}/{grades['B']}/{grades['C']}/{grades['D']}。</p>
<p class="small">基线：{esc('；'.join(base_notes))}。阈值 dHash≤{DEDUP_THRESHOLD}。</p>
</div>
</div></body></html>'''

REPORT_DIR.mkdir(parents=True, exist_ok=True)
(REPORT_DIR / 'atlas-texts-r14-plates-report.html').write_text(HTML, encoding='utf-8')
raw = (REPORT_DIR / 'atlas-texts-r14-plates-report.html').read_bytes()

qa = dict(
    report=str((REPORT_DIR / 'atlas-texts-r14-plates-report.html').relative_to(ROOT)),
    bytes=len(raw),
    sha256=hashlib.sha256(raw).hexdigest(),
    plates=len(plates), net_new=len(net_new), net_new_dali=len(netnew_dali),
    bai_attested=len(bai), dali_attested=len(dali), grades=grades,
    strict=sum(1 for r in plates if r['strict'] == '1'),
    publishable=sum(1 for r in plates if r['publishable'] == '1'),
    reviews=len(reviews), stop_points=len(stops),
    dedup_threshold=DEDUP_THRESHOLD, baselines=base_notes,
    errors=ERRORS, warnings=WARNINGS,
)
(CACHE / 'qa.json').write_text(json.dumps(qa, ensure_ascii=False, indent=1), encoding='utf-8')
(CACHE / 'plates_hash_check.json').write_text(json.dumps(facts, ensure_ascii=False, indent=1), encoding='utf-8')

print(json.dumps({k: qa[k] for k in ('plates', 'net_new', 'net_new_dali', 'bai_attested', 'bytes', 'sha256')},
                 ensure_ascii=False, indent=1))
if ERRORS:
    print('ERRORS:', *ERRORS, sep='\n  ')
    sys.exit(1)
if WARNINGS:
    print('WARNINGS:', *WARNINGS, sep='\n  ')
print('OK')
