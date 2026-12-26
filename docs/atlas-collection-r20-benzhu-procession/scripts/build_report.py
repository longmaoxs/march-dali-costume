#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import base64, csv, io, os, sys
from collections import Counter, OrderedDict
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(BUILD, "..", ".."))
OUT = os.path.join(REPO, "docs", "atlas-collection-r20-benzhu-procession")
sys.path.insert(0, HERE)
import data as D


def rows(name):
    with open(os.path.join(OUT, name), encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


ev = rows("evidence.csv")
arts = rows("artifacts.csv")
roles = rows("roles.csv")
vills = rows("villages.csv")
lit = rows("literature.csv")
srcs = {r["sid"]: r for r in rows("sources.csv")}
undet = rows("undetermined.csv")


def b64(path, maxw=880):
    im = Image.open(path).convert("RGB")
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=82, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# 覆盖统计
grp = OrderedDict()
for r in ev:
    k = (r["county"], r["township"], r["village"])
    grp.setdefault(k, []).append(r)
cov = sorted(grp.items(), key=lambda kv: (["云龙县", "洱源县", "大理市", "剑川县", "鹤庆县"].index(kv[0][0]) if kv[0][0] in ["云龙县", "洱源县", "大理市", "剑川县", "鹤庆县"] else 9, -len(kv[1])))
county_cnt = Counter(r["county"] for r in ev)
grade_cnt = Counter(r["evidence_grade"] for r in ev)

CSS = """
:root{--ink:#1c1b19;--mute:#6b6862;--line:#dcd8d0;--bg:#f6f4ef;--acc:#7a3b2e}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.75 -apple-system,"PingFang SC","Songti SC",serif}
.wrap{max-width:1080px;margin:0 auto;padding:28px 20px 80px}
h1{font-size:27px;line-height:1.35;margin:0 0 8px;letter-spacing:.3px}
.sub{color:var(--mute);font-size:14px;margin-bottom:24px}
h2{font-size:19px;margin:38px 0 12px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:16px;margin:22px 0 8px}
p{margin:10px 0}
.lead{background:#fff;border-left:3px solid var(--acc);padding:12px 16px;font-size:15px}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:16px 0 4px}
.stat{background:#fff;border:1px solid var(--line);padding:10px 12px}
.stat b{display:block;font-size:24px;line-height:1.2;color:var(--acc)}
.stat span{font-size:12px;color:var(--mute)}
.tw{overflow-x:auto;-webkit-overflow-scrolling:touch}
table{border-collapse:collapse;width:100%;font-size:13.5px;background:#fff}
th,td{border:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top}
th{background:#efece5;font-weight:600}
td.c,th.c{text-align:center}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:18px;margin-top:12px}
.card{background:#fff;border:1px solid var(--line);padding:10px}
.card img{width:100%;height:auto;display:block;background:#eee}
.card .rid{font-size:12px;color:var(--acc);letter-spacing:.4px;margin-top:6px}
.card .nm{font-size:14px;font-weight:600;margin:2px 0 3px}
.card .cap{font-size:12.5px;color:var(--mute);line-height:1.6}
.tag{display:inline-block;font-size:11px;border:1px solid var(--line);padding:0 5px;margin:4px 4px 0 0;color:var(--mute)}
.gA{border-color:#7a3b2e;color:#7a3b2e}
.quote{background:#fff;border-left:3px solid var(--line);padding:8px 14px;font-size:14px;color:#33302b;margin:6px 0 2px}
.lit{background:#fff;border:1px solid var(--line);padding:12px 14px;margin:12px 0}
.lit h3{margin:0 0 4px;font-size:15px}
.lit .why{font-size:13px;color:var(--mute)}
.lit .q{font-size:14px;margin:8px 0 0;line-height:1.85}
.lit .src{font-size:12px;color:var(--mute);margin-top:6px}
@media (max-width:760px){
 .wrap{padding:18px 12px 60px}
 .grid{grid-template-columns:1fr}
 .stats{grid-template-columns:repeat(2,1fr)}
 h1{font-size:21px}
 table{font-size:12px;table-layout:fixed;width:100%}
 th,td{padding:5px 4px;white-space:normal;overflow-wrap:anywhere}
 table.tc td:nth-child(1),table.tc th:nth-child(1){width:16%}
 table.tc td:nth-child(2),table.tc th:nth-child(2){width:13%}
 table.tc td:nth-child(3),table.tc th:nth-child(3){width:34%}
 table.tc td:nth-child(4),table.tc th:nth-child(4){width:9%}
 table.ta td:nth-child(1),table.ta th:nth-child(1){width:8%}
 table.ta td:nth-child(2),table.ta th:nth-child(2){width:20%}
 table.ta td:nth-child(3),table.ta th:nth-child(3){width:11%}
 table.tr td:nth-child(1),table.tr th:nth-child(1){width:8%}
 table.tr td:nth-child(2),table.tr th:nth-child(2){width:20%}
 table.tv td:nth-child(1),table.tv th:nth-child(1){width:14%}
 table.tv td:nth-child(2),table.tv th:nth-child(2){width:14%}
 table.tv td:nth-child(3),table.tv th:nth-child(3){width:24%}
 table.td2 td:nth-child(1),table.td2 th:nth-child(1){width:14%}
 table.td2 td:nth-child(2),table.td2 th:nth-child(2){width:26%}
}
"""

h = []
h.append('<!doctype html><html lang="zh-CN"><meta charset="utf-8">')
h.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
h.append('<title>第二十轮采集 · 本主出巡仪仗器物与队伍角色</title>')
h.append(f"<style>{CSS}</style><body><div class='wrap'>")

h.append("<h1>白族本主出巡的仪仗器物与队伍角色 · 第二十轮</h1>")
h.append("<div class='sub'>atlas-collection-r20-benzhu-procession ｜ 剑川·洱源·大理·鹤庆·云龙 ｜ "
         "只计净新，strict / publishable 恒 0，分级只用 evidence_grade ｜ 离线单文件报告，无外链</div>")

h.append("<div class='stats'>")
h.append(f"<div class='stat'><b>{len(ev)}</b><span>净新幅数</span></div>")
h.append(f"<div class='stat'><b>{len(arts)}</b><span>器物种类</span></div>")
h.append(f"<div class='stat'><b>{len(roles)}</b><span>队伍角色（岗位）</span></div>")
h.append(f"<div class='stat'><b>{len(grp)}</b><span>有图村数 / {len(county_cnt)} 县</span></div>")
h.append("</div>")

h.append("<div class='lead'>上一轮接过本主的 28 幅，几乎全是<b>人</b>：盛装妇女、包头、围腰。队伍里真正决定“这是仪式而非赶集”的东西——"
         "銮驾的宝盖、万民伞、回避肃静牌、五色旌旗、执旗与抬轿的分工——一幅没记。本轮把镜头从人脸移到器物与岗位："
         "器物与岗位，逐条给原文与图号；同时如实记下鹤庆、剑川本主出巡<b>公开图源为零</b>这件事，不拿相邻场合的图充数。</div>")
h.append("<div class='lead'>三条自纠：①海印队首那两顶长杆伞盖，前稿当作“銮驾”，逐张放大后确认是<b>万民伞</b>，銮驾是后面那顶琉璃瓦亭轿，已拆成两类器物；②周城的鼓是<b>架鼓（堂鼓）</b>不是挎鼓；③P06 图集里两帧湖岸队伍因村属不可确认已撤出主账——宁可少两幅，不留两幅猜的。</div>")

# 一、口径
h.append("<h2>一、口径</h2><p>沿用 atlas-index-v2b 与 r19 账：把 13 个兄弟工作区的 <code>evidence.csv</code> 汇总为去重基线 "
         "<b>7133 条 sha256 / 6623 条 dHash / 7814 条 URL</b>。同 sha、或 dHash 汉明距 ≤6、或本轮批内重复（dHash ≤2），一律不计；"
         "尺寸下限 560×380。族属只认原文；村籍只认原文——没有原文写村名的，单列 <code>undetermined.csv</code>，不进主账。</p>"
         "<p>全部帧为公开网页可见图像，未获授权：<code>rights=public-web-research-only</code>，只作离线研究比对与图录索引，不转载、不商用。"
         "不推送、不联系机构、不登录、不绕墙；抓取失败如实记 blocked。</p>")

# 二、覆盖
h.append("<h2>二、净新与覆盖</h2>")
h.append(f"<p><b>净新 {len(ev)} 幅</b>（A {grade_cnt.get('A',0)} / B {grade_cnt.get('B',0)} / C {grade_cnt.get('C',0)}），"
         f"村籍无原文依据单列 {len(undet)} 幅（不计）。逐县：" +
         "、".join(f"{k} {v}" for k, v in county_cnt.most_common()) + "。</p>")
h.append("<div class='tw'><table class='tc'><thead><tr><th>县</th><th>乡镇</th><th>村 / 点位</th><th class='c'>幅数</th><th>场合与器物</th></tr></thead><tbody>")
for (c, t, v), rs in cov:
    occ = "；".join(sorted({r["occasion"] for r in rs}))
    h.append(f"<tr><td>{esc(c)}</td><td>{esc(t)}</td><td>{esc(v)}</td><td class='c'>{len(rs)}</td><td>{esc(occ)}</td></tr>")
h.append("</tbody></table></div>")

# 三、器物
h.append(f"<h2>三、器物种类（{len(arts)} 类）</h2>")
h.append("<p>每一类都分两栏写清：<b>形制</b>只写画面看得见的（顶式、柱数、绸色、抬法），<b>原文</b>给依据。"
         "只有文字、没有画面的（木轮拖车、回避肃静牌、金瓜刀矛、令字旗、大红印），器物表照记但注明“仅文本”，"
         "并在图号栏留空——不拿别村、别场合的图顶上。</p>")
h.append("<div class='tw'><table class='ta'><thead><tr><th>编号</th><th>器物</th><th>类别</th><th>形制（画面可见）</th><th>图号</th><th>出现地</th><th class='c'>等级</th></tr></thead><tbody>")
for a in arts:
    h.append(f"<tr><td>{a['artifact_id']}</td><td><b>{esc(a['name'])}</b></td><td>{esc(a['class'])}</td>"
             f"<td>{esc(a['form_desc'])}</td><td>{esc(a['image_codes'])}</td><td>{esc(a['places'])}</td>"
             f"<td class='c'>{a['evidence_grade']}</td></tr>")
h.append("</tbody></table></div>")

# 四、角色
h.append(f"<h2>四、队伍角色与岗位装（{len(roles)} 个）</h2>")
h.append("<p>“岗位装”是本轮的重点：同一条队伍里，抬轿的新婚男子穿夹克，莲池会的老妇穿蓝布斜襟加黑绒绣花围腰加蓝白包头，"
         "童男童女穿绣花战袄戴雉翎冠——三套衣服对应三种身份，不是一套“民族服装”。表里把<b>职务动作</b>与<b>穿戴器物</b>分开写。</p>")
h.append("<div class='tw'><table class='tr'><thead><tr><th>编号</th><th>角色</th><th>在队伍里做什么</th><th>穿戴与持物</th><th>图号</th><th class='c'>等级</th></tr></thead><tbody>")
for r in roles:
    h.append(f"<tr><td>{r['role_id']}</td><td><b>{esc(r['role'])}</b></td><td>{esc(r['duty'])}</td>"
             f"<td>{esc(r['dress_and_kit'])}</td><td>{esc(r['image_codes'])}</td><td class='c'>{r['evidence_grade']}</td></tr>")
h.append("</tbody></table></div>")

# 五、逐村
h.append("<h2>五、逐村记录（剑川 / 洱源 / 大理 / 鹤庆 / 云龙）</h2>")
h.append("<p>五县逐村过一遍，<b>包括记 0 的村</b>。“有（文字）”意为有公开报道原文、无可用画面；“0”意为连原文都没找到出巡记录。</p>")
h.append("<div class='tw'><table class='tv'><thead><tr><th>县</th><th>乡镇</th><th>村</th><th>场合与仪仗</th><th>记录</th><th>依据类型 / 图号</th></tr></thead><tbody>")
for v in vills:
    h.append(f"<tr><td>{esc(v['county'])}</td><td>{esc(v['township'])}</td><td>{esc(v['village'])}</td>"
             f"<td>{esc(v['occasion_and_regalia'])}</td><td>{esc(v['record_found'])}</td>"
             f"<td>{esc(v['evidence_type'])}<br>{esc(v['frame_codes'])}</td></tr>")
h.append("</tbody></table></div>")

# 六、文字
h.append("<h2>六、文字依据（12 段原文）</h2>")
h.append("<p>器物与岗位的判定全部落在这 12 段公开原文上；引文照抄，不改字。</p>")
for l in lit:
    sid = l["source_id"].split("/")[0]
    s = srcs.get(sid, {})
    h.append("<div class='lit'>")
    h.append(f"<h3>{l['lit_id']}　{esc(l['source_title'])}</h3>")
    h.append(f"<div class='why'>{esc(l['why_it_matters'])}</div>")
    h.append(f"<div class='q'>{esc(l['verbatim'])}</div>")
    h.append(f"<div class='src'>{esc(l['place'])}　·　{s.get('name','')}　{s.get('date','')}　·　{esc(l['use_note'])}</div>")
    h.append("</div>")

# 七、图版
h.append(f"<h2>七、图版（{len(ev)} 帧，按县分组）</h2>")
order = ["云龙县", "洱源县", "大理市", "剑川县"]
h.append("<div class='grid'>")
for c in order:
    for r in ev:
        if r["county"] != c:
            continue
        img = os.path.join(OUT, r["local_path"])
        h.append("<div class='card'>")
        h.append(f"<img alt='{esc(r['code'])}' src='{b64(img)}'>")
        h.append(f"<div class='rid'>{r['code']}　{r['pixels']}　<span class='tag g{r['evidence_grade']}'>evidence_grade {r['evidence_grade']}</span></div>")
        h.append(f"<div class='nm'>{esc(r['village'])}　{esc(r['subject'])}</div>")
        h.append(f"<div class='cap'>{esc(r['parts_visible'])}<br>器物：{esc(r['artifact_tags'])}<br>角色：{esc(r['role_tags'])}</div>")
        h.append("</div>")
h.append("</div>")

# 八、未定与止点
h.append("<h2>八、村籍未注（单列，不计净新）与止点</h2>")
h.append("<div class='tw'><table class='td2'><thead><tr><th>编号</th><th>文件</th><th>县（村未注）</th><th>画面</th><th>为什么不计</th></tr></thead><tbody>")
for u in undet:
    h.append(f"<tr><td>{u['code']}</td><td>{esc(u['file'])}</td><td>{esc(u['county'])}</td><td>{esc(u['visible_subject'])}</td><td>{esc(u['reason'])}</td></tr>")
h.append("</tbody></table></div>")
h.append("<p><b>止点三条。</b>①<b>鹤庆县本主出巡 0 幅</b>：甸北“春客”轮值表、千感灵、天子庙会都有官方页，但 2026 年的两篇县融媒稿自己写明已转为集市、对歌与物资交流；"
         "《鹤庆本主风俗记》把仪仗次序写得很细（龙狮花灯—彩轿—洞经—长者—巫祝），页面却是 JS 壳，图取不到。宁可记 0，不用庙会集市图冒充出巡。"
         "②<b>剑川本主出巡 0 幅</b>：剑川能拿到的只有二月八太子会（八抬大轿、花样旗幡、童男童女背印），那是佛事游四门，不是本主巡境，已在 villages 表里按场合分开写、图号也只挂在太子会名下。"
         "③<b>观远《本主节全纪实》图集</b>三十余幅队伍全景（万民伞、执旗、抬轿）非常好，但逐图无村名，按口径整组单列，一幅不进主账。</p>")

# 九、方法
h.append("<h2>九、方法与文件</h2>")
h.append("<p>20 条检索式（<code>search-log.csv</code>），30 个来源族（<code>sources.csv</code>），26 个页面抓取、247 幅候选过尺寸门槛，"
         "逐幅算 sha256 与 64 位 dHash 对基线判重（<code>dedup.csv</code>），6 列拼版肉眼初筛后逐幅复核（<code>review.csv</code>）。"
         "7 处页面受阻如实记 <code>blocked.csv</code>（JS 壳、加密 data-src、配图小于门槛），未用二手图替代。</p>")
h.append("<p>文件：<code>evidence.csv</code>（36 帧主账）·<code>artifacts.csv</code>（器物 20）·<code>roles.csv</code>（角色 13）·"
         "<code>villages.csv</code>（逐村 20）·<code>literature.csv</code>（原文 12）·<code>undetermined.csv</code>（6）·"
         "<code>dedup.csv</code>（247 候选）·<code>review.csv</code>·<code>sources.csv</code>·<code>search-log.csv</code>·"
         "<code>blocked.csv</code>·<code>image-delta.csv</code>·<code>included/</code>（36 jpg）。</p>")
h.append("<p style='color:#6b6862;font-size:13px;margin-top:26px'>本页为离线单文件：全部图像内嵌 base64，无外部链接、无外部脚本。"
         "strict 0 / publishable 0。</p>")
h.append("</div></body></html>")

os.makedirs(os.path.join(OUT, "report"), exist_ok=True)
p = os.path.join(OUT, "report", "atlas-collection-r20-report.html")
open(p, "w", encoding="utf-8").write("".join(h))
print("report bytes:", os.path.getsize(p))
