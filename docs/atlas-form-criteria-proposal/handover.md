# 交接 · 形制判据口径方案（atlas-form-criteria-proposal）

2026-12-26 · 上一手：`docs/atlas-branch-dossiers-v3/`（甸南复核）、`docs/atlas-recheck-r20-va-hats/`（V&A 四件复核）、`docs/atlas-texts-r20-multisource/`、`docs/atlas-texts-r20-contemporary-parts/`、`docs/atlas-collection-r20-zhoucheng-crown/`。

## 一 · 本轮做了什么

把"三判据全过才算 ready"这套现口径摆上桌，算清它为什么让全库长期为 0，并给出三套可选口径与一个明确推荐。

1. **现状表**：九支系逐支系一行（`current-state.csv`），三判据各什么状态、缺哪一样、最接近的一格是什么。
2. **三套口径**（`scenario-compare.csv`）：A 严格 ready／B 分层／C 区间，各写判定规则、适用条件、代价、风险。
3. **逐方案算**（`by-branch-verdict.csv`）：A → 0 支 0 格；B → 3 支 4 格；C → 3 支 5 格。逐支给结论与理由。
4. **推荐 B 分层制**，并写清 A 与 C 为什么不行（`proposal.md` §5）。
5. **必补口子 22 处**（`mandatory-gaps.csv`），P0 11 处，其中 6 处是"整支连图带数都没有"。
6. **自证教训清单**（`self-cert-checklist.md`）：6 主项＋6 附项＋10 分钟开跑流程＋禁止话术。
7. **离线报告＋双视口验收**（`report.html`、`verification.md`、`offline-qa.json`）。

## 二 · 本轮没做什么（明确边界）

- **没采集。** 净新 0 幅；没有打开任何新藏品页，没有下载任何新图。
- **没改既有结论。** v3、recheck-r20-va-hats、texts-r20-*、zhoucheng-crown 一个字未动。
- **没绘图。** 形制未定前不开画；本目录没有任何图版产物。
- **没执行两处记录级更正。** `E-L001` 两句应与 2022 文旅头条对齐、甸南 fixture 的 `faces.front/side` 与 `scale_source_id` 需回改——只写进待办（`proposal.md` §8 第 2 步），等口径拍板后一起做，避免"改记录"被当成"改结论"。

## 三 · 留给下一手的三件事

1. **等用户拍板口径。** 推荐 B；若选 B，需同时确认三条硬规矩：器物级不打折、部件级必标 `composite`、发布闸不放松。
2. **落规矩。** 建议新增 `00-standards/19-ready-levels.md`（三级与三个标记 `grade`／`single_source`／`unknown`）与 `qc/rules/G1.9.yaml`（器物级要 `head_views` 四条、部件级要 `supported_views` 与角度带、整套级要部件清单齐）。
3. **先开 3 支。** 周城新娘冠（器物级）、甸南盘盘帽（部件级，图注写 `composite`、写明两帧不是同一件）、鹤庆头帕与扇面包头（部件级）。三支都**不出整套图**。

## 四 · 一处必须提醒的坑

**B 的"部件级可画"很容易被下游读成"这件可以出版了"。** 部件级只解决"能不能画"，不解决"能不能印"。`internal-only` 的素材可以画、不可以印；印刷前逐图换授权或改用完全自持版权的重绘图。这一条不随口径选择而变。

## 五 · 复跑

```sh
python3 docs/atlas-form-criteria-proposal/build_tables.py --check
python3 docs/atlas-form-criteria-proposal/build_report.py
python3 docs/atlas-form-criteria-proposal/verify_viewports.py
```

## 六 · 建议的下一步

口径一旦拍板，**第一个动手的应该是周城新娘冠**：它是全库唯一一格 ①②③ 同时有材料的器物，缺的只是 ② 的第二人复算（P0-G19）。复算一过，器物级就有了第一张真正可出的四视图，也就有了"分层制到底长什么样"的样板。

WORKER_DONE: yes  0  docs/atlas-form-criteria-proposal/
