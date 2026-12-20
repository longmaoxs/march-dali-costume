# 核验记录（第九轮县市-乡镇-村公开补证）

2026-12-20 CST。所有校验在本地完成；未推送、未改旧账。图片、页面快照、联系表、显示副本与单文件报告均在 Git 忽略目录 `evidence/cache/atlas-collection-round9/`。

## 1. 数据表完整性

| 文件 | 行数 | 校验 |
| --- | ---: | --- |
| `evidence.csv` | 84 | 42列对齐；`record_id` 唯一；唯一 SHA-256 84；唯一 dHash 83（bc-hecun26-08 与 bc-hecun26-19 灰白底多视合成同版式碰撞，目检不同配色/服装，均纳入）；`strict_delta`/`publishable_delta` 全0；支系计数：binchuan 35、dali-shangguan 13、eryuan-fengyu 9、jianchuan-shaxi 9、eryuan-xishan-qiaohou 7、heqing-diannan 4、dali-yunnan 2、dali-haidong 2、heqing 1、heqing-dianbei 1、dali-zhoucheng 1 |
| `image-delta.csv` | 84 | 20列对齐；与 evidence 记录/哈希/尺寸/字节一一对应 |
| `dedup.csv` | 282 | 18列对齐；`new-research` 84、`excluded-dup-old` 25、`excluded-dup-candidate` 10、`excluded-scope` 163；每行含旧库完整 SHA/`baseline_exact`、dHash 最近距离与最近旧文件（下载失败2条为空值并在reason注明） |
| `review.csv` | 282 | 17列对齐；84新逐图原注/边界/复核方式；排除候选记原因 |
| `sources.csv` | 34 | 11列对齐；净新合计 84（15有净新家族+19零净新/止点/旧画面路线）；文献合计 34（与 literature.csv 逐家族一致） |
| `literature.csv` | 34 | 14列对齐；`AC9-L-` 编号唯一；含预览页/JS壳/图床占位/加密图/抓取失败止点标注 |
| `search-log.csv` | 36 | 9列对齐；逐路线公开状态、候选/页、净增、止点与换路；净增合计 84 |
| `branch-scope.csv` | 36 | 10列对齐；36档与 round8 口径一致，本轮定向更新；净新合计 84 |
| `people.tsv` | 7 | 8列；逐人原注事实与图-人绑定边界（刘茂菲/王丽美/陈寿辉/陈燕飞/刘绪书/李家润/新华村新郎） |
| `report-image-map.csv` | 84 | 10列；`original_sha256` 与原件/evidence 一致，`embedded_sha256` 与报告内嵌显示副本一致 |

## 2. 原件与报告哈希核对

- 84幅原件逐字节 SHA-256 与 `evidence.csv`、`image-delta.csv`、`report-image-map.csv` 的 `original_sha256` 全部一致：**84/84，0差异**。
- 报告内嵌显示副本（`report/display/<record_id>.jpg`）SHA-256 与 `report-image-map.csv` 的 `embedded_sha256` 全部一致：**84/84，0差异**；报告 HTML 中 `src="data:image/jpeg;base64,` 计数 **84**。
- 报告：`evidence/cache/atlas-collection-round9/report/atlas-collection-round9-report.html`，**11,092,977 字节**，SHA-256 `692d4e2d1034f807502ad4c84cd4608d7c9ff67c666cee10f9c7615e15ed8a3a`。
- `report-image-map.csv` SHA-256 `91052dbba8cc845a20a663095c5b6238db9bbd2f8e9a4509f737d17ec72016eb`。

## 3. 离线双视口验收

- 脚本：`evidence/cache/atlas-collection-round9/verify_offline_run.js`（复制报告到新建空目录、Chrome CDP `Network.emulateNetworkConditions{offline:true}` 并 `Network.setCacheDisabled{true}`，对1280与390视口逐图 `img.decode()`）。
- 命令：

```sh
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("evidence/cache/atlas-collection-round9/report/atlas-collection-round9-report.html").resolve())) + "; const expectedImages = 84;")'
  cat evidence/cache/atlas-collection-round9/verify_offline_run.js
) | ego-browser nodejs
cp evidence/cache/atlas-collection-round9/report/offline-qa.json evidence/cache/atlas-collection-round9/offline-qa.json
```

