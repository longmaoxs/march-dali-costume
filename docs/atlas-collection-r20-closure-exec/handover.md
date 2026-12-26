# 交接（handover）

## 交付状态

- worktree：`atlas-r20-eryuan`，分支 `atlas-r20-eryuan`，远端 `origin: longmaoxs/march-dali-costume`
- 交付目录：`docs/atlas-collection-r20-closure-exec/`
- 结论：**169 留观格实采，落村净新 0，填格率 0.0%；相对首扫 60 村的 3.3% 是降；存量兜底上限 1.8%，仍 <5% → 定向采集这条路在村级已到顶。**

## 文件清单

| 文件 | 行数/内容 |
|---|---|
| `executed.csv` | 170 行（169 留观 + 1 待核），一格一记四件事 |
| `no-source.csv` | 169 行 `no_source`，含子类、代表性来源、缺什么材料 |
| `fill-rate.md` | 填格率、细分、与 3.3% 对比、存量上限、判定 |
| `remaining-clusters.csv` | 20 个县镇簇 |
| `README.md` / `verification.md` | 判据、结果、验收、已知限制 |
| `report/index.html` | 报告页；`report/acceptance/*.png` 1280/390；`report/thumbs/` |
| `work/targets.csv` | 170 格清单（来自 closure-recommendation.csv） |
| `work/build.py` | 村证字典 → 三表；改村证即重算 |
| `work/report.py` / `work/shots.py` | 报告与双视口截图（chrome channel） |
| `work/obs-log.md` | 实采流水（每批检索、看到了什么、判定） |
| `raw/` | 落盘取图：`hualong_yangwenhuan.jpg`（sha 命中存量） |

## 复算

```bash
cd docs/atlas-collection-r20-closure-exec
python3 work/build.py      # executed / no-source / remaining-clusters
python3 work/report.py     # report/index.html
python3 work/shots.py      # 1280 / 390 截图
```

## 给下一手的三条

1. **不要再派“按缺口表加检索”的村级轮。** 本轮证明边际收益已到 0：剩余格缺的是村籍标注与在场授权，不是检索量。
2. **优先走“改挂/关格”而非采集。** 可立即关：古生村 其他节庆（存量 2 幅火把节 C）。需维护者拍板：化龙村 劳作/工艺（杨文焕图已在 `records-v5` 记作“展览/陈列”）、大城村 日常（择菜图疑首扫劳作帧，sha 待验）、康廊村 本主节（E0 待核格）。
3. **要提率只能换渠道**：村史馆/地方志图版、摄影者个人授权、馆藏编号追查、临展图文。换渠道时按 `remaining-clusters.csv` 的 20 簇分批，先打私域占比低、`image_no_caption` 集中的簇（挖色 24、大理镇 20、上关 19）。

WORKER_DONE: yes  0  docs/atlas-collection-r20-closure-exec/
