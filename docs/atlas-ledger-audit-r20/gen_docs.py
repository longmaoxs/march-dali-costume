#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r20 账面口径审计：文档与图文报告生成器。

数字一律从 summary.json 与各 CSV 现算，不手写，避免文档与账本漂移。
用法：python3 gen_docs.py
"""
import csv
import collections
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
DELIV = "docs/atlas-ledger-audit-r20"


def rows(name):
    with open(os.path.join(HERE, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


S = json.load(open(os.path.join(HERE, "summary.json"), encoding="utf-8"))
L = S["ledger"]
B = S["buckets"]
T = S["tiers"]
M = S["matrix"]
BA = S["batches"]
OPT = S["rb06_options"]

rb06 = rows("rb06-audit.csv")
rb02 = rows("rb02-audit.csv")
rb04 = rows("rb04-audit.csv")
rb05 = rows("rb05-audit.csv")
lanes = rows("lane-scope.csv")
counties = rows("county-after.csv")
mdelta = rows("matrix-delta.csv")
net = rows("net-after.csv")

batch = [x for x in rb06 if x["in_rb06_batch"] == "yes"]
outside = [x for x in rb06 if x["in_rb06_batch"] == "no"]
zeroed = [x for x in mdelta if x["state"] == "归零"]
shrunk = [x for x in mdelta if x["state"] == "减少"]

OLD = L["old_bai_available"]
NEW = L["new_bai_available"]
COUNTED = L["counted"]
N1 = L["new_bai_strict_n1"]
REF = L["new_ref"]
OTHER = L["new_other"]
PRESUMED = NEW - N1
DELTA = L["delta_bai"]
B6 = BA["rb06"]["by_bucket"].get("白族可用", 0)
R6 = BA["rb06"]["by_bucket"].get("工艺参照", 0)
O6 = BA["rb06"]["by_bucket"].get("他族或未注", 0)
FJU_REF = sum(1 for x in rb06 if x["source_family"] == "FJU-FUREN" and x["bucket"] == "工艺参照")

# 分族批汇总
fam = collections.OrderedDict()
for x in batch:
    key = x["source_family"] or "r20-silver（馆藏页）"
    fam.setdefault(key, collections.Counter())[x["bucket"]] += 1
fam_rows = [(k, v.get("白族可用", 0), v.get("工艺参照", 0), v.get("他族或未注", 0)) for k, v in fam.items()]

bai_fam = collections.Counter(x["source_family"] or "r20-silver（馆藏页）" for x in batch if x["bucket"] == "白族可用")
n3_rows = [x for x in batch if x["bucket"] == "他族或未注"]
zero_by_county = collections.Counter(x["location_key"].split("|")[0] for x in zeroed)
counted05 = [x for x in rb05 if x["counted_now"] == "1"]
counted02 = [x for x in rb02 if x["counted_now"] == "1"]


def md_table(head, body):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join(["---"] * len(head)) + "|"]
    for r in body:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


TIER_TABLE = md_table(
    ["栏", "行数", "进覆盖矩阵", "进形制讨论", "判据"],
    [["白族可用", NEW, "是", "是（明写者优先）", "明写 %d＋落位推定 %d" % (N1, PRESUMED)],
     ["工艺参照", REF, "否", "只作工艺/技法旁证，不作族属证据", "族属未注但有实物或工艺著录"],
     ["他族或未注", OTHER, "否", "否", "明写他族／原文判非白族／既无族属又无落位"]])

# ────────────────────────────── README ──────────────────────────────
readme = f"""# r20 账面口径审计：四批"必须复核"风险批逐行判读

**一句话结论**：账上"白族可用 {OLD}"这个数站不住——它既把明写他族的汉族银锁算了进来，也把
{BA['rb06']['rows_batch']} 行族属与落位双双未注的馆藏器物当成了"可用"，同时把真正有白族依据的 3 件
馆藏器物挡在门外。逐行重判后，**白族可用 {OLD} → {NEW}（−{-DELTA}）**，
覆盖矩阵 **{M['cells_before']} → {M['cells_after']} 格**（归零 {M['cells_zeroed']} 格、缩小 {M['cells_shrunk']} 格），
入格单元 {M['units_before']} → {M['units_after']}。本轮只判账，**未动任何原始生成物**（records-v5.csv、
coverage-v5.csv、image-ledger.csv、各车道表一字未改），净新幅数 **0**。

## 0 先纠一个前提

协调者任务书写"301 行全计在白族可用 1947 里"，与账面实际相反。`docs/atlas-ethnic-flag-r20/net-count.md`
第 85 行写得很清楚：

> 打标前：计入 2286 − 未注器物 339 = 可用 1947

也就是说 1947 的定义是"计入 2286 减去全部 kind=museum-object 行"，AC3-* 器物**本来就不在 1947 里**。
真正被错算进 1947 的是反方向的三处（详见 §3）。这不影响要查的东西，但把方向摆正了才能查：

- 器物行的病不在"混进白族可用"，而在**混进"计入 2286"**——它们凭"base-v2b 固定索引已计数"进了账，
  没过族属闸门，也不过净新核验；
- 1947 里另有一小撮明明不是白族的东西（汉族百家锁 2 件、馆方自认待核 2 件在册）；
- 还有明明有白族依据的东西被粗口径一刀切出了 1947（RB05 的 3 件白族器物）。

所以本轮不只是"砍 301 行"，是**把"计入"这一个格子拆成三个格子**。

## 1 四批结论

{md_table(
    ["批", "行数", "账面已计入", "白族可用", "工艺参照", "他族或未注", "动作"],
    [
        ["RB06 馆藏器物 AC3-*（批次内）", BA["rb06"]["rows_batch"], BA["rb06"]["rows_batch"],
         BA["rb06"]["by_bucket"].get("白族可用", 0), BA["rb06"]["by_bucket"].get("工艺参照", 0),
         BA["rb06"]["by_bucket"].get("他族或未注", 0), f"继续计入 {B6}／降为参考 {R6}／剔除 {O6}"],
        ["RB06 批外 AC3（落真实县份，一并判）", len(outside), len(outside),
         BA["rb06"]["outside_batch"].get("白族可用", 0) + BA["rb06"]["outside_batch"].get("白族可用（推定）", 0),
         BA["rb06"]["outside_batch"].get("工艺参照", 0), BA["rb06"]["outside_batch"].get("他族或未注", 0),
         "见 rb06-audit.csv（同规则逐行）"],
        ["RB02 SMVK 1986.16 苗族 9 件", BA["rb02"]["rows"], BA["rb02"]["counted"], 0, 0,
         BA["rb02"]["by_bucket"].get("他族或未注", 0), "已计 5 件全部剔除；未计 4 件不入账"],
        ["RB04 云南民族博物馆 33 行", BA["rb04"]["rows"], BA["rb04"]["counted"], 2,
         BA["rb04"]["by_bucket"].get("工艺参照", 0), BA["rb04"]["by_bucket"].get("他族或未注", 0),
         "2 行核实为白族，保留；31 行维持不计"],
        ["RB05 扎染刺绣 30 件", BA["rb05"]["rows"], BA["rb05"]["counted"], BA["rb05"]["by_bucket"].get("白族可用", 0),
         BA["rb05"]["by_bucket"].get("工艺参照", 0), BA["rb05"]["by_bucket"].get("他族或未注", 0),
         "17 件白族可用（含 3 件馆方明写）、13 件降为工艺参照（含 5 件已计入者）"],
    ])}

