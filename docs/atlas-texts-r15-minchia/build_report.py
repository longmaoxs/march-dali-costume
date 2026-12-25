# -*- coding: utf-8 -*-
"""r15 离线报告构建器（可复跑）。

用法（仓库根目录）：
    /usr/bin/python3 docs/atlas-texts-r15-minchia/build_report.py

做四件事：
  1. 表间一致性校验（段落↔来源↔复核；图版↔复核；strict/publishable 恒 0）
  2. **原文逐字复核**：把每条 quote_original 去空白后回查 raw/ 内原抓取件，必须仍能命中
  3. 图版本地副本 SHA-256 校验 + 旧库基线去重复核
  4. 生成单文件离线 HTML（图片 base64 内嵌、外部资源 0）+ 写 qa.json

依赖：/usr/bin/python3（含 Pillow）。不联网。
"""
import base64
import csv
import hashlib
import io
import json
import re
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    sys.exit('需要 Pillow：请用 /usr/bin/python3 运行')

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-texts-r15-minchia'
RAW = CACHE / 'raw'
REPORT_DIR = CACHE / 'report'
BASELINES = [
    ROOT / 'evidence/cache/atlas-texts-r8b/baseline.json',
    ROOT / 'evidence/cache/atlas-collection-r13-yunlong-lanping/baseline.json',
]
R14_FACTS = ROOT / 'evidence/cache/atlas-texts-r14-plates/plates_hash_check.json'
DEDUP_THRESHOLD = 6
THUMB_WIDTH = 900
JPEG_QUALITY = 72

ERR, WARN = [], []


def read_csv(name):
    with (HERE / name).open(encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh))


def sha256_of(path):
    h = hashlib.sha256()
    with path.open('rb') as fh:
        for c in iter(lambda: fh.read(1 << 16), b''):
            h.update(c)
    return h.hexdigest()


def dhash_of(path):
    with Image.open(path) as im:
        g = im.convert('L').resize((9, 8), Image.LANCZOS)
        px = list(g.getdata())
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
            WARN.append(f'基线缺失：{p}')
            continue
        d = json.loads(p.read_text(encoding='utf-8'))
        sha.update(d.get('sha', []))
        for k, v in d.get('dhash', {}).items():
            dh.setdefault(k, []).extend(v if isinstance(v, list) else [v])
        notes.append(f"{p.parent.name}: {d.get('count', '?')} 项")
    if R14_FACTS.exists():
        d = json.loads(R14_FACTS.read_text(encoding='utf-8'))
        for v in d.values():
            sha.add(v['sha256'])
            dh.setdefault(v['dhash64'], []).append(v['sha256'])
        notes.append(f'r14 图版事实表: {len(d)} 幅')
    else:
        WARN.append('r14 事实表缺失')
    return sha, dh, notes


def strip_ws(s):
    return re.sub(r'\s+', '', s or '')


# ------------------------------------------------------------- 1. 读表
tp = read_csv('text-passages.csv')
plates = read_csv('plates.csv')
lit = read_csv('literature.csv')
src = read_csv('sources.csv')
rev = read_csv('review.csv')

SRC_RAW = {
    'TX15-T01': 'fr_garnier_t1_yunnan_taly.html',
    'TX15-T02': 'fr_garnier_t1_taly_saigon.html',
    'TX15-T03': 'fr_bonin1897_bsg.html',
    'TX15-T04': 'en_cath_china.txt',
    'TX15-T05': 'en_morrison1895_pg19172.txt',
    'TX15-T06': 'en_morrison1895_pg19172.txt',
    'TX15-T07': 'en_anderson1876_pg67758.txt',
    'TX15-T08': 'ja_ajg_03_179.txt',
    'TX15-T09': 'ja_ajg_03_138.txt',
    'TX15-T10': 'zh_laoshe_dianxingduanji.txt',
    'TX15-T11': 'zh_laoshe_dianxingduanji.txt',
}


def raw_text(fn):
    p = RAW / fn
    t = p.read_text(encoding='utf-8', errors='replace')
    if fn.endswith('.html'):
        t = re.sub(r'<script.*?</script>', '', t, flags=re.S)
        t = re.sub(r'<style.*?</style>', '', t, flags=re.S)
        t = re.sub(r'<[^>]+>', '', t)
        t = (t.replace('&#160;', ' ').replace('&#32;', ' ')
              .replace('&amp;', '&').replace('&#39;', "'").replace('&quot;', '"'))
    if fn.startswith('ja_'):
        d = json.loads(t)
        t = re.sub(r'<[^>]+>', '', d['extmetadata']['ImageDescription']['value'])
        t = t.replace('&amp;', '&').replace('&#160;', ' ')
    return t


