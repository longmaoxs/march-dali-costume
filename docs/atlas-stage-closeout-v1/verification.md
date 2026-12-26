# verification · 逐项证据核对

本文件回答一个问题：本目录里每个数，**出自哪个文件的哪一段**。凡表内无出处的数，本目录一律不写。

核对方式分三种：**G** 逐行 grep 原文件；**R** 读原文件相应段落；**S** 本目录内自检（脚本/渲染实测）。

---

## 一、路线台账（route-ledger.csv，91 行）

| 断言 | 出处 | 核对方式 |
| --- | --- | --- |
| 91 条路线 | 各车道 `docs/*` 目录中命中 R20/R21 及本轮无编号新增路线的目录 | G：按 `r20`/`r21`/`unit-ruler`/`form-register`/`part-*` 等键枚举，逐个要求存在 `README.md` 或 `handover.md` |
| 每行净新 | 各目录 `handover.md` 的 `WORKER_DONE: yes <n>` 行 | G：`grep WORKER_DONE` 取末行；无此行者取 README 明写的净新数 |
| 每行结论一句话 | 各目录 `README.md` 的"一句话"/"结论"段或 handover 首段 | R：逐目录读结论段后压缩为一句，未改数值 |
| 发起日 = 2026-12-26 | `git -C <worktree> log --all --diff-filter=A --date=short -- docs/<dir>/` | G：91 个目录逐个取首提交日期，全部为 2026-12-26 |
| 分类分布 A2/B15/C11/D12/E17/F16/G18 | 本目录 CSV 自检 | S：`csv.DictReader` 计数，合计 91 |
| 39 行净新为 0 | 同上 | S：`sum(1 for r if r['净新']=='0')` = 39 |

**可再审等级是本轮判读，不是上游字段**——判读依据写在每行"可再审条件"列，条件句本身来自该目录 README 的缺口/下一轮段。若复核者对某行等级有异议，改等级不改数。

---

## 二、六条死路（dead-ends.csv）

| 断言 | 数值 | 出处文件 | 核对方式 |
| --- | --- | --- | --- |
| cm 可测率 7.3% | 82 张 → 6 张过三关 → 净新 5 张/9 条 | `atlas-r20-measure/docs/atlas-collection-r20-photo-measure-v3/README.md` | R：结论段与可测率表 |
| 尺数只能给区间 | 31 条 = 1 单值 / 21 区间 / 8 不折；救回 9 格 6 支 | `jinhua-lane-academic/docs/atlas-unit-ruler-v1/README.md` | R：三类判据表与计数段 |
| 图内找字救回 0.0% | 57 格 → 重开 51 → 11 处字 → 直接证明 1（海印）→ 入账 0 | `atlas-index-r2/docs/atlas-visual-locator-r20/README.md` | R：结论段与三级判证表 |
| 全身构图合格 0 | 30 张全拒收；合格 A/B/C = 0；25 个来源页含 404/403 | `atlas-form-pilot/docs/atlas-shots-fullbody-r20/README.md` | R：拒收分布表与结论 |
| 丛刊 0/11 可读 | 11 种口径 0 种可读正文；7 处节位；passages 0 行 | `atlas-texts-r8/docs/atlas-texts-r20-ethnographic-survey/README.md` | R：可达性盘点表＋服饰节位图 |
| 村志 16 条仅 1 条可读 | 16 条 → 可读 1（周城志稿）→ 15 句全落村 | `atlas-r20-film/docs/atlas-collection-r20-village-gazetteer/README.md` | R：源类盘点表 |
| 死因 3/1/2 | 素材形态 3（DE-01/03/04）、证据结构 1（DE-02）、资源不可达 2（DE-05/06） | 本目录对六条的归类 | S：CSV `死因类别` 列计数 |
| 6/6 在线重撞 | 见 `remaining-paths.md` 与各条"唯一出口" | 本目录判读 | R：每条出口均指向购书/借阅/实拍，无一指向"再搜" |

---

## 三、账的三次校正（account-correction.md）

