#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 v2 四张 CSV + proofs/ 渲染成离线单页 report/index.html（不联网、不引外部资源）。"""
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


M = rows("measurements-v2.csv")
REF = rows("references-v2.csv")
U = rows("unmeasurable-v2.csv")
T = rows("triangulation-v2.csv")

conf_cnt = collections.Counter(r["conf"] for r in M)
part_cnt = collections.Counter(r["part"] for r in M)
ref_kind = collections.Counter(r["ref_kind"] for r in M)
branch_cnt = collections.Counter(r["branch"] for r in M)
verdict_cnt = collections.Counter(r["verdict"] for r in T)
reason_cnt = collections.Counter(r["reason"] for r in U)
photos = sorted({r["record_id"] for r in M})

FUNNEL = [("全库行（baseline-index）", 18712, 100.0),
          ("本地存在", 18662, 99.7),
          ("sha256 去重后唯一图", 11345, 60.6),
          ("非 v1 池 / 非派生 / ≥400px", 4383, 23.4),
          ("候选池（竖构图或关键词）", 2080, 11.1),
          ("人工判读", 29, 0.15),
          ("可测（入表）", 18, 0.10)]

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
        f'<figcaption>{esc(p)}　绿=参照线（R-A 瞳距／R-E 身高），青=目标线</figcaption></figure>'
        for p in photos)

    stat_branch = "".join(f'<tr><td>{esc(k)}</td><td class="n">{v}</td></tr>' for k, v in branch_cnt.most_common())
    stat_reason = "".join(f'<tr><td>{esc(k)}</td><td class="n">{v}</td></tr>' for k, v in reason_cnt.most_common())
    stat_conf = "".join(f'<tr><td>{esc(k)}</td><td class="n">{v}</td></tr>' for k, v in conf_cnt.most_common())

    htmls = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20 照片比例测量 v2 · 扩容轮</title><style>{CSS}</style></head>
<body><div class="wrap">
<h1>R20 照片比例测量 v2（扩容轮）</h1>
<p class="sub">方法未改，只扩样本 ｜ 只给区间不给点值 ｜ strict = 0 · publishable = 0 ｜ 只用 evidence_grade（本轮全部 C）</p>

<div class="kpis">
  <div class="kpi"><b>{len(M)}</b><span>测量条</span></div>
  <div class="kpi"><b>{len(photos)}</b><span>可测照片</span></div>
  <div class="kpi"><b>{len(U)}</b><span>不可测（写理由）</span></div>
  <div class="kpi"><b>{len(branch_cnt)}</b><span>本轮覆盖县级桶</span></div>
  <div class="kpi"><b>{len(T)}</b><span>三方对照组</span></div>
  <div class="kpi"><b>0</b><span>strict / publishable</span></div>
</div>

<h2>一、样本漏斗（从 18712 个文件到 18 张可测）</h2>
{tbl(["级", "数量", "占比（相对全库）", "条形"], funnel_rows)}
<p class="note">最后一级掉到 0.10%：不是筛得太严，而是"正面睁眼 + 目标部位完整 + 最短边≥400px + 可署名到县"四件事同时成立的照片本身只有 18 张。</p>

<h2>二、测量表（measurements-v2.csv）</h2>
{tbl(["mid", "record_id", "branch", "部位", "参照类", "ref_px", "tgt_px", "区间 cm", "误差%", "档", "strict", "publishable", "grade"], m_rows)}

<h2>三、参照表（references-v2.csv）</h2>
{tbl(["ref_id", "record_id", "branch", "类", "参照物", "cm", "u_ref", "grade", "目标数", "依据"], r_rows)}

<h2>四、不可测表（unmeasurable-v2.csv）</h2>
{tbl(["record_id", "branch", "理由码", "标题", "说明"], u_rows)}

<h2>五、三方对照（triangulation-v2.csv）</h2>
{tbl(["id", "部位", "支系", "照片", "照片区间", "文本", "文本数值", "实物/著录", "判定", "说明"], t_rows)}

<h2>六、分组小计</h2>
<div class="scroll"><table><thead><tr><th>县级桶</th><th>条数</th></tr></thead><tbody>{stat_branch}</tbody></table></div>
<div class="scroll"><table><thead><tr><th>可信度档</th><th>条数</th></tr></thead><tbody>{stat_conf}</tbody></table></div>
<div class="scroll"><table><thead><tr><th>不可测理由</th><th>条数</th></tr></thead><tbody>{stat_reason}</tbody></table></div>

<h2>七、逐张叠图（proofs/）</h2>
<p class="note">绿线=参照物（R-A 瞳距或 R-E 全身高），青线=目标部位，红点=端点；图上标注像素长度与该条区间。</p>
<div class="grid">{figs}</div>

<h2>八、边界声明</h2>
<p>①只做扩容，方法、判据、误差模型、取整规则、五条硬规矩与 v1 完全一致；②本轮全部测量 evidence_grade = C（来源为公开图集，无机构授权），strict / publishable 一律 0；③只到县，村籍未注的一律标"仅到县"；④不推送、不联系机构、不登录、不绕墙；⑤矛盾项不修正、不外推，原样并列。</p>
</div></body></html>"""
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(htmls)
    print("wrote", OUT, len(htmls), "bytes;", len(photos), "proofs")


if __name__ == "__main__":
    main()
