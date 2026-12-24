#!/usr/bin/env python3
"""Build the single-file offline report for atlas-sameperson-angles.

Reads candidates.csv / sameperson-ledger.csv / sources.csv / review.csv.
Embeds every referenced JPEG as a base64 data URI, so the result is one
self-contained HTML file with no network dependency.

Usage:
    python3 build_report.py [--out PATH]
"""
import argparse, base64, csv, html, os, sys

DOCS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(DOCS))
ASSETS = os.path.join(REPO, 'evidence', 'cache', 'atlas-sameperson-angles', 'assets')
DEFAULT_OUT = os.path.join(REPO, 'evidence', 'cache', 'atlas-sameperson-angles', 'report', 'atlas-sameperson-angles.html')

GROUPS = ['G01','G02','G03','G04','G05','G06','G07','G08','G09','G10','G11']
TITLES = {
 'G01':'赵怀珠｜黑包头·蓝丝绒领褂（12帧一组，跨2019/2020/2023）',
 'G02':'赵怀珠｜宝蓝布衫立领（2023 与 2024-08）',
 'G03':'排除项｜未具名红衣老者（疑似赵怀珠，不计数）',
 'G04':'杨银梅｜红底白边绣领褂（2024-07 聚艺轩）',
 'G05':'杨银梅｜蓝领褂·浅蓝绣缘（2024-11 聚艺轩）',
 'G06':'观远《白子白孙·100幅》｜未具名金花（026/031/036）',
 'G07':'凤羽“姑妮姆”｜赵尔顺与同场群舞（疑似）',
 'G08':'鹤庆甸南｜新娘头饰两帧（疑似同套同人）',
 'G09':'张孝雷《大理的白族服饰》｜6幅四格=12组正/背',
 'G10':'周城实婚｜Z23-B / Z23-G 同一对新人',
 'G11':'周城具名新人｜杨启相 / 杨全敏',
}
STATUS_LABEL = {'verified':'可核实','suspected':'疑似','rejected':'排除','verified(reference)':'既有可核'}

