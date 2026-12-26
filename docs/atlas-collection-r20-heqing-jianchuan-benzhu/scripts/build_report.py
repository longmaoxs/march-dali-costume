#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import base64, csv, io, os, sys
from collections import Counter, OrderedDict
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)


def rows(name):
    with open(os.path.join(BASE, name), encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


ev = rows("evidence.csv")
arts = rows("artifacts.csv")
roles = rows("roles.csv")
vills = rows("villages.csv")
lit = rows("literature.csv")
srcs = {r["sid"]: r for r in rows("sources.csv")}
unk = rows("unknown-location.csv")


def b64(path, maxw=760):
    im = Image.open(path).convert("RGB")
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=80, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


grp = OrderedDict()
for r in ev:
    grp.setdefault((r["county"], r["township"], r["village"]), []).append(r)
county_cnt = Counter(r["county"] for r in ev)
grade_cnt = Counter(r["evidence_grade"] for r in ev)

CSS = """
:root{--ink:#1c1b19;--mute:#6b6862;--line:#dcd8d0;--bg:#f6f4ef;--acc:#6b4a1f}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.75 -apple-system,"PingFang SC","Songti SC",serif}
.wrap{max-width:1080px;margin:0 auto;padding:28px 20px 80px}
h1{font-size:26px;line-height:1.35;margin:0 0 8px}
.sub{color:var(--mute);font-size:14px;margin-bottom:22px}
h2{font-size:19px;margin:38px 0 12px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:15.5px;margin:20px 0 6px}
p{margin:10px 0}
code{word-break:break-all}
.lead{background:#fff;border-left:3px solid var(--acc);padding:12px 16px;font-size:15px;margin:10px 0}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:16px 0 4px}
.stat{background:#fff;border:1px solid var(--line);padding:10px 12px}
.stat b{display:block;font-size:24px;line-height:1.2;color:var(--acc)}
.stat span{font-size:12px;color:var(--mute)}
.tw{overflow-x:auto;-webkit-overflow-scrolling:touch}
table{border-collapse:collapse;width:100%;font-size:13px;background:#fff}
th,td{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
th{background:#efece5;font-weight:600}
td.c,th.c{text-align:center}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;margin-top:12px}
.card{background:#fff;border:1px solid var(--line);padding:9px}
.card img{width:100%;height:auto;display:block;background:#eee}
.card .rid{font-size:12px;color:var(--acc);letter-spacing:.3px;margin-top:6px}
.card .nm{font-size:14px;font-weight:600;margin:2px 0 3px}
.card .cap{font-size:12.5px;color:var(--mute);line-height:1.6}
.tag{display:inline-block;font-size:11px;border:1px solid var(--line);padding:0 5px;margin:4px 4px 0 0;color:var(--mute)}
.gA{border-color:#6b4a1f;color:#6b4a1f}
.gB{border-color:#8a6a3a;color:#8a6a3a}
.lit{background:#fff;border:1px solid var(--line);padding:12px 14px;margin:12px 0}
.lit h3{margin:0 0 4px}
.lit .why{font-size:13px;color:var(--mute)}
.lit .q{font-size:14px;margin:8px 0 0;line-height:1.85}
.lit .src{font-size:12px;color:var(--mute);margin-top:6px}
@media (max-width:760px){
 .wrap{padding:18px 12px 60px}
 .grid{grid-template-columns:1fr}
 .stats{grid-template-columns:repeat(2,1fr)}
 h1{font-size:20px}
 table{font-size:11.5px;table-layout:fixed;width:100%}
 th,td{padding:4px 4px;white-space:normal;overflow-wrap:anywhere}
}
"""

h = []
h.append('<!doctype html><html lang="zh-CN"><meta charset="utf-8">')
h.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
h.append('<title>第二十轮 · 鹤庆剑川本主巡境</title>')
h.append(f"<style>{CSS}</style><body><div class='wrap'>")
h.append("<h1>鹤庆／剑川本主巡境专项 · 第二轮攻坚</h1>")
h.append("<div class='sub'>atlas-collection-r20-heqing-jianchuan-benzhu ｜ 鹤庆 6 点位 + 剑川 4 点位 ｜ "
         "只计净新，strict / publishable 恒 0，分级只用 evidence_grade ｜ 离线单文件，无外链</div>")

h.append("<div class='stats'>")
h.append(f"<div class='stat'><b>{len(ev)}</b><span>净新幅数</span></div>")
h.append(f"<div class='stat'><b>{len(arts)}</b><span>器物</span></div>")
h.append(f"<div class='stat'><b>{len(roles)}</b><span>队伍角色</span></div>")
h.append(f"<div class='stat'><b>{len(unk)}</b><span>无村名单列</span></div>")
h.append("</div>")

h.append("<div class='lead'>上一路把鹤庆记成 0 幅、剑川本主巡境记成 0 幅。本轮回到鹤庆逐点找旧稿，结论比上一路更硬："
         "<b>鹤庆县公开图源里确实没有一帧“抬神像出巡”</b>——不是没找到，是县内四个庙会的官方稿自己写明已转为集市、对歌与非遗展演；"
         "而制度文字（轮值表、迎送链、仪仗次第）比图更完整，本轮把轮值表逐条抄了下来。"
         "剑川则相反：太子会（二月八）公开图很足，本轮得 13 幅巡游与仪仗，但那是佛事游四门，<b>不入本主账</b>，场合栏一律写“太子会”。</div>")
h.append("<div class='lead'>一条自纠：上一路把观远《本主节全纪实》三十余幅队伍全景整组弃用。本轮不改它的去向，改为<b>单列一册</b>"
         "（<code>unknown-location.csv</code>，31 幅），逐幅记作者、媒体、日期、可辨文字与地点线索——"
         "其中 1 幅石碑可读“小普陀”，把这一组从“大理州某地”收窄到洱海东岸。不并入主账，但也不再丢。</div>")

h.append("<h2>一、口径</h2>")
h.append("<p>沿用 atlas-index-v2b 与 r20 本主仪仗账：把 13 个兄弟工作区的 CSV 汇总为去重基线 "
         "<b>8227 条 sha256／7710 条 dHash／9065 条 URL</b>（含上一轮 r20 候选池）。同 sha、或 dHash 汉明距 ≤6、"
         "或本轮批内重复（≤2），一律不计；尺寸下限 480×320。村籍只认原文：原文没有村名的，进 <code>unknown-location.csv</code>，不进主账。</p>"
         "<p>全部帧为公开网页可见图像，未获授权：<code>rights=public-web-research-only</code>，仅作离线研究比对与图录索引，不转载、不商用。不推送、不联系机构、不登录、不绕墙。</p>")

h.append("<h2>二、净新与覆盖</h2>")
h.append(f"<p><b>净新 {len(ev)} 幅</b>（A {grade_cnt.get('A',0)} / B {grade_cnt.get('B',0)} / C {grade_cnt.get('C',0)}）："
         + "、".join(f"{k} {v}" for k, v in county_cnt.most_common()) + "。"
         f"另有 <b>{len(unk)}</b> 幅无村名单列（不计）。本账累计 56 幅。</p>")
h.append("<div class='tw'><table><thead><tr><th>县</th><th>乡镇</th><th>点位</th><th class='c'>幅数</th><th>场合</th></tr></thead><tbody>")
for (c, t, v), rs in grp.items():
    occ = "；".join(sorted({r["occasion"] for r in rs}))
    h.append(f"<tr><td>{esc(c)}</td><td>{esc(t)}</td><td>{esc(v)}</td><td class='c'>{len(rs)}</td><td>{esc(occ)}</td></tr>")
h.append("</tbody></table></div>")

h.append(f"<h2>三、器物（{len(arts)} 类）</h2>")
h.append("<p>分两栏：<b>形制</b>只写画面看得见的（顶式、杆长、绸色、抬法、几人抬），<b>原文</b>给依据。"
         "鹤庆庙会只留下匾额、香炉、供桌、摊棚、横幅五类——没有一件是出巡用器，这一点在表里如实写着。</p>")
h.append("<div class='tw'><table><thead><tr><th>编号</th><th>器物</th><th>类别</th><th>形制（画面可见）</th><th>图号</th><th>地点</th><th class='c'>级</th></tr></thead><tbody>")
for a in arts:
    h.append(f"<tr><td>{a['artifact_id']}</td><td><b>{esc(a['name'])}</b></td><td>{esc(a['class'])}</td><td>{esc(a['form_desc'])}</td>"
             f"<td>{esc(a['image_codes'])}</td><td>{esc(a['places'])}</td><td class='c'>{a['evidence_grade']}</td></tr>")
h.append("</tbody></table></div>")

h.append(f"<h2>四、队伍角色与岗位装（{len(roles)} 个）</h2>")
h.append("<p>剑川太子会的队伍分成三层人：<b>开道的乐手与旗手</b>（便装）、<b>扮神的童子</b>（戏装、面具）、"
         "<b>念佛的长者</b>（蓝布斜襟＋黑绒绣花围腰＋蓝白包头）。三层衣服对应三种身份，不是一套“民族服装”。</p>")
h.append("<div class='tw'><table><thead><tr><th>编号</th><th>角色</th><th>在队伍里做什么</th><th>穿戴与持物</th><th>图号</th><th class='c'>级</th></tr></thead><tbody>")
for r in roles:
    h.append(f"<tr><td>{r['role_id']}</td><td><b>{esc(r['role'])}</b></td><td>{esc(r['duty'])}</td><td>{esc(r['dress_and_kit'])}</td>"
             f"<td>{esc(r['image_codes'])}</td><td class='c'>{r['evidence_grade']}</td></tr>")
h.append("</tbody></table></div>")

h.append("<h2>五、逐村记录（含记 0 的村）</h2>")
h.append("<p>“有文字，无图”＝公开报道写了这件事、但没有可用画面；“0”＝连原文都没有。</p>")
h.append("<div class='tw'><table><thead><tr><th>县</th><th>乡镇</th><th>村／点位</th><th>场合与仪仗</th><th>记录</th><th>依据／图号</th></tr></thead><tbody>")
for v in vills:
    h.append(f"<tr><td>{esc(v['county'])}</td><td>{esc(v['township'])}</td><td>{esc(v['village'])}</td>"
             f"<td>{esc(v['occasion_and_regalia'])}</td><td>{esc(v['record_found'])}</td>"
             f"<td>{esc(v['evidence_type'])}<br>{esc(v['frame_codes'])}</td></tr>")
h.append("</tbody></table></div>")

h.append(f"<h2>六、制度文字（{len(lit)} 段原文）</h2>")
h.append("<p>鹤庆这一轮的收获主要在文字：轮值表、迎送链、仪仗次第、会期与场地，全部照抄不改字。</p>")
for l in lit:
    sid = l["source_id"]
    s = srcs.get(sid, {})
    h.append("<div class='lit'>")
    h.append(f"<h3>{l['lit_id']}　{esc(l['source_title'])}</h3>")
    h.append(f"<div class='why'>{esc(l['why_it_matters'])}</div>")
    h.append(f"<div class='q'>{esc(l['verbatim'])}</div>")
    h.append(f"<div class='src'>{esc(l['place'])}　·　{s.get('name','')}　{s.get('date','')}　·　{esc(l['use_note'])}</div>")
    h.append("</div>")

h.append(f"<h2>七、图版（{len(ev)} 帧）</h2>")
h.append("<div class='grid'>")
for c in ["剑川县", "鹤庆县"]:
    for r in ev:
        if r["county"] != c:
            continue
        img = os.path.join(BASE, r["local_path"])
        h.append("<div class='card'>")
        h.append(f"<img alt='{esc(r['code'])}' src='{b64(img)}'>")
        h.append(f"<div class='rid'>{r['code']}　{r['pixels']}　<span class='tag g{r['evidence_grade']}'>evidence_grade {r['evidence_grade']}</span></div>")
        h.append(f"<div class='nm'>{esc(r['village'])}　{esc(r['subject'])}</div>")
        h.append(f"<div class='cap'>{esc(r['occasion'])}<br>器物：{esc(r['artifact_tags'])}　角色：{esc(r['role_tags'])}<br>图注：{esc(r['original_caption'])}</div>")
        h.append("</div>")
h.append("</div>")

h.append(f"<h2>八、无村名册（{len(unk)} 幅，单列不计）</h2>")
h.append("<p>观远《大理白族本主节全纪实（一）请神 迎神》2014-10-10。逐图无村名，作者未注拍摄地。"
         "册内只记画面、可辨文字与地点线索，不做村籍推断。30 幅为上一轮候选池已见（未入账），1 幅本轮新见。</p>")
h.append("<div class='tw'><table><thead><tr><th>编号</th><th>像素</th><th>画面</th><th>可辨文字</th><th>地点线索</th><th>状态</th></tr></thead><tbody>")
for u in unk:
    h.append(f"<tr><td>{u['code']}</td><td>{u['pixels']}</td><td>{esc(u['visible_subject'])}</td>"
             f"<td>{esc(u['visible_text'])}</td><td>{esc(u['place_clue'])}</td><td>{esc(u['dup_status'])}</td></tr>")
h.append("</tbody></table></div>")

h.append("<h2>九、止点：鹤庆出巡仍为 0 的三条原因</h2>")
h.append("<p><b>①官方口径已转。</b>县融媒 2026 正月十五稿全文无“接本主”“出巡”“仪仗”，只有摊位、套圈、游乐设施（L08）；"
         "千感灵二月初八稿只有踏青、对歌、野炊（L09）；非遗稿把天子庙会、密息会、西山赛歌会定位为“非遗展演平台”（L13）。"
         "佛教导航的老条目直接写“今演变为骡马物资交流会”（L10）。</p>")
h.append("<p><b>②旧稿的关键一页取不到图。</b>大理日报洪松平《白族接本主》图注里有“村民与本主合影。鹤庆县安乐村 2015年”——"
         "这是本轮最贴近鹤庆出巡的一条线索，但搜狐把图全放在加密 data-src 里，无 JS 无法还原（B-01）。美篇《鹤庆本主风俗记》"
         "把仪仗次第写得很细，页面却是 JS 壳（B-02）。</p>")
h.append("<p><b>③西山片三村是唯一还在迎送的地方，但零公开图。</b>《甸北“春客”》明说“只有西山片区的马厂、新峰、安乐等村寨沿袭了下来”，"
         "本轮把这三个村单列在 villages 表，记 0，不用别的村图顶上。</p>")
h.append("<p><b>剑川本主巡境亦仍 0。</b>剑川能拿到的公开图只有二月八太子会（金华坝、沙溪坝各一场）——太子行像、八抬、童男童女、霸王鞭，"
         "是佛事游四门，不是本主巡境。场合栏逐帧写成“太子会”，避免混账。</p>")

h.append("<h2>十、方法与文件</h2>")
h.append("<p>13 条检索式（<code>search-log.csv</code>），18 个来源族（<code>sources.csv</code>），16 个页面抓取、197 幅候选过尺寸门槛，"
         "逐幅算 sha256 与 64 位 dHash 对基线判重（<code>dedup.csv</code>），联系表 300px 初筛后逐幅 900px 复核（<code>review.csv</code>）。"
         "8 处页面受阻如实记 <code>blocked.csv</code>（JS 壳、加密 data-src、配图小于门槛），未用替代图。</p>")
h.append("<p>文件：<code>evidence.csv</code>（20 帧主账）·<code>artifacts.csv</code>（20）·<code>roles.csv</code>（15）·"
         "<code>villages.csv</code>（22）·<code>literature.csv</code>（13）·<code>unknown-location.csv</code>（31）·"
         "<code>dedup.csv</code>·<code>review.csv</code>·<code>sources.csv</code>·<code>search-log.csv</code>·<code>blocked.csv</code>·"
         "<code>image-delta.csv</code>·<code>included/</code>（20 jpg）·<code>unknown-location/</code>（31 jpg）。</p>")
h.append("<p style='color:#6b6862;font-size:13px;margin-top:26px'>本页为离线单文件：全部图像内嵌 base64，无外部链接、无外部脚本。strict 0 / publishable 0。</p>")
h.append("</div></body></html>")

os.makedirs(os.path.join(BASE, "report"), exist_ok=True)
p = os.path.join(BASE, "report", "atlas-collection-r20-heqing-jianchuan-report.html")
open(p, "w", encoding="utf-8").write("".join(h))
print("report bytes:", os.path.getsize(p))