# ------------------------------------------------------------- 2. 校验
if not tp:
    ERR.append('text-passages.csv 为空')

ids = [r['passage_id'] for r in tp]
if len(ids) != len(set(ids)):
    ERR.append('passage_id 重复')

src_ids = {r['source_id'] for r in src}
lit_ids = {r['record_id'] for r in lit}
for r in tp:
    if r['source_id'] not in src_ids:
        ERR.append(f"{r['passage_id']}: source_id {r['source_id']} 不在 sources.csv")
    if r['record_id'] not in lit_ids:
        ERR.append(f"{r['passage_id']}: record_id {r['record_id']} 不在 literature.csv")
    for col in ('strict', 'publishable'):
        if r[col] != '0':
            ERR.append(f"{r['passage_id']}: {col} 须为 0")
    if not r['quote_original'].strip():
        ERR.append(f"{r['passage_id']}: 原文为空")
    if not r['quote_translation_zh'].strip():
        ERR.append(f"{r['passage_id']}: 缺译文")
    if r['evidence_grade'] not in ('A', 'B', 'C', 'D'):
        ERR.append(f"{r['passage_id']}: evidence_grade 非法")
    if r['bai_attested'] == '1' and 'bai_named' not in r['evidence_kind']:
        ERR.append(f"{r['passage_id']}: bai_attested=1 但 kind={r['evidence_kind']}")
    # 逐字复核
    fn = SRC_RAW.get(r['passage_id'])
    if not fn or not (RAW / fn).exists():
        ERR.append(f"{r['passage_id']}: 缺原始件 {fn}")
    else:
        if strip_ws(r['quote_original']) not in strip_ws(raw_text(fn)):
            ERR.append(f"{r['passage_id']}: 原文在 raw/ 原件内回查不到（可能被改动）")
    # 族称必须真的出现在原文里
    tf = r['term_form']
    if tf and not tf.startswith('猓') and tf not in r['quote_original']:
        WARN.append(f"{r['passage_id']}: term_form「{tf}」未出现在原文中")
    if r['page_verified'] != 'yes':
        WARN.append(f"{r['passage_id']}: 页码未经带页核验（{r['page_locator']}）")

# 图版
pid = [r['plate_id'] for r in plates]
if len(pid) != len(set(pid)):
    ERR.append('plate_id 重复')
for r in plates:
    if r['source_id'] not in src_ids:
        ERR.append(f"{r['plate_id']}: source_id 不在 sources.csv")
    for col in ('strict', 'publishable'):
        if r[col] != '0':
            ERR.append(f"{r['plate_id']}: {col} 须为 0")
    if not r['caption_original'].strip():
        ERR.append(f"{r['plate_id']}: 题注为空")
    if len(r['sha256']) != 64:
        ERR.append(f"{r['plate_id']}: sha256 非法")

# 复核表覆盖
rev_t = {r['target_id'] for r in rev}
for r in tp:
    if r['passage_id'] not in rev_t:
        ERR.append(f"{r['passage_id']}: 复核表缺条目")
for r in plates:
    if r['plate_id'] not in rev_t:
        ERR.append(f"{r['plate_id']}: 复核表缺条目")

# ------------------------------------------------------------- 3. 哈希/去重
sha_base, dh_base, base_notes = load_baseline()
facts = {}
for r in plates:
    p = ROOT / r['local_path']
    if not p.exists():
        ERR.append(f"{r['plate_id']}: 本地副本缺失 {r['local_path']}")
        continue
    s = sha256_of(p)
    if s != r['sha256']:
        ERR.append(f"{r['plate_id']}: SHA 与表不符")
    d = dhash_of(p)
    exact = s in sha_base
    best = min(ham(d, k) for k in dh_base) if dh_base else 99
    if r['net_new'] == '1' and (exact or best <= DEDUP_THRESHOLD):
        ERR.append(f"{r['plate_id']}: 标净新但去重命中（SHA={exact}, dHash={best}）")
    facts[r['plate_id']] = dict(sha256=s, dhash64=d, exact_dup=exact, nearest_dhash=best,
                                file_size=p.stat().st_size)

