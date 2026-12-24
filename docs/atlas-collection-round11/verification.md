# 核验记录（第十一轮公开摄影展赛/摄影家作品/摄影博客白族服饰专题）

2026-12-24 CST（2026-12-20 启动，余额中断后续跑完成）。所有校验在本地完成；未推送、未改旧账。图片、页面快照、联系表、显示副本与单文件报告均在 Git 忽略目录 `evidence/cache/atlas-collection-round11/`。

## 1. 数据表完整性

| 文件 | 行数 | 校验 |
| --- | ---: | --- |
| `evidence.csv` | 290 | 42列对齐；`record_id` 唯一；唯一 SHA-256 290（`AC11-` 290）；唯一 dHash 290；`strict_delta`/`publishable_delta` 全0；支系计数：dali-yunnan 100、heqing 72、jianchuan 67、(未归支系) 24、eryuan 14、binchuan 7、yunlong 5、lanping 1 |
| `image-delta.csv` | 290 | 20列对齐；与 evidence 记录/哈希/尺寸/字节/支系一一对应 |
| `dedup.csv` | 499 | 18列对齐；`new-research` 290、`excluded-dup-old` 67、`excluded-dup-candidate` 5、`excluded-scope` 137；每行含旧库完整 SHA/`baseline_exact`、dHash 最近距离与最近旧文件（失效占位记录空哈希并注明） |
| `review.csv` | 499 | 17列对齐；290新逐图原注/边界/复核方式；209排除候选记原因 |
| `sources.csv` | 24 | 11列对齐；净新合计 290（10有净新家族+14零净新/失效/止点路线）；文献合计 24（与 literature.csv 逐家族一致） |
| `literature.csv` | 24 | 14列对齐；`AC11-L-01`–`AC11-L-24` 编号唯一；`family_id` 对齐 sources；含专辑分组、展赛元数据、失效占位与止点说明 |
| `search-log.csv` | 25 | 9列对齐；逐路线公开状态、候选/页、净增、止点与换路；净增合计 290 |
| `branch-scope.csv` | 36 | 10列对齐；36档与 round10 口径一致，净新合计 290 |
| `people.tsv` | 9 | 16列；逐人原注事实与图-人绑定边界（摄影师/相关人物；被摄者无逐图实名） |
| `report-image-map.csv` | 290 | 10列；`original_sha256` 与原件/evidence一致，`embedded_sha256` 与报告内嵌显示副本一致 |

## 2. 原件与报告哈希核对

- 290幅原件逐字节 SHA-256 与 `evidence.csv`、`image-delta.csv`、`report-image-map.csv` 的 `original_sha256` 全部一致：**290/290，0差异**。
- 报告内嵌显示副本（`report/display/<record_id>.jpg`）SHA-256 与 `report-image-map.csv` 的 `embedded_sha256` 全部一致：**290/290，0差异**；报告 HTML 中 `src="data:image/jpeg;base64,` 计数 **290**。
- 报告：`evidence/cache/atlas-collection-round11/report/atlas-collection-round11-report.html`，**24,105,116 字节**，SHA-256 `d3f64873d7b2b288c249a2079d7602461d78342d8eef3727896fa2ebdf08add1`。
- `report-image-map.csv` SHA-256 `3bc151a818f5a1caea95a6c5d722edaa6d7aa9413d44533e822d4a0cb8cf96f5`。

## 3. 离线双视口验收

- 脚本：`evidence/cache/atlas-collection-round11/verify_offline_run.js`（复制报告到新建空目录、Chrome CDP `Network.emulateNetworkConditions{offline:true}` 并 `Network.setCacheDisabled{true}`，对1280与390视口逐图 `img.decode()`）。
- 命令：

```sh
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("evidence/cache/atlas-collection-round11/report/atlas-collection-round11-report.html").resolve())) + "; const expectedImages = 290;")'
  cat evidence/cache/atlas-collection-round11/verify_offline_run.js
) | ego-browser nodejs
cp evidence/cache/atlas-collection-round11/report/offline-qa.json evidence/cache/atlas-collection-round11/offline-qa.json
```

- 回执（`offline-qa.json`，任务 `图谱续核离线验收 offline-eev3xY`）：

