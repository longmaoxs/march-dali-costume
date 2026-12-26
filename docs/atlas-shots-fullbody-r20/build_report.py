#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 report/index.html（自包含，无外链）。数据全部来自本目录 CSV 与 why-none.md。"""
import csv
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def read(name):
    with open(os.path.join(HERE, name)) as fh:
        return list(csv.DictReader(fh))


AX = read("axis-coverage-gain.csv")
REJ = read("rejected.csv")
CAND = read("fullbody-candidates.csv")

BRANCH_LABEL = {
    "dali-zhoucheng": ("周城", "大理市喜洲镇"),
    "heqing-diannan": ("甸南", "鹤庆金墩乡"),
    "heqing-dianbei": ("甸北", "鹤庆辛屯/草海"),
    "dali-xizhou": ("喜洲", "大理市喜洲镇"),
    "eryuan-fengyu": ("凤羽", "洱源凤羽镇"),
    "eryuan-dengchuan": ("邓川右所", "洱源右所/邓川"),
    "jianchuan-wajin": ("挖金", "剑川（待核）"),
    "binchuan-hecun": ("萡村（萂村）", "宾川大营镇"),
    "jianchuan-shaxi": ("沙溪", "剑川沙溪镇"),
    "yunlong-guanping": ("云龙", "云龙关坪乡"),
}
AXES = []
for r in AX:
    if r["axis_id"] not in [a[0] for a in AXES]:
        AXES.append((r["axis_id"], r["part_zh"] + "·" + r["axis_zh"]))

CELL = {}
for r in AX:
    if r["threshold_met"] == "yes":
        st = "ok"
    elif int(r["post_images"]) >= 3 and r["post_has_opposite_class"] == "yes":
        st = "conf"
    elif int(r["post_images"]) == 0 and r["note"].startswith("（上轮该支系无 scope"):
        st = "none"
    else:
        st = "gap"
    CELL[(r["branch_id"], r["axis_id"])] = (st, r)


def matrix():
    head = "".join(
        f'<th class="ax"><span>{html.escape(a)}</span><em>{html.escape(n)}</em></th>'
        for a, n in AXES)
    rows = []
    for bid, (name, sub) in BRANCH_LABEL.items():
        cells = []
        for a, n in AXES:
            st, r = CELL[(bid, a)]
            tip = f"{name} · {a} {n}｜可判图 {r['post_images']}｜源 {r['post_sources_proxy']}｜{r['threshold_met']}"
            cells.append(f'<td class="c {st}" title="{html.escape(tip)}"></td>')
        rows.append(f'<tr><th class="bh"><b>{html.escape(name)}</b><i>{html.escape(sub)}</i></th>{"".join(cells)}</tr>')
    # 移动端：转置（轴为行、支系为列），10 列才放得下
    SHORT = {"dali-zhoucheng":"周城","heqing-diannan":"甸南","heqing-dianbei":"甸北","dali-xizhou":"喜洲",
             "eryuan-fengyu":"凤羽","eryuan-dengchuan":"右所","jianchuan-wajin":"挖金",
             "binchuan-hecun":"萂村","jianchuan-shaxi":"沙溪","yunlong-guanping":"云龙"}
    bhead = "".join(f'<th class="ax2">{html.escape(SHORT[b])}</th>' for b in BRANCH_LABEL)
    mrows = []
    for a, n in AXES:
        cells = "".join(f'<td class="c {CELL[(b, a)][0]}"></td>' for b in BRANCH_LABEL)
        mrows.append(f'<tr><th class="bh2"><b>{html.escape(a)}</b><i>{html.escape(n.split("·")[-1])}</i></th>{cells}</tr>')
    return (f'<div class="mx-wrap desk"><table class="mx"><thead><tr><th class="bh">支系＼轴</th>{head}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>'
            f'<div class="mx-wrap mob"><table class="mx2"><thead><tr><th class="bh2">轴＼支系</th>{bhead}</tr></thead>'
            f'<tbody>{"".join(mrows)}</tbody></table></div>')