# ------------------------------------------------------------- 4. 统计
net_new_tp = [r for r in tp if r['net_new'] == '1']
net_new_pl = [r for r in plates if r['net_new'] == '1']
costume_tp = [r for r in tp if r['costume_relevant'] == '1']
bai_tp = [r for r in tp if r['bai_attested'] == '1']
dali_tp = [r for r in tp if r['dali_attested'] == '1']
grades_t = {g: sum(1 for r in tp if r['evidence_grade'] == g) for g in 'ABCD'}
grades_p = {g: sum(1 for r in plates if r['evidence_grade'] == g) for g in 'ABCD'}


def term_hits(pat):
    rx = re.compile(pat)
    return [r for r in tp if rx.search(r['quote_original'])]


hits_minchia = term_hits(r'Min[- ]?kia|Min[- ]?chia|Minchia')
hits_minjia = term_hits(r'民家')
hits_mingjia = term_hits(r'明家')
stops = [r for r in rev if r['decision'].startswith('stop')]

FAMILY_LABEL = {
    'GARNIER-1873-FR': '法文·Garnier／Doudart de Lagrée《印度支那探查记》t.1（1873）',
    'BONIN-1897-FR': '法文·Bonin〈红河源头考〉（1897，法国地理学会刊）',
    'CATH-ENC-1913': '英文·《Catholic Encyclopedia》«China»（1913）',
    'MORRISON-1895': '英文·Morrison《An Australian in China》（1895）',
    'ANDERSON-1876': '英文·Anderson《Mandalay to Momien》（1876）',
    'AJG-1927': '日文·《亜東印画輯》第3冊（1927–28）',
    'LAOSHE-1939-ZH': '中文·老舍《滇行短記》（1939）',
}
GRADE_LABEL = {'A': 'A 级（族称直指＋形制细节）', 'B': 'B 级（族称＋地点，无服饰）',
               'C': 'C 级（族称仅作并列／仅名称）', 'D': 'D 级（图版无服饰主体）'}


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


def passage_card(r):
    return f'''<article class="psg" id="{r['passage_id']}">
  <header><span class="pid">{r['passage_id']}</span>
    <span class="grade g{r['evidence_grade']}">{GRADE_LABEL[r['evidence_grade']]}</span>
    <span class="tag">{'净新' if r['net_new'] == '1' else '前轮已录'}</span>
    {'<span class="tag bai">族称→白族</span>' if r['bai_attested'] == '1' else ''}
    {'<span class="tag dali">大理</span>' if r['dali_attested'] == '1' else ''}
    {'<span class="tag cos">涉服饰</span>' if r['costume_relevant'] == '1' else ''}
    <span class="term">旧称作「{esc(r['term_form'])}」</span></header>
  <p class="verb">{esc(r['quote_original'])}</p>
  <p class="trans"><b>译文</b>{esc(r['quote_translation_zh'])}</p>
  <dl>
    <dt>出处</dt><dd>{esc(r['work_title'])}｜{esc(r['volume_issue'])}｜{esc(r['page_locator'])}
      <span class="muted">（页核：{esc(r['page_verified'])}）</span></dd>
    <dt>语种</dt><dd>{esc(r['lang'])}　<b>旧称规范</b>：{esc(r['term_normalized'])}</dd>
    <dt>身份依据</dt><dd>{esc(r['identity_basis'])}</dd>
    <dt>证据</dt><dd>grade {esc(r['evidence_grade'])}／kind {esc(r['evidence_kind'])}</dd>
    <dt>边界</dt><dd>{esc(r['limits'])}</dd>
    <dt>评注</dt><dd>{esc(r['notes'])}</dd>
  </dl>
  <p class="src">来源页：<span class="mono">{esc(r['source_page_url'])}</span></p>
</article>'''


cards = []
for fam, label in FAMILY_LABEL.items():
    rows = [r for r in tp if r['family_id'] == fam]
    if not rows:
        continue
    cards.append(f'<h2>{esc(label)}<span class="count">{len(rows)} 条</span></h2>')
    cards += [passage_card(r) for r in rows]
cards = '\n'.join(cards)

plate_cards = []
for r in plates:
    b64 = thumb_b64(ROOT / r['local_path'])
    plate_cards.append(f'''<figure class="plate">
  <div class="media"><img alt="{esc(r['plate_id'])}" src="data:image/jpeg;base64,{b64}"></div>
  <figcaption><b>{esc(r['plate_id'])}</b>　<span class="verb2">{esc(r['caption_original'])}</span>
  <span class="muted">{esc(r['volume_issue'])}｜{esc(r['page_locator'])}｜grade {esc(r['evidence_grade'])}｜
  {esc(r['dedup_status'])}</span>
  <p>{esc(r['notes'])}</p></figcaption></figure>''')
