#!/usr/bin/env python3
"""Build a single-file offline HTML report for atlas-collection-r13-eyuan.

Images are embedded as base64 JPEG thumbnails, so the report opens with the
network off and the originals stay in the git-ignored cache directory.
"""
import base64, csv, io, html, collections, sys
from pathlib import Path

DOCS = Path(__file__).resolve().parent
EV = DOCS / 'evidence'
BASE = Path('/Users/louis/orca/workspaces/march-dali-costume/atlas-archive-r8/evidence/cache/atlas-collection-r13-eyuan')
OUT_DIR = BASE / 'report'


def resolve(rel):
    p = Path(rel)
    if not p.is_absolute():
        p = BASE / p
    if p.exists():
        return p
    for cand in p.parent.glob(p.stem + '.*'):
        return cand
    return p
OUT = OUT_DIR / 'atlas-r13-eyuan-offline.html'
THUMB_W = 460
QUALITY = 72

TOWNSHIP_ORDER = ['凤羽镇', '茈碧湖镇', '邓川镇', '右所镇', '三营镇', '牛街乡', '乔后镇', '炼铁乡', '洱源县（乡镇原文未注）']
INTRO = {
    '凤羽镇': '凤翔书院（布扎摊、银杏下的霸王鞭）、凤翔村（2025-07 大理大学田野访谈服饰手艺老人）、佛堂村（油菜花旅拍）、起凤村（2024 开秧门与田家乐）。凤羽是本轮唯一同时拿到「书院—花田—稻田」三种场合的片区。',
    '茈碧湖镇': '松鹤村 2025 梅花文化季「云上赏梅」走秀与市集，另有 2026 摄影采风一家四口。走秀台服饰为舞台化搭配，与日常装有别。',
    '邓川镇': '中和村乳扇作坊（工作装）、邓川街省级传承人李沛和晾乳扇（黑白）、沙坝街周三集市摊主。本镇成套装仍缺。',
    '右所镇': '团结村城西组刺绣（2018）、幸福村稻田耍马舞／霸王鞭／邓川汉调（2023，含署名摄影）。',
    '三营镇': '本轮净新 0。庄稼会与集市只有人群、多民族展演远景，无白族服饰主体画面。',
    '牛街乡': '太平村王权松／罗亚美服饰作坊 9 幅与旧库 SHA 完全一致，净新 0。',
    '乔后镇': '旧库杂货铺老年夫妇 1 幅已覆盖，净新 0；其余为盐矿、白饼等场景。',
    '炼铁乡': '茄叶村宣传队入户，约 10 名妇女围坐庭院（日常蓝布包头与围腰）。',
    '洱源县（乡镇原文未注）': '市集舞台远景 1 幅，服饰细节不清，仅作场合记录。',
}

rows = list(csv.DictReader(open(EV / 'evidence.csv', encoding='utf-8')))
try:
    from PIL import Image
except ImportError:
    sys.exit('Pillow required: run inside the atlas venv')


def thumb(path):
    try:
        im = Image.open(path).convert('RGB')
        w, h = im.size
        if w > THUMB_W:
            im = im.resize((THUMB_W, round(h * THUMB_W / w)), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, 'JPEG', quality=QUALITY, optimize=True, progressive=True)
        return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()
    except Exception as e:
        print('thumb fail', path, e)
        return ''


def esc(s):
    return html.escape(s or '')


cards = collections.defaultdict(list)
for r in rows:
    src = thumb(resolve(r['local_path']))
    badge = 'badge-strict' if r['strict'] == '1' else 'badge-loose'
    label = '严格口径' if r['strict'] == '1' else '宽口径'
    cards[r['township']].append(f"""
<article class="card">
  <div class="shot">{f'<img loading="lazy" src="{src}" alt="{esc(r["subject"])}">' if src else '<div class="ph">图像缺失</div>'}</div>
  <div class="meta">
    <div class="rid">{esc(r['record_id'])} <span class="{badge}">{label}</span></div>
    <h3>{esc(r['subject'])}</h3>
    <dl>
      <dt>镇／村</dt><dd>{esc(r['township'])} · {esc(r['village'])}</dd>
      <dt>场合</dt><dd>{esc(r['occasion'])}</dd>
      <dt>服饰</dt><dd>{esc(r['garment_notes'])}</dd>
      <dt>作者／媒体</dt><dd>{esc(r['credit'])} ／ {esc(r['media'])}（{esc(r['publish_date'])}）</dd>
      <dt>原图注</dt><dd>{esc(r['caption_original'])}</dd>
      <dt>村籍依据</dt><dd>{esc(r['locality_evidence'])}</dd>
      <dt>授权</dt><dd class="lic">{esc(r['license'])}</dd>
    </dl>
    <p class="px">{esc(r['width'])}×{esc(r['height'])} · SHA {esc(r['sha256'][:12])}… · <a href="{esc(r['page_url'])}">来源页</a></p>
  </div>
</article>""")

