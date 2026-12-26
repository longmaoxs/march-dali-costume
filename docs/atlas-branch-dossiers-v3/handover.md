# handover.md · atlas-branch-dossiers-v3

2026-12-26 · 甸南盘盘帽独立复核 ＋ 九支系成熟度 v3

## 一句话

**甸南 ready 不成立，降回 partial；全库 ready 仍为 0。** 缺的是①（同件正＋侧）。② 数值真但单源，③ 真齐。

## 本轮做了什么

1. 把"同件多角度路"报的三判据全绿拆开，一条一条独立复核，不让它自证：
   - **同件**：两帧（E-P002 正面 / E-P001 侧面）7 项特征逐项对，2 项对不上（背景、衣装）、5 项不可判、0 项支持同件 → **同件不成立**，降为"同人不同件"（同人只有耳饰一项，也属未证）。
   - **角度**：正面帧实为 3/4（见到耳廓背面、面中线右移），判 25–40°，**不达 0±10**；侧面帧判 80–90°，**容差内但证不到 88°**。顺带证明"帽檐消失点"对偏航没有判别力。
   - **量**：30／15／60 最早出自陈萍 2014（大理州博物馆），量帽、厘米；但 **30 只有一条谱系 → 单源**，且与照片无绑定。所谓"S02"在库里不存在，`scale_source_id=E-L013` 也错挂（S001 现行页无 30／15）。
   - **③**：部位／材质／颜色／穿法 **4/4 齐**，2020 政府页＋2022 传承人口述两条互证 → 成立（本轮唯一全绿）。
2. 产出 `quadrant-checks.csv`（32 条，带 verdict / evidence_grade / source_ref）与 `maturity-v3.csv`（九支系；只有甸南一行是复核结果，其余照抄 v2，断言强制）。
3. 出单文件离线报告 `report.html`，1280／390 双视口实测通过（零溢出、零外链、零图片）。

## 本轮**没有**动的东西（故意的）

- 没改 `docs/atlas-form-terminology/`（fixture、verification.md 里三处打架的记录仍在原地，见下）。
- 没改 `docs/atlas-branch-dossiers-v2/`，也没改 `01-evidence/` 里任何 yaml。
- 没往 `01-evidence` 登记任何新照片（同篇另 5 幅只看不登）。
- 没画图、没做形制推断。

## 留给下一手的三处"记录打架"（都已写在 recheck-diannan.md §2.3 / §3）

1. `fixtures/FG-heqing-diannan-part-04-001.json` 的 `faces.front.source_id` / `faces.side.source_id` **挂反了**（应 front=E-P002、side=E-P001），与 `pack.yaml` 和照片卡相反。
2. 正面角有 **4°／8°** 两个数，且都无测量过程可复算；`verification.md` 写"88° 未达 90±10"这句本身不成立（88 在 80–100 内），真实理由是"只有正面一面"。
3. `E-L001` 摘录的「帽口直径只有 15 厘米……」「帽檐径约三十厘米……」在 S001 页面定位不到，实为 2022 文旅头条那篇的句子；引用应改挂 R20-S08。`E-P003` 实为带 "HOLLY PHOTOGRAPHY" 水印的第三方棚拍、3/4 侧，`angle: 严格侧面, near: true` 需改。

## 下一步（按性价比）

1. 找**同一顶帽的正＋侧两帧**（同场次、同衣装、最好同框有尺）——唯一能把①一次补齐。
2. 对某一顶具体的帽做一次**带尺实量**，记录里写死"这顶帽＝照片 X"，同时解决②的单源与"数值—图"断链。
3. 回改上面三处记录，再跑一次 `build_v3.py --check`。

## 复跑

```sh
python3 docs/atlas-branch-dossiers-v3/build_v3.py --check
python3 docs/atlas-branch-dossiers-v3/build_v3.py
python3 docs/atlas-branch-dossiers-v3/verify_viewports.py
```

## 提交情况

按"每表落盘即提交"：`quadrant-checks.csv` 与 `maturity-v3.csv` 各自单独一个 commit（随表带 `build_v3.py`，保证表可由脚本重出）。本轮**未 git push**，把推送留给统一收口的人——同一仓库还有别的 worktree 在跑，避免抢 index。

## 口径备忘

- 净新 0 幅；strict / publishable 一律 0；只用 `evidence_grade`（A／B／C）。
- 不推送、不联系机构、不登录、不绕墙。
- 只在公开页面做过原文核对（春城晚报报道页、鹤庆县政府页、大理州政府页），均无需登录。

WORKER_DONE: yes  0  docs/atlas-branch-dossiers-v3/