def kpis():
    n_ok = sum(1 for r in AX if r["threshold_met"] == "yes")
    n_gap = sum(1 for r in AX if r["threshold_met"] != "yes" and int(r["post_images"]) < 3)
    n_conf = sum(1 for r in AX if r["threshold_met"] != "yes" and int(r["post_images"]) >= 3)
    return f"""
  <div class="kpis">
    <div class="kpi"><span class="n">0</span><span class="l">本轮净新合格帧</span><span class="s">A 0 / B 0 / C 0</span></div>
    <div class="kpi"><span class="n">0</span><span class="l">支系×轴 新增达标</span><span class="s">唯一价值指标</span></div>
    <div class="kpi"><span class="n">30</span><span class="l">判读后拒收帧</span><span class="s">全部留证</span></div>
    <div class="kpi"><span class="n">{n_ok}<em>/200</em></span><span class="l">上轮已达标（构图不敏感轴）</span><span class="s">VA-06/07/08/09/10/14</span></div>
    <div class="kpi warn"><span class="n">{n_conf}</span><span class="l">卡在"有相反档"</span><span class="s">图≥3 且 源≥2</span></div>
  </div>"""


def spec_table():
    rows = [
        ("A", "正面全身含脚", "头顶饰物最高点→鞋底接地线全入框，双脚完整", "±20°", "20 轴（2 条 ◐）",
         "围腰全形、裤脚、鞋、鞋底厚度、脚口—鞋帮交界"),
        ("B", "正面含下摆到膝", "头顶→膝下 5–10 cm，围腰下摆整条边线＋两侧转角", "±20°", "13 轴（10 条 ●）",
         "围腰外廓/覆盖终点/下摆缘形、门襟、领型、袖型、覆额"),
        ("C", "侧身全身含脚", "头顶→鞋底，须见鞋侧轮廓与裤脚—鞋帮交界", "60°–90°", "12 轴（9 条 ●）",
         "鞋底与跟、脚口、裤长、侧身外缘走向"),
    ]
    body = "".join(
        f"<tr><td class='tag'>{c}</td><td><b>{html.escape(n)}</b></td><td>{html.escape(b)}</td>"
        f"<td>{html.escape(ang)}</td><td>{html.escape(ax)}</td><td class='mono'>{html.escape(p)}</td></tr>"
        for c, n, b, ang, ax, p in rows)
    return f"""<table class="t spec"><thead><tr>
      <th>类</th><th>名称</th><th>取景边界（必须同时入框）</th><th>角度容差</th><th>可判轴数</th><th>主要判什么</th>
    </tr></thead><tbody>{body}</tbody></table>"""


def ok_table():
    rows = [r for r in AX if r["threshold_met"] == "yes"]
    body = "".join(
        f"<tr><td>{html.escape(BRANCH_LABEL[r['branch_id']][0])}</td><td class='mono'>{r['axis_id']}</td>"
        f"<td>{html.escape(r['part_zh'] + '·' + r['axis_zh'])}</td><td>{r['post_images']}</td>"
        f"<td>{r['post_sources_proxy']}</td></tr>" for r in rows)
    return f"""<table class="t"><thead><tr><th>支系</th><th>轴</th><th>部件·轴</th><th>可判图</th><th>来源页</th></tr></thead><tbody>{body}</tbody></table>"""


def rej_table():
    body = ""
    for r in REJ:
        body += (
            f"<tr><td class='mono'>{html.escape(r['frame_id'])}</td>"
            f"<td>{html.escape(BRANCH_LABEL.get(r['branch_id'], ('—',''))[0] if r['branch_id'] in BRANCH_LABEL else '通稿·不落村')}</td>"
            f"<td class='mono'>{html.escape(r['pixels'])}</td>"
            f"<td><span class='code'>{html.escape(r['reject_code'])}</span> <i>{r['reject_class_E']}</i></td>"
            f"<td>{html.escape(r['reject_reason_zh'])}</td>"
            f"<td class='cap'>{html.escape(r['caption_verbatim'])}</td>"
            f"<td class='mono url'>{html.escape(r['image_url'][:78])}</td></tr>")
    return f"""<div class="tbl-wrap"><table class="t rej"><thead><tr>
      <th>帧号</th><th>支系</th><th>像素</th><th>拒因</th><th>为什么不合格</th><th>题注原文</th><th>图 URL</th>
    </tr></thead><tbody>{body}</tbody></table></div>{rej_cards()}"""