| 断言 | 数值 | 出处文件 | 核对方式 |
| --- | --- | --- | --- |
| 计入 2286 | 2286 | `docs/atlas-index-v6-coverage/README.md` §2 差异表「counted=1（进总账）」 | G：`grep "2286"` |
| 白族可用 1947 → 1640 | −307；明写 761 / 推定 879 | 同上 §2；`docs/atlas-ledger-audit-r20/README.md` §2 | G/R |
| 1947 = 计入 2286 − 全部器物 339 | 一刀切 | 同上 §2 表下注与 §2 第 1 行 | G |
| 三栏相加仍 2286 | 1640 + 354（工艺参照）+ 292（他族或未注）= 2286 | 同上 §2 | S：算术自检 |
| 覆盖 480 → 426 | 归零 54（县 53 + 镇 1）、缩小 45 | 同上 §2/§3 | G |
| 入格 1915 → 1586 | −329；白族可用里 54 条落位未注 | 同上 §1/§2 | G |
| 每格平均 3.99 → 3.72 | −0.27 | 同上 §2 | G |
| 记录总数 2456 不变 | 2456 / 2456 | 同上 §2 | G |
| 归零最多：宾川 8、大理市 8、洱源 8、兰坪 6、云龙 4、鹤庆 4 | — | 同上 §3「归零最多的县/桶」表 | G |
| 三处典型归零 | 海外 21→0；大理州婚礼 7→0；宾川丧葬 7→0 | 同上 §4「归零格前 12 例」 | G |
| 明写白族器物 46 件回列 | 46 | 同上 §2 | G |
| 净新 0 | 三处 handover 均 0 | `atlas-ethnic-flag-r20`、`atlas-ledger-audit-r20`、`atlas-index-v6-coverage` 的 handover | G |
| strict/publishable 0 | 0 | 同上（README 与 handover 均写明） | G |

**未复核的部分（如实标注）：** 推定层 879 行依赖各车道自报口径，本目录未逐行复核；`records-v5.csv` 未改，v6 落库仍为建议。

---

## 四、形制端正状（form-status.md）

| 断言 | 数值 | 出处文件 | 核对方式 |
| --- | --- | --- | --- |
| 五册证据行 | 围腰 79 / 头帕 84 / 下装 56 / 上衣 84 / 鞋履 92（鞋本体 67） | `docs/atlas-part-apron-v1`、`-headwrap-`、`-trousers-`、`atlas-part-jacket-v1`、`-footwear-` 各 README | R |
| 120 格 = 24 行 × 5 部件 | 120 | `docs/atlas-form-register-v1/README.md` §1/§2 | G |
| 25 / 28 / 19 / 48 | 九支 15/10/10/10；扩支 10/18/9/38 | 同上 §2 全表行、§7 回格段 | G |
| 14 条轴 = 4 量目型 + 10 枚举型 | 25 格中 21 格靠枚举型、4 格另有量目型 | 同上 §1 一句话与 §7 | G |
| 计数链条 23 → +3 → 26 → −1 → 25 | 掉格 0 | 同上 §7 计数链条与 D 段 | G |
| B 案 51 格试算 | 4 格 / 3 支 | `docs/atlas-form-scenario-b-exec/README.md` 结论段 | G |
| 全部部件级、器物级 0 | 4 格全部件级；整套级 0 | 同上第 3 条引用块 | G |
| ① pass 0 / band 7 / blank 44 | 上一轮 1/3/47 | 同上第 4 条 | G |
| ② 单源 4 / 真双源 0 | 唯二真双源格仍不开 | 同上第 5 条 | G |
| 器物级 1 → 0 | 周城冠 Z23-30/27/26；原 Z23-25 正斜；细部不足 400px | 同上开头引用块；`b-criteria.md` §8 | G |
| 许可门可印 0 | 周城冠"仅内部"、另三格"可画不可印"；89 帧中 10 张可分发 | 同上第 6 条 | G |
| ready 0 | 甸南 ready 不成立降 partial | `docs/atlas-branch-dossiers-v3/README.md` | R |
| strict / publishable 恒 0 | 0 | 各采集目录 handover 与 `00-standards/01-evidence.md` 口径 | G |
| 三面齐全库只 1 组 | 326 行/316 独立帧/27 同件组/硬同件 20 组 | `docs/atlas-frames-linkage-v1/README.md` | G |

---

## 五、待决四项（decisions.md）

| 断言 | 出处 | 核对方式 |
| --- | --- | --- |
| B-1 / B-2 / B-3 三读法及后果 | `docs/atlas-form-scenario-b-exec/b-criteria.md` §5.1（三读法表、V&A 复核原文） | R |
| 4 格 ② 全单源、真双源 0 | 同上 §5.1 表；scenario README 第 5 条 | G |
| 鹤庆两格共用 E-P009／E-P010／E-P019 与 IC01 | 同上 §5.2 | R |
| 合并 → 3 支 3 格；不合并 → 3 支 4 格 | 同上 §5.2 两条 | G |
| 严格 → 器物级 0；alt → 器物级 1；两套并列 | 同上 §8 与 scenario README 第 3 条 | G |
| B-4 补帧三选择 | 同上 §8.6（B-4 条目）＋ scenario README 第 7 条 | R |

