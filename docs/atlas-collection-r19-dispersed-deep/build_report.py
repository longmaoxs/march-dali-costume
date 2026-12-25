#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成单文件离线报告 report.html（图片以缩略 base64 内嵌，不依赖外链）。"""
import base64, csv, html, io, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "../.."))
CACHE = os.path.join(REPO, "evidence/cache/atlas-collection-r19-dispersed-deep")
OUT = os.path.join(HERE, "report.html")

ev = list(csv.DictReader(open(os.path.join(HERE, "evidence.csv"))))
fc = list(csv.DictReader(open(os.path.join(HERE, "form-compare.csv"))))
src = list(csv.DictReader(open(os.path.join(HERE, "sources.csv"))))
delta = list(csv.DictReader(open(os.path.join(HERE, "image-delta.csv"))))

kept = [e for e in ev if e["screen_verdict"] == "keep" and e["net_new"] == "Y"]


def thumb(path, maxw=880, q=80):
    p = os.path.join(REPO, path)
    if not os.path.exists(p):
        p = os.path.join(CACHE, "originals", os.path.basename(path))
    im = Image.open(p).convert("RGB")
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=q, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


VIEW_CN = {"front": "正面", "side": "侧面", "back": "背面", "side-front": "斜侧", "wide": "远景"}
TYPE_CN = {"group": "群像", "portrait-single": "单人", "scene": "场景",
           "detail": "细节", "object": "实物/陈列"}


def esc(s):
    return html.escape(s or "")


REGIONS = [
    ("湖南桑植", "湖南桑植（洪家关 / 刘家坪 / 芙蓉桥 / 马合口）",
     "元代自大理征调（1258 寸白军）后裔，1984 年认定为白族。本轮拿到本批最完整的男装现场：游神抬轿、仗鼓舞、抬木龙、婚礼服饰陈列。"),
    ("云南丽江", "云南丽江（九河白族乡 / 金山白族乡）",
     "九河属剑川系（首巾/纫角子、襡衣、比甲、七星羊披），金山属鹤庆系（红黑对襟短衣、黑地绣花围腰）。本轮补到街子天服饰交易现场与东山庙会背面视角。"),
    ("云南昆明西山区", "昆明西山区（观音山社区百草村）",
     "滇池西岸白族世居社区，2026 年 5 月办第 40 届“三月街”民族节。服饰已明显“演出装化”：红坎肩＋白裤＋白头帕，围腰飘带简化。"),
    ("四川攀枝花盐边", "四川攀枝花盐边 / 凉山（会理、德昌）",
     "本轮影像净新为 0。所获火把节图集均为彝族朵洛荷、黄伞队列；白石岩村白族实拍在公开网络仍不可得。"),
]

css = """
:root{--ink:#1b1b1b;--muted:#5d6470;--line:#dfe3e8;--bg:#fbfbfa;--accent:#8a2b2b;--chip:#eef1f4}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:16px/1.72 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:32px 20px 80px}
h1{font-size:30px;line-height:1.3;margin:0 0 8px}
h2{font-size:21px;margin:44px 0 12px;padding-bottom:8px;border-bottom:2px solid var(--ink)}
h3{font-size:17px;margin:26px 0 8px}
p,li{font-size:15.5px}
.lede{color:var(--muted);margin:0 0 22px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:22px 0 6px}
.kpi{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.kpi b{display:block;font-size:26px;line-height:1.1}
.kpi span{color:var(--muted);font-size:13px}
table{width:100%;border-collapse:collapse;margin:14px 0 8px;background:#fff;font-size:14px}
th,td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
th{background:var(--chip);font-weight:600}
.tbl-wrap{overflow-x:auto}
.note{color:var(--muted);font-size:13.5px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px;margin-top:12px}
.card{background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden}
.card img{display:block;width:100%;height:auto}
.card .meta{padding:10px 12px 12px}
.card .rid{font:12px/1.4 ui-monospace,Menlo,monospace;color:var(--accent)}
.card .t{font-weight:600;margin:2px 0 4px}
.card .s{font-size:12.5px;color:var(--muted)}
.tag{display:inline-block;background:var(--chip);border-radius:999px;padding:1px 8px;font-size:12px;margin:2px 4px 2px 0}
ul{padding-left:20px}
.warn{background:#fff8f2;border-left:4px solid #c8792a;padding:10px 14px;border-radius:6px}
@media (max-width:640px){
 .wrap{padding:20px 14px 60px}
 h1{font-size:23px} h2{font-size:18px}
 .cards{grid-template-columns:1fr}
 table.stack thead{display:none}
 table.stack tr{display:block;border:1px solid var(--line);border-radius:10px;margin:0 0 10px;background:#fff}
 table.stack td{display:block;border:0;padding:6px 12px}
 table.stack td::before{content:attr(data-label);display:block;font-size:12px;color:var(--muted)}
 table.stack td:first-child{background:var(--chip);border-radius:10px 10px 0 0}
}
"""

