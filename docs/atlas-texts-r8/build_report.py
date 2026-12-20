# -*- coding: utf-8 -*-
"""生成第八轮文献/图版采集单文件离线报告，并校验表间一致性、图版哈希与去重基线。
运行：python3 docs/atlas-texts-r8/build_report.py
图版原件在 Git 忽略目录 evidence/cache/atlas-texts-r8/originals/；
报告与内嵌显示副本只写入 Git 忽略目录 evidence/cache/atlas-texts-r8/report/。
"""
import base64
import csv
import hashlib
import html
import io
import json
import sys
from datetime import datetime
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CACHE = ROOT / 'evidence/cache/atlas-texts-r8'
OUT = CACHE / 'report'
DISP = OUT / 'display'
DISP.mkdir(parents=True, exist_ok=True)


def read_tsv(name):
    with (HERE / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def read_csv(name):
    with (HERE / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def dhash(im):
    im = im.convert('L').resize((9, 8), Image.Resampling.LANCZOS)
    px = list(im.getdata())
    bits = 0
    for r in range(8):
        for c in range(8):
            bits = (bits << 1) | (1 if px[r * 9 + c] > px[r * 9 + c + 1] else 0)
    return f'{bits:016x}'


def hamming(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count('1')


lit = read_tsv('literature.tsv')
plates = read_csv('plates.csv')
review = read_csv('review.csv')
sources = read_csv('sources.csv')

# ---------- consistency checks ----------
errors = []
if len({r['record_id'] for r in lit}) != len(lit):
    errors.append('literature.tsv record_id 非唯一')
if len({r['plate_id'] for r in plates}) != len(plates):
    errors.append('plates.csv plate_id 非唯一')
if len({r['family_id'] for r in sources}) != len(sources):
    errors.append('sources.csv family_id 非唯一')
lit_ids = {r['record_id'] for r in lit}
plate_ids = {r['plate_id'] for r in plates}
fam_ids = {r['family_id'] for r in sources}
for r in lit:
    if r['family_id'] not in fam_ids:
        errors.append(f"literature {r['record_id']} family_id 不在 sources.csv")
    for pid in [x for x in r['plate_ids'].split(';') if x]:
        if pid not in plate_ids:
            errors.append(f"literature {r['record_id']} 引用未知图版 {pid}")
for r in plates:
    if r['family_id'] not in fam_ids:
        errors.append(f"plate {r['plate_id']} family_id 不在 sources.csv")
    if r['source_id'] not in fam_ids:
        errors.append(f"plate {r['plate_id']} source_id 不在 sources.csv")
for r in review:
    if r['plate_id'] and r['plate_id'] not in plate_ids:
        errors.append(f"review {r['review_id']} 引用未知图版 {r['plate_id']}")
    if r['record_id'] and r['record_id'] not in lit_ids:
        errors.append(f"review {r['review_id']} 引用未知文献 {r['record_id']}")

# per-family counts cross-check
fam_plate_count = {}
for p in plates:
    fam_plate_count[p['family_id']] = fam_plate_count.get(p['family_id'], 0) + 1
fam_lit_count = {}
for l in lit:
    fam_lit_count[l['family_id']] = fam_lit_count.get(l['family_id'], 0) + 1
for s in sources:
    fid = s['family_id']
    if int(s['net_new_plates']) != fam_plate_count.get(fid, 0):
        errors.append(f"sources {fid} net_new_plates 与 plates.csv 不一致")
    if int(s['literature_rows']) != fam_lit_count.get(fid, 0):
        errors.append(f"sources {fid} literature_rows 与 literature.tsv 不一致")

# ---------- plate integrity, display copies, dedup baseline ----------
baseline = None
bp = CACHE / 'baseline.json'
if bp.exists():
    baseline = json.loads(bp.read_text(encoding='utf-8'))
base_sha = set(baseline['sha']) if baseline else set()
base_dh = baseline['dhash'] if baseline else {}
seen_sha = {}
seen_dh = {}
figs = []
for i, r in enumerate(plates, 1):
    srcp = ROOT / r['local_path']
    if not srcp.exists():
        errors.append(f"图版文件缺失：{r['local_path']}")
        continue
    b = srcp.read_bytes()
    sha = hashlib.sha256(b).hexdigest()
    if sha != r['sha256']:
        errors.append(f"{r['plate_id']} SHA-256 与 plates.csv 不符")
    with Image.open(srcp) as im:
        w, h = im.size
        dh = dhash(im)
        if str(w) != r['width'] or str(h) != r['height']:
            errors.append(f"{r['plate_id']} 尺寸与 plates.csv 不符")
        if dh != r['dhash']:
            errors.append(f"{r['plate_id']} dHash 与 plates.csv 不符")
    if sha in seen_sha:
        errors.append(f"{r['plate_id']} 与 {seen_sha[sha]} 同 SHA")
    if dh in seen_dh:
        errors.append(f"{r['plate_id']} 与 {seen_dh[dh]} 同 dHash")
    seen_sha[sha] = r['plate_id']
    seen_dh[dh] = r['plate_id']
    if baseline:
        if sha in base_sha:
            errors.append(f"{r['plate_id']} SHA-256 命中旧库基线")
        nd = min(hamming(dh, k) for k in base_dh)
        if nd <= 6:
            errors.append(f"{r['plate_id']} 与旧库 dHash 最近距离 {nd} ≤ 6")
    # display copy (ignored)
    dst = DISP / (r['plate_id'] + '.jpg')
    with Image.open(srcp) as im:
        im = im.convert('RGB')
        im.thumbnail((1280, 1280), Image.Resampling.LANCZOS)
        im.save(dst, 'JPEG', quality=78, optimize=True)
    db = dst.read_bytes()
    with Image.open(io.BytesIO(db)) as chk:
        chk.load()
        dw, dh2 = chk.size
    rr = dict(r)
    rr['_fig'] = i
    rr['_esh'] = hashlib.sha256(db).hexdigest()
    rr['_px'] = f'{dw}×{dh2}'
    rr['_uri'] = 'data:image/jpeg;base64,' + base64.b64encode(db).decode()
    figs.append(rr)

if errors:
    print('VALIDATION FAILED:')
    for e in errors:
        print(' -', e)
    sys.exit(1)

# report-image-map.csv (safe text)
with (HERE / 'report-image-map.csv').open('w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['figure_index', 'plate_id', 'record_id', 'family_id', 'caption_original',
                                      'original_sha256', 'embedded_sha256', 'display_px', 'local_path', 'source_page_url'],
                       lineterminator='\n')
    w.writeheader()
    for r in figs:
        w.writerow({'figure_index': r['_fig'], 'plate_id': r['plate_id'], 'record_id': r['record_id'],
                    'family_id': r['family_id'], 'caption_original': r['caption_original'],
                    'original_sha256': r['sha256'], 'embedded_sha256': r['_esh'], 'display_px': r['_px'],
                    'local_path': r['local_path'], 'source_page_url': r['source_page_url']})

e = html.escape


def kv_row(d, keys):
    out = []
    for k, label in keys:
        v = d.get(k, '')
        if v:
            out.append(f'<div class="kv"><span class="k">{e(label)}</span><span class="v">{e(v)}</span></div>')
    return ''.join(out)


def plate_card(r):
    return f'''<figure id="plate-{e(r['plate_id'])}">
<img src="{r['_uri']}" alt="{e(r['caption_original'])}">
<figcaption>
<div class="fighead"><b>图版 {r['_fig']:02d}</b> <code>{e(r['plate_id'])}</code> <span class="fam">{e(r['family_id'])}</span></div>
<div class="cap">{e(r['title_cn'])}</div>
<div class="caporig">原图题注：{e(r['caption_original'])}</div>
<div class="capzh">{e(r['caption_zh'])}</div>
<div class="meta">
<span class="tag">类型：{e(r['plate_type'])}</span>
<span class="tag">年代：{e(r['year'])}</span>
<span class="tag">支系：{e(r['branch_scope'])}</span>
<span class="tag">部件：{e(r['components'])}</span>
<span class="tag">性别原注：{e(r['gender_attested'])}</span>
<span class="tag">年龄原注：{e(r['age_attested'])}</span>
<span class="tag">权利：{e(r['rights'])}</span>
</div>
<div class="limit"><b>出处：</b>{e(r['author'])}（{e(r['year'])}）《{e(r['work'])}》，{e(r['locator'])}</div>
<div class="src">来源页（纯文本）：<span class="url">{e(r['source_page_url'])}</span></div>
<div class="src">图源（纯文本）：<span class="url">{e(r['source_image_url'])}</span></div>
<div class="hash">SHA-256 <code>{e(r['sha256'])}</code><br>dHash <code>{e(r['dhash'])}</code> ｜ {e(r['width'])}×{e(r['height'])} ｜ {e(r['bytes'])} bytes ｜ 旧库最近dHash距离 {e(r['nearest_baseline_dhash_distance'])}｜ {e(r['dedup_status'])}</div>
<div class="limit"><b>边界：</b>{e(r['limits'])}</div>
</figcaption></figure>'''


def card_list(rows, fields, title_key=None):
    out = []
    for r in rows:
        head = ''
        if title_key:
            head = f'<div class="cardhead"><b>{e(r.get(title_key, ""))}</b></div>'
        out.append(f'<article class="rowcard">{head}{kv_row(r, fields)}</article>')
    return ''.join(out)


lit_fields = [('record_id', '编号'), ('source_id', '来源ID'), ('evidence_type', '证据类型'),
              ('author', '作者/机构'), ('year', '年份'), ('title', '题名'), ('publication', '出版/载体'),
              ('locator', '页码/图版/定位'), ('source_url', '出处URL（纯文本）'),
              ('original_excerpt', '原文摘录'), ('branch_scope', '覆盖支系/范围'), ('parts_covered', '覆盖部件'),
              ('plate_ids', '关联图版'), ('notes', '发现/说明'), ('limits', '边界/止点'), ('verification', '核验方式')]
rev_fields = [('review_id', '复核号'), ('decision', '决定'), ('include', '纳入'), ('plate_id', '图版'),
              ('family_id', '来源家族'), ('caption_original', '原图题注'), ('visible_structure', '可见结构'),
              ('branch_attribution', '支系归属'), ('identity_basis', '身份/题注依据'), ('age_attested', '年龄原注'),
              ('gender_attested', '性别原注'), ('marital_attested', '婚况原注'), ('ethnicity_attested', '族属原注'),
              ('rights_review', '权利复核'), ('image_or_text', '图像/文字'), ('limits', '边界'), ('review_note', '复核备注')]
src_fields = [('family_id', '家族ID'), ('family_name', '名称'), ('author', '作者'), ('year', '年份'),
              ('channel', '通道'), ('source_urls', '出处URL（纯文本）'), ('access_date', '访问日期'),
              ('net_new_plates', '净新图版'), ('literature_rows', '文献行'), ('strict', '严格'), ('publishable', '可发布'),
              ('notes', '备注')]

n_lit = len(lit)
n_plates = len(plates)
n_stop = sum(1 for r in lit if r['evidence_type'].startswith('catalog/stop-point'))
n_public = sum(1 for r in plates if r['license_class'] == 'public-domain')
n_text = sum(1 for r in lit if not r['evidence_type'].startswith(('image-plate', 'catalog/stop-point')))

offline_note = '离线验收未运行或未通过，见 verification.md。'
oqa = CACHE / 'offline-qa.json'
if oqa.exists():
    try:
        q = json.loads(oqa.read_text(encoding='utf-8'))
        c0, c1 = q['checks'][0], q['checks'][1]
        offline_note = (f"离线验收：空目录副本、断网并禁用缓存；1280/390两视口下解码 {c0['decoded']}/{c0['images']} 与 "
                        f"{c1['decoded']}/{c1['images']} 幅，全部 data:image 内嵌，外部链接 {c0['externalLinks']}、"
                        f"外部资源 {c0['externalResources']}、无横向溢出（详见 verification.md）。")
    except Exception:
        offline_note = '离线验收文件存在但未解析。'

html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>第八轮文献与历史图版采集 · 单文件离线报告</title>
<style>
*{{box-sizing:border-box}}
body{{font-family:-apple-system,"PingFang SC","Songti SC",serif;margin:0;background:#f6f1e7;color:#2f2a24;line-height:1.55;max-width:100%;overflow-x:hidden;overflow-wrap:anywhere;word-break:break-word}}
header{{padding:28px 22px;background:#24506b;color:#f4fbff}}
header h1{{margin:0 0 6px;font-size:26px}} header p{{margin:2px 0;font-size:13px;opacity:.92}}
main{{max-width:1280px;width:100%;margin:0 auto;padding:18px}}
section,.panel{{background:#fffdf7;border:1px solid #e4d9c4;border-radius:8px;padding:16px;margin:14px 0;max-width:100%;overflow:hidden}}
h2{{margin:0 0 8px;font-size:20px;color:#1f4760;border-bottom:1px solid #eadfca;padding-bottom:6px}}
h2 small{{font-weight:400;color:#7c6c56;font-size:12px}}
h3{{margin:14px 0 6px;font-size:15px;color:#24506b}}
.metrics{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:10px 0}}
.metric{{background:#fbf6eb;border:1px solid #e4d9c4;border-radius:8px;padding:10px}}
.metric b{{display:block;font-size:24px;color:#24506b}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px;min-width:0}}
figure{{margin:0;background:#fff;border:1px solid #e7dcc8;border-radius:6px;overflow:hidden;display:flex;flex-direction:column;min-width:0}}
figure img{{width:100%;height:300px;object-fit:contain;background:#f3efe6;display:block}}
figcaption{{padding:8px;font-size:11px;line-height:1.45}}
.fighead{{font-size:11px;color:#1f4760;word-break:break-all}}
.cap{{font-size:12px;margin:4px 0;color:#2f2a24;font-weight:600}}
.caporig{{font-size:11px;margin:2px 0;color:#24506b}}
.capzh{{font-size:11px;margin:3px 0}}
.meta{{margin:3px 0}} .tag{{display:inline-block;background:#eef2e9;border-radius:4px;padding:1px 5px;margin:1px 3px 1px 0;font-size:10px;color:#40523a}}
.limit{{color:#6a5a45;margin-top:3px;font-size:10.5px}}
.src{{color:#87775f;font-size:10px;word-break:break-all;margin-top:3px}}
.hash{{font-size:9.5px;color:#87775f;word-break:break-all;margin-top:3px}}
.url{{font-family:ui-monospace,Menlo,monospace;font-size:9.5px;color:#6d5c46}}
.rowcard{{background:#fff;border:1px solid #e7dcc8;border-radius:6px;padding:9px 10px;margin:8px 0;font-size:11px;min-width:0}}
.cardhead{{font-size:12px;color:#1f4760;margin-bottom:4px;word-break:break-all}}
.kv{{display:grid;grid-template-columns:112px minmax(0,1fr);gap:5px;padding:2px 0;border-bottom:1px dashed #eee4d2}}
.kv:last-child{{border-bottom:0}}
.kv .k{{color:#87775f;font-size:10px}}
.kv .v{{white-space:pre-wrap;word-break:break-word;min-width:0}}
.note{{font-size:12px;color:#5a4b38}} .warn{{background:#fff1e6;border-left:4px solid #b5532c;padding:8px 10px;font-size:12px}}
code{{font-family:ui-monospace,Menlo,monospace;font-size:10px;color:#6d5c46}}
.famnote{{font-size:12px;color:#6a5a45;margin:4px 0 10px}}
nav a{{color:#ffe9c8;margin-right:10px;font-size:12px}}
@media(max-width:640px){{main{{padding:10px}} .grid{{grid-template-columns:1fr}} figure img{{height:240px}} .kv{{grid-template-columns:84px minmax(0,1fr)}}}}
</style></head><body>
<header>
<h1>第八轮文献与历史图版采集 · 单文件离线报告</h1>
<p>独立工作区 docs/atlas-texts-r8 ｜ 生成时间 {datetime.now().strftime('%Y-%m-%d %H:%M')} CST ｜ 全部图版内嵌，无外部资源/外链</p>
<p><nav><a href="#summary">摘要</a><a href="#plates">图版</a><a href="#literature">文献</a><a href="#review">复核</a><a href="#sources">来源</a><a href="#handover">止点与交接</a></nav></p>
</header>
<main>
<section id="summary"><h2>一 · 摘要</h2>
<div class="metrics">
<div class="metric"><b>{n_plates}</b>净新图版（唯一SHA/唯一dHash）</div>
<div class="metric"><b>{n_lit}</b>文献/出处行（含止点 {n_stop} 行）</div>
<div class="metric"><b>{n_text}</b>文字叙述行（不含图版主行/止点）</div>
<div class="metric"><b>{len(sources)}</b>来源家族</div>
<div class="metric"><b>{n_public}</b>公有领域来源图版</div>
<div class="metric"><b>0 / 0</b>严格 / 可发布净增</div>
</div>
<div class="warn"><b>口径：</b>本报告只收“民国及以前西方与中国考察记、民族调查资料、地方志、学术论文”及可公开核对的后续学术摘要/论文中的白族（含历史称名白人、民家、Min-kia/Min-chia）服饰图版、图注与历史来由文字。图版证据与文字叙述分列（plates.csv 只列图版；literature.tsv 的 evidence_type 标明 image-plate / text-narrative / abstract / stop-point）。全部图版原著出版于 1761–1883 年，属公有领域；扫描来源为 Internet Archive 公开页；仅本地研究，未发布、未推送、未联系机构、未登录、未绕限制；严格与可发布净增均为 0。</div>
<p class="note">构成：清代官修《皇清職貢圖》白人／白人婦 2 图；1873 年 Garnier 湄公河考察記 Atlas pl. XLIII 混合场景 1 图；1883 年 Colquhoun《Across Chrysê》Tali Min-kia 人物类型图 1 图、Min-chia 婦孺图 1 图。文字补元代《雲南志略》白人服饰与“纂组文绣”由来、传世《南詔野史》白民条、民国《大理縣志稿》卷三白民/旱僰夷服饰、1873/1883/1904/1908/1913 西人考察记的 Min-kia/Min-chia 名物描述，以及 2005/2019 两篇公开学术摘要/开放全文。</p>
</section>
<section id="plates"><h2>二 · 图版（{n_plates} 幅，按图版编号）</h2>
<p class="note">每幅列图版编号、来源家族、原图题注、中文说明、类型、年代、支系范围、部件、性别/年龄原注、权利、出处、来源页/图源纯文本、SHA-256/dHash 与边界。原件在忽略目录；此处为等比显示副本，逐图原件/内嵌哈希见 report-image-map.csv。</p>
<div class="grid">{''.join(plate_card(r) for r in figs)}</div>
</section>
<section id="literature"><h2>三 · 文献与出处（{n_lit} 条）</h2>
{card_list(lit, lit_fields, 'record_id')}
</section>
<section id="review"><h2>四 · 逐图复核与排除/止点（{len(review)} 条）</h2>
{card_list(review, rev_fields, 'review_id')}
</section>
<section id="sources"><h2>五 · 来源家族（{len(sources)} 条）</h2>
{card_list(sources, src_fields, 'family_id')}
</section>
<section id="handover"><h2>六 · 核验、止点与交接</h2>
<div class="warn"><b>离线核验：</b>{e(offline_note)} 图版原件 SHA-256、内嵌显示副本 SHA-256 与逐图映射见 report-image-map.csv；图片、报告 HTML 与基线缓存均在 Git 忽略目录，仅安全文本与脚本在 docs/atlas-texts-r8/，不推送。</div>
<p class="note"><b>去重：</b>本机扫描同项目兄弟工作区及主仓 12,969 个图像文件，得 7,171 个唯一 SHA-256、5,721 个唯一 dHash；本轮 5 图版 SHA-256 均未命中，dHash 最近距离 11–15（阈值 ≤6 提示复查），图版间 SHA/dHash 均唯一，判定净新 5 幅。</p>
<p class="note"><b>关键发现：</b>①《皇清職貢圖》卷七白人/白人婦图与说文直接称白人“又稱民家子”，是清代官修图志中将“白人”与“民家”对应的可核图版；②1873 年 Garnier 考察记 p.518 记 Ta-ly 东岸 Min-kia/Pen-ti 青年男女戴缀银珠之特异帽，并注引 Atlas pl. XLIII；③1883 年 Colquhoun 第二卷图版“Types of Min-kia (or Min-chia) at Tali”与 p.275“Min-chia women and children”提供了晚清 Tali Min-kia 男女及妇孺的成组形象；④元代《雲南志略》把“纂組文繡”追溯到唐太和南诏掠成都工技，并记斗笠、黑巾、青纱盘发、金耳环、象牙缠臂、绣方幅、细毡上服；⑤民国《大理縣志稿》卷三载白民“女鑲邊衣，以銀花、銀吊為飾”，并引《南詔野史》载旱僰夷青布裹头簪花、红绿包头、五色衣、桶裙绣边。</p>
<p class="note"><b>止点：</b>①NLC《滇西邊區考察記》（方国瑜，1943）在线读书需读者登录，未登录取全文；②HathiTrust《In the Far East》（1883）全文页直接访问403/超时，未取得原页；③Fitzgerald《The Tower of Five Glories》（1941）PAHAR PDF 403、Open Library 无电子版，版权仍在，未绕；④肖丽琼 2005 论文仅公开摘要，CNKI 全文/图版需机构或付费；⑤《皇清職貢圖》NLC 武英殿本仅核著录（未下載），本报告图版据 IA 四库全书荟要本；⑥Gallica/BnF 图版页被 Cloudflare 拦截，未绕，改用 IA/Wikisource 公共本；⑦《服裝學報》2026 罗罗论文属彝族罗罗非白族，已排除。</p>
<p class="note"><b>交接：</b>详见 handover.md 与 verification.md；复跑：<code>python3 docs/atlas-texts-r8/build_report.py</code>。</p>
</section>
</main></body></html>'''

OUT.mkdir(parents=True, exist_ok=True)
report_path = OUT / 'atlas-texts-r8-report.html'
report_path.write_text(html_doc, encoding='utf-8')
rb = report_path.read_bytes()
print(json.dumps({
    'plates': n_plates, 'literature_rows': n_lit, 'sources': len(sources), 'review_rows': len(review),
    'report': str(report_path), 'report_bytes': len(rb), 'report_sha256': hashlib.sha256(rb).hexdigest(),
    'embedded_images': len(figs), 'baseline_checked': bool(baseline)
}, ensure_ascii=False, indent=1))
