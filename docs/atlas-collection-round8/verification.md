# 核验记录（第八轮公开无登录白族服饰报道定向补证）

2026-12-20 CST。所有校验在本地完成；未推送、未改旧账。图片、页面快照、联系表、显示副本与单文件报告均在 Git 忽略目录 `evidence/cache/atlas-collection-round8/`。

## 1. 数据表完整性

| 文件 | 行数 | 校验 |
| --- | ---: | --- |
| `evidence.csv` | 94 | 42列对齐；`record_id` 唯一；唯一 SHA-256 94、唯一 dHash 94；`strict_delta`/`publishable_delta` 全0；支系计数：eryuan-fengyu 30、heqing-diannan 28、dali-yinqiao 10、binchuan 8、heqing 4、未归支系4、lanping 4、eryuan-dengchuan 3、dali-zhoucheng 2、jianchuan 1 |
| `image-delta.csv` | 94 | 20列对齐；与 evidence 记录/哈希/尺寸/字节一一对应 |
| `dedup.csv` | 306 | 18列对齐；`new-research` 94、`excluded-dup-old` 145、`excluded-dup-candidate` 5、`excluded-scope` 62；每行含旧库完整 SHA/`baseline_exact`、dHash 最近距离与最近旧文件 |
| `review.csv` | 306 | 17列对齐；94新逐图原注/边界/复核方式，排除候选记原因 |
| `sources.csv` | 29 | 11列对齐；净新合计 94；文献合计 29（与 literature.csv 逐家族一致：17条有净新家族+12条零净新/止点/旧画面路线） |
| `literature.csv` | 29 | 14列对齐；`AC8-L-` 编号唯一；含检索摘要/预览页/验证墙/403/JS壳止点标注 |
| `search-log.csv` | 32 | 9列对齐；逐路线公开状态、候选/页、净增、止点与换路；净增合计 94 |
| `branch-scope.csv` | 36 | 10列对齐；36档与 round6 口径一致，本轮定向更新；净新合计 94 |
| `people.tsv` | 29 | 8列；逐人原注事实与图-人绑定边界 |
| `report-image-map.csv` | 94 | 10列；`original_sha256` 与原件/evidence 一致，`embedded_sha256` 与报告内嵌显示副本一致 |

## 2. 原件与报告哈希核对

- 94 幅原件逐字节 SHA-256 与 `evidence.csv`、`image-delta.csv`、`report-image-map.csv` 的 `original_sha256` 全部一致：**94/94，0 差异**。
- 报告内嵌显示副本（`report/display/<record_id>.jpg`）SHA-256 与 `report-image-map.csv` 的 `embedded_sha256` 全部一致：**94/94，0 差异**；报告 HTML 中 `src="data:image/jpeg;base64,` 计数 **94**。
- 报告：`evidence/cache/atlas-collection-round8/report/atlas-collection-round8-report.html`，**13,077,618 字节**，SHA-256 `ce7c6b2b8ef69ecb951ec5e371e18fa8d4afb56e779304d9e240c0c78e22d9a3`。
- `report-image-map.csv` SHA-256 `f32a5e51d6daf2d26c32bad3339f3eec48a8c9bb3da5d5f233aa420147f30a17`。

## 3. 离线双视口验收

- 脚本：`evidence/cache/atlas-collection-round8/verify_offline_run.js`（复制报告到新建空目录、Chrome CDP `Network.emulateNetworkConditions{offline:true}` 并 `Network.setCacheDisabled{true}`，对 1280 与 390 视口逐图 `img.decode()`）。
- 命令：

```sh
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("evidence/cache/atlas-collection-round8/report/atlas-collection-round8-report.html").resolve())) + "; const expectedImages = 94;")'
  cat evidence/cache/atlas-collection-round8/verify_offline_run.js
) | ego-browser nodejs
cp evidence/cache/atlas-collection-round8/report/offline-qa.json evidence/cache/atlas-collection-round8/offline-qa.json
```

- 回执（`offline-qa.json`，任务 `图谱续核离线验收 offline-uRpctZ`）：

```json
{
  "task": "图谱续核离线验收 offline-uRpctZ",
  "checks": [
    {"onLine": false, "images": 94, "embedded": 94, "decoded": 94, "externalLinks": 0, "externalResources": 0, "viewport": 1280, "width": 1280},
    {"onLine": false, "images": 94, "embedded": 94, "decoded": 94, "externalLinks": 0, "externalResources": 0, "viewport": 390, "width": 390}
  ]
}
```

- 结论：1280/390 两视口均断网 `navigator.onLine=false`、94/94 为 data:image 内嵌并逐一 decode 成功、外部链接0、外部资源请求0、无横向溢出（`viewport==width`）。

## 4. 去重与口径交叉校验

- 旧库基线：6,275 SHA / 1,718 URL / 2,808 dHash（扫描 5,989 图像文件；含 round1–6、索引 build、form-pilot、主仓 01-evidence 及同级在制缓存）；本轮候选 306。
- 候选决定：94纳入 + 145旧库同图/同字节/旧画面 + 5候选内部重复 + 62范围/低相关排除 = 306。
- 旧库命中逐对目检：zhanlan 2020省博 7图与旧库/既有缓存同画面；bcfuneral 16图与 round4 原件 SHA 同字节；couple 9图与轮1原件 SHA 同字节；shandi 14图与主仓 yunlong-shandi/轮4原件 SHA 同字节；wenlv 7图与主仓 heqing-diannan 候选 SHA 同字节；qqbride26 多尺寸组与 round4 tencent-bride 原图 SHA/dHash 0；people-dn-08/zhl-02/yangtaoying-05/shida-01/02 与旧库候选同帧（dHash 0–2）；dlrm-zh-06/07/09 与旧库同字节、dlrm-zh-08 dHash1；minwang-01/03/05/06/07/08/12 与旧库/既有缓存同画面。
- 候选内部重复：qqgrandma-03 与 grandma-02 同帧；zaizi-02 与 dlrm-shida-14 同帧（只计 dlrm-shida-14）；dlrm-zh-13 与 zhl-01 同帧（只计 zhl-01）；ynrb-ywh 预览帧与 ywstable 对应帧同帧；shida-01/02 互相重复。均不计新。
- 身份/年龄/婚况/民族/支系逐图只录原注；无逐图题注者不绑人。杨文焕“1959年生”与“年过七旬”同文并存未调和；杨若前 82 岁/1942 年生见云南日报-云新闻 2025-04-15；王秉秀绘画帧按非本轮服饰主体排除；张思阳 8 岁白族男孩仅文本线索。
- 授权边界：所有来源未见开放可分发许可；人物照无肖像同意；严格净增0、可发布净增0。微信验证页、学习强国JS壳、腾讯婚礼稿配图403、中国民族报旧文镜像超时/403、中新网JS壳、360doc 502、春城晚报单篇404、搜狐配图内嵌不可取等均按规则停止未绕。

## 5. 复跑

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-collection
python3 docs/atlas-collection-round8/build_report.py
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("evidence/cache/atlas-collection-round8/report/atlas-collection-round8-report.html").resolve())) + "; const expectedImages = 94;")'
  cat evidence/cache/atlas-collection-round8/verify_offline_run.js
) | ego-browser nodejs
cp evidence/cache/atlas-collection-round8/report/offline-qa.json evidence/cache/atlas-collection-round8/offline-qa.json
```

重建报告会更新生成时间与报告哈希；重建后须按上文重跑离线脚本并核对 `report-image-map.csv` 的内嵌哈希。