parts = [f"<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>"
         f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
         f"<title>散居白族服饰证据采集 R19（影像深挖）</title><style>{css}</style></head><body><div class='wrap'>"]

n_sang = sum(1 for e in kept if e["region"] == "湖南桑植")
n_lij = sum(1 for e in kept if e["region"] == "云南丽江")
n_km = sum(1 for e in kept if e["region"] == "云南昆明西山区")

parts.append("<h1>散居白族服饰证据采集 R19：四区影像深挖</h1>")
parts.append("<p class='lede'>2026-12-25 ｜ 目标四区逐个单独打 ｜ 只计净新 ｜ "
             "<b>strict = 0、publishable = 0</b>，只用 <code>evidence_grade</code>（A 官方/学术/名录，B 地方融媒专题，C 转载聚合）</p>")
parts.append("<div class='kpis'>"
             f"<div class='kpi'><b>24</b><span>净新影像（幅）</span></div>"
             f"<div class='kpi'><b>{n_sang}</b><span>桑植</span></div>"
             f"<div class='kpi'><b>{n_lij}</b><span>丽江（九河 6 / 金山 3）</span></div>"
             f"<div class='kpi'><b>{n_km}</b><span>昆明西山</span></div>"
             "<div class='kpi'><b>0</b><span>盐边·凉山</span></div>"
             f"<div class='kpi'><b>{len(ev)}</b><span>入库候选（含剔除）</span></div>"
             "</div>")
parts.append("<p class='note'>去重基线：<code>atlas-index-v2b/image-ledger.csv</code> + 本仓库 r8/r9/r18 的 evidence.csv，"
             f"合计 1722 条（SHA 1597 / dHash 1595）。判定：SHA 全等 → dup-sha；dHash 汉明 ≤6 → dup-near；7–10 → suspect-near；&gt;10 → new。"
             "净新 = 目检合格 ∧ 去重为 new ∧ 无批内重复。</p>")

for key, title, blurb in REGIONS:
    rows = [e for e in kept if e["region"] == key]
    parts.append(f"<h2>{esc(title)}</h2><p>{esc(blurb)}</p>")
    if not rows:
        parts.append("<p class='warn'><b>本轮净新 0</b>：检索 4 次（2 次通用搜索 + 2 次图搜）、页面抓取 2 页，"
                     "所获火把节图集为彝族朵洛荷/黄伞队列，与白族服饰无关；白石岩村白族仅有志书文字与调研文字，无实拍。"
                     "已如实记为 0，不以邻近民族图像顶替。</p>")
        continue
    parts.append("<div class='cards'>")
    for e in rows:
        parts.append(
            "<div class='card'>"
            f"<img src='{thumb(e['file'])}' alt='{esc(e['title'])}'>"
            "<div class='meta'>"
            f"<div class='rid'>{esc(e['record_id'])} · {esc(e['evidence_grade'])} 级</div>"
            f"<div class='t'>{esc(e['title'])}</div>"
            f"<div class='s'>{esc(e['media'])} ｜ {esc(e['published_at'][:10])} ｜ {esc(e['width'])}×{esc(e['height'])}</div>"
            f"<div class='tag'>{esc(e['branch'])}</div>"
            + (f"<div class='tag'>{TYPE_CN.get(e['photo_type'], e['photo_type'])}</div>" if e['photo_type'] else "")
            + (f"<div class='tag'>{VIEW_CN.get(e['view'], e['view'])}视角</div>" if e['view'] else "")
            + f"<p class='note'>{esc(e['note'])}</p>"
            "</div></div>")
    parts.append("</div>")

parts.append("<h2>桑植 × 大理：形制异同（14 项）</h2>")
parts.append("<p class='note'>桑植一列据本轮影像 + 桑植文博馆/口述史原文；大理一列据 r18 对照区与通行描述，"
             "标注“待核”的项留待形制确认会。此表不进绘图流程。</p>")
parts.append("<div class='tbl-wrap'><table class='stack'><thead><tr>"
             "<th>项</th><th>部件</th><th>桑植</th><th>大理（对照）</th><th>判定</th><th>差异要点</th><th>依据</th><th>状态</th>"
             "</tr></thead><tbody>")