- 回执（`offline-qa.json`，任务 `图谱续核离线验收 offline-02lU49`）：

```json
{
  "task": "图谱续核离线验收 offline-02lU49",
  "checks": [
    {"onLine": false, "images": 84, "embedded": 84, "decoded": 84, "externalLinks": 0, "externalResources": 0, "viewport": 1280, "width": 1280},
    {"onLine": false, "images": 84, "embedded": 84, "decoded": 84, "externalLinks": 0, "externalResources": 0, "viewport": 390, "width": 390}
  ]
}
```

- 结论：1280/390 两视口均断网 `navigator.onLine=false`、84/84 为 data:image 内嵌并逐一 decode 成功、外部链接0、外部资源请求0、无横向溢出（`viewport==width`）。

## 4. 去重与口径交叉校验

- 旧库基线：7,482 SHA / 2,027 URL / 5,031 dHash（扫描10,149图像文件；含round1–8、r7 worktree、r8 siblings archive/texts/overseas、索引build、form-pilot、主仓01-evidence及同级缓存）；本轮候选282。
- 候选决定：84纳入 + 25旧库同图/同字节/旧画面 + 10候选内部重复 + 163范围/低相关/下载失败 = 282。
- 旧库命中逐对目检：yunnan-yunlong-01..10 全部SHA命中旧库（2026-01-30学习强国稿复用旧图）；dalidaily-heqing-01 与旧索引缩略 dHash0 目检同照片；heqing-diannan2020-01/03与旧索引缩略同画面，06与主仓 dn-c-a0ea8bc2a0 同照片裁切（dHash5）；bc-tongmao25-09 与旧库 hat-rgb-004 同画面（dHash3）；dalidaily-heqing250611-01/02 与 round6 同字节；cssn-heqing-wedding-02/03 与旧库同字节；dlzrm-liumaofei-01 与 round8 dlrm-shida-01 同字节。
- 候选内部重复：宾川融媒三稿共用logo/横幅/广告/END图（bc-hecun26-01/02/03/04、bc-tongmao25-01/02/03/19/20/21、bc-wedding25-01/02/03/25/26等），同字节按候选内部重复/范围排除，不计数。
- 边界并排：bc-hecun26-08/11/12/13/14/17/19 与旧库 round4 preview/qc tencent-bride 图 dHash 2–6，目检为不同白底服装/版式；bc-hecun26-08 与 19 dHash 同为 b2b2… 但目检不同配色服装；均纳入并在此说明（唯一dHash 83）。
- 身份/年龄/婚况/民族/支系逐图只录原注：bc-tongmao25-04 图注“白族小女孩”记录性别女/民族白族（年龄未注）；其余不绑人。陈寿辉79/陈燕飞52、刘茂菲1975生、刘绪书/李家润仅文本（people.tsv）。美篇高斌/杨显银婚礼为现代红裙/西装，非白族传统服饰主体，范围排除。
- 授权边界：所有来源未见开放可分发许可；人物照无肖像同意；严格净增0、可发布净增0。微信验证页、学习强国JS壳、小红书登录墙、史志库/CNKI付费、微信图床mmbiz 140×140占位、搜狐加密图、鹤庆县政府JS壳、文旅新闻抓取失败等均按规则停止未绕。

## 5. 复跑

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-collection
python3 evidence/cache/atlas-collection-round9/build_dataset.py
python3 docs/atlas-collection-round9/build_report.py
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("evidence/cache/atlas-collection-round9/report/atlas-collection-round9-report.html").resolve())) + "; const expectedImages = 84;")'
  cat evidence/cache/atlas-collection-round9/verify_offline_run.js
) | ego-browser nodejs
cp evidence/cache/atlas-collection-round9/report/offline-qa.json evidence/cache/atlas-collection-round9/offline-qa.json
```

重建报告会更新生成时间与报告哈希；重建后须按上文重跑离线脚本并核对 `report-image-map.csv` 的内嵌哈希。
