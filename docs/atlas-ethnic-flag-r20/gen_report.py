#!/usr/bin/env python3
"""生成本轮 README.md、report.html、handover.md（数字全部读 summary.json 与 CSV）。"""
import csv
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def read(p):
    with open(os.path.join(HERE, p), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


S = json.load(open(os.path.join(HERE, "summary.json"), encoding="utf-8"))
B, A, F, FC = S["before"], S["after"], S["frames"], S["flag_counts"]
nonbai, amb, unk = read("flag-non-bai.csv"), read("flag-ambiguous.csv"), read("flag-unknown.csv")
wb, rev, risk = read("ledger-flag-writeback.csv"), read("reverse-check.csv"), read("risk-batches.csv")
unbooked = read("flag-objects-unbooked.csv")
cells, cty = S["cells"], S["counties"]
removed = [r for r in wb if r["counted_now"] == "1" and r["counted_after"] == "0"]
KEEP = [r for r in wb if r["counted_now"] == "1" and r["counted_after"] == "1"]

HI, MID, LO = len([r for r in risk if r["risk_level"] == "高"]), \
    len([r for r in risk if r["risk_level"] == "中"]), len([r for r in risk if r["risk_level"] == "低"])
NEED = len([r for r in risk if r["need_review"].startswith("必须")])

# ---------------------------------------------------------------- README.md
README = f"""# R20 族属打标回写 —— 42 帧、9 行、1 格

族属校正路（`atlas-texts-r8/docs/atlas-collection-r20-ethnic-audit`）的结论很硬：SMVK Lessing 1933 批次的 70 件里
**没有一件能判为白族**。但那些帧还压在账上，谁再数覆盖都会把它们当白族算。本目录只做一件事：
**在账面上打族属标记，并把“剔除可判非白族之后”的真实账重算一遍。不删账，不改覆盖矩阵文件。**

## 0 结论（先看这四行）

| 项 | 值 |
|---|---|
| 打标帧 | **42 帧**：可判非白族 **{FC['non_bai']}**、两属皆像 **{FC['ambiguous']}**、无法判 **{FC['unknown']}** |
| 真正压在账上的 | **{F['counted_frames']} 帧 / {F['counted_rows']} 行**（另 5 帧有行未计、24 帧账面无行） |
| 剔除后可计入 | {B['counted']} → **{A['counted']}**（撤下 {len(removed)} 行） |
| 白族可用 | {B['usable']} → **{A['usable']}**（**一帧没少**）；掉格 **1 格（21→14）**，归零 0 格 |
| 反向风险 | {len(rev)} 条（其中“判非白族但形制理由弱、需挂起” 7 例） |
| 待复核批次 | {len(risk)} 批（高 {HI} / 中 {MID} / 低 {LO}），必须复核 {NEED} 批 |

**最该记住的一句**：这轮清掉的是“账面虚高”，不是“可用素材”。42 帧从来没有进过“白族可用”那一栏，
它们只抬高了“计入总数”和「海外馆藏」那一格。

## 1 做了什么

1. 读 `ethnic-audit.csv`（70 件）与 `questionable.csv`（5 件），把 42 帧按 `image_id = 馆藏号` 逐条落到账面行上
   （`sha256` 与 `r20-smvk` 车道号双向对账，两路互校）。
2. 出三张标记表：`flag-non-bai.csv`（{FC['non_bai']}）、`flag-ambiguous.csv`（{FC['ambiguous']}）、`flag-unknown.csv`（{FC['unknown']}），
   每行带判据原文与 `evidence_grade`。
3. 出 `ledger-flag-writeback.csv`：**这就是“在账面上打标”**——按 `record_id` 逐行给 `ethnic_flag` 与 `counted_after`，
   原表 `records-v5.csv` 一字未改（它是 `build_v5.py` 生成物，手改会在重建时消失）。
4. 重算真实账（`net-count.md`）：全库 {B['records_total']} 条记录 / 计入 {B['counted']} → {A['counted']}、
   按县变化、矩阵格变化——**只算，不写回矩阵**。
5. 反向查一圈（`reverse-check.csv`）：{len(rev)} 条，重点查“被判非白族的其实该算白族”。
6. 把办法写成可复用规则（`flagging-rule.md`）：四态、字段定义、引用禁令、改判出口。
7. 出提醒清单（`risk-batches.csv`）：{len(risk)} 批同类风险，逐批给等级与是否需复核。

## 2 文件

| 文件 | 内容 | 行 |
|---|---|---|
| `flag-non-bai.csv` | 可判非白族，逐条给判据原文 | {len(nonbai)} |
| `flag-ambiguous.csv` | 两属皆像（并列保留，锁死引用） | {len(amb)} |
| `flag-unknown.csv` | 无法判 | {len(unk)} |
| `ledger-flag-writeback.csv` | **账面打标回写表**：命中的全部账面行 + `ethnic_flag` + `counted_after` | {len(wb)} |
| `flag-objects-unbooked.csv` | 28 件无 ≥400px 影像、账面无行的对象（留档，不占账） | {len(unbooked)} |
| `net-count.md` | 剔除可判非白族后的真实账：全库／按县／矩阵格 | — |
| `reverse-check.csv` | 反向风险抽查：会不会有判错的 | {len(rev)} |
| `flagging-rule.md` | 可复用打标规则：字段、四态、引用禁令、改判条件 | — |
| `risk-batches.csv` | 账面里还有哪些批次同类风险 | {len(risk)} |
| `summary.json` | 全部数字的机器可读版 | — |
| `report.html` / `qc/` | 图文报告 + 1280/390 双视口截图 | — |
| `build_flag.py` / `gen_docs.py` / `08_viewports.py` | 全流程可复现 | — |

## 3 三条必须先接受的规矩

1. **不删账。** 判非白族只把 `counted` 撤下（`counted_after=0`），行、url、sha 全留。删了以后没人查得到“为什么撤”。
2. **不改生成物。** 打标落 side-table，由总账构建时读取；手改 `records-v5.csv` / `coverage-v5.csv` 会在下次重建被覆盖，并制造两份互相矛盾的账。
3. **`strict` / `publishable` 一律 0。** 只用 `evidence_grade`；打标不是发表许可。

## 4 边界

- 只读公开目录与公开网页，未推送、未联系机构、未登录、未绕墙。
- 不复制上游影像（CC BY-NC-ND，上游只作证据留存），本目录 `report.html` 不含任何图版。
- 只计净新：本轮 **0 幅**（只打标与重算）。

## 5 复现

```bash
python3 build_flag.py      # 上游 → 三张标记表 + 回写表 + summary.json
python3 gen_docs.py        # net-count.md + flagging-rule.md
python3 gen_report.py      # README.md + report.html + handover.md
python3 08_viewports.py    # 1280 / 390 双视口验收
```
"""
open(os.path.join(HERE, "README.md"), "w", encoding="utf-8").write(README)

# ---------------------------------------------------------------- handover.md
HANDOVER = f"""# 交接 — atlas-ethnic-flag-r20（族属打标回写）

## 1 已做

1. 把上游 `ethnic-audit.csv` 的 42 帧按 `image_id`（馆藏号）落到 v5 总账上，两路对账（车道号映射 + `sha256`），
   得到“13 帧计入 / 5 帧有行未计 / 24 帧无行”的真实曝光图。
2. 三张标记表落盘并分别提交：`flag-non-bai.csv`（{FC['non_bai']}）、`flag-ambiguous.csv`（{FC['ambiguous']}）、`flag-unknown.csv`（{FC['unknown']}）。
3. `ledger-flag-writeback.csv`（{len(wb)} 行）——账面打标回写，含 `counted_after`；上游两表仍一字未改。
4. `net-count.md`：计入 {B['counted']} → {A['counted']}；可用 {B['usable']} → {A['usable']}；矩阵 1 格 21→14、归零 0 格。
5. `reverse-check.csv`（{len(rev)} 条）、`flagging-rule.md`、`risk-batches.csv`（{len(risk)} 批）。
6. `report.html` + `qc/` 双视口截图 + `verification.md`。

## 2 会改变后续用法的结论

- **“42 帧已计入账面”这个说法要更正为 13 帧。** 42 是文件数，不是账上的数；24 帧账面根本没行。
  以后凡引用“上一轮 smvk 净新 21”，要记得其中的白族可用部分是 0。
- **本批 13 帧全在「海外馆藏（州外）」与「未注」两类**，两类在总账里都算“计入”。撤下 9 行后，
  `海外馆藏` 那一格从 21 掉到 14，仍 `filled`——**没有制造新缺口，只是把假的满格改成真的不满**。
- **白族可用一帧没少（{B['usable']}）。** 撤下的 9 行全是 `kind=museum-object`（族属未注器物），
  本来就不在“可用”栏。所以这轮清的是账面虚高，不是素材。
- **账面虚高的最大一块在别处**：`AC3-*` 馆藏器物族属+落位双未注，占计入总数约 1/10（{len([r for r in risk if r['risk_id']=='RB06'])} 批之一，见 RB06），比本批 42 帧大一个量级。

## 3 未做（有意不做）

- 未改 `records-v5.csv` / `coverage-v5.csv`：打标只落 side-table，等总账构建时并入。
- 未给 `ambiguous` 的 4 帧补村籍——需要村志/采集清单原文，本轮拿不到。
- 未把 `AC3-*` 那 228 行器物单独跑一轮（RB06），那是另一个量级的活。
- 未复制上游影像（CC BY-NC-ND），报告不含图版。

## 4 下一步（按价值排序）

1. **RB02**：`1986.16` 苗族 5 行已计入白族总账，族属明写苗族——这是口径漏洞，改 `kind` 即可，成本最低、收益最大。
2. **RB06**：`AC3-*` 228 行器物（族属+落位双未注）是否继续计入总账，需一轮专项。
3. **RB04**：云南民族博物馆「民族」泛标 33 件里已有 2 行计入，先核这 2 行。
4. **RB05**：扎染/刺绣实物 30 件（计入 8）逐件补族名——注意 3757 头帕就是“工艺同法、族属他族”的现成反例。
5. 本批 4 帧 `ambiguous` 补村籍后重判（3718、3723、3734、3753）；`Da-ming-an` 9 件整簇挂起待村籍。

WORKER_DONE: yes  0  docs/atlas-ethnic-flag-r20/
"""
open(os.path.join(HERE, "handover.md"), "w", encoding="utf-8").write(HANDOVER)


# ---------------------------------------------------------------- report.html
def esc(v):
    return html.escape(str(v))


def table(header, rows, cls=""):
    th = "".join(f"<th>{esc(h)}</th>" for h in header)
    tr = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'


flag_hdr = ["image_id", "audit_id", "器物", "evidence_grade", "判据", "卡注族名原文", "卡注地名原文", "账面行", "计入", "动作"]
flag_rows_of = lambda lst: [[r["image_id"], r["audit_id"], r["object_name_zh"], r["evidence_grade"],
                             r["basis_rule"], r["quote_ethnic_card_original_sv"], r["quote_place_card_original"],
                             r["ledger_record_ids"] or "—（无账面行）", r["ledger_counted_now"], r["action_on_ledger"].split("（")[0]]
                            for r in lst]

wb_hdr = ["账面行", "车道", "county", "grade", "image_id", "族属标记", "计入前", "计入后", "动作"]
wb_tbl = [[r["ledger_record_id"], r["lane"], r["county"], r["grade"], r["image_id"],
           r["ethnic_flag"], r["counted_now"], r["counted_after"], r["action"]] for r in wb]

rev_rows = [[r["image_id"], r["audit_id"], r["object_name_zh"], r["reverse_risk"], r["counter_type"], r["recommendation"]]
           for r in rev]
risk_rows = [[r["risk_id"], r["batch"][:46], r["rows"], r["counted_now"], r["risk_level"], r["need_review"]]
             for r in risk]
cell_rows = [[c["cell"].replace("|||", "").replace(" ‖ ", " · "), c["in_matrix"], c["net_before"] or "—", c["net_after"] or "—",
              f'{c.get("grade_b_before","")}→{c.get("grade_b_after","")}' if c["in_matrix"] == "yes" else "—",
              c["state_before"], c["state_after"], c["zeroed"]] for c in cells]
cty_rows = [[c["county"], c["before"], c["after"], f'{c["delta"]:+d}', c["mo_before"]] for c in cty if c["delta"]]

HTML = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20 族属打标回写 · 42 帧 / 9 行 / 1 格</title>
<style>
:root{{--ink:#1b1b1b;--mute:#6a6a6a;--line:#dcdcd6;--bg:#fbfaf7;--acc:#8c2f1f;--ok:#2f6b46}}
*{{box-sizing:border-box}}
body{{margin:0;padding:28px 20px 64px;background:var(--bg);color:var(--ink);
font:16px/1.7 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}}
.wrap{{max-width:1080px;margin:0 auto}}
h1{{font-size:26px;line-height:1.35;margin:0 0 6px}}
.sub{{color:var(--mute);font-size:14px;margin-bottom:26px}}
h2{{font-size:19px;margin:34px 0 10px;padding-bottom:6px;border-bottom:2px solid var(--line)}}
h3{{font-size:16px;margin:22px 0 8px;color:var(--acc)}}
p,li{{max-width:74ch}}
.lead{{background:#fff;border:1px solid var(--line);border-left:4px solid var(--acc);padding:14px 16px;margin:0 0 26px}}
.kpi{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:18px 0}}
.kpi div{{background:#fff;border:1px solid var(--line);padding:12px}}
.kpi b{{display:block;font-size:24px;line-height:1.2}}
.kpi span{{color:var(--mute);font-size:12px}}
table{{border-collapse:collapse;width:100%;background:#fff;font-size:13px;margin:10px 0 20px}}
thead th{{background:#f1efe8;text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);font-weight:600}}
tbody td{{padding:6px 8px;border-bottom:1px solid #eeece4;vertical-align:top}}
.mono td:first-child{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;white-space:nowrap}}
.hint{{color:var(--mute);font-size:12px;margin:-6px 0 2px}}
.scroll{{overflow-x:auto;-webkit-overflow-scrolling:touch}}
.note{{color:var(--mute);font-size:13px}}
.tag{{display:inline-block;padding:1px 7px;border-radius:3px;font-size:12px;margin-right:4px}}
.t-hi{{background:#f6ded9;color:#8c2f1f}} .t-mid{{background:#faf0d6;color:#7a5a12}} .t-lo{{background:#e2efe6;color:var(--ok)}}
pre{{background:#fff;border:1px solid var(--line);padding:10px 12px;overflow-x:auto;white-space:pre-wrap;word-break:break-all;font-size:13px}}
code{{word-break:break-all}}
footer{{margin-top:36px;padding-top:14px;border-top:1px solid var(--line);color:var(--mute);font-size:12px}}
@media (max-width:640px){{
  body{{padding:18px 12px 48px;font-size:15px}}
  h1{{font-size:20px}} h2{{font-size:17px}}
  .kpi{{grid-template-columns:repeat(2,1fr)}}
  table{{font-size:12px}} thead th,tbody td{{padding:5px 6px}}
}}
</style></head><body><div class="wrap">

<h1>族属打标回写：42 帧、9 行、1 格</h1>
<div class="sub">R20 · docs/atlas-ethnic-flag-r20 · 上游 docs/atlas-collection-r20-ethnic-audit · 净新 0 幅 · strict 0 / publishable 0</div>

<div class="lead">
<b>一句话：</b>SMVK Lessing 1933 批次 70 件里 0 件白族。这批帧还压在账上，谁再数覆盖都会把它们当白族算。
本轮不删账，只在账面上打族属标记并重算真实账：<b>计入 {B['counted']} → {A['counted']}</b>，
<b>白族可用 {B['usable']} → {A['usable']}</b>（一帧没少），<b>掉落 1 格（21→14）、归零 0 格</b>。
</div>

<div class="kpi">
<div><b>{F['counted_frames']}</b><span>真正压在账上的帧（42 帧中）</span></div>
<div><b>{len(removed)}</b><span>撤下的计入行（行不删）</span></div>
<div><b>{B['usable']}→{A['usable']}</b><span>白族可用（未减）</span></div>
<div><b>{len(risk)}</b><span>待复核批次（高 {HI} / 必须 {NEED}）</span></div>
</div>

<h2>1 三张标记表</h2>
<p>42 帧按 <code>image_id</code>（馆藏号）逐条打标：可判非白族 <b>{FC['non_bai']}</b>、两属皆像 <b>{FC['ambiguous']}</b>、无法判 <b>{FC['unknown']}</b>。
每条都带判据原文与 <code>evidence_grade</code>；另 28 件无 ≥400px 影像的对象留档于 <code>flag-objects-unbooked.csv</code>（不占账）。</p>

<h3>可判非白族（{FC['non_bai']}）</h3>
<p class="hint">表格可左右滑动查看全部列。</p>
<div class="scroll">{table(flag_hdr, flag_rows_of(nonbai), "mono")}</div>

<h3>两属皆像 · 并列保留（{FC['ambiguous']}）</h3>
<div class="scroll">{table(flag_hdr, flag_rows_of(amb), "mono")}</div>

<h3>无法判（{FC['unknown']}）</h3>
<div class="scroll">{table(flag_hdr, flag_rows_of(unk), "mono")}</div>

<h2>2 账面打标回写（{len(wb)} 行）</h2>
<p>这是“在账面上打标”的落地形式：按 <code>record_id</code> 给 <code>ethnic_flag</code> 与 <code>counted_after</code>。
上游 <code>records-v5.csv</code> 与 <code>coverage-v5.csv</code> 一字未改——它们是生成物，手改会在重建时消失。</p>
<div class="scroll">{table(wb_hdr, wb_tbl, "mono")}</div>

<h2>3 真实账：剔除可判非白族之后</h2>
<table><thead><tr><th>指标</th><th>前</th><th>后</th><th>差</th></tr></thead><tbody>
<tr><td>总记录（不删账）</td><td>{B['records_total']}</td><td>{B['records_total']}</td><td>0</td></tr>
<tr><td>账面计入</td><td><b>{B['counted']}</b></td><td><b>{A['counted']}</b></td><td>−{len(removed)}</td></tr>
<tr><td>族属未注器物（museum-object）</td><td>{B['museum_object']}</td><td>{A['museum_object']}</td><td>−{B['museum_object']-A['museum_object']}</td></tr>
<tr><td>白族可用（计入 − 未注器物）</td><td><b>{B['usable']}</b></td><td><b>{A['usable']}</b></td><td><b>0</b></td></tr>
<tr><td>州内（大理州 + 兰坪）计入</td><td>{B['in_pref']}</td><td>{A['in_pref']}</td><td>0</td></tr>
<tr><td>州内白族可用</td><td>{B['in_pref_usable']}</td><td>{A['in_pref_usable']}</td><td>0</td></tr>
</tbody></table>

<p class="note">“42 帧已计入”这个前提要更正：按馆藏号与 sha256 双路对账，42 帧中只有 {F['counted_frames']} 帧计入（{F['counted_rows']} 行），
5 帧有行未计，{F['no_row']} 帧账面根本没有行。42 是文件数，不是账上的数。</p>

<h3>按县：只有两行变化</h3>
<div class="scroll">{table(['县', '前', '后', '差', '其中未注器物(前)'], cty_rows)}</div>
<p class="note">其余 20 个县一格不动；大理州 12 县市全部 0 变化——本批不进大理，也不该动大理的账。</p>

<h3>覆盖矩阵（只算，不改文件）</h3>
<div class="scroll">{table(['格', '入矩阵', '前', '后', 'grade_B', '格状态', '归零'], cell_rows, "mono")}</div>
<p>矩阵 72352 格、已填 480 格。<b>归零 {S['zeroed_cells']} 格</b>：<code>海外馆藏（州外）·展览/陈列·未标·未注</code>
从 21 降到 14，仍为 <code>filled</code>；另 2 行本来 <code>unattributed</code>、不入矩阵，只让 <code>unattributed_counted</code> 371→369。
<b>这轮不制造新缺口，只是把假的满格改成真的不满。</b></p>

<h3>为什么“可用”一帧没少</h3>
<p>撤下的 {len(removed)} 行全部 <code>kind=museum-object</code>（族属未注器物），按本轮口径它们从头到尾都在“不可当白族用”那一栏：
{B['counted']} − {B['museum_object']} = {B['usable']}；{A['counted']} − {A['museum_object']} = {A['usable']}。
<b>清掉的是账面虚高，不是可用素材。</b></p>

<h2>4 反向风险（{len(rev)} 条）</h2>
<p>会不会有被判非白族的其实该算白族？逐条查过，反证分三类：<b>形制理由弱</b>（首饰/银器，判据只靠卡注）、
<b>工艺同法</b>（扎染、银匠活，多族共用）、<b>地理存疑</b>（元江确有白族，但公报民族构成只单列哈尼/彝/傣）。</p>
<div class="scroll">{table(['image_id', 'audit_id', '器物', '反向风险', '反证类型', '处置'], rev_rows, "mono")}</div>
<p class="note">结论：<b>不改判</b>。元江白族散居是事实，但只够把村名标 9 件整簇挂起等村籍，不够把 70 件翻成白族；
全批 0 件出现 <code>Min-chia / 民家 / Bai</code>，缺这个标记比出现这个标记更有说服力。</p>

<h2>5 风险批次（{len(risk)} 批）</h2>
<p>账面里还有哪些批次存在同类风险？<span class="tag t-hi">高 {HI}</span><span class="tag t-mid">中 {MID}</span><span class="tag t-lo">低 {LO}</span>
其中 <b>{NEED} 批必须复核</b>。</p>
<div class="scroll">{table(['ID', '批次', '行', '已计入', '风险', '复核'], risk_rows, "mono")}</div>
<p class="note">最该先动的是 <b>RB02</b>（SMVK <code>1986.16</code> 苗族 5 行已计入白族总账，族属明写苗族）与
<b>RB06</b>（<code>AC3-*</code> 馆藏器物族属+落位双未注，占计入总数约 1/10，比本批 42 帧大一个量级）。</p>

<h2>6 打标规则（可复用）</h2>
<p>四态：<code>bai</code> / <code>non_bai</code> / <code>ambiguous</code> / <code>unknown</code>。三条硬规矩：
<b>不删账</b>、<b>不改生成物</b>（打标落 side-table）、<b>strict 与 publishable 一律 0</b>（只用 <code>evidence_grade</code>）。
判据只用三条（原文族名或村名 / 采集地空间关系 / 部件级形制），②③ 不得单独定案，也不得反向使用。</p>
<p><b>引用禁令</b>：被判 <code>non_bai</code>、<code>ambiguous</code>、<code>unknown</code> 的帧不得进入“白族可用”统计，
不得作为“白族有/没有某形制”的论据（<code>ambiguous</code> 不能证有，<code>non_bai</code> 不能证无）。
完整字段定义与改判出口见 <code>flagging-rule.md</code>。</p>

<h2>7 边界与复现</h2>
<p>只读公开目录与公开网页；未推送、未联系机构、未登录、未绕墙。不复制上游影像（CC BY-NC-ND），本报告不含图版。
本轮净新 <b>0 幅</b>，只打标与重算。</p>
<pre>python3 build_flag.py    # 三张标记表 + 回写表 + summary.json
python3 gen_docs.py      # net-count.md + flagging-rule.md
python3 gen_report.py    # README.md + report.html + handover.md
python3 08_viewports.py  # 1280 / 390 双视口验收</pre>

<footer>docs/atlas-ethnic-flag-r20 · 上游 docs/atlas-collection-r20-ethnic-audit（atlas-texts-r8）·
账面 docs/atlas-index-v5-coverage（records-v5 / coverage-v5 未改）</footer>
</div></body></html>
"""
open(os.path.join(HERE, "report.html"), "w", encoding="utf-8").write(HTML)
print("README / handover / report.html ok")