plate_cards = '\n'.join(plate_cards)

lit_rows = '\n'.join(
    f"<tr><td class=mono>{esc(r['record_id'])}</td><td>{esc(r['author'])}<br><i>{esc(r['title'])}</i><br>"
    f"{esc(r['publisher'])}，{esc(r['year'])}</td><td class=verb2>{esc(r['quote'][:260])}</td>"
    f"<td>{esc(r['relevance'])}</td><td class=small>{esc(r['access'])}</td></tr>" for r in lit)

src_rows = '\n'.join(
    f"<tr><td class=mono>{esc(r['source_id'])}</td><td>{esc(r['title'])}</td>"
    f"<td class=small>{esc(r['access'])}</td><td class=small>{esc(r['rights_status'][:80])}</td>"
    f"<td class=small>{esc(r['notes'][:160])}</td></tr>" for r in src)

rev_rows = '\n'.join(
    f"<tr><td class=mono>{esc(r['review_id'])}</td><td class=mono>{esc(r['target_id'])}</td>"
    f"<td>{esc(r['decision'])}</td><td class=verb2>{esc(r['quote_or_caption'][:140])}</td>"
    f"<td class=small>{esc(r['identity_basis'][:120])}</td><td>{esc(r['evidence_grade'])}</td></tr>"
    for r in rev)