**协调者建议（B-3 / 严格 / 不合并＋同源标记 / 走公开源）是本轮写的建议，不是上游结论**——上游明确"不替用户裁定"，四处只列读法与后果。

---

## 六、剩余三条路径（remaining-paths.md）

| 断言 | 数值 | 出处文件 | 核对方式 |
| --- | --- | --- | --- |
| 丛刊三辑与年份 | 二辑 1987 / 一辑 1983 / 三辑 1991（四辑 1991） | `atlas-texts-r8/docs/atlas-texts-r20-ethnographic-survey/README.md` 开篇与节位表 | G |
| 孔夫子 ¥7–800 | 约 7–800 元，无内页书影 | 同上「旧书站」条 | G |
| BS07 唯一服饰入节名 | 二辑 1987 · 洱源西山 · 三 服饰和婚姻 | 同上服饰节位图 | G |
| 7 处节位、26 行节位表 | 7 / 26 | 同上 §三与产出表 | G |
| 单村专篇 4 个 | 下沐邑／周城／挖色／河涘城 | 同上结构判断段 | G |
| 州志卷九服饰仅 2 页 | p.91–92 | 同上反向线索段 | G |
| 格数"表内无可推" | passages 0 行 | 同上产出表「服饰原句 0 段」 | G |
| 借阅可解 5 图录 / 4 村志 / 6 篇文史 / 2 部州省志 | 5 / 4 / 6 / 2 | `atlas-texts-r20-costume-albums`、`-village-gazetteer`、`-wenshi-texts`、`-production-chain` 各 README | R |
| 图录路"能升 2+ 支系 0" | 0 | `atlas-texts-r20-costume-albums/README.md` | G |
| 三轴可判率 10% / 4% / 2% | 围腰外廓 10%、脚口 4%、鞋底 2% | `docs/atlas-shots-fullbody-r20/fullbody-spec.md` §0；`docs/atlas-form-visual-axes-v1/README.md` 第 35 行段 | G |
| 对照轴 51% / 59% / 43% / 67% | 领型/袖型/门襟/覆额 | 同上 | G |
| A/B/C 三类构图覆盖轴数 | A 20 轴（2 ◐）／B 13 轴（10 ●）／C 12 轴（9 ●） | `fullbody-spec.md` §5 统计口径行 | G |
| 围腰外廓 24 行只 2 行有值 | 24 / 2 | `docs/atlas-part-apron-v1/README.md` | G |
| +1 器物级（有条件） | ① pass 0 / band 7 / blank 44；三面齐只 1 组 | scenario README 第 4 条；frames-linkage README | G |
| A 案 0 支 0 格 | 0 / 0 | `docs/atlas-form-criteria-proposal/README.md` | G |

---

## 七、本目录自检（S）

| 项 | 结果 |
| --- | --- |
| route-ledger.csv 行数 | 91（表头 + 91 数据行） |
| dead-ends.csv 行数/列数 | 6 行 / 9 列，无错列 |
| 报告 1280 视口 | `scrollWidth = 1280`，`innerWidth = 1280`，无横向溢出 |
| 报告 390 视口 | `scrollWidth = 390`，`innerWidth = 390`，无横向溢出 |
| 自包含 | `grep -c http index.html` = **0**；无 `src=` / `href=` 外链 |
| 截图 | `report/view-1280.png`（1280×5106）、`report/view-390.png`（390×8261），全页 |
| 上游改动 | `git status` 仅本目录新增；未改任何上游文件 |
| 本轮净新 | 0 幅 / 0 条 / 0 格 |

## 八、已知未核（如实列出）

1. **推定层 879**：依赖各车道 README 自报的落位口径，本目录未逐行复核；若某车道口径有误，879 会整体松动。
2. **91 行的"结论一句话"是压缩句**：数值未改，但语气被压平；需要原句请回各目录 README。
3. **可再审等级为判断项**：同一路线不同人可能给不同等级（如 E 与 F 的边界）；本目录已在"可再审条件"列写出理由，便于改判。
4. **报告用系统 Chrome 渲染**：若在没有 Chrome 的机器复核，截图不可复现，但 HTML 自包含可直接打开。
