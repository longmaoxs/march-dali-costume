# 周城新娘冠 · ②可量参照补格（R20）

上游判据见 `..//atlas-r20-faces/docs/atlas-collection-r20-multi-face/branch-upgrade.csv` 第 7 行：
周城 part-08 新娘冠 ①✅ ③✅，②冠格空，缺「新娘冠自身的可量参照（冠高／冠围／绒球数）任一项」。
本轮只做这一件事：把那顶冠的量做出来。

## 一句话结论

**②在影像侧成立，文本侧不成立。** 文本侧只有一条著录（40 × 15，C 级转录，且属另一件「塔形帽」）；
影像侧本轮做出可复算区间：冠体高 **21.7 cm［17.9—25.5］**、冠总高 **31.4［26.0—36.9］**、冠宽 **24.2［20.0—28.5］**，u = 17.4%（1 帧，C 级估算）。
两者不是同一顶冠，**不可互证、不可平均、不可替换**。周城因此进 **ready 候选**，下一步须独立复核。

## 文件

| 文件 | 是什么 |
|---|---|
| `crown-dims.csv` | 冠句上下文里凡出现数字的逐条摘（8 条：2 条有数、6 条无数字也留痕） |
| `sources-check.csv` | 第二独立源检索与判定（10 个候选：单源／无数字／未获／不可用／影像独立） |
| `photo-estimate.csv` | 影像估算（3 项，1 帧入选；参照、比例尺、区间、u 全列） |
| `pompom-counts.csv` | 绒球计数（4 帧，全部 unknown；只给下界与配色） |
| `verdict.md` | 判定书：②成立与否、为什么、下一步 |
| `verification.md` | 本轮跑过的检查与结果（可复现） |
| `handover.md` | 交接（末尾带 WORKER_DONE 行） |
| `proofs/` | 证据图：冠体三线、2 倍放大、冠区 ROI |
| `report/index.html` | 自包含报告（1280/390 双视口已验） |
| `build_tables.py` `build_report.py` `shoot.py` | 生成脚本，带断言 |

## 复现

```sh
python3 build_tables.py     # 出 4 张表 + 证据图（内含断言）
python3 build_report.py     # 出 report/index.html
python3 shoot.py            # 1280 / 390 双视口整页截图 + 横向溢出检测
```

## 口径

- 只计净新：本轮**未采新图**，全部在既有在册帧上复算 → **净新影像 0 幅**
- strict / publishable：**0 / 0**
- 只用 evidence_grade（C 为主，B 用于形制定性）
- 400 px 门槛未放宽；未达标帧逐条记明排除理由
- 未推送、未联系机构、未登录、未绕墙
- 未修改任何他轮表格，唯一例外是 `docs/atlas-branch-dossiers-v3/maturity-v3.csv` 的 zhoucheng 行（任务要求的同步更新，其余行未动）