HTML = f'''<!DOCTYPE html>
<html lang="zh-Hans"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>atlas-texts r15 文字入口报告（Min-chia／民家）</title>
<style>
:root{{--ink:#1b1b1b;--muted:#6b6b6b;--line:#dcd7cd;--bg:#faf8f4;--card:#fff;--accent:#5a4630}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 "Songti SC","Source Han Serif SC",Georgia,serif}}
.wrap{{max-width:940px;margin:0 auto;padding:32px 20px 64px}}
h1{{font-size:clamp(22px,4.2vw,32px);line-height:1.25;margin:0 0 6px}}
h2{{font-size:clamp(17px,2.6vw,21px);margin:38px 0 12px;padding-bottom:8px;border-bottom:2px solid var(--line);
 display:flex;justify-content:space-between;align-items:baseline;gap:12px;flex-wrap:wrap}}
h2 .count{{font-size:13px;color:var(--muted);font-weight:400}}
.sub{{color:var(--muted);margin:0 0 20px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:20px 0 8px}}
.kpi{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}}
.kpi b{{display:block;font-size:26px;line-height:1.1;color:var(--accent)}}
.kpi span{{font-size:12.5px;color:var(--muted)}}
.psg{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px 16px;margin:16px 0}}
.psg header{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:10px}}
.pid{{font:600 13px/1 ui-monospace,monospace;background:#efe8dc;padding:5px 8px;border-radius:6px}}
.grade{{font-size:12px;padding:4px 8px;border-radius:999px;border:1px solid var(--line);background:#f6f2ea}}
.gA{{background:#e9f5ea;border-color:#bfd8bf}} .gB{{background:#fdf3e3;border-color:#e6cf9f}}
.gC{{background:#f2f2f2}} .gD{{background:#fafafa;color:#777}}
.tag{{font-size:11.5px;padding:3px 7px;border-radius:4px;background:#eceff3;color:#444}}
.tag.bai{{background:#e6efe4;color:#2f5c33}} .tag.dali{{background:#ede7f5;color:#4a3a6b}}
.tag.cos{{background:#fdecec;color:#7a2f2f}}
.term{{font-size:12px;color:var(--muted);margin-left:auto}}
.verb{{font-size:16.5px;padding:10px 12px;margin:0 0 10px;background:#fbf6ea;border-left:3px solid #c9a96a;
 border-radius:0 6px 6px 0;word-break:break-word}}
.verb2{{font-size:13.5px;color:#3b3b3b;word-break:break-word}}
.trans{{font-size:14.5px;color:#3d3d3d;margin:0 0 10px;word-break:break-word}}
.trans b{{font-size:12px;color:var(--muted);font-weight:400;margin-right:6px}}
dl{{display:grid;grid-template-columns:76px 1fr;gap:5px 12px;margin:0;font-size:13.8px}}
dt{{color:var(--muted);font-size:12.5px}} dd{{margin:0;word-break:break-word}}
.src{{margin:10px 0 0;padding-top:8px;border-top:1px dashed var(--line);font-size:11.8px;color:#555;word-break:break-all}}
.mono{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11.5px;word-break:break-all}}
.plate{{background:var(--card);border:1px solid var(--line);border-radius:12px;margin:14px 0;overflow:hidden}}
.media{{background:#111;display:flex;justify-content:center}}
.media img{{max-width:100%;height:auto;display:block}}
figcaption{{padding:10px 14px 14px;font-size:13.5px}}
table{{width:100%;border-collapse:collapse;font-size:13px;background:var(--card);border:1px solid var(--line);
 border-radius:10px;overflow:hidden}}
th,td{{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid var(--line)}}
th{{background:#f1ece2;font-size:12px}}
.small{{font-size:12px;color:#4a4a4a}} .muted{{color:var(--muted);font-size:12px}}
.scroll{{overflow-x:auto;-webkit-overflow-scrolling:touch}}
.note{{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);
 border-radius:0 10px 10px 0;padding:14px 16px;margin:14px 0;font-size:14px}}
ul{{padding-left:20px}} li{{margin:6px 0}}
@media (max-width:520px){{
 .wrap{{padding:20px 14px 48px}} dl{{grid-template-columns:1fr}} dt{{margin-top:6px}}
 body{{font-size:15px}} .verb{{font-size:15px}} th,td{{padding:7px}} .term{{margin-left:0;width:100%}}
}}
</style></head><body><div class="wrap">
<h1>大理白族服饰图鉴 · 文字入口 r15：Min-chia／Min-kia／民家</h1>
<p class="sub">入口＝<b>白族在西文与中文旧记录里的旧称</b>（Min-chia／Min-kia／Minchia／Minkia／民家／明家／Min-kia Tze）。
1830–1940 年间法文考察记、英文游记与参考书、日本调查画册、中文游记四路并进，只取<b>公开免登录</b>页；
原文逐字摘录，译文另栏并列；<b>净新</b>只算旧库之外的。</p>

<div class="kpis">
 <div class="kpi"><b>{len(tp)}</b><span>文字段落（逐字）</span></div>
 <div class="kpi"><b>{len(net_new_tp)}</b><span>其中净新段落</span></div>
 <div class="kpi"><b>{len(hits_minchia)}</b><span>Min-chia／Minchia／Minkia 命中</span></div>
 <div class="kpi"><b>{len(hits_minjia)}</b><span>「民家」命中</span></div>
 <div class="kpi"><b>{len(hits_mingjia)}</b><span>「明家」命中</span></div>
 <div class="kpi"><b>{len(net_new_pl)}</b><span>净新图版</span></div>
 <div class="kpi"><b>{sum(1 for r in tp if r['strict'] == '1')} / {sum(1 for r in tp if r['publishable'] == '1')}</b><span>strict / publishable（恒 0）</span></div>
</div>

<div class="note"><b>一句话结论：</b>本轮四条渠道共得 {len(tp)} 条逐字段落，净新 {len(net_new_tp)} 条；
以族称直指白族并有形制细节的 A 级只有 2 条——1873 年 Garnier t.1 第518页「Min-kia 妇女不缠足、男女青年戴银珠帽」，
与 1927 年《亜東印画輯》『明家』の娘（前轮已录）的「銀細工の珠」头饰，前后 54 年同一条线索。
净新图版 <b>0</b> 幅：全 8 冊《亜東印画輯》1,422 页枚举后，雲南只在第3冊（第36–53回），明家仅 1 张且前轮已录。</div>

<h2>文字段落（逐字原文＋译文）<span class="count">按渠道家族排列</span></h2>
{cards}

<h2>图版复核（全部为旧库重复）<span class="count">{len(plates)} 幅</span></h2>
{plate_cards}

<h2>文献与出处<span class="count">{len(lit)} 条</span></h2>
<div class="scroll"><table><tr><th>记录</th><th>作者／书名／版本</th><th>原文摘录</th><th>用途</th><th>可达性</th></tr>
{lit_rows}</table></div>

<h2>来源与可达性<span class="count">{len(src)} 条（受阻 {sum(1 for r in src if r['access'].startswith('blocked'))}）</span></h2>
<div class="scroll"><table><tr><th>来源</th><th>书／库</th><th>取得方式</th><th>权利</th><th>备注</th></tr>
{src_rows}</table></div>

<h2>逐条复核与止点<span class="count">{len(rev)} 条（止点 {len(stops)}）</span></h2>
<div class="scroll"><table><tr><th>复核</th><th>对象</th><th>结论</th><th>原文／题注</th><th>身份依据</th><th>级</th></tr>
{rev_rows}</table></div>

<h2>口径与边界<span class="count">strict / publishable 一律 0</span></h2>
<div class="note"><ul>
<li><b>净新</b>：旧库＝r8b 基线＋r13 基线＋r14 图版事实表（合计 {len(sha_base)} 个 SHA-256）。图版 SHA 精确命中或 dHash 距离 ≤{DEDUP_THRESHOLD} 一律标旧库重复；段落以「是否已在前轮表内著录」为判，T08 明家段前轮已录故 net_new=0。</li>
<li><b>证据强度</b>只用 evidence_grade：A＝族称直指＋形制细节；B＝族称＋地点、无服饰；C＝族称仅并列或仅名称；D＝图版无服饰主体。</li>
<li><b>旧称↔今日民族</b>：Min-chia／Min-kia／Minchia／Minkia／民家／明家 均指大理一带的原住民（今白族）；<b>猓々／Lo-lo 为罗罗（彝族）</b>，本册第138页与第179页分列，不得互串；Pen-ti／Penti 为「本地」汉移民后裔，亦非民家。</li>
<li><b>原文</b>只做空白规范化（换行→空格、CJK 去空格），不改拼写、不改标点；脚本对每条回查 raw/ 原件，回查不到即报错。</li>
<li>「民家」在中文语料里多义（民居／百姓人家 vs 族称），泛检索命中的不作族称证据（见 review TX15-R17）。</li>
</ul></div>

<h2>构建校验<span class="count">{'通过' if not ERR else '有错误'}</span></h2>
<div class="note"><p>表间一致性、原文回查、SHA-256、去重、strict/publishable＝0：{'<b>全部通过</b>' if not ERR else '<b>存在错误</b>'}。
错误 {len(ERR)} 项，提示 {len(WARN)} 项。段落 {len(tp)} 条（A/B/C/D＝{grades_t['A']}/{grades_t['B']}/{grades_t['C']}/{grades_t['D']}），
图版 {len(plates)} 幅（A/B/C/D＝{grades_p['A']}/{grades_p['B']}/{grades_p['C']}/{grades_p['D']}）。</p>
<p class="small">基线：{esc('；'.join(base_notes))}；阈值 dHash≤{DEDUP_THRESHOLD}。</p></div>
</div></body></html>'''

