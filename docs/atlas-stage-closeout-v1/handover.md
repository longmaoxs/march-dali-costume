# handover · atlas-stage-closeout-v1

## 1. 本轮做了什么

汇编一本供项目负责人拍板的总账，六节：

1. **路线台账**：R20 至今 **91 条**路线逐行列出（路线名/车道/证据目录/发起日/净新/结论一句话/可再审等级/**可再审条件**）。全部取数自各 `docs` 目录的 README 与 handover，发起日取 `git log --all --diff-filter=A`。
2. **六条死路**：cm 可测率 7.3%、尺制 31 条（1 单值/21 区间/8 不折）、图内找字 0.0%、全身构图合格 0、丛刊 0/11、村志 1/16；每条给死因类别（素材形态 3 / 证据结构 1 / 资源不可达 2）与"再派人会不会重撞"。
3. **账的三次校正**：2286 计入 → 白族可用 1640（明写 761/推定 879）→ 覆盖 480→426 格；并解释 1947 与 1640 的口径差别。
4. **形制端正状**：五册专档、120 格矩阵 25/28/19/48、14 条轴（4 量目型/10 枚举型）、B 案 51 格试算 4 格 3 支全部件级、器物级 1→0、许可门可印 0；单列 ready / strict / publishable 恒 0。
5. **待决四项**：② 单源门槛（B-1/B-2/B-3）、① 严格 vs alt、鹤庆两格合并、是否补帧；每项三选择三后果＋协调者建议（B-3 / 严格 / 不合并＋同源标记 / 走公开源）。
6. **剩余三条路径**：A 购书（丛刊 1983/1987/1991，¥7–800，7 处节位已定位）、B 借阅（州图/大理大学/云南民大）、C 实拍（fullbody-spec 三机位）；预期格数只引现有表里的数。

## 2. 本轮没做什么（纪律留痕）

- **没采集**：净新 0 幅 / 0 条 / 0 格。没有打开任何新藏品页、没有下载任何新图。
- **没改上游**：`git status` 仅本目录新增；`records-v5.csv`、`coverage-v5`、五册专档、`b-*` 系列一字未动。
- **没判 ready**：没有新增/修改任何 `ready`、`strict`、`publishable` 判定；对四项待决只给建议，不裁。
- **没画图**：形制未拍板前不开画（项目纪律）。

## 3. 结论三句

1. 采集端公开线贴地：六条路全判死，6/6 在线重撞，出口只有买书/借阅/实拍。
2. 形制端算完账但没越门：4 格部件级、0 器物级、0 可印、ready 0。
3. 对外只报 **1640 条 / 426 格**；1947 是旧口径，不可混用。

## 4. 下一步（按优先级）

1. **拍四项**（`decisions.md`）：先拍 ② 与 ①，因为它们决定"这 4 格画不画、怎么画"；鹤庆与 B-4 可随后补签。
2. **拍完再改表**：`b-open-list.csv` 的允许画什么/不许画什么、`13-proportion-sheet.md` 暂缓、鹤庆两格 summary 加同源句、`b-cell-matrix.csv` 的 level 列。
3. **文本侧**：按 `remaining-paths.md` 先走 B 借阅（顺带核对 A 的书版本），把 7 处节位与 5 部图录从"读不到"变"读过"。
4. **图侧**：只有在决定继续做图时才启动 C 实拍；启动前先谈周城冠许可（现降"仅内部"）。

## 5. 待办（未闭环，逐条指名）

- [ ] v6 落库：总账加 `ethnic_bucket`／`ethnic_basis`／`ethnic_tier` 三列，`counted_bai` 派生，覆盖矩阵改读 `counted_bai`（建议在 `docs/atlas-ledger-audit-r20/ledger-policy.md` §5）。
- [ ] 存量文档改数：`docs/atlas-ethnic-flag-r20/net-count.md` 的 1947、以及各轮 README/handover 里引用 1947/2286 的段落统一改写。
- [ ] RB01/RB03/RB07/RB08 四批复核（`docs/atlas-ledger-audit-r20` 已给 `audit-rule.md`）。
- [ ] 53 个归零县级格回源补族名（不是永久判死）。
- [ ] `docs/atlas-collection-r18-dispersed-bai` 的 R18-235～R18-243 七条误标（白素衣彩面/白面）待该轮负责人修正。

## 6. 文件与验收

| 文件 | 说明 |
| --- | --- |
| `route-ledger.csv` | 91 行 / 10 列 |
| `dead-ends.csv` | 6 行 / 9 列 |
| `account-correction.md` | 三次校正＋一句对外引用话 |
| `form-status.md` | 形制端正状 |
| `decisions.md` | 四项待决＋建议 |
| `remaining-paths.md` | A/B/C 三路径 |
| `README.md` | 目录导读 |
| `verification.md` | 逐项出处与复核方式 |
| `report/index.html` | 六节总账，自包含无外链 |
| `report/view-1280.png` / `view-390.png` | 双视口全页截图 |

验收实测：1280 视口 `scrollWidth=1280`、390 视口 `scrollWidth=390`，均无横向溢出；`grep -c http index.html` = 0；CSV 行列自检通过。

## 7. 本轮净新

- 净新幅数：**0**
- 新增记录：**0**
- 新增可画格 / 可印格：**0 / 0**

WORKER_DONE: yes  0  docs/atlas-stage-closeout-v1