for r in fc:
    parts.append("<tr>"
                 f"<td data-label='项'>{esc(r['item_id'])}</td>"
                 f"<td data-label='部件'>{esc(r['part'])}</td>"
                 f"<td data-label='桑植'>{esc(r['sangzhi_form'])}</td>"
                 f"<td data-label='大理'>{esc(r['dali_form'])}</td>"
                 f"<td data-label='判定'>{esc(r['same_or_diff'])}</td>"
                 f"<td data-label='差异要点'>{esc(r['difference_note'])}</td>"
                 f"<td data-label='依据'>{esc(r['sangzhi_evidence'])}</td>"
                 f"<td data-label='状态'>{esc(r['status'])}</td></tr>")
parts.append("</tbody></table></div>")

parts.append("<h2>仍为 0 的区域与原因</h2><ul>")
parts.append("<li><b>四川攀枝花盐边（国胜乡白石岩村）</b>：文字齐全（火把节“川主捉孽龙”叙事、男子白/蓝包头对襟麻布衣、"
             "女子苧麻大偏襟衣＋白节鞋＋蓝裹脚带），但公开网络<b>无一张可归属到该村的服饰实拍</b>；"
             "县政府页与高校调研页均为纯文字，学院页配图为页头与书页扫描。</li>")
parts.append("<li><b>凉山（会理、德昌）</b>：所检索到的 2026 火把节图集主体是彝族（朵洛荷、黄伞、达体舞），"
             "会理小黑箐镇白沙村为彝族村；未见白族村寨的服饰影像，也未见乡级定位。</li>")
parts.append("<li>处理原则：<b>宁缺不借</b>。不用邻近民族图像、不用无地点标注的通用白族图顶替。</li></ul>")

parts.append("<h2>入库与剔除</h2><div class='tbl-wrap'><table class='stack'><thead><tr>"
             "<th>采集入口</th><th>地区</th><th>下载</th><th>合格</th><th>剔除</th><th>净新</th></tr></thead><tbody>")
for r in delta:
    parts.append("<tr>"
                 f"<td data-label='入口'>{esc(r['entry'])}</td>"
                 f"<td data-label='地区'>{esc(r['region'])}</td>"
                 f"<td data-label='下载'>{esc(r['downloaded'])}</td>"
                 f"<td data-label='合格'>{esc(r['kept'])}</td>"
                 f"<td data-label='剔除'>{esc(r['dropped'])}</td>"
                 f"<td data-label='净新'>{esc(r['net_new'])}</td></tr>")
parts.append("</tbody></table></div>")
parts.append("<p class='note'>剔除主因：无服饰场景（风景/建筑/展板/书页/二维码）、与 r18 旧账重复、批内重复机位、族属存疑。</p>")

parts.append("<h2>限制</h2><ul>")
parts.append("<li>桑植“满肩巴衣”的领型与开襟结构、童帽（虎头/鼓钉）仍只有文字，无正面细节图。</li>")
parts.append("<li>丽江九河 3 张群像与 r18 已收图完全同源（SHA 相同），本轮不重复计数。</li>")
parts.append("<li>昆明西山的“团结街道”一侧只拿到社区级图文，村级服饰差异仍缺。</li>")
parts.append("<li>婚礼（桑植）仅 1 张陈列照，缺仪式现场；盐边、凉山影像仍为 0。</li>")
parts.append("<li>所有图源均为中文媒体/政府/非遗页，<b>未标开放许可</b>，一律记“版权归原媒体，仅内部研究”；不对外发布。</li></ul>")

parts.append("<p class='note' style='margin-top:34px'>报告由 <code>build_report.py</code> 从 evidence.csv / form-compare.csv / "
             "image-delta.csv 生成；图片为缩略 base64 内嵌，原图在 <code>evidence/cache/atlas-collection-r19-dispersed-deep/originals/</code>（gitignore）。</p>")
parts.append("<script>document.addEventListener('DOMContentLoaded',function(){"
             "var d=document.createElement('div');d.id='qa';"
             "d.style.cssText='position:absolute;left:-9999px';"
             "d.textContent=document.documentElement.scrollWidth+'|'+document.documentElement.clientWidth+'|'+window.innerWidth;"
             "document.body.appendChild(d);});</script>")
parts.append("</div></body></html>")

open(OUT, "w").write("\n".join(parts))
print("wrote", OUT, os.path.getsize(OUT) // 1024, "KB", "cards", len(kept))