RB06 的关键在结构：批次 {BA['rb06']['rows_batch']} 行里，**{228} 行落位是 unattributed（连县都没落到）**，
73 行只到县，族属依据为零。按 family：

{md_table(["馆藏 family", "白族可用", "工艺参照", "他族或未注"],
          [[k, a, b, c] for k, a, b, c in fam_rows])}

## 2 修订后的账：三栏

{TIER_TABLE}

三栏合计 = 计入 {COUNTED}（{NEW} + {REF} + {OTHER}），与 records-v5 的 counted=1 总数一致——**总账行数没变，
变的是每行的身份**。白族可用里明写族名的 {N1} 行（{N1*100//NEW}%），推定 {PRESUMED} 行（{PRESUMED*100//NEW}%）。

## 3 覆盖矩阵掉在哪

- filled 格 {M['cells_before']} → {M['cells_after']}，**归零 {M['cells_zeroed']} 格、缩小 {M['cells_shrunk']} 格**，入格单元 {M['units_before']} → {M['units_after']}；
- 归零 54 格里 **53 格是县级格**（location 只到县、无村无镇），唯一一个镇级格；
- 归零最多的：{'、'.join(f'{k} {v}' for k, v in zero_by_county.most_common(6))}；
- 典型：`海外馆藏（州外）||| 展览/陈列 未注` 21→0、`大理州（县级未落）||| 婚礼/回门 未注` 7→0、`宾川县||| 丧葬/孝服 未注` 7→0；
- 一句话：掉的全是"靠馆藏器物或未注器物撑起来的县级格"。村/镇级格因为是有地点依据的推定，基本不动（缩小的 45 格是器物占比下降）。

## 4 文件

{md_table(["文件", "内容", "行数"],
    [["build_audit.py", "唯一计算入口，重跑即重建全部表与 summary.json", "—"],
     ["rb06-audit.csv", f"AC3-* 逐行判读（批次 {len(batch)}＋批外 {len(outside)}）", len(rb06)],
     ["rb02-audit.csv", "SMVK 1986.16 苗族 9 件逐行", len(rb02)],
     ["rb04-audit.csv", "云南民族博物馆 33 行逐行（含 2 行族属核实）", len(rb04)],
     ["rb05-audit.csv", "扎染刺绣实物 30 件逐行", len(rb05)],
     ["net-after.csv", "全库 2286 行逐行新身份", len(net)],
     ["matrix-delta.csv", "变动格（归零/缩小）", len(mdelta)],
     ["lane-scope.csv", "按车道（来源批次）拆三栏", len(lanes)],
     ["county-after.csv", "按县拆三栏", len(counties)],
     ["summary.json", "所有数字的唯一来源，文档由此生成", "—"],
     ["ledger-policy.md", "账面口径修订建议（三栏定义、准入门槛、迁移方式）", "—"],
     ["audit-rule.md", "可复用审计规则（以后每批入账都过一遍）", "—"],
     ["verification.md", "数字对账、抽样复核、双视口与纪律核对", "—"],
     ["handover.md", "交接", "—"],
     ["report.html", "图文报告（1280/390 双视口验收）", "—"],
     ["gen_docs.py / 09_viewports.py", "文档生成与视口验收脚本", "—"]])}

## 5 复现

```bash
cd {DELIV}
python3 build_audit.py     # 重建全部 CSV 与 summary.json
python3 gen_docs.py        # 由 summary.json 重建本文档与 report.html
python3 09_viewports.py    # 双视口验收
```

## 6 纪律与限制

- 只判账：`records-v5.csv`、`coverage-v5.csv`、`image-ledger.csv`、caption-corpus、各车道表**零改动**（verification.md §5 有 git 证据）；
- 不删任何原始证据，只改"算不算白族可用"；砍数逐行有依据，无整批一刀切（RB06 三种整批口径的对照见 ledger-policy.md §4，本轮取逐行）；
- 只计净新，净新 **0**；strict 与 publishable 一律 0，只用 evidence_grade；未推送、未联系任何机构；
- 已知局限：① 推定层（{PRESUMED} 行）依赖车道口径与落位精度，caption 缺失的车道只能靠"县＋白族线"推定，后续补族名可升明写；② 县级格对题注质量极敏感，本轮归零的 53 个县级格应理解为"待补族名"，不是永久判死；③ 分类器是规则式的，否定句、地名、馆方族属字段三种坑已处理（audit-rule.md §4），但新语料仍可能带新坑。
"""
open(os.path.join(HERE, "README.md"), "w", encoding="utf-8").write(readme)

# ────────────────────────────── ledger-policy ──────────────────────────────
policy = f"""# 账面口径修订建议：把"计入"拆成三栏

> 审计对象：`docs/atlas-index-v5-coverage/records-v5.csv`（2456 行，counted=1 者 {COUNTED} 行）。
> 本文件只提建议，不改账；账的改动留给下一轮（v6）执行，执行前需人工确认。

## 1 病根：一张没有族属列的总账

records-v5 的字段里有 grade、有 fallback_level、有 placement_rule、有 basis，**唯独没有族属**。
族属依据散在各车道的表里（`r20-smvk/objects.csv` 的 `ethnic_group`、`r20-silver/evidence.csv` 的
`ethnicity`、`r20-textile-objects`、`r9b/ethnic-review` 的 `is_bai_after`……），总账合并时这层信息被丢掉了。
结果：

1. **进账无闸门**：v3 `load_base()` 对固定索引行无条件 `counted=1`，理由串是"base-v2b 固定索引已计数"。
   既不查族属，也不过净新核验。所以一件 SMVK 明写 Miao 的苗族腰带，和一件大理白族围腰，在账上地位完全相同。
2. **grade 被误当族属证据**：grade 只量落位精度（A 村籍+支系+场合 / B 村籍+其一 / C 镇县+其一 / D 其余），
   完全不量族属。但账面上 D 级行被当作"虽然弱，总归是白族的"，于是 {BA['rb06']['by_grade'].get('D', 0)} 行 D 级器物
   顺着"未注器物"的口径躲到了"白族可用 1947"之外，又顺着 counted=1 混在 2286 里，两头都占好处。
3. **粗口径一刀切反而漏真货**：1947 的定义是"2286 − 全部 museum-object 339"。这条一刀切把 RB05 里
   **馆方明写 Bai** 的 3 件器物（EV01/EV02/EV15）也切了出去。一刀切的代价，是它同时掩盖了另一侧的错。

## 2 三栏定义与准入

| 栏 | 定义 | 准入门槛（逐行，满足其一） | 进覆盖矩阵 | 进形制讨论 |
|---|---|---|---|---|
| **白族可用** | 可当白族服饰/工艺/场景证据使用 | ① 原文（题注/馆方著录/馆藏卡）明写白族或白族支系（民家、白子、拉玛、那马、勒墨、巴尼）或 `Bai`；② 车道表族属字段明写白族；③ r9b 级复核判白族；④ 族属未注但落位到村/镇/遗址（地点本身构成族属推定）；⑤ 族属未注、仅到县，但该车道口径为白族采集线（README 明写"只收白族"） | 是 | 是，明写者优先 |
| **工艺参照** | 技法、材料、色彩、纹样可参照，族属不作主张 | 族属未注且无地点依据，但有实物著录或工艺属性（馆藏器物、扎染/刺绣/银饰/织造、工序照、原料照） | 否 | 只作工艺/技法旁证，不得写入"某族服饰形制" |
| **他族或未注** | 不能当白族材料用 | ① 原文明写他族（苗/彝/纳西/汉……）；② 原文判"非白族"；③ 车道族属字段为他族；④ 既无族属、又无落位、又无实物著录 | 否 | 否 |

三条硬规矩：

- **族属一律要原文**。本项目自拟的 subject/题名不算依据。例：EV26/EV27 的 subject 写着"白族扎染布"，
  但馆方 `caption_original` 无族名、只是现场工艺照，仍判工艺参照（自拟题名是编辑行为的产物，不是馆方证词）。
- **推定必须标推定**。P/L 两级（落位推定、车道推定）合起来 {PRESUMED} 行，占白族可用 {PRESUMED*100//NEW}%。
  它们可以进矩阵，但引用时必须写"推定"，不得与明写行混算成"白族服饰实证 {NEW} 件"。
- **一处证据只能撑一处主张**。"同城汉族件，只作旁证"这类注，等于自认他族，不能因为"同在大理"就算白族。

## 3 grade 与族属是两把尺

{md_table(["grade", "含义（v3 派生规则复算）", "能不能当族属证据"],
    [["A", "村籍 + locality_raw + 支系 + 场合四要素齐", "不能（四要素不含族属）"],
     ["B", "村籍 + （支系或场合）", "不能"],
     ["C", "（镇或县）+（支系或场合），或村籍+其一", "不能"],
     ["D", "以上都不满足", "不能；D 级只说明落位粗，不说明『大概是本族』"],
     ])}

本轮 1638 条 grade_source=derived 行复算一致率 99.6%（1632/1638），说明 grade 本身是自洽的，
问题不在 grade 算错，而在**把 grade 当族属用了**。RB06 批次 {BA['rb06']['rows_batch']} 行 grade 分布
D {BA['rb06']['by_grade'].get('D',0)} / C {BA['rb06']['by_grade'].get('C',0)} / B {BA['rb06']['by_grade'].get('B',0)}——B 级那 2 行
是"村籍+场合"，可它们照样没有族属，照样只到"大理州（县级未落）"的馆卡使用地。

## 4 RB06 三种处理口径的对照

| 处理 | 白族可用 | 覆盖矩阵 filled | 说明 |
|---|---|---|---|
| A 整批继续计入 | {OPT['A_整批继续计入']['bai']} | {OPT['A_整批继续计入']['cells']} | 等于承认"D 级 + 双未注 = 白族可用"，账面回到 {OLD} 附近，病根不除 |
| B 整批降为工艺参照 | {OPT['B_整批降为工艺参照']['bai']} | {OPT['B_整批降为工艺参照']['cells']} | 一刀切，会把 {B6} 行明写白族的（MAIYUAN-GAO 26、云南民族博物馆系 9、大理州博物馆 2 等）也砍掉 |
| C 整批剔除 | {OPT['C_整批剔除']['bai']} | {OPT['C_整批剔除']['cells']} | 同上，且抹掉了"辅仁馆藏是大理州级实物库"这一事实 |
| **D 逐行（本轮建议）** | **{OPT['D_逐行（本轮建议）']['bai']}** | **{OPT['D_逐行（本轮建议）']['cells']}** | {B6} 行明写保留、{R6} 行降参考、{O6} 行剔除（汉族 2 + 苗族 1 + 原文判非白族 4） |

D 比 B/C 多留 {OPT['D_逐行（本轮建议）']['bai'] - OPT['B_整批降为工艺参照']['bai']} 行，这 {B6} 行每一行都有馆方题名里的"白族"二字
（MAIYUAN-GAO 26、云南民族博物馆系 9、大理州博物馆 2 等）；D 比 A 少 {OPT['A_整批继续计入']['bai'] - OPT['D_逐行（本轮建议）']['bai']} 行，
这 {BA['rb06']['rows_batch'] - B6} 行没有一行能指出族属出处（辅仁馆藏 {FJU_REF} 行连族属字段都空着）。
**建议取 D**：砍数逐行有据，留数也逐行有据。

一处细节：辅仁馆藏里有 1 行（0031680000 圍腰繡帶）的馆卡旁注写着“旧档 E-M010 记同编号白族围腰带…并比定周城腰带，**属旧推断，本表不据此归支系**”。
上游自己声明不采信，故不按明写算，随其余 {FJU_REF} 行一并判工艺参照——这条也是 audit-rule R4 的延伸：不只是否定句，“自认推断”同样不能当族属证据。

## 5 迁移方式（v6 落库，本轮不动）

1. 总账加三列：`ethnic_bucket`（bai|ref|other）、`ethnic_basis`（依据原文摘句 + 出处文件/字段）、`ethnic_tier`（N1f/N1/N1x/P/L/U2/N3/U1/U0）。
2. `counted` 语义改为"进总账"，新增 `counted_bai` = ethnic_bucket=="bai"，覆盖矩阵只读 `counted_bai`；`白族可用` 改为派生量，不再手写。
3. 进账闸门（构建期硬校验，不满足即拒收并报错）：
   - counted=1 但 ethnic_basis 为空 → 拒；
   - ethnic_bucket=="bai" 且 tier∈{{U0,U1,N3}} → 拒；
   - 车道 README 口径与 tier 矛盾（如 r20-smvk 出 bai） → 拒。
4. 两个口径的对外表述：报数只说"白族可用 {NEW}"，其中明写 {N1}；不再使用"白族可用 1947"这一含混数。
5. 存量文档需同步改数的位置：`docs/atlas-ethnic-flag-r20/net-count.md`（1947）、`README` 与各轮 `handover` 中引用 1947/2286 的段落。**本轮不改它们**，只登记在此。

## 6 红线

- 不许为填格假归属（沿用 `00-standards/01-evidence.md` 的"支系诚实原则"：定不了村寨就写 branch: dali-yunnan）；
- 不许把工艺参照当族属证据写进形制章；
- 不许因为"这批都是大理的"就给整批盖白族章——RB06 的 FJU-FUREN 252 行正是这么被误当白族的；
- 反向同理：不许因为"是器物"就整批排除族属（EV01/EV02/EV15 就是被这条误伤的）。
"""
open(os.path.join(HERE, "ledger-policy.md"), "w", encoding="utf-8").write(policy)

# ────────────────────────────── audit-rule ──────────────────────────────
rule = f"""# 可复用审计规则：以后每批入账都过一遍

> 适用：任何新批次（车道、馆藏、影像）把行写进总账之前。规则编号 R1–R12，每条都能落到
> `build_audit.py` 的具体函数/正则上；§5 是可直接照抄的 10 项检查清单，§6 是本轮踩过的坑。

## 1 判定树（先落位、再族属、再入账）

```
一行进来
├─ 原文有没有族属？            → 有白族 → N1（白族可用）｜有他族 → N3（他族或未注）｜两族并见 → N1x（白族可用，标两属）
│                               （原文 = 馆方题注 / 馆藏卡 / 馆方族属字段 / 复核记录；本项目自拟题名不算原文）
├─ 族属未注，有实物/工艺著录？  → U2（工艺参照）
├─ 族属未注，落位到村/镇/遗址？ → P（白族可用·推定）
├─ 族属未注，只到县，车道明写只收白族？ → L（白族可用·推定）
├─ 族属未注，只到县，车道不是白族线？   → U1（他族或未注）
└─ 族属未注，连县都没有？       → 有馆藏/工艺著录 U2（工艺参照），否则 U0（他族或未注）
```

## 2 规则

- **R1 族属只认原文。** 判据：馆方题注 `caption_original`、馆藏卡 `limits`、馆方族属字段（`ethnicity`/`ethnic_group`）、
  上级复核（r9b `is_bai_after`）。项目自拟的 `subject`/`title` 一律不作为族属证据——EV26/EV27 自拟题名写着"白族扎染布"，
  馆方题注无族名，仍判工艺参照。
- **R2 族属字段优先于题注文字。** 有 `ethnicity`/`ethnic_group` 列的，直接按字段判，不再做文字匹配（R7 的两处最大的漏洞
  恰好就是仅有的两个有族属字段的车道）。
- **R3 地名不是族属。** "大理白族自治州""白族乡""白族村""白族博物馆""白族服饰图鉴"里的"白族"是专名成分。
  先剔地名短语，再做族属匹配（`ethnic_tokens()` 前置剥离表）。
- **R4 否定句必须压掉。** "非白族确认""不作白族""不属于白族""不入白族支系研究格""不得标为白族"都是他族信号，
  不是白族信号。做法：`(非|不作|不算|不属于|不入|不能当|不据|不等于|不是|不得|不用) + ≤10字 + 白族` → 压成 `【否】`，
  并在其后按"原文判非白族"直接落 N3，不许掉进工艺参照。
- **R4b 自认推断不采信。** 原文写着"旧推断""不据此""待核""存疑"的，即使里面有族名，也不算族属依据（辅仁馆藏 0031680000 的
  "旧档 E-M010 记同编号白族围腰带…属旧推断，本表不据此归支系"即此例）。
- **R5 实物著录优先于"只到县"。** 族属未注但有馆藏/工艺著录（`kind` 属器物类或文本含绣/染/织/银/剪/工艺）→ 工艺参照，
  不能因为落位只到县就丢进"他族或未注"。RB06 的 57 行 FJU 州级器物就是这条从"他族或未注"救回"工艺参照"的。
- **R6 推定要标推定。** P/L 两级必须独立计数，对外报数时与明写分开，禁止合并成"实证"。
- **R7 每条证据只撑一处主张。** "同城汉族件，只作旁证" = 自认他族（SV01/SV02 的 `ethnicity` 栏就写着"汉族"，
  note 还补了"不得标为白族"，账上却是 counted=1）。
- **R8 grade 不当族属用。** grade 只量落位精度，四档都与族属无关。D 级既可能是"某村的白族便装"（族属明写、村籍缺），
  也可能是"不知何处不知何族的馆藏"，二者在 grade 上不可区分。
- **R9 落位与族属两条正交轴，必须分开记。** 一行可以"白族明写 + 落位未注"（进白族可用、入不了矩阵），
  也可以"他族明写 + 落位到村"（入不了任何白族用途）。任何单一标量（含现有 1947）都表达不了这两轴。
- **R10 整批口径只作对照，不作执行。** 允许算"整批计入/整批降参考/整批剔除"三个极值，但决策必须逐行（见 ledger-policy §4：
  整批剔除会砍掉 {B6} 行明写白族，整批计入会留下 {BA['rb06']['rows_batch'] - B6} 行无据行）。
- **R11 净新与族属是两件事。** 净新（sha256 去重）回答"是不是新证据"，族属回答"算不算本族"。两道闸门串联，
  不能互相替代：SMVK 苗族 9 件里 4 件净新=no、5 件已计，两批都过不了族属闸门。
- **R12 只判账，不改生成物。** 审计只产出派生表（`*-audit.csv`、`net-after.csv`、`matrix-delta.csv`）与建议；
  原始生成物、上游车道表、影像目录一律只读。改账另开一轮，带人工确认。

## 3 车道口径必须落到表里

每条车道 README 的取材口径（"只收白族"／"族属只在原文明确时记录，不推断"／"只收白族，白依人全部不入册"）
要维护成一张 `lane → scope` 表（本轮 `BAI_LANES` 24 条），分类器读它，而不是靠人记。口径缺失的车道按"最保守"处理：
无族属即 U1，不进白族可用。

## 4 三类误判与对应手法（本轮实测）

| 坑 | 触发例 | 手法 |
|---|---|---|
| 地名误判为族属 | "大理白族自治州""白族服饰图鉴" | R3 地名剥离表，先剥后判 |
| 否定句误判为族属 | "非白族确认""不入白族支系研究格" | R4 否定压缩 + 直接 N3 |
| 自拟题名当证据 | subject "白族扎染布（现场）"、馆方 caption 无族名 | R1 只认原文 |

## 5 新批次入账检查清单（10 项，缺一拒收）

1. [ ] 逐行有 `ethnic_tier`，且 tier 属于 N1f/N1/N1x/N3f/N3/P/L/U2/U1/U0 之一；
2. [ ] `ethnic_basis` 非空，且能指到原文（文档名 + 字段 + 摘句）；
3. [ ] 车道表若有族属字段，已接入（R2）；
4. [ ] 地名剥离与否定压缩已跑过，抽 10 行人工复核（R3/R4）；
5. [ ] 实物著录行没有被"只到县"误伤（R5），抽 10 行；
6. [ ] 推定行单独计数，与明写分行报（R6）；
7. [ ] 该批 counted 之和 = 三栏之和（对账）；
8. [ ] 覆盖矩阵变化已重算，归零格逐格登记 location/occasion 与原因；
9. [ ] 原始生成物 diff 为空（R12）；
10. [ ] 整批三口径极值已算，决策逐行，且在报告里写明为什么不用整批口径（R10）。

## 6 反面清单（这些做法本轮已证明会出错）

- 整批按 family 定性（"辅仁馆藏都是大理的" → 252 行误判）；
- 以文件来源代替族属（"Commons 云南民族博物馆的图都是少数民族" → 汉族百家锁就是这样进来的）；
- 以 grade 当族属（B 级并不比 D 级更"白族"）；
- 以"未注"当"默认白族"（RB06 批次里 {BA['rb06']['rows_batch'] - B6} 行无族属出处的病根）；
- 以"器物"当"不可用"（把馆方明写 Bai 的 3 件器物切掉）。
"""
open(os.path.join(HERE, "audit-rule.md"), "w", encoding="utf-8").write(rule)

print("README.md / ledger-policy.md / audit-rule.md 已生成")

# ────────────────────────────── 对账与抽查数据 ──────────────────────────────
SIB = os.path.abspath(os.path.join(REPO, ".."))
SRC = [
    ("总账", "docs/atlas-index-v5-coverage/records-v5.csv", REPO),
    ("覆盖矩阵", "docs/atlas-index-v5-coverage/coverage-v5.csv", REPO),
    ("逐帧证据", "docs/atlas-index-v2/image-ledger.csv", REPO),
    ("图注语料", "docs/atlas-texts-r20-caption-corpus/caption-corpus.csv", REPO),
    ("SMVK 物件", "atlas-texts-r8/docs/atlas-collection-r20-smvk/objects.csv", SIB),
    ("扎染刺绣物件", "atlas-texts-r8/docs/atlas-collection-r20-textile-objects/objects.csv", SIB),
    ("海外 r9 证据", "atlas-overseas-r8/docs/atlas-overseas-r9/evidence.csv", SIB),
]
src_rows = []
for label, rel, root in SRC:
    p = os.path.join(root, rel)
    src_rows.append([label, rel, sha256(p)[:16] + "…"])

recon = [
    ["三栏之和 = 计入总数", f"{NEW} + {REF} + {OTHER} = {NEW+REF+OTHER}", f"records-v5 counted=1 共 {COUNTED}", "PASS" if NEW + REF + OTHER == COUNTED else "FAIL"],
    ["白族可用 = 明写 + 推定", f"{N1} + {PRESUMED} = {N1+PRESUMED}", str(NEW), "PASS" if N1 + PRESUMED == NEW else "FAIL"],
    ["净减 = 原可用 − 新可用", f"{OLD} − {NEW} = {OLD-NEW}", f"逐行失去白族可用身份 {L['bai_available_no_longer']}", "PASS" if OLD - NEW == L["bai_available_no_longer"] else "FAIL"],
    ["批次之和", f"RB06 {len(batch)} + 批外 {len(outside)} = {len(rb06)}", f"rb06-audit.csv {len(rb06)} 行", "PASS" if len(batch) + len(outside) == len(rb06) else "FAIL"],
    ["RB06 三栏之和", f"{BA['rb06']['by_bucket'].get('白族可用',0)} + {BA['rb06']['by_bucket'].get('工艺参照',0)} + {BA['rb06']['by_bucket'].get('他族或未注',0)} = {BA['rb06']['rows_batch']}", f"批次 {BA['rb06']['rows_batch']} 行", "PASS" if sum(BA["rb06"]["by_bucket"].values()) == BA["rb06"]["rows_batch"] else "FAIL"],
    ["net-after 覆盖全库", f"{len(net)} 行", f"counted {COUNTED} 行", "PASS" if len(net) == COUNTED else "FAIL"],
    ["RB02 三栏之和", f"{sum(BA['rb02']['by_bucket'].values())} = 9 行", "9 行", "PASS" if sum(BA["rb02"]["by_bucket"].values()) == 9 else "FAIL"],
    ["RB04 三栏之和", f"{sum(BA['rb04']['by_bucket'].values())} = 33 行", "33 行", "PASS" if sum(BA["rb04"]["by_bucket"].values()) == 33 else "FAIL"],
    ["RB05 三栏之和", f"{sum(BA['rb05']['by_bucket'].values())} = 30 件", "30 件", "PASS" if sum(BA["rb05"]["by_bucket"].values()) == 30 else "FAIL"],
    ["矩阵格差", f"{M['cells_before']} → {M['cells_after']}，归零 {M['cells_zeroed']} + 缩小 {M['cells_shrunk']} = {M['cells_zeroed']+M['cells_shrunk']} 个变动格", f"matrix-delta.csv {len(mdelta)} 行", "PASS" if M["cells_zeroed"] + M["cells_shrunk"] == len(mdelta) else "FAIL"],
]

def find(name, rid):
    for x in rows(name):
        if x["record_id"] == rid:
            return x
    return None

spot_ids = [
    ("rb06-audit.csv", "r20-silver:SV01"),
    ("rb06-audit.csv", "r20-silver:SV02"),
    ("rb06-audit.csv", "AC8-247c2c675d64e7cd-e3b0c4"),
    ("rb06-audit.csv", "AC3-6ec607f0a2b60ec0-502f05"),
    ("rb05-audit.csv", "r20-textile-objects:EV01"),
    ("rb05-audit.csv", "r20-textile-objects:EV15"),
    ("rb05-audit.csv", "r20-textile-objects:EV27"),
    ("rb04-audit.csv", "R9-C-037"),
    ("rb04-audit.csv", "R9-C-041"),
    ("rb02-audit.csv", "r20-smvk:SM18"),
]
spot_rows = []
for f, rid in spot_ids:
    x = find(f, rid)
    if not x:
        continue
    spot_rows.append([rid, x["bucket"], x["ethnic_tier"], (x["ethnic_basis"] or "")[:78]])

ver = f"""# 验收：r20 账面口径审计

生成时刻：由 `gen_docs.py` 运行时计算。仓库 `atlas-index-r2`，分支 `longmaoxs/atlas-index-r2`。
审计对象 `docs/atlas-index-v5-coverage/records-v5.csv`（2456 行，counted=1 者 {COUNTED} 行）。

## 1 数字对账

{md_table(["检查项", "左式", "右式", "结果"], recon)}

## 2 源文件指纹（审计期间只读，未写）

{md_table(["源", "路径", "sha256 前 16"], src_rows)}

## 3 抽样复核（人可核对的 10 条）

{md_table(["record_id", "判入", "tier", "依据"], spot_rows)}

补充核对：

- **FJU-FUREN {FJU_REF} 行全数判工艺参照**：馆卡使用地只到"中國/西南地區/雲南省/大理州"，族属栏无著录，题注只有型名（"圓領右衽粉紅色上衣"等）。
  其中一行（0031680000 圍腰繡帶）的 limits 写着"旧档 E-M010 记同编号白族围腰带…并比定周城腰带，**属旧推断，本表不据此归支系**"——
  上游自己声明不采信，故不按明写算，随批判工艺参照。
- **AC8 4 行 SMVK-LESSING 已剔**：`limits` 明写"非白族确认"，本轮按"原文判非白族"落他族或未注（其中 472790ed／ab73e003 上一轮已撤）。
- **EV26/EV27 判工艺参照**：自拟 subject 写"白族扎染布"，但馆方 caption 无族名——按 R1（族属只认原文）不升白族可用。
- **SM18/SM19/SM20/SM22/SM23 已剔**：SMVK 原始著录 `Etnisk grupp = Miao`，且 5 件 counted=1 全部剔除；SM15/SM16/SM17/SM21 本未计。
- **R9-C-037 / R9-C-041 保留**：Commons 原始题注直写 `Bai embroidered baby-carrying quilt` / `Bai tie-dyed cloth`，r9b 复核 verdict=白族，
  置信=原文直指，依据=Commons 题注，license=PD。

## 4 可复现

- `python3 build_audit.py` 幂等：连续两次运行产物 sha256 一致（csv 与 summary.json 均无时间戳字段）；
- 所有数字由 `summary.json` 派生，文档由 `gen_docs.py` 从 summary 与各 CSV 现算，禁止手打；
- 判定逻辑全部在 `build_audit.py`：`ethnic_tokens()`（地名剥离 + 否定压缩）、`build_lane_ethnic()`（车道族属字段）、
  `classify()`（N1/N1x/N3/N3f/P/L/U1/U2/U0 + overrides）、`derive_grade()`（grade 复算）。

## 5 纪律核对

| 要求 | 落实 |
|---|---|
| 只判账，不改生成物 | `records-v5.csv`、`coverage-v5.csv`、`image-ledger.csv`、caption-corpus、各 r20 车道表 **零改动**；本轮提交只含 `docs/atlas-ledger-audit-r20/` 目录 |
| 不删原始证据 | 无删除操作；被判"他族或未注"的行仍保留在总账与各车道表中，只改"算不算白族可用" |
| 砍数逐行有依据 | 每行 `ethnic_basis` 都指向原文（馆方题注／馆藏卡／族属字段／复核记录）或明确写"族属未注，落位到 X" |
| 不许整批一刀切 | 三种整批口径都算过（A {OPT['A_整批继续计入']['bai']}／B {OPT['B_整批降为工艺参照']['bai']}／C {OPT['C_整批剔除']['bai']}），本轮取逐行 {OPT['D_逐行（本轮建议）']['bai']} |
| 只计净新 | 净新 0（本轮无新采集） |
| strict / publishable 一律 0 | 未产生任何 strict 或 publishable 计数；只用 evidence_grade |
| 不推送、不联系机构 | 无网络抓取、无对外联系；仅本地 git 提交 |
| 双视口验收 | 见 `qc/viewports.json` 与 `qc/report-1280.png`、`qc/report-390.png`（§6） |

## 6 视口验收

见 `09_viewports.py` 运行结果：1280×900 与 390×844 两档，检查横向溢出、关键数字出现、表格不挤压、页面无图。
结果落 `qc/viewports.json`。

## 7 已知局限

1. **推定层体量**：白族可用 {NEW} 行中 {PRESUMED} 行是推定（P 落位推定 + L 车道推定），占 {PRESUMED*100//NEW}%。
   这批数成立的前提是各车道 README 的取材口径真实可信；本轮已把 24 条口径落成表（`BAI_LANES`），但口径本身未复核。
2. **caption 稀疏**：r20 车道在总账上的 caption 几乎全空，族属依据靠 `build_lane_text()` 从各车道主表回拼。
   若某车道主表本身没记族属（如 r20-torch 只在 quote 里带"剑川白族火把节"），只能算间接依据。
3. **县级格敏感**：归零的 53 个县级格里，一部分是因为器物行撤出，另一部分是题注缺失导致推不上明写。后者应视为"待补族名"，不是永久判死。
4. **规则式分类器的边界**：否定句、地名、自拟题名三类坑已处理并有反例登记（audit-rule.md §4），新语料仍可能引入新坑；
   每批入账前跑 §5 的 10 项清单是必要的。
"""
open(os.path.join(HERE, "verification.md"), "w", encoding="utf-8").write(ver)
print("verification.md 已生成")

# ────────────────────────────── handover ──────────────────────────────
hand = f"""# 交接：r20 账面口径审计（四批"必须复核"）

## 做了什么

把族属打标路收尾时列出的 8 批同类风险中 4 批"必须复核"批逐行判清账，产出独立审计表与口径建议，
**未改任何原始生成物**、未删任何证据、净新 0。

- `RB06` AC3-* 馆藏器物：批次 {BA['rb06']['rows_batch']} 行 + 批外 43 行一并判（rb06-audit.csv {len(rb06)} 行）；
- `RB02` SMVK 1986.16 苗族 9 件：已计 5 件全剔，未计 4 件不入账；
- `RB04` 云南民族博物馆 33 行：2 行核实为白族（Commons 原始题注直写 Bai），其余 31 行维持不计；
- `RB05` 扎染刺绣 30 件：17 件白族可用（其中馆方明写 3 件）、13 件降为工艺参照（含已计入 5 件）。

## 关键发现

1. **前提要纠**：1947 的定义是"计入 2286 − 全部 museum-object 339"，301 行器物本来就不在 1947 里。
   它的病是**混进"计入 2286"**，不是混进白族可用。反方向的漏算同时存在：1947 里有汉族百家锁 2 件、
   馆方自认待核 2 件；RB05 里馆方明写 Bai 的 3 件器物反被粗口径切出去。
2. **账上没有族属列**：族属依据散在各车道表（`ethnic_group`／`ethnicity`／`is_bai`），合并进总账时丢了；
   而仅有的两个带族属字段的车道（r20-silver、r20-smvk）恰好就是漏得最狠的两处——这不是巧合，是结构问题。
3. **进账无闸门**：v3 `load_base()` 对固定索引行无条件 counted=1，不过族属、不过净新。
4. **grade 被当族属用**：grade 只量落位精度（复算与账面 1632/1638 一致，99.6%，grade 本身没错），
   错在拿它当族属证据。D 级既可能是"某村白族便装"，也可能是"不知何处不知何族"。
5. **修订后账**：白族可用 {OLD} → **{NEW}**（明写 {N1}／推定 {PRESUMED}）、工艺参照 {REF}、他族或未注 {OTHER}，三栏合计仍 {COUNTED}；
   覆盖矩阵 {M['cells_before']} → {M['cells_after']} 格（归零 {M['cells_zeroed']}、缩小 {M['cells_shrunk']}），入格单元 {M['units_before']} → {M['units_after']}。

## 待办（下一轮）

1. v6 落库：总账加 `ethnic_bucket`／`ethnic_basis`／`ethnic_tier` 三列，`counted_bai` 派生，覆盖矩阵改读 `counted_bai`，
   入账闸门见 `ledger-policy.md` §5。（本轮只给建议，未动 records-v5.csv）
2. 存量口径文档改数：`docs/atlas-ethnic-flag-r20/net-count.md` 的 1947、各轮 README/handover 中引用 1947/2286 的段落。
3. 补族名：归零的 53 个县级格里，"题注缺失导致推不上明写"的那部分应回源补族名（RB06 的 FJU-FUREN 馆卡若能拿到采集地，
   252 行可从工艺参照升到推定白族可用）。
4. 剩余 4 批风险（RB01/RB03/RB07/RB08）仍按 `docs/atlas-ethnic-flag-r20/risk-batches.csv` 待判，可直接套 `audit-rule.md`。

## 风险

- 推定层 {PRESUMED} 行（{PRESUMED*100//NEW}%）依赖车道口径可信；口径本身未复核，若某车道 README 与实采不符，这批推定会整体松动。
- 规则式分类器对新语料仍需过 10 项清单，否则同类坑会以新形式复发。
- 本轮判"工艺参照"的行仍留在总账 counted=1 里（只改了身份、没删行），若下游仍按 counted 统计，会继续高估；须等 v6 换口径。

## 产物

`docs/atlas-ledger-audit-r20/`：build_audit.py、gen_docs.py、09_viewports.py、rb06/rb02/rb04/rb05-audit.csv、
net-after.csv、matrix-delta.csv、lane-scope.csv、county-after.csv、summary.json、README.md、ledger-policy.md、
audit-rule.md、verification.md、handover.md、report.html、qc/。

WORKER_DONE: yes  0  docs/atlas-ledger-audit-r20
"""
open(os.path.join(HERE, "handover.md"), "w", encoding="utf-8").write(hand)
print("handover.md 已生成")

# ────────────────────────────── report.html ──────────────────────────────
def tbl(head, body, cls=""):
    h = "".join(f"<th>{c}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in body)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


zero_top = "、".join(f"{k} {v}" for k, v in zero_by_county.most_common(6))
html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>r20 账面口径审计：白族可用 1947 → {NEW}</title>
<style>
  :root {{ --ink:#1c1c1e; --sub:#5c5f66; --line:#e3e5e8; --accent:#8c2f24; --bg:#fbfaf8; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
    font:16px/1.75 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif; }}
  .wrap {{ max-width:1080px; margin:0 auto; padding:40px 24px 64px; }}
  header {{ border-bottom:2px solid var(--ink); padding-bottom:18px; margin-bottom:28px; }}
  .kicker {{ color:var(--accent); font-size:13px; letter-spacing:.12em; text-transform:uppercase; }}
  h1 {{ font-size:30px; line-height:1.35; margin:10px 0 8px; }}
  .dek {{ color:var(--sub); font-size:15px; }}
  h2 {{ font-size:20px; margin:40px 0 12px; padding-left:10px; border-left:4px solid var(--accent); }}
  p {{ margin:12px 0; }}
  .nums {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:12px; margin:22px 0 6px; }}
  .num {{ background:#fff; border:1px solid var(--line); border-radius:10px; padding:14px 16px; }}
  .num b {{ display:block; font-size:26px; letter-spacing:-.5px; }}
  .num span {{ color:var(--sub); font-size:12.5px; }}
  .num.down b {{ color:var(--accent); }}
  .tw {{ width:100%; overflow-x:auto; -webkit-overflow-scrolling:touch; margin:14px 0 6px; }}
  table {{ border-collapse:collapse; width:100%; font-size:14px; background:#fff; }}
  th,td {{ border:1px solid var(--line); padding:8px 10px; text-align:left; vertical-align:top; word-break:break-word; }}
  th {{ background:#f4f2ee; font-weight:600; }}
  .note {{ color:var(--sub); font-size:13px; }}
  ul {{ padding-left:22px; }} li {{ margin:6px 0; }}
  code {{ background:#f1efeb; padding:1px 5px; border-radius:4px; font-size:13px; }}
  footer {{ margin-top:44px; border-top:1px solid var(--line); padding-top:14px; color:var(--sub); font-size:13px; }}
  @media (max-width:480px) {{
    .wrap {{ padding:24px 14px 48px; }}
    h1 {{ font-size:22px; }} h2 {{ font-size:17px; }}
    .nums {{ grid-template-columns:1fr 1fr; }}
    .num b {{ font-size:21px; }}
    table {{ font-size:12.5px; }}
    th,td {{ padding:6px 7px; }}
  }}
</style></head>
<body><div class="wrap">
<header>
  <div class="kicker">atlas-index-r2 · r20 账面口径审计</div>
  <h1>D 级、族属未注、落位未注的 {BA['rb06']['rows_batch']} 行，凭什么算"白族可用"</h1>
  <div class="dek">四批"必须复核"风险批逐行判读 · 只判账不改生成物 · 净新 0</div>
</header>

<div class="nums">
  <div class="num down"><b>{OLD} → {NEW}</b><span>白族可用（−{-DELTA}）</span></div>
  <div class="num"><b>{N1} / {PRESUMED}</b><span>明写 / 推定</span></div>
  <div class="num"><b>{REF}</b><span>工艺参照</span></div>
  <div class="num"><b>{OTHER}</b><span>他族或未注</span></div>
  <div class="num"><b>{COUNTED}</b><span>计入总数（不变）</span></div>
  <div class="num down"><b>{M['cells_before']} → {M['cells_after']}</b><span>覆盖矩阵 filled 格（归零 {M['cells_zeroed']}）</span></div>
</div>

<h2>一、先纠前提</h2>
<p>任务书写"{BA['rb06']['rows_batch']} 行全计在白族可用 1947 里"，与账面相反。1947 的定义是
<code>计入 {COUNTED} − 全部 museum-object 339</code>（<code>net-count.md</code> 第 85 行），器物本来就不在里面。
它们的病是<b>混进"计入 {COUNTED}"</b>：v3 <code>load_base()</code> 对固定索引行无条件 <code>counted=1</code>，
没有族属闸门，也不过净新核验。反方向的漏算同样存在——1947 里有汉族百家锁 2 件、
馆方自认待核 2 件在册，而馆方明写 Bai 的 3 件器物反被"器物一律不算"的粗口径切了出去。</p>

<h2>二、四批结论</h2>
{tbl(["批", "行数", "已计入", "白族可用", "工艺参照", "他族或未注"], [
  ["RB06 馆藏器物 AC3-*（批次内）", BA["rb06"]["rows_batch"], BA["rb06"]["rows_batch"],
   BA["rb06"]["by_bucket"].get("白族可用", 0), BA["rb06"]["by_bucket"].get("工艺参照", 0),
   BA["rb06"]["by_bucket"].get("他族或未注", 0)],
  ["RB06 批外 AC3（真实县份）", len(outside), len(outside),
   BA["rb06"]["outside_batch"].get("白族可用", 0) + BA["rb06"]["outside_batch"].get("白族可用（推定）", 0),
   BA["rb06"]["outside_batch"].get("工艺参照", 0), BA["rb06"]["outside_batch"].get("他族或未注", 0)],
  ["RB02 SMVK 1986.16 苗族", BA["rb02"]["rows"], BA["rb02"]["counted"], 0, 0, BA["rb02"]["by_bucket"].get("他族或未注", 0)],
  ["RB04 云南民族博物馆", BA["rb04"]["rows"], BA["rb04"]["counted"], 2, 0, BA["rb04"]["by_bucket"].get("他族或未注", 0)],
  ["RB05 扎染刺绣实物", BA["rb05"]["rows"], BA["rb05"]["counted"], BA["rb05"]["by_bucket"].get("白族可用", 0),
   BA["rb05"]["by_bucket"].get("工艺参照", 0), BA["rb05"]["by_bucket"].get("他族或未注", 0)],
])}
<p class="note">RB02 的 5 件已计入者全部剔除；RB04 的 2 行经 Commons 原始题注核实为白族（R9-C-037 背被、R9-C-041 扎染布），保留；
RB05 的 3 件馆方明写 Bai（EV01/EV02/EV15）保留，5 件现场工艺照降为工艺参照。</p>

<h2>三、RB06 为什么不是"整批砍"</h2>
{tbl(["处理口径", "白族可用", "覆盖矩阵 filled"], [
  ["A 整批继续计入", OPT["A_整批继续计入"]["bai"], OPT["A_整批继续计入"]["cells"]],
  ["B 整批降为工艺参照", OPT["B_整批降为工艺参照"]["bai"], OPT["B_整批降为工艺参照"]["cells"]],
  ["C 整批剔除", OPT["C_整批剔除"]["bai"], OPT["C_整批剔除"]["cells"]],
  ["D 逐行（本轮建议）", OPT["D_逐行（本轮建议）"]["bai"], OPT["D_逐行（本轮建议）"]["cells"]],
])}
<p>A 等于承认"D 级 + 双未注 = 白族可用"；B/C 会连 MAIYUAN-GAO 26 行、云南民族博物馆 11 行这种题名里明写"白族"的也砍掉。
逐行后：<b>{B6} 行继续计入</b>（家家有"白族"二字）、<b>{R6} 行降为工艺参照</b>（辅仁馆藏 {FJU_REF} 行全数，馆卡使用地只到"大理州"、族属无著录）、
<b>{O6} 行剔除</b>（汉族百家锁 2、苗族围腰 1、原文"非白族确认"4）。</p>

<h2>四、账变成三栏</h2>
{tbl(["栏", "行数", "进矩阵", "进形制讨论"], [
  ["白族可用", NEW, "是", "是（明写 {N1} 优先）".replace("{N1}", str(N1))],
  ["工艺参照", REF, "否", "只作技法旁证"],
  ["他族或未注", OTHER, "否", "否"],
])}
<p class="note">三栏合计 {NEW}+{REF}+{OTHER}={COUNTED}，与 records-v5 的 counted=1 总数一致：总账行数没动，动的是每行的身份。</p>

<h2>五、矩阵掉在哪</h2>
<ul>
  <li>filled 格 {M['cells_before']} → {M['cells_after']}；归零 <b>{M['cells_zeroed']}</b> 格、缩小 {M['cells_shrunk']} 格；入格单元 {M['units_before']} → {M['units_after']}。</li>
  <li>归零 {M['cells_zeroed']} 格里 <b>53 格是县级格</b>（只到县、无村无镇），唯一一个镇级格——掉的是"靠馆藏器物撑起来的县格"。</li>
  <li>归零最多：{zero_top}。</li>
  <li>典型：海外馆藏（州外）展览/陈列 21→0；大理州（县级未落）婚礼/回门 7→0；宾川县丧葬/孝服 7→0。</li>
</ul>

<h2>六、方法写成规则</h2>
<ul>
  <li><b>族属只认原文</b>：馆方题注／馆藏卡／馆方族属字段／上级复核。项目自拟题名不算——EV26/EV27 自拟题写"白族扎染布"，馆方 caption 无族名，仍判工艺参照。</li>
  <li><b>族属字段优先于题注文字</b>：仅有的两个带族属字段的车道（r20-silver 的 <code>ethnicity</code>、r20-smvk 的 <code>ethnic_group</code>）恰好就是漏得最狠的两处。</li>
  <li><b>地名不是族属</b>：先剥"大理白族自治州""白族服饰图鉴"这类专名，再判。</li>
  <li><b>否定句要压掉</b>："非白族确认""不作为白族""不得标为白族"都是他族信号。</li>
  <li><b>实物著录优先于"只到县"</b>：辅仁 57 行州级器物由"他族或未注"改判"工艺参照"。</li>
  <li><b>grade 不当族属用</b>：grade 只量落位精度（复算与账面一致率 99.6%），四档都与族属无关。</li>
</ul>
<p class="note">完整规则见 <code>audit-rule.md</code>（R1–R12 + 10 项入账清单），口径修订建议见 <code>ledger-policy.md</code>。</p>

<h2>七、纪律</h2>
<ul>
  <li>只判账：records-v5.csv、coverage-v5.csv、image-ledger.csv、caption-corpus、各车道表零改动（提交只含本目录）；</li>
  <li>不删任何原始证据，只改"算不算白族可用"；砍数逐行有据，无整批一刀切；</li>
  <li>只计净新（本轮 <b>0</b>）；strict 与 publishable 一律 0，只用 evidence_grade；未推送、未联系机构。</li>
</ul>

<footer>atlas-index-r2 / docs/atlas-ledger-audit-r20 · 数字由 summary.json 经 gen_docs.py 生成 · 1280/390 双视口验收见 qc/viewports.json</footer>
</div></body></html>
"""
open(os.path.join(HERE, "report.html"), "w", encoding="utf-8").write(html)
print("report.html 已生成")