```json
{
  "task": "图谱续核离线验收 offline-eev3xY",
  "checks": [
    {"onLine": false, "images": 290, "embedded": 290, "decoded": 290, "externalLinks": 0, "externalResources": 0, "viewport": 1280, "width": 1280},
    {"onLine": false, "images": 290, "embedded": 290, "decoded": 290, "externalLinks": 0, "externalResources": 0, "viewport": 390, "width": 390}
  ]
}
```

- 结论：1280/390 两视口均断网 `navigator.onLine=false`、290/290 为 data:image 内嵌并逐一 decode 成功、外部链接0、外部资源请求0、无横向溢出（`viewport==width`）。

## 4. 去重与口径交叉校验

- 旧库基线：9,750 SHA / 2,785 URL / 7,078 dHash（扫描12,961图像文件，dHash成功12,883；含round1–10、r7/r8 worktrees、索引build、form-pilot、主仓01-evidence及同级缓存；排除round11自身）；本轮候选499。
- 候选决定：290纳入 + 67旧库同图/同字节/旧索引 + 5候选内部重复 + 137范围/低相关/失效占位 = 499。
- 旧库/候选重复逐对核对：
  - 搜狐《白族人像60幅》59条：媒体URL全部命中旧库 atlas-evidence-index/jinhua-lane（观远剑川白族人像等），且与2018上/下逐图 dHash 0–1 同画面；0净新，换路至新浪观远原始专辑。
  - `gyx-028`：与旧库 `atlas-evidence-index` 大山谷图库鹤庆白族服饰 `db-c-a1aaa66610` 同画面（dHash 1，旧库local_sha 0f1cc75b…）；排除。
  - 大理日报赵渝7图：SHA-256 全部命中 `atlas-collection/evidence/cache/atlas-collection/originals/` 旧藏；排除。
  - 候选内部重复：`gy100-100`↔`gy100-099`（dHash 0）；`gyx-001`↔`gyjc-003`、`gyx-005`↔`gyjc-008`、`gyx-006`↔`gyjc-032`、`gyx-012`↔`gyjc-031`（dHash 1–2，保留早出2010版）。
  - 失效占位：`gy100-021/059` 及新浪鹤庆白族婚礼62图位全为新浪360×360 GIF占位（7092字节）/空响应；排除并记止点。
  - 旧库低距目检：张孝雷 `wx-zxl-083`–`088` dHash 最近8–12（旧库帽饰拼图 `hat_001301_001302_001303.jpg` 与 round9 `bc-hecun26-08.png`）目检版式/画面不同；观远 `gyhq-010/060`、`gyshang-022`、`gyjc-002` 等 dHash 10–12 经联系表复核非旧图。纳入图无旧库 dHash≤6。
- 身份/年龄/婚况/民族/支系逐图只录原注：观远专辑族属仅据专辑题名/作者原文“土生土长的白族”，逐图无姓名/年龄/婚况/村籍；张孝雷组照题名《大理的白族服饰》但逐图人物/支系未注（ethnicity 留空）；路德民俗现场民族未逐图注明（组照说明涉白族与彝族）。
- 授权边界：所有来源未见开放可分发许可；人物照无肖像同意；严格净增0、可发布净增0。微信验证页、百度安全验证、知乎反爬、网易404、小红书/抖音登录墙、失效GIF占位、ZOL空页、色影无忌展陈装置低清、林添福7幅白族金婚未展示等均按规则停止或换路，未绕。

## 5. 复跑

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-collection
python3 evidence/cache/atlas-collection-round11/build_dataset.py
python3 docs/atlas-collection-round11/build_report.py
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("evidence/cache/atlas-collection-round11/report/atlas-collection-round11-report.html").resolve())) + "; const expectedImages = 290;")'
  cat evidence/cache/atlas-collection-round11/verify_offline_run.js
) | ego-browser nodejs
cp evidence/cache/atlas-collection-round11/report/offline-qa.json evidence/cache/atlas-collection-round11/offline-qa.json
```

重建报告会更新生成时间与报告哈希；重建后须按上文重跑离线脚本并核对 `report-image-map.csv` 的内嵌哈希。