def rej_cards():
    out = ""
    for r in REJ:
        br = BRANCH_LABEL[r["branch_id"]][0] if r["branch_id"] in BRANCH_LABEL else "通稿·不落村"
        out += (
            "<div class='rcard'>"
            f"<div class='rc-h'><span class='mono'>{html.escape(r['frame_id'])}</span>"
            f"<span class='code'>{html.escape(r['reject_code'])}</span><i>{r['reject_class_E']}</i></div>"
            f"<div class='rc-m'>{html.escape(br)} · {html.escape(r['pixels'])}</div>"
            f"<p>{html.escape(r['reject_reason_zh'])}</p>"
            f"<p class='rc-cap'>题注：{html.escape(r['caption_verbatim'])}</p></div>")
    return f"<div class='rejcards'>{out}</div>"


def why():
    items = [
        ("周城", "E2", "模板图文页把周城定死在 600×337；学习强国稿是视频页无静帧；州通稿那张单人全身是男装、另一张裁到膝。最近差在 1000×667 四人并列。"),
        ("甸南", "E3", "单人稿裁到上大腿且托盘压住围腰；三人并列 800×800、五绣娘坐姿 1415×944 都过像素，但单人区域 265 px、坐姿堆叠。"),
        ("甸北", "E3", "两处同稿都是十二人合影，原图 1080×720，单人 60–90 px，外排鞋被游客挡。"),
        ("喜洲", "E3", "六人并排 1080×706、院落人群场景；Commons 无喜洲单人全身。"),
        ("凤羽", "E2", "县发布群舞 648×432；云南网稿 15 张原图全 404；搜狐四人合影短边 508。"),
        ("邓川右所", "E2", "无独立成人全身稿：省博人台 800×600、信息港 334×500；转载页整页 URLError。"),
        ("挖金", "E1", "县站内与全网检索均无与服饰并置的公开页，村名归属本身待核。"),
        ("萡村（萂村）", "E3", "素材最好却全被形态挡死：三格合成图 567×456（分格后 150 px）、接天子扮相属舞台、刺绣场景为坐姿半身。"),
        ("沙溪", "E2", "开放许可高像素那张是胸像；山花服为平铺且直链失效；县政府稿 608×608 半身。"),
        ("云龙", "E2", "关坪三人并立 700×393、云南网 10 张 1080×607；诺邓奶奶为坐姿近景且村不符（E4 亚因）。"),
    ]
    body = "".join(
        f"<div class='wy'><div class='wy-h'><b>{html.escape(n)}</b><span class='ec'>{c}</span></div>"
        f"<p>{html.escape(t)}</p></div>" for n, c, t in items)
    return f"<div class='wy-grid'>{body}</div>"


def main():
    n_j = len(REJ)
    page = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>R20 全身构图定向检索 · 报告</title>
