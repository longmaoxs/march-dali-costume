# 核验记录（第六轮第4–10项）

2026-12-20 CST。所有校验在本地完成；未推送、未改旧账。图片、页面快照、联系表、显示副本与单文件报告均在 Git 忽略目录 `evidence/cache/atlas-collection-round6/`。

## 1. 数据表完整性

| 文件 | 行数 | 校验 |
| --- | ---: | --- |
| `evidence.csv` | 27 | 42列对齐；`record_id` 唯一；唯一 SHA-256 27、唯一 dHash 27；`strict_delta`/`publishable_delta` 全0；分支计数：heqing-diannan 8、dali-shangguan 7、dali-zhoucheng 5、eryuan-dengchuan 4、空支系3 |
| `image-delta.csv` | 27 | 20列对齐；与 evidence 记录/哈希/尺寸/字节一一对应 |
| `dedup.csv` | 68 | 18列对齐；`new-research` 27、`excluded-dup-old` 19、`excluded-dup-candidate` 1、`excluded-scope` 21；每行含 dHash 最近距离与最近旧文件 |
| `review.csv` | 68 | 17列对齐；27新逐图原注/边界/复核方式，排除候选记原因 |
| `sources.csv` | 23 | 11列对齐；净新合计 27；文献合计 18（与 literature.csv 逐家族一致） |
| `literature.csv` | 18 | 14列对齐；`AC6-L-` 编号唯一；含检索摘要/付费目录/验证墙止点标注 |
| `search-log.csv` | 18 | 9列对齐；逐路线公开状态、候选/页、净增、止点与换路 |
| `branch-scope.csv` | 36 | 10列对齐；36档与 round5 口径一致，本轮定向7档更新 |
| `people.tsv` | 6 | 8列；逐人原注事实与图-人绑定边界 |
| `report-image-map.csv` | 27 | 10列；`original_sha256` 与原件/evidence 一致，`embedded_sha256` 与报告内嵌显示副本一致 |

## 2. 原件与报告哈希核对

- 27幅原件逐字节 SHA-256 与 `evidence.csv`、`image-delta.csv`、`report-image-map.csv` 的 `original_sha256` 全部一致：**27/27，0 差异**。
- 报告内嵌显示副本（`report/display/<record_id>.jpg`）SHA-256 与 `report-image-map.csv` 的 `embedded_sha256` 全部一致：**27/27，0 差异**；报告 HTML 中 `src="data:image/jpeg;base64,` 计数 **27**。
- 报告：`evidence/cache/atlas-collection-round6/report/atlas-collection-round6-report.html`，**2,895,586 字节**，SHA-256 `e6373652c6d318fc0a37feb39c7622667c6806ea92cd22599d4f954518a89f79`。
- `report-image-map.csv` SHA-256 `b39ea662302803359d0d84108984bfa60256b23be0ee323cfe138124b9b3d154`。

## 3. 离线双视口验收

- 脚本：`evidence/cache/atlas-collection-round6/verify_offline_run.js`（复制报告到新建空目录、Chrome CDP `Network.emulateNetworkConditions{offline:true}` 并 `Network.setCacheDisabled{true}`，对 1280 与 390 视口逐图 `img.decode()`）。
- 命令：

```sh
(cat evidence/cache/atlas-collection-round6/verify_offline_run.js) | ego-browser nodejs
```

- 回执（`offline-qa.json`，任务 `图谱续核离线验收 offline-fmAgAz`）：

```json
{
  "task": "图谱续核离线验收 offline-fmAgAz",
  "checks": [
    {"onLine": false, "images": 27, "embedded": 27, "decoded": 27, "externalLinks": 0, "externalResources": 0, "viewport": 1280, "width": 1280},
    {"onLine": false, "images": 27, "embedded": 27, "decoded": 27, "externalLinks": 0, "externalResources": 0, "viewport": 390, "width": 390}
  ]
}
```

- 结论：1280/390 两视口均断网 `navigator.onLine=false`、27/27 为 data:image 内嵌并逐一 decode 成功、外部链接0、外部资源请求0、无横向溢出（`viewport==width`）。

## 4. 去重与口径交叉校验

- 旧库基线：5,732 SHA / 1,623 URL / 2,327 dHash（扫描 3,391 图像文件）；本轮候选 68。
- 候选决定：27纳入 + 19旧库同图/同字节/版面别名 + 1候选内部重复 + 21范围/低相关排除 = 68。
- 旧库命中逐对目检：hh-01..04 与 round4 `eryuan-meilin-yntv-01..04` SHA 同字节；ynhdq-01..06 与 round3 daligov 旧图 dHash 0；ywh25-01..05/dlrb-ywh-02 与旧库同展图 dHash 0–3（dlrb-ywh-01 为含旧照片的版面）；baiyi-19 dHash 0；ys-03 dHash 2（同款儿童绣帽旧图）；cpc-wbx-2021-page 与 cyol-wbx-2021 同帧（dHash 同）计候选内部重复。
- 身份/年龄/婚况/民族/支系逐图只录原注；未以外观推断；王秉秀年龄按各文并存（2021年88岁、2025年92岁、2026-06预览页93岁、2026-07另稿92岁），未调和；2026-06预览页在 limits 标注“未发布、48小时预览”。
- 支系边界：六合乡8图因彝族支系白依人范围排除；瓦窑三寨3图未归支系；芸作5图归周城档（喜洲本村待考）；杨文焕8图归甸南但非杨芝雄/非新娘装；严格净增0、可发布净增0。

## 5. 复跑

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-collection
python3 docs/atlas-collection-round6/build_report.py
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("evidence/cache/atlas-collection-round6/report/atlas-collection-round6-report.html").resolve())) + "; const expectedImages = 27;")'
  cat evidence/cache/atlas-collection-round6/verify_offline_run.js
) | ego-browser nodejs
cp evidence/cache/atlas-collection-round6/report/offline-qa.json evidence/cache/atlas-collection-round6/offline-qa.json
```

重建报告会更新生成时间与报告哈希；重建后须按上文重跑离线脚本并核对 `report-image-map.csv` 的内嵌哈希。