def read_csv(name):
    with open(os.path.join(DOCS, name), newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def data_uri(path):
    with open(path, 'rb') as f:
        return 'data:image/jpeg;base64,' + base64.b64encode(f.read()).decode()

def esc(s):
    return html.escape(str(s or ''))

def render_frame(fr, uri):
    role = fr['role']
    badge = {'new':('净新帧','b-new'),'reference':('库内参考','b-ref'),'rejected':('排除','b-rej')}[role]
    rec = f" · {fr['record_id']}" if fr['record_id'] else ''
    return f"""<figure class="frame {role}">
  <div class="shot"><img src="{uri}" alt="{esc(fr['candidate_id'])} {esc(fr['view'])}" loading="eager"></div>
  <figcaption>
    <div class="fhead"><span class="badge {badge[1]}">{badge[0]}</span><b>{esc(fr['candidate_id'])}</b></div>
    <div class="view">{esc(fr['view'])}</div>
    <div class="cap">{esc(fr['locator_caption'])}</div>
    <div class="meta">源 {esc(fr['source_id'])} · {esc(fr['published'])}{esc(rec)}</div>
  </figcaption>
</figure>"""

def build(out):
    cands = read_csv('candidates.csv')
    ledger = read_csv('sameperson-ledger.csv')
    sources = read_csv('sources.csv')
    checks = read_csv('review.csv')
    led = {g['group_id']: g for g in ledger}

    byg = {}
    for fr in cands:
        byg.setdefault(fr['group_id'], []).append(fr)

    new_total = sum(1 for fr in cands if fr['role'] == 'new')
    groups_n = len([g for g in GROUPS if g != 'G03'])
    pairs_new = sum(int(float(led[g]['new_pairs'])) for g in led)
    pairs_all = sum(int(float(led[g]['pairs_total'])) for g in led)
    verified = [g for g in led if led[g]['status'] == 'verified']
    suspected = [g for g in led if led[g]['status'] == 'suspected']
    strict = new_total
    publishable = 0
    images = 0

    sections = []
    for gid in GROUPS:
        if gid not in led:
            continue
        g = led[gid]
        frames = byg.get(gid, [])
        tiles = []
        for fr in frames:
            p = os.path.join(ASSETS, os.path.basename(fr['asset']))
            if not os.path.exists(p):
                print('missing asset', p, file=sys.stderr); sys.exit(1)
            images += 1
            tiles.append(render_frame(fr, data_uri(p)))
        cls = 'group ' + ('rejected-group' if gid == 'G03' else '')
        sections.append(f"""<section class="{cls}" id="{gid.lower()}">
  <div class="ghead">
    <div>
      <div class="gid">{gid}</div>
      <h2>{TITLES[gid]}</h2>
      <div class="gsuit">{esc(g['subject'])}｜{esc(g['suit'])}</div>
    </div>
    <div class="gstat">
      <span class="pill {('p-verified' if g['status'].startswith('verified') else 'p-suspected' if g['status']=='suspected' else 'p-rej')}">{STATUS_LABEL.get(g['status'],g['status'])}</span>
      <span class="conf">{esc(g['confidence'])}</span>
      <span class="counts">{('入选 %d / 全组 %s · ' % (len(frames), esc(g['frames_total']))) if len(frames) != int(float(g['frames_total'])) else ''}净新 {esc(g['new_frames'])} · 对 {esc(g['pairs_total'])}</span>
    </div>
  </div>
  <div class="views">视角覆盖：{esc(g['view_coverage'])}</div>
  <div class="frames">{''.join(tiles)}</div>
  <dl class="criteria">
    <dt>同一人判据</dt><dd>{esc(g['identity_basis'])}</dd>
    <dt>同套判据</dt><dd>{esc(g['suit_match_basis'])}</dd>
    <dt>同场判据</dt><dd>{esc(g['scene_basis'])}</dd>
    <dt>边界与缺口</dt><dd>{esc(g['limits'])}</dd>
  </dl>
</section>""")

    srows = ''.join(
        f"<tr><td>{esc(s['source_id'])}</td><td>{esc(s['title'])}<div class='sub'>{esc(s['publisher'])} · {esc(s['author_photographer'])}</div></td>"
        f"<td>{esc(s['published'])}</td><td>{esc(s['images_used'])}/{esc(s['new_frames'])}</td><td class='url'>{esc(s['url'])}</td>"
        f"<td>{esc(s['rights'])}</td></tr>" for s in sources)

    crows = ''.join(
        f"<tr><td>{esc(c['check_id'])}</td><td>{esc(c['group_id'])}</td><td>{esc(c['item'])}<div class='sub'>{esc(c['method'])}</div></td>"
        f"<td>{esc(c['observed'])}</td><td class='res {('ok' if c['result'].startswith('pass') else 'part')}'>{esc(c['result'])}</td></tr>" for c in checks)

    gaps = [
      ('张孝雷 12 组正/背','6幅2×2拼合=12组，全部无侧视；影会展讯、2026美术高考网与2023高清组图均只给拼合或展板翻拍，未获单帧原图或侧视。'),
      ('周城 Z23 同一对新人','正斜、背向、正向全身、近景齐；仍缺纯侧全身与冠内骨架过程帧。'),
      ('周城 C26 具名新人','5帧同套且具名；未获背面，逐图摄影者未载。'),
      ('甸南新娘','两帧仅正面半身，同套已证、同人仅推定；无侧、背、全身。'),
      ('凤羽赵尔顺','肖像1帧+群舞2帧；群舞中多人同装、人物小，未能逐人锁定；领褂紫/黑色差未校。'),
      ('金华赵怀珠','已得正面、3/4、坐姿、45°侧背；缺90°纯侧、180°正背，及同件跨年复用的织物证据。'),
      ('杨银梅','红、蓝两套各得正面/近景/教学；两套均缺侧视与背面全身。'),
      ('观远100幅','同人同套3帧均为半身；专辑无姓名/村籍题注，无法升级实名或全身。'),
    ]
    gap_html = ''.join(f"<li><b>{esc(t)}</b>：{esc(d)}</li>" for t, d in gaps)

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>同人同套·另一角度线索辑｜atlas-sameperson-angles</title>
<style>
:root{{--ink:#231f1c;--muted:#6b625a;--line:#ddd4c8;--paper:#fbf8f3;--card:#fff;--accent:#8b3a2f;--ok:#2f6b46;--warn:#8a5a1f}}
*{{box-sizing:border-box}}
html,body{{margin:0;background:var(--paper);color:var(--ink)}}
body{{font:15px/1.65 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;-webkit-font-smoothing:antialiased}}
.wrap{{max-width:1180px;margin:0 auto;padding:34px 22px 64px}}
header{{border-bottom:2px solid var(--ink);padding-bottom:22px;margin-bottom:26px}}
.eyebrow{{letter-spacing:.18em;font-size:12px;color:var(--accent);text-transform:uppercase}}
h1{{font-size:34px;line-height:1.25;margin:8px 0 10px;font-weight:800}}
.lede{{color:var(--muted);max-width:860px}}
.stats{{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;margin:22px 0 6px}}
.stat{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}}
.stat .n{{font-size:26px;font-weight:800;line-height:1.1}}
.stat .k{{font-size:12px;color:var(--muted);margin-top:4px}}
.note{{font-size:12.5px;color:var(--muted);margin-top:10px}}
.method{{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:10px;padding:16px 18px;margin:24px 0 30px}}
.method h3{{margin:0 0 8px;font-size:15px}}
.method p{{margin:0 0 6px;font-size:13.5px;color:#3d3631}}
.group{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px 20px 18px;margin:0 0 22px;box-shadow:0 1px 0 rgba(0,0,0,.02)}}
.rejected-group{{opacity:.82;border-style:dashed}}
.ghead{{display:flex;justify-content:space-between;gap:18px;align-items:flex-start;border-bottom:1px solid var(--line);padding-bottom:14px}}
.gid{{font-size:12px;letter-spacing:.14em;color:var(--accent);font-weight:700}}
h2{{font-size:20px;line-height:1.35;margin:4px 0 6px}}
.gsuit{{font-size:13px;color:var(--muted)}}
.gstat{{text-align:right;flex:0 0 auto;display:flex;flex-direction:column;gap:5px;align-items:flex-end}}
.pill{{font-size:11.5px;padding:2px 9px;border-radius:99px;font-weight:700}}
.p-verified{{background:#e6f1ea;color:var(--ok)}} .p-suspected{{background:#f6edd9;color:var(--warn)}} .p-rej{{background:#f0e6e4;color:#7b3f39}}
.conf{{font-size:11.5px;color:var(--muted)}} .counts{{font-size:11.5px;color:var(--muted)}}
.views{{font-size:12.5px;color:var(--muted);margin:12px 0 4px}}
.frames{{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px;margin:12px 0 16px}}
.frame{{margin:0;border:1px solid var(--line);border-radius:10px;overflow:hidden;background:#faf7f2}}
.frame.new{{border-color:#d9b9ae}}
.shot{{background:#efe9df;aspect-ratio:4/3;display:flex;align-items:center;justify-content:center;overflow:hidden}}
.shot img{{width:100%;height:100%;object-fit:contain}}
figcaption{{padding:9px 10px 10px}}
.fhead{{display:flex;align-items:center;gap:6px;font-size:12px}}
.badge{{font-size:10px;padding:1px 6px;border-radius:4px;font-weight:700}}
.b-new{{background:var(--accent);color:#fff}} .b-ref{{background:#e8e1d5;color:#4a423a}} .b-rej{{background:#f0dcd8;color:#7b3f39}}
.view{{font-size:12.5px;font-weight:650;margin-top:4px}}
.cap{{font-size:12px;color:#4a423a;margin-top:3px}}
.meta{{font-size:11px;color:var(--muted);margin-top:5px;overflow-wrap:anywhere}}
.criteria{{display:grid;grid-template-columns:78px 1fr;gap:4px 12px;margin:0;padding-top:10px;border-top:1px dashed var(--line);font-size:12.5px}}
.criteria dt{{color:var(--accent);font-weight:700}} .criteria dd{{margin:0;color:#3d3631}}
section.block{{margin-top:34px}}
section.block h2{{border-left:4px solid var(--accent);padding-left:10px;font-size:19px;margin:0 0 12px}}
table{{width:100%;border-collapse:collapse;background:var(--card);font-size:12px;table-layout:fixed}}
th,td{{border:1px solid var(--line);padding:7px 8px;vertical-align:top;overflow-wrap:anywhere}}
th{{background:#f3ede3;text-align:left;font-size:11.5px}}
.sub{{color:var(--muted);font-size:11px;margin-top:2px}}
.url{{font-family:ui-monospace,Menlo,monospace;font-size:10.5px;color:#584f47}}
.res.ok{{color:var(--ok);font-weight:700}} .res.part{{color:var(--warn);font-weight:700}}
.gaps{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 20px 16px 20px}}
.gaps ul{{margin:8px 0 0;padding-left:20px}}
.gaps li{{margin:0 0 7px;font-size:13px}}
footer{{margin-top:36px;border-top:1px solid var(--line);padding-top:16px;font-size:11.5px;color:var(--muted)}}
@media (max-width:760px){{
 .wrap{{padding:22px 14px 48px}}
 h1{{font-size:25px}}
 .stats{{grid-template-columns:repeat(3,1fr)}}
 .ghead{{flex-direction:column;gap:8px}}
 .gstat{{align-items:flex-start;text-align:left;flex-direction:row;flex-wrap:wrap;gap:8px}}
 .frames{{grid-template-columns:1fr}}
 .criteria{{grid-template-columns:1fr;gap:2px}}
 .criteria dt{{margin-top:6px}}
 table{{font-size:11px}} th,td{{padding:5px 5px}}
}}
</style></head>
<body><div class="wrap">
<header>
  <div class="eyebrow">march-dali-costume · atlas-sameperson-angles · 2026-12-24</div>
  <h1>同人同套·另一角度线索辑</h1>
  <p class="lede">只为已入库但缺另一角度的人与套补侧面、背面、四视图或同场连拍。只追线索不铺量：公开无登录来源、逐帧图注/村籍原文、服饰细节与场景比对，不凭外貌；不改旧账、不推图。</p>
  <div class="stats">
    <div class="stat"><div class="n">{new_total}</div><div class="k">净新帧（严格）</div></div>
    <div class="stat"><div class="n">{groups_n}</div><div class="k">成组对象</div></div>
    <div class="stat"><div class="n">{pairs_new}</div><div class="k">新建立同人对</div></div>
    <div class="stat"><div class="n">{len(verified)}</div><div class="k">可核实组</div></div>
    <div class="stat"><div class="n">{len(suspected)}</div><div class="k">疑似待证组</div></div>
    <div class="stat"><div class="n">{publishable}</div><div class="k">可发布</div></div>
  </div>
  <div class="note">严格 {strict} / 可发布 {publishable}（全部来源未声明许可、可识别人物肖像同意未核，仅内部研究）。同人对合计 {pairs_new}（新帧参与）＋ {pairs_all - pairs_new}（库内既有/对照），共 {pairs_all}。</div>
</header>

<div class="method">
  <h3>方法与边界</h3>
  <p>指纹取自 docs/atlas-index-v2b（分支 longmaoxs/atlas-index-r2）：image-ledger 1,256 条记录 + matrix 同人同套列；旧库查重基线 9,750 SHA / 7,078 dHash。新帧下载后逐张计算 SHA-256 与 dHash64，与旧库比对后才计入净新。</p>
  <p>同一人判据只用题注实名/正文实名、村籍原文与服饰结构（冠、领褂、袖缘、围腰、鞋），不以面容推断；同套判据为纹样、缘饰、结法、磨损等可见细节连续；同场判据为背景、道具、光线与连续动作。</p>
  <p>停点：微信策展文只给六幅四格拼合；影会展板与2026美术高考网只给展板翻拍；Sohu 2019 文图需浏览器解析后取 CDN 直链；未绕任何登录墙或验证页。</p>
</div>

{''.join(sections)}

<section class="block"><h2>仍缺项</h2><div class="gaps"><ul>{gap_html}</ul></div></section>

<section class="block"><h2>来源登记</h2>
<table><thead><tr><th style="width:7%">ID</th><th style="width:34%">标题 / 出版者 / 作者</th><th style="width:9%">日期</th><th style="width:8%">用图/净新</th><th style="width:22%">URL（公开无登录）</th><th style="width:20%">权利状态</th></tr></thead>
<tbody>{srows}</tbody></table></section>

<section class="block"><h2>验收记录</h2>
<table><thead><tr><th style="width:7%">ID</th><th style="width:7%">组</th><th style="width:38%">检查项 / 方法</th><th style="width:38%">实测</th><th style="width:10%">结果</th></tr></thead>
<tbody>{crows}</tbody></table></section>

<footer>
  <p>本文件为单文件离线报告：全部 {images} 张图内嵌为 data URI，无外链、无脚本、无字体请求。断网 1280×900 与 390×900 双视口验收：图片全部解码、无横向溢出。</p>
  <p>图仅存 evidence/cache/atlas-sameperson-angles/（忽略目录）；文本数据在 docs/atlas-sameperson-angles/。重建：python3 build_report.py。</p>
  <p>严格计数只代表内部研究可用；可发布 0。旧库记录、旧报告与图片库均未改动，未推送。</p>
</footer>
</div></body></html>"""

    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        f.write(doc)
    print(f'wrote {out} ({os.path.getsize(out)/1048576:.2f} MB), images={images}')

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=DEFAULT_OUT)
    a = ap.parse_args()
    build(a.out)