<style>
:root{{--ink:#14130f;--sub:#5d5952;--line:#dcd8cf;--paper:#f7f5f0;--ok:#2f6b57;--conf:#a76b2a;--gap:#cfcbc1;--none:#e9e6df;}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.68 "Songti SC","Noto Serif CJK SC",Georgia,serif;-webkit-font-smoothing:antialiased}}
.wrap{{max-width:1180px;margin:0 auto;padding:56px 40px 80px}}
h1{{font-size:34px;line-height:1.25;margin:0 0 10px;letter-spacing:.01em}}
.kicker{{font:13px/1.4 ui-sans-serif,system-ui,"PingFang SC";letter-spacing:.18em;text-transform:uppercase;color:var(--sub)}}
.lede{{font-size:20px;margin:18px 0 6px;max-width:820px}}
.lede b{{border-bottom:2px solid var(--ink)}}
h2{{font-size:19px;margin:52px 0 6px;padding-top:14px;border-top:1px solid var(--line)}}
h2 em{{font:12px/1 ui-sans-serif,system-ui;color:var(--sub);font-style:normal;letter-spacing:.12em;margin-left:8px}}
p.note{{color:var(--sub);font-size:14px;max-width:860px;margin:6px 0 16px;overflow-wrap:anywhere}}
.kpis{{display:grid;grid-template-columns:repeat(5,1fr);gap:1px;background:var(--line);border:1px solid var(--line);margin-top:30px}}
.kpi{{background:#fff;padding:16px 14px 14px;display:flex;flex-direction:column;gap:4px}}
.kpi .n{{font:600 26px/1.1 ui-sans-serif,system-ui;letter-spacing:-.02em}}
.kpi .n em{{font-style:normal;font-size:14px;color:var(--sub)}}
.kpi .l{{font-size:13px;color:var(--ink)}}
.kpi .s{{font:11px/1.3 ui-monospace,SFMono-Regular,Menlo;color:var(--sub)}}
.kpi.warn .n{{color:var(--conf)}}
.t{{width:100%;border-collapse:collapse;background:#fff;font-size:13.5px}}
.t th,.t td{{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top;overflow-wrap:anywhere}}
.t th{{background:#efece4;font:600 12.5px/1.4 ui-sans-serif,system-ui;letter-spacing:.03em}}
.t .mono{{font-family:ui-monospace,Menlo;font-size:12px;color:#3b3833}}
.t .tag{{font:600 14px/1 ui-sans-serif;color:var(--ok)}}
.t .cap{{color:var(--sub);font-size:12.5px}}
.t .url{{max-width:280px;overflow-wrap:anywhere;word-break:break-all}}
.tbl-wrap{{overflow-x:auto;border:0;max-width:100%}}
.rej{{table-layout:auto}}
.rejcards{{display:none}}
.rcard{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 12px;margin:8px 0}}
.rc-h{{display:flex;gap:8px;align-items:center;font-size:12px;color:var(--sub);flex-wrap:wrap}}
.rc-h .code{{background:#23262b;color:#fff;border-radius:3px;padding:1px 5px;font-size:10px}}
.rc-m{{font-size:11px;color:var(--sub);margin:4px 0 6px}}
.rcard p{{margin:0 0 4px;font-size:12.5px;line-height:1.55}}
.rc-cap{{color:var(--sub)}}
.code{{font:11px/1 ui-monospace;background:#14130f;color:#f7f5f0;padding:3px 5px;border-radius:2px;letter-spacing:.02em}}
.mx-wrap{{overflow-x:auto;margin-top:10px;max-width:100%}}
.mx{{border-collapse:separate;border-spacing:3px;min-width:780px}}
.mx th.bh{{text-align:left;font:600 12px/1.35 ui-sans-serif;min-width:118px;vertical-align:bottom}}
.mx th.bh b{{display:block;font-size:13px}}
.mx th.bh i{{font:10.5px/1.3 ui-sans-serif;color:var(--sub);font-style:normal}}
.mx th.ax{{font:500 10px/1.15 ui-monospace;color:var(--sub);width:32px;vertical-align:bottom;text-align:center}}
.mx th.ax em{{display:block;font:9px/1.25 ui-sans-serif;color:#8d887f;font-style:normal;margin-top:2px;max-width:44px}}
.mx td.c{{width:32px;height:26px;border-radius:2px}}
.mob{{display:none}}
.mx2{{border-collapse:separate;border-spacing:3px}}
.mx2 th.bh2{{text-align:left;font:600 11px/1.3 ui-sans-serif;min-width:88px}}
.mx2 th.bh2 b{{display:block;font-size:11px}}
.mx2 th.bh2 i{{font:9.5px/1.25 ui-sans-serif;color:#8d887f;font-style:normal;display:block}}
.mx2 th.ax2{{font:600 9.5px/1.1 ui-sans-serif;color:var(--sub);text-align:center;vertical-align:bottom}}
.mx2 th.ax2{{font-size:9px;white-space:nowrap}}
.mx2 td.c{{width:20px;height:18px;border-radius:2px}}
.c.ok{{background:var(--ok)}} .c.conf{{background:var(--conf)}} .c.gap{{background:var(--gap)}} .c.none{{background:var(--none)}}
.legend{{display:flex;gap:18px;flex:wrap;font:11.5px/1 ui-sans-serif;color:var(--sub);margin:12px 0 0}}
.legend span{{display:flex;align-items:center;gap:6px}}
.legend i{{width:14px;height:14px;display:inline-block;border-radius:2px}}
.wy-grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:1px;background:var(--line);border:1px solid var(--line);margin-top:8px}}
.wy{{background:#fff;padding:14px 16px}}
.wy-h{{display:flex;align-items:baseline;gap:10px;margin-bottom:4px}}
.wy-h b{{font-size:15px}}
.ec{{font:11px/1 ui-monospace;background:#14130f;color:#f7f5f0;padding:3px 5px}}
.wy p{{margin:0;font-size:13px;color:#3b3833}}
.foot{{margin-top:56px;padding-top:14px;border-top:1px solid var(--line);font-size:12.5px;color:var(--sub)}}
@media (max-width:900px){{
  .wrap{{padding:32px 18px 56px}}
  h1{{font-size:25px}}
  .lede{{font-size:17px}}
  .kpis{{grid-template-columns:repeat(2,1fr)}}
  .wy-grid{{grid-template-columns:1fr}}
  .desk{{display:none}} .mob{{display:block}}
  .rej .url{{display:none}}
  .t td,.t th{{word-break:break-all}}
  .tbl-wrap{{display:none}}
  .rejcards{{display:block}}
  .t{{font-size:12.5px}}
  .t th,.t td{{padding:6px 7px}}
}}
</style></head><body><div class="wrap">
<p class="kicker">atlas-shots-fullbody-r20 · 影像形制轴路证明</p>
<h1>能定的轴都不挑构图，挑构图的轴一张都没来</h1>
<p class="lede">十条优先支系翻了一遍公开池：<b>净新合格全身帧 0 幅</b>，<b>支系×轴增益 0 条</b>。
找到的不是"缺图"，而是 30 张"差一点的图"——全身含脚的多是合影，单人的多裁到膝，构图达标的又只有 800×600。</p>
{kpis()}
<h2>支系×轴 覆盖矩阵<em>200 格 = 10 支系 × 20 轴</em></h2>
<p class="note">绿的 8 格是上轮就已达标的轴，全部落在<b>对构图不敏感</b>的一侧；橙的 15 格是"图≥3 且 源≥2、但档值互斥"，靠多拍同类解决不了；其余 177 格全部卡在"可判图不足 3 张"——它们才是需要 A/B/C 三类构图去打的格。</p>
{matrix()}
<div class="legend"><span><i style="background:var(--ok)"></i>已达标 8</span><span><i style="background:var(--conf)"></i>有相反档 15</span><span><i style="background:var(--gap)"></i>可判图不足 3 · 177</span><span><i style="background:var(--none)"></i>上轮无格</span></div>
<h2>三类构图规格<em>给下一轮拍摄用的任务单</em></h2>
<p class="note">短边 ≥800 才入册；面部遮挡可，部件遮挡（围腰上口/下摆转角/袖口/裤脚/鞋）一律出局；拼图、人台、橱窗、舞台扮相四类不收。完整版见 <span class="mono">fullbody-spec.md</span>。</p>
{spec_table()}
<h2>上轮已达标的 8 格<em>都在这几条轴上</em></h2>
<p class="note">这 8 格的判读全部只依赖领口、袖、门襟、覆额、衣长与下摆线——半身与合影就能判。反过来就是本轮的结论：其余 192 格需要的是"看得见的构图"，不是更多的图。</p>
{ok_table()}
<h2>判读后拒收的 {n_j} 帧<em>每一帧都有为什么</em></h2>
<p class="note">拒因只用一组固定码（HALF/CROP/LOWRES/GROUP/MANNEQUIN/STAGE/COMPOSITE/NOVILLAGE/NOSOURCE），归口 topgaps 的 E1–E4，不另造分类。像素一律读原图文件头，原图不落盘、不入库。</p>
{rej_table()}
<h2>十条支系为什么是 0<em>why-none.md 摘要</em></h2>
{why()}
<p class="foot">口径：净新只计 A/B/C 合格构图帧；strict 与 publishable 全库为 0，只用 evidence_grade；未改动上游 axis-tally / sampled-images 任何一行。纪律：不推送、不联系机构、不登录、不绕墙；本轮记录到 404（云南网凤羽图床全失）、URLError（shturl.cc 整页不可达）、429（Commons API 限流后停手）。
数据源：<span class="mono">src/frames.py → build_tables.py</span>，本页由 <span class="mono">build_report.py</span> 生成。</p>
</div></body></html>"""
    os.makedirs(os.path.join(HERE, "report"), exist_ok=True)
    with open(os.path.join(HERE, "report", "index.html"), "w") as fh:
        fh.write(page)
    print("report/index.html", len(page), "bytes")


if __name__ == "__main__":
    main()
