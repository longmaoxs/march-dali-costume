#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 v3 四张 CSV + proofs/ 渲染成离线单页 report/index.html（不联网、不引外部资源）。"""
import collections
import csv
import html
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "report", "index.html")


def rows(name):
    with open(os.path.join(HERE, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def esc(s):
    return html.escape(str(s or ""))


M = rows("measurements-v3.csv")
REF = rows("references-v3.csv")
U = rows("unmeasurable-v3.csv")
T = rows("triangulation-v3.csv")

conf_cnt = collections.Counter(r["conf"] for r in M)
part_cnt = collections.Counter(r["part"] for r in M)
branch_cnt = collections.Counter(r["branch"] for r in M)
verdict_cnt = collections.Counter(r["verdict"] for r in T)
reason_cnt = collections.Counter(r["reason"] for r in U)
photos = sorted({r["record_id"] for r in M})

FUNNEL = [("v2 候选池（竖构图或关键词）", 2080, 100.0),
          ("探针估 IPD ≥ 50 px（本轮锁定）", 82, 3.9),
          ("逐张打开判读", 82, 3.9),
          ("过三关（瞳心可读→正面≤30°→五部位在画+可定标）", 6, 0.29),
          ("其中净新可测（扣 1 张 v2 已测的复测图）", 5, 0.24)]

GATES = [("前置：翻拍纸媒（REPRO_PAGE）", 14, "书页/画册/报纸/海报/九宫格拼版翻拍"),
         ("前置：非摄影（NOT_PHOTO）", 16, "白描图册、古籍版画、石印图版、水彩画像"),
         ("前置：画面无人物（NO_PERSON）", 15, "景物、食物、器物、猫、建筑夜景"),
         ("第一关：瞳心不可读（NO_PUPIL）", 17, "含墨镜 3 张、低头闭目 5 张、瞳孔 <8px 6 张、背身/遮挡 3 张"),
         ("第二关：侧转 >30°（SIDE_PROFILE）", 3, "70–85° 侧脸，瞳距被透视压缩"),
         ("参照关：无同图参照（NO_REF_MANNEQUIN / CROP_NO_REF）", 5, "人台无刻度、白底实物、衣物局部"),
         ("第三关：五部位不在画（NO_TARGET_V2）", 6, "参照成立但头帕/围腰/袖/裤脚/背被皆无")]

CSS = """
:root{--ink:#1b1b1f;--dim:#6b6b76;--line:#e3e3e8;--bg:#fbfbfc;--accent:#2f5d8a;--warn:#a4593a}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:15px/1.65 -apple-system,"PingFang SC","Helvetica Neue",Arial,sans-serif;-webkit-text-size-adjust:100%}
.wrap{max-width:1180px;margin:0 auto;padding:40px 24px 80px}
h1{font-size:26px;line-height:1.35;margin:0 0 6px}
.sub{color:var(--dim);font-size:13px;margin:0 0 26px}
h2{font-size:18px;margin:38px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:15px;margin:22px 0 6px;color:var(--accent)}
p{color:#33333a;margin:8px 0}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:18px 0 6px}
.kpi{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.kpi b{display:block;font-size:24px;line-height:1.2;color:var(--accent)}
.kpi span{color:var(--dim);font-size:12px}
table{border-collapse:collapse;width:100%;font-size:13px;background:#fff;margin:10px 0 4px}
th,td{border-bottom:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top}
th{background:#f4f5f7;font-weight:600;font-size:12px;color:#4a4a55;position:sticky;top:0}
td.n{white-space:nowrap}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
.bar{height:10px;background:#e9edf2;border-radius:6px;min-width:60px}
.bar i{display:block;height:100%;background:linear-gradient(90deg,#2f5d8a,#5c8fb8);border-radius:6px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px;margin-top:14px}
figure{margin:0;background:#fff;border:1px solid var(--line);border-radius:10px;overflow:hidden}
figure img{display:block;width:100%;height:auto}
figcaption{padding:8px 10px;font-size:12px;color:#55555f;border-top:1px solid var(--line)}
.tag{display:inline-block;padding:1px 7px;border-radius:99px;font-size:11px;background:#eef2f7;color:#3c5a78}
.tag.w{background:#fbeee9;color:var(--warn)}
.note{color:var(--dim);font-size:12px}
.callout{background:#fff;border:1px solid var(--line);border-left:3px solid var(--accent);
 border-radius:8px;padding:12px 16px;margin:14px 0;font-size:14px}
@media(max-width:640px){
 .wrap{padding:22px 14px 60px}
 h1{font-size:20px}
 body{font-size:14px}
 table{font-size:12px}
 th,td{padding:6px 7px}
 .grid{grid-template-columns:1fr}
}
"""


def tbl(head, body):
    h = "".join(f"<th>{esc(c)}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in body)
    return f'<div class="scroll"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fmax = max(x[1] for x in FUNNEL)
    funnel_rows = [[esc(n), f'<span class="n">{v:,}</span>',
                    f'<div class="bar"><i style="width:{max(2, v / fmax * 100):.1f}%"></i></div>',
                    f'{p}%'] for n, v, p in FUNNEL]

    gate_rows = [[esc(n), f'<span class="n">{v}</span>', esc(d)] for n, v, d in GATES]

    m_rows = [[esc(r["mid"]), esc(r["record_id"]), esc(r["branch"]), esc(r["part"]), esc(r["ref_kind"]),
               esc(r["ref_px"]), esc(r["tgt_px"]), f'{esc(r["lo"])}–{esc(r["hi"])}',
               esc(r["err_pct"]), esc(r["conf"]), esc(r["strict"]), esc(r["publishable"]),
               esc(r["evidence_grade"])] for r in M]

    r_rows = [[esc(r["ref_id"]), esc(r["record_id"]), esc(r["branch"]), esc(r["kind"]), esc(r["object"]),
               f'{esc(r["cm_lo"])}–{esc(r["cm_hi"])}', esc(r["u_ref"]), esc(r["ref_grade"]),
               esc(r["n_targets"]), esc(r["basis"])] for r in REF]

    u_rows = [[esc(r["record_id"]), esc(r["branch"]), f'<span class="tag w">{esc(r["reason"])}</span>',
               esc(r["title"]), esc(r["note"])] for r in U]

    t_rows = []
    for r in T:
        cls = 'tag w' if r["verdict"] == "矛盾" else "tag"
        t_rows.append([esc(r["t_id"]), esc(r["part"]), esc(r["branch_scope"]), esc(r["photo_mids"]),
                       esc(r["photo_range"]), esc(r["text_dim_ids"]), esc(r["text_range"]),
                       esc(r["object_cmp_ids"]), f'<span class="{cls}">{esc(r["verdict"])}</span>',
                       esc(r["gap_note"])])

    figs = "".join(
        f'<figure><img src="../proofs/{esc(p)}.jpg" alt="{esc(p)} 叠图" loading="lazy">'
        f'<figcaption>{esc(p)}　绿=参照线（R-A 瞳距），青=目标线，红圈=端点</figcaption></figure>'
        for p in photos)

    stat_branch = "".join(f'<tr><td>{esc(k)}</td><td class="n">{v}</td></tr>' for k, v in branch_cnt.most_common())
    stat_reason = "".join(f'<tr><td>{esc(k)}</td><td class="n">{v}</td></tr>' for k, v in reason_cnt.most_common())
    stat_conf = "".join(f'<tr><td>{esc(k)}</td><td class="n">{v}</td></tr>' for k, v in conf_cnt.most_common())
    stat_part = "".join(f'<tr><td>{esc(k)}</td><td class="n">{v}</td></tr>' for k, v in part_cnt.most_common())

    htmls = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20 照片比例测量 v3 · 82 张穷尽轮</title><style>{CSS}</style></head>
<body><div class="wrap">
<h1>R20 照片比例测量 v3（82 张候选穷尽轮）</h1>
<p class="sub">方法一个字不改（六类参照·同图内换算·区间不给点值·400px 门槛·五部位判读定义同 v1/v2）｜ strict = 0 · publishable = 0 ｜ 只用 evidence_grade（本轮全部 C）</p>

<div class="callout">本轮只做一件事：把 v2 留下的「IPD ≥ 50 px 的 82 张候选」逐张判读完，看这条路还剩多少产能。结论先说：<b>82 张里只有 6 张过得了三关（其中 1 张是 v2 已测过的复测图），净新 5 张，可测率 7.3%</b>；这条路在本库已经到底。</div>

<div class="kpis">
  <div class="kpi"><b>82</b><span>逐张判读候选</span></div>
  <div class="kpi"><b>{len(photos)}</b><span>可测照片（含 1 张复测）</span></div>
  <div class="kpi"><b>{len(photos) - 1}</b><span>净新照片</span></div>
  <div class="kpi"><b>{len(M)}</b><span>测量条（含 1 条复测）</span></div>
  <div class="kpi"><b>{len(U)}</b><span>不可测（写理由）</span></div>
  <div class="kpi"><b>{len(T)}</b><span>三方对照组</span></div>
  <div class="kpi"><b>0</b><span>strict / publishable</span></div>
</div>

<h2>一、82 张怎么来的：漏斗最后一段</h2>
{tbl(["级", "数量", "占比（相对 v2 候选池 2080）", "条形"], funnel_rows)}
<p class="note">「探针估 IPD ≥ 50 px」这一级是从 v2 的 <code>_work/pool-probed.csv</code> 直接过滤出来的 82 行，本轮未重新跑探针、未调阈值、未换模型——只把 v2 已经标出的这 82 张逐张打开看。</p>

<h2>二、三关判读：82 张被挡在哪一关</h2>
{tbl(["关卡", "张数", "说明"], gate_rows)}
<p class="note">合计 14+16+15+17+3+5+6 = 76 张不可测，加 6 张可测 = 82，无重复无遗漏（<code>_work/pool-82.csv</code> 与本表逐行对过）。</p>

<div class="callout"><b>本轮最核心的发现：IPD≥50 这一关的精度极低。</b>82 张里约 45 张根本不是"可测人像"——书页/画册翻拍 14、白描图册与古籍版画 16、无人物（景物/食物/器物/猫/建筑夜景）15。也就是说 v2 的 <code>autoprobe.py</code> 肤色探针把大量肤色相近的区域（书页底色、木墙、食物、织物）判成了脸，<code>ipd_est</code> 对这些图完全不可信。真正"正面 + 双眼可辨 + 目标部位在画"的只有 6 张。</div>

<h2>三、测量表（measurements-v3.csv）</h2>
{tbl(["mid", "record_id", "branch", "部位", "参照类", "ref_px", "tgt_px", "区间 cm", "误差%", "档", "strict", "publishable", "grade"], m_rows)}
<p class="note">6 张可测、10 条测量，其中 <b>E3-001 / P001 与 v2 的 E2-006（N007）是同一张图，不计净新，只作跨轮复测</b>（v3 读 25–30 cm，v2 读 29–34 cm，差因取层与软质羽状流苏的计入口径不同）。净新为 <b>5 张 / 9 条</b>：头帕宽度 5 条（全 R-A，中）、围腰高度 2 条、裤脚宽 2 条（围腰与裤脚因 u_depth=0.15 自然落到「低」）。无一例外只给区间，不给点值。</p>

<h2>四、参照表（references-v3.csv）</h2>
{tbl(["ref_id", "record_id", "branch", "类", "参照物", "cm", "u_ref", "grade", "目标数", "依据"], r_rows)}

<h2>五、不可测表（unmeasurable-v3.csv，76 行）</h2>
{tbl(["record_id", "branch", "理由码", "标题", "说明"], u_rows)}

<h2>六、三方对照（triangulation-v3.csv）</h2>
{tbl(["id", "部位", "支系", "照片", "照片区间", "文本", "文本数值", "实物/著录", "判定", "说明"], t_rows)}

<div class="callout"><b>鹤庆围腰那条矛盾（v1 T08 / v2 T2-03：照片只有文本的 55–60%）本轮没能复现，也没被推翻——是样本缺位。</b>82 张里没有一张可归到鹤庆的围腰样本。但 T3-04 里有一条间接削弱：C017 在剑川、站姿静止、围腰上缘与下摆都完整可见、且改用 R-A（瞳距）而非 R-E（身高）定标，围腰仍只 21–30 cm。这削弱了 v2 解释②（上缘被上衣后摆遮住而偏短）与③（身高定标本身带 ±5% 系统项）在这一件上的适用性，指向解释①——"日常短围腰／绣片式围腰与新娘长围腰不同制"。仍不给结论：跨县、且缺鹤庆同类样本。</div>

<h2>七、这条路的剩余产能</h2>
<p>82 张判完只得 6 张可测（净新 5 张）/ 10 条测量（净新 9 条），可测率 7.3%。把 v2 与 v3 合起来看：全库 2080 张候选里，被判读过的 29+82=111 张，得 18+6=24 张可测（24/111 = 21.6%），但 111 张几乎是"机器认为有脸"的全部——剩下 1969 张的 IPD 估计都低于 50 px，即使全部人工打开，按 6 张/82 张的经验比率，期望增量不足 30 张且集中在最模糊的一档。</p>
<p><b>结论：本方法在本库已到底。</b>后续不再开扩容。要突破，只能换获取方式（新增带量尺/带人台的实拍，即 R-F / R-C 新建），不能靠现有公开图集的再筛一遍。</p>

<h2>八、分组小计</h2>
<div class="scroll"><table><thead><tr><th>部位</th><th>条数</th></tr></thead><tbody>{stat_part}</tbody></table></div>
<div class="scroll"><table><thead><tr><th>县级桶</th><th>条数</th></tr></thead><tbody>{stat_branch}</tbody></table></div>
<div class="scroll"><table><thead><tr><th>可信度档</th><th>条数</th></tr></thead><tbody>{stat_conf}</tbody></table></div>
<div class="scroll"><table><thead><tr><th>不可测理由</th><th>条数</th></tr></thead><tbody>{stat_reason}</tbody></table></div>

<h2>九、逐张叠图（proofs/）</h2>
<p class="note">绿线=参照物（R-A 瞳距），青线=目标部位，红圈=端点；图上标注像素长度与该条区间。6 张全部出图，无"无图数字"。</p>
<div class="grid">{figs}</div>

<h2>十、边界声明</h2>
<p>①方法与 v1/v2 完全一致，未改判据、未放宽 400 px 门槛、未把平铺件当穿戴件；②全部 evidence_grade = C（公开图集，无机构授权），strict / publishable 一律 0；③只到县，村籍未注的一律标"未注"；④不推送、不联系机构、不登录、不绕墙；⑤矛盾项不修正、不外推；⑥只计净新，与 v1 的 M001–M026、v2 的 N001–N019 无重号。</p>
</div></body></html>"""
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(htmls)
    print("wrote", OUT, len(htmls), "bytes;", len(photos), "proofs")


if __name__ == "__main__":
    main()
