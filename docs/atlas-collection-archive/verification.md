# 核验记录（第8轮网页存档补采）

2026-12-20 CST。所有校验在本地完成；未推送、未改旧账。图片、页面快照、联系表、显示副本与单文件报告均在 Git 忽略目录 `evidence/cache/atlas-collection-archive/`，`docs/atlas-collection-archive/` 仅安全文本。

## 1. 数据表完整性

| 文件 | 行数 | 校验 |
| --- | ---: | --- |
| `evidence.csv` | 24 | 48 列对齐；`record_id` 唯一；唯一 SHA-256 24、唯一 dHash 24；`strict_delta`/`publishable_delta` 全 0；分支：yunlong 9、dali-zhoucheng 7、dali-yunnan 4、binchuan 2、dali-haidong 1、dali-shangguan 1 |
| `image-delta.csv` | 24 | 24 列对齐；与 evidence 记录/哈希/尺寸/字节一一对应 |
| `dedup.csv` | 37 | 20 列对齐；`new-research` 24、`excluded-dup-old` 8、`excluded-scope` 5；每行含旧库 SHA 命中、dHash 最近距离与最近旧文件、存档URL/时间 |
| `review.csv` | 37 | 19 列对齐；24 新逐图原注/边界/复核方式；8 旧图与 5 范围排除记原因 |
| `sources.csv` | 11 | 11 列对齐；净新合计 24；严格/可发布 0；文献 11 条与 literature.csv 对应 |
| `literature.csv` | 11 | 14 列对齐；`AC8-L-` 编号唯一；含仅文字/范围排除标注 |
| `blocked-urls.csv` | 93 | 8 列对齐；Wayback 有快照/已处理/仅门户/范围外/无快照逐条记录；与 search-log 一致 |
| `search-log.csv` | 24 | 9 列对齐；逐路线公开状态、候选/页、净新、止点与换路 |
| `branch-scope.csv` | 36 | 10 列对齐；36 档与 round6 口径一致；净新合计 24；严格/可发布 0 |
| `people.tsv` | 4 | 8 列；逐人原注事实与图-人绑定边界 |
| `report-image-map.csv` | 24 | 14 列；`original_sha256` 与原件/evidence 一致，`embedded_sha256` 与报告内嵌显示副本一致，含存档页/存档图 URL 与时间 |

## 2. 原件与报告哈希核对

- 24 幅原件逐字节 SHA-256 与 `evidence.csv`、`image-delta.csv` 一致：**24/24，0 差异**；`pixel_size` 与原件尺寸 24/24 一致。
- 报告内嵌显示副本（`report/display/<record_id>.jpg`）SHA-256 与 `report-image-map.csv` 的 `embedded_sha256` 全部一致：**24/24，0 差异**；报告 HTML 中 `src="data:image/jpeg;base64,` 计数 **24**。
- 报告：`evidence/cache/atlas-collection-archive/report/atlas-collection-archive-report.html`，**3,802,066 字节**，SHA-256 `e1da657649ae5f9292182e5ebe93cdc354d5b72b53a653d454958d0ff28cad1f`。
- `report-image-map.csv` SHA-256 `699eda5170fcc76bca41007ddc5a5c109c0117862ee2c9b62d0726ba93c599bb`。
- 其他安全文本 SHA-256（前 16 位见下，完整可本地 `shasum -a 256`）：`evidence.csv` `07bb691315e3c76a`；`image-delta.csv` `0c5188aee647b212`；`dedup.csv` `05175dae9026b897`；`review.csv` `9c579b71b298957e`；`sources.csv` `80460547e3dde820`；`literature.csv` `92b3a6af95c0b693`；`blocked-urls.csv` `078497303520fbbb`；`search-log.csv` `b0b96648d3d5cfb3`；`branch-scope.csv` `150d5b889748eaba`；`people.tsv` `b0e96d6f1ee35d8e`；`build_report.py` `d907513751e33f9e`。

## 3. 离线双视口验收

- 脚本：`evidence/cache/atlas-collection-archive/verify_offline.js`（复制报告到新建空目录、Chrome CDP `Network.emulateNetworkConditions{offline:true}` 并 `Network.setCacheDisabled{true}`，对 1280 与 390 视口逐图 `img.decode()`）。
- 命令：

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-archive-r8
(cat evidence/cache/atlas-collection-archive/verify_offline.js) | ego-browser nodejs
```

- 回执（`offline-qa.json`，任务 `网页存档补采离线验收 offline-e8NSGZ`）：

```json
{
  "task": "网页存档补采离线验收 offline-e8NSGZ",
  "checks": [
    {"onLine": false, "images": 24, "embedded": 24, "decoded": 24, "externalLinks": 0, "externalResources": 0, "viewport": 1280, "width": 1280},
    {"onLine": false, "images": 24, "embedded": 24, "decoded": 24, "externalLinks": 0, "externalResources": 0, "viewport": 390, "width": 390}
  ]
}
```

- 结论：1280/390 两视口均断网 `navigator.onLine=false`、24/24 为 data:image 内嵌并逐一 decode 成功、外部链接 0、外部资源请求 0、无横向溢出（`viewport==width`）。

## 4. 去重与口径交叉校验

- 旧库基线：7,102 SHA / 1,793 URL / 4,738 dHash（扫描 6,335 图像文件；round1–6+index+form-pilot+主仓 01-evidence；排除并行未提交 round8/9 与本轮 archive）；本轮候选 37 幅（全部下载自 Wayback 存档图且可解码）。
- 候选决定：24 纳入 + 8 旧库同图/同字节 + 5 范围/载体排除 = 37。
- 旧库命中逐项核对：YNMINZU2020-01/04/06 与 round1 旧原件 SHA-256 同字节（周城新郎服/剑川金华新娘服/绕三灵服装）；YNMINZU2020-05 与旧索引 `culture.yunnan.cn` 2020-06-10 洱源腊坪白族新娘服同画面（dHash 5，并排目检同幅）；YNSOC2021-01/03/05/06 与 round3 宾川融媒 binchuan-11/04/10/14 同画面（dHash 0/0/0/3，并排目检同帧异压缩）；WL721779-10 页尾小图、HH739622-01 展讯海报、RMPL2024P2-01 玩具、RMPL2024P8-01 壁画、RMPL2024P9-01 巨幅作品按范围/载体排除。
- 身份/年龄/婚况/民族/支系逐图只录原注；未以外观推断；段银开图注绑定图04/05/06，年龄/婚况未注；省博展3图只按图注展签地名归周城/海东/上关；红河展讯4图仅展陈语境；云龙9图归云龙县层级；宾川2图归报道语境；周城扎染图01/07仅工艺/作坊教学语境。
- 严格净增 0、可发布净增 0；未创建正式验收记录、未改旧账、未重算矩阵格。

## 5. 复跑

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-archive-r8
python3 docs/atlas-collection-archive/build_report.py
(cat evidence/cache/atlas-collection-archive/verify_offline.js) | ego-browser nodejs
cp evidence/cache/atlas-collection-archive/report/offline-qa.json evidence/cache/atlas-collection-archive/offline-qa.json
cp evidence/cache/atlas-collection-archive/offline-qa.json docs/atlas-collection-archive/offline-qa.json
```

重建报告会更新生成时间与报告哈希；重建后须按上文重跑离线脚本并核对 `report-image-map.csv` 的内嵌哈希。图片/报告/页面快照与联系表均在忽略目录，不入库、不推送。