stats = len(rows)
strict = sum(1 for r in rows if r['strict'] == '1')
sections = []
for t in TOWNSHIP_ORDER:
    rs = [r for r in rows if r['township'] == t]
    st = sum(1 for r in rs if r['strict'] == '1')
    head = f"<h2 id=\"{esc(t)}\">{esc(t)}<span class=\"count\">{len(rs)} 幅 · 严格 {st}</span></h2><p class=\"lead\">{esc(INTRO[t])}</p>"
    body = '<div class="grid">' + ''.join(cards[t]) + '</div>' if rs else '<p class="zero">本轮无净新登记。详见 <a href="#gaps">缺口清单</a>。</p>'
    sections.append(head + body)

html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>洱源县域白族服饰公开图像采集 · r13</title>
<style>
:root{{--ink:#1b1d1f;--muted:#6b7280;--line:#e5e1d8;--bg:#fbf9f5;--accent:#8a3b2f}}
*{{box-sizing:border-box}}
img{{max-width:100%;height:auto}}
html,body{{overflow-x:hidden}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 -apple-system,"PingFang SC","Noto Sans SC",sans-serif}}
.wrap{{max-width:1240px;margin:0 auto;padding:48px 32px 80px}}
header{{border-bottom:2px solid var(--ink);padding-bottom:24px}}
h1{{font-size:32px;line-height:1.25;margin:0 0 12px;letter-spacing:.02em}}
.sub{{color:var(--muted);font-size:14px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:14px;margin:28px 0 8px}}
.kpi{{border:1px solid var(--line);background:#fff;padding:16px 18px}}
.kpi b{{display:block;font-size:30px;line-height:1.1;font-variant-numeric:tabular-nums}}
.kpi span{{font-size:13px;color:var(--muted)}}
.note{{border-left:3px solid var(--accent);padding:10px 0 10px 16px;margin:24px 0;font-size:14.5px;color:#3d3a35;background:#fff9f2}}
h2{{font-size:21px;margin:44px 0 6px;padding-bottom:8px;border-bottom:1px solid var(--line);display:flex;flex-wrap:wrap;gap:10px;align-items:baseline}}
h2 .count{{font-size:13px;font-weight:400;color:var(--muted)}}
.lead{{color:#4b5257;font-size:14.5px;margin:0 0 18px;max-width:76ch}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:18px}}
.card{{background:#fff;border:1px solid var(--line);display:flex;flex-direction:column;min-width:0;overflow:hidden}}
.shot{{aspect-ratio:4/3;background:#efece5;overflow:hidden;min-width:0}}
.shot img{{width:100%;height:100%;object-fit:contain;display:block}}
.ph{{display:flex;height:100%;align-items:center;justify-content:center;color:var(--muted);font-size:13px}}
.meta{{padding:14px 16px 16px}}
.rid{{font:12px/1.4 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--muted);letter-spacing:.04em}}
.badge-strict{{background:#e8f0e4;color:#3d6b31;padding:1px 7px;border-radius:2px;margin-left:6px;font:11px/1.6 -apple-system,sans-serif}}
.badge-loose{{background:#f4eee2;color:#8a6a2f;padding:1px 7px;border-radius:2px;margin-left:6px;font:11px/1.6 -apple-system,sans-serif}}
h3{{font-size:15.5px;line-height:1.45;margin:8px 0 10px;font-weight:600}}
dl{{margin:0;font-size:13px;line-height:1.55}}
dt{{color:var(--muted);float:left;width:74px;clear:left}}
dd{{margin:0 0 5px 80px;color:#333}}
dd.lic{{color:var(--accent)}}
.px{{font:11.5px/1.5 ui-monospace,Menlo,monospace;color:var(--muted);margin:10px 0 0;word-break:break-all}}
.zero{{border:1px dashed #c9c2b4;padding:20px;color:#6d6656;font-size:14px}}
#gaps{{margin-top:48px}}
#gaps ol{{padding-left:22px}}
#gaps ol li{{margin-bottom:8px}}
table{{border-collapse:collapse;width:100%;font-size:13.5px;margin:12px 0}}
th,td{{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}}
th{{background:#f4f1ea;font-weight:600}}
footer{{margin-top:56px;border-top:1px solid var(--line);padding-top:18px;font-size:12.5px;color:var(--muted)}}
@media (max-width:640px){{
  .kpis{{grid-template-columns:1fr 1fr}}
  .grid{{grid-template-columns:minmax(0,1fr)}}
  .card,.note,.lead,dl,dd{{min-width:0;overflow-wrap:anywhere}}
  nav.sub{{line-height:1.9}}
  .wrap{{padding:28px 18px 56px}}
  h1{{font-size:23px}}
  .kpi b{{font-size:24px}}
  .grid{{grid-template-columns:1fr}}
  dt{{float:none;width:auto}} dd{{margin-left:0}}
  table{{font-size:12.5px}}
  th:nth-child(3),td:nth-child(3){{display:table-cell}}
  .lit{{font-size:12px}}
}}
</style></head><body><div class="wrap">
<header>
  <div class="sub">atlas-collection-r13-eyuan · 大理白族服饰图鉴项目 · 证据采集（非绘图）</div>
  <h1>洱源县域白族服饰公开图像采集</h1>
  <div class="sub">生成日期 2026-12-24 · 53 个公开来源 · 651 幅下载 · 736 条候选 · 18,712 个旧库图像基线去重</div>
</header>

<div class="kpis">
  <div class="kpi"><b>{stats}</b><span>净新画面</span></div>
  <div class="kpi"><b>{strict}</b><span>严格口径</span></div>
  <div class="kpi"><b>6</b><span>覆盖镇／乡（含县内未注）</span></div>
  <div class="kpi"><b>0</b><span>可发布（无再利用授权）</span></div>
  <div class="kpi"><b>66</b><span>旧库重复剔除</span></div>
</div>

<p class="note">本轮只做采集与登记：不推断年龄、婚否、族属；原图注缺失处写“原文未给单图说明”，不补写人物身份。图片版权属各媒体与摄影师，报告内缩略图仅用于研究核对，<b>不得再发布</b>。</p>

<nav class="sub">片区：{' · '.join(f'<a href="#{esc(t)}">{esc(t)}</a>' for t in TOWNSHIP_ORDER)}</nav>

{''.join(sections)}

<h2 id="gaps">仍为 0 的镇村与场合</h2>
<ol>
<li><b>三营镇</b>：庄稼会（农历二月十五）与集市只有人群与多民族展演远景，无白族服饰主体。</li>
<li><b>牛街乡（净新）</b>：太平村服饰作坊 9 幅与旧库 SHA 完全一致。</li>
<li><b>乔后镇（净新）</b>：仅旧库杂货铺 1 幅；无女性服饰特写。</li>
<li><b>邓川镇本镇日常成套</b>：只有作坊白围裙与集市摊主劳作装。</li>
<li><b>凤羽老年节日全套盛装</b>：仅得日常黑／蓝包头＋蓝衣白围腰，凤凰帽齐全的老年全套为 0。</li>
<li>茈碧湖镇梨园村、右所镇中所／腊坪、炼铁乡茄叶村以外行政村：本轮净新 0（腊坪白族新娘服旧库已有 1 幅）。</li>
</ol>

<h2>文献依据（四片区划分的直接出处）</h2>
<table class="lit"><tr><th>出处</th><th>日期</th><th>要点</th></tr>
<tr><td>《大理地区白族女性服饰的类型》</td><td>—</td><td>洱源女性服饰分邓川、凤羽、牛街三营、乔后西山炼铁四片区</td></tr>
<tr><td>云南日报·云新闻《梅林深处…》</td><td>2025-02-08</td><td>「洱源白族服饰因居住区域不同而各有差异」分片描述</td></tr>
<tr><td>大理州政府《白族服饰》专题</td><td>2026-04-07</td><td>头帕／领褂形制与洱源、鹤庆并列举例</td></tr>
<tr><td>大理市政府《大理白族服饰》</td><td>2026</td><td>以头巾区分洱源、大理、鹤庆等地</td></tr>
</table>

<footer>
图像与文字版权归原媒体及摄影师所有；本报告为内部研究用离线单文件，缩略图为 base64 内嵌，断网可读。<br>
台账：evidence/evidence.csv（{stats} 行）· evidence/dedup.csv · evidence/review.csv · evidence/image-delta.csv · evidence/sources.csv（53 条）· evidence/literature.csv · evidence/search-log.csv
</footer>
</div></body></html>"""

OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT.write_text(html_doc, encoding='utf-8')
print('wrote', OUT, f'{OUT.stat().st_size/1e6:.2f} MB')