REPORT_DIR.mkdir(parents=True, exist_ok=True)
rpt = REPORT_DIR / 'atlas-texts-r15-minchia-report.html'
rpt.write_text(HTML, encoding='utf-8')
raw = rpt.read_bytes()

qa = dict(
    report=str(rpt.relative_to(ROOT)), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
    passages=len(tp), passages_net_new=len(net_new_tp), passages_costume=len(costume_tp),
    passages_bai=len(bai_tp), passages_dali=len(dali_tp),
    hits_minchia=len(hits_minchia), hits_minjia=len(hits_minjia), hits_mingjia=len(hits_mingjia),
    grades_passages=grades_t, plates=len(plates), plates_net_new=len(net_new_pl),
    grades_plates=grades_p, strict=sum(1 for r in tp if r['strict'] == '1'),
    publishable=sum(1 for r in tp if r['publishable'] == '1'),
    literature=len(lit), sources=len(src), reviews=len(rev), stop_points=len(stops),
    dedup_threshold=DEDUP_THRESHOLD, baseline_sha=len(sha_base), baselines=base_notes,
    errors=ERR, warnings=WARN,
)
(CACHE / 'qa.json').write_text(json.dumps(qa, ensure_ascii=False, indent=1), encoding='utf-8')
(CACHE / 'plates_hash_check.json').write_text(json.dumps(facts, ensure_ascii=False, indent=1), encoding='utf-8')

print(json.dumps({k: qa[k] for k in ('passages', 'passages_net_new', 'hits_minchia', 'hits_minjia',
                                     'hits_mingjia', 'plates', 'plates_net_new', 'bytes', 'sha256')},
                 ensure_ascii=False, indent=1))
if ERR:
    print('ERRORS:', *ERR, sep='\n  ')
    sys.exit(1)
if WARN:
    print('WARNINGS:', *WARN, sep='\n  ')
print('OK')
