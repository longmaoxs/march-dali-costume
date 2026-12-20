# 核验记录（第十轮官方名录与公开图文补证）

2026-12-20 CST。所有校验在本地完成；未推送、未改旧账。图片、页面快照、联系表、显示副本与单文件报告均在 Git 忽略目录 `evidence/cache/atlas-collection-round10/`。

## 1. 数据表完整性

| 文件 | 行数 | 校验 |
| --- | ---: | --- |
| `evidence.csv` | 49 | 42列对齐；`record_id` 唯一；唯一 SHA-256 49；唯一 dHash 49；`strict_delta`/`publishable_delta` 全0；支系计数：heqing-diannan 19、binchuan 8、yunlong-guanping 6、dali-yunnan 5、dali-shangguan 5、dali-zhoucheng 4、heqing 2；来源家族10个 |
| `image-delta.csv` | 49 | 20列对齐；与 evidence 记录/哈希/尺寸/字节一一对应 |
| `dedup.csv` | 219 | 18列对齐；`new-research` 49、`excluded-dup-old` 96、`excluded-dup-candidate` 6、`excluded-scope` 68（49+96+6+68=219）；每行含基线 SHA 命中标记、dHash 最近距离与最近旧文件（下载失败1条 `shida-dali-2024-12` 为空值并在 reason 注明） |
| `review.csv` | 219 | 17列对齐；49新逐图原注/边界/可见结构/复核方式；排除候选记原因 |
| `sources.csv` | 33 | 11列对齐；净新合计49（10条有净新+23条零净新/止点/官方名单文本路线）；文献合计44（与 literature.csv 逐家族一致） |
| `literature.csv` | 44 | 14列对齐；`AC10-L-01`–`AC10-L-44` 唯一；`source_id` 对齐 families；含官方名单/项目批次/止点/索引摘要说明 |
| `search-log.csv` | 28 | 9列对齐；逐路线公开状态、候选/页、净增、止点与换路；净增合计49 |
| `branch-scope.csv` | 36 | 10列对齐；36档沿用 round9 口径；本轮定向更新；净新合计49 |
| `people.tsv` | 26 | 16列；逐人姓名/性别/年龄/婚姻/村籍原注、村籍原文依据、级别、批次、项目、原注事实、公开图检索结果、同人同套线索、图-人绑定边界、授权状态、出处；所有 `source_refs` 均在 `AC10-L-01`–`44` 内 |
| `report-image-map.csv` | 49 | 10列；`original_sha256` 与原件/evidence 一致，`embedded_sha256` 与报告内嵌显示副本一致 |

## 2. 原件与报告哈希核对

- 49幅原件逐字节 SHA-256 与 `evidence.csv`、`image-delta.csv`、`report-image-map.csv` 的 `original_sha256` 全部一致：**49/49，0差异**。
- 报告内嵌显示副本（`report/display/<record_id>.jpg`）SHA-256 与 `report-image-map.csv` 的 `embedded_sha256` 全部一致：**49/49，0差异**；报告 HTML 中 `src="data:image/jpeg;base64,` 计数 **49**。
- 报告：`evidence/cache/atlas-collection-round10/report/atlas-collection-round10-report.html`，**6,562,627 字节**，SHA-256 `62b62cab16eafb6a59dc7eed85ee19183d8069e358d45bdd2abfe5cd397788bc`。
- `report-image-map.csv` SHA-256 `e69c769ac609edcb2cbdd5db676197087c7f80f8d80cbc95256e74c7d4c1072d`。

## 3. 离线双视口验收

- 脚本：`evidence/cache/atlas-collection-round10/verify_offline_run.js`（从 round9 复制；复制报告到新建空目录、Chrome CDP `Network.emulateNetworkConditions{offline:true}` 并 `Network.setCacheDisabled{true}`，对1280与390视口逐图 `img.decode()`）。
- 命令：

```sh
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("evidence/cache/atlas-collection-round10/report/atlas-collection-round10-report.html").resolve())) + "; const expectedImages = 49;")'
  cat evidence/cache/atlas-collection-round10/verify_offline_run.js
) | ego-browser nodejs
cp evidence/cache/atlas-collection-round10/report/offline-qa.json evidence/cache/atlas-collection-round10/offline-qa.json
```

- 回执（`evidence/cache/atlas-collection-round10/offline-qa.json`，任务 `图谱续核离线验收 offline-ZMGMxd`）：

```json
{
  "task": "图谱续核离线验收 offline-ZMGMxd",
  "checks": [
    {"onLine": false, "images": 49, "embedded": 49, "decoded": 49, "externalLinks": 0, "externalResources": 0, "viewport": 1280, "width": 1280},
    {"onLine": false, "images": 49, "embedded": 49, "decoded": 49, "externalLinks": 0, "externalResources": 0, "viewport": 390, "width": 390}
  ]
}
```

- 结论：1280/390 两视口均断网 `navigator.onLine=false`、49/49 为 data:image 内嵌并逐一 decode 成功、外部链接0、外部资源请求0、无横向溢出（`viewport==width`）。静态 HTML 中无 `href="http`（外链均为纯文本 span/code/td），运行时资源请求0。

## 4. 去重与口径交叉校验

- 旧库基线：8,558 SHA / 2,538 URL / 5,968 dHash（扫描11,427图像文件，dHash成功11,359，errors 3；含 round1–9、r7/r8 worktrees、索引 build、form-pilot、主仓01-evidence 及同级缓存；排除 round10 自身目录）。本轮候选219（含1条下载失败记录）。
- 候选决定：49纳入 + 96旧库同图/同字节/旧画面 + 6候选内部重复 + 68范围/低相关/相关推荐/下载失败 = 219。
- 候选内部重复6：`bc28-06`（同字节于 `bc-yihua26-06`）、`bc28-11`（同画面于 `bc-yihua26-09`，像素差0）、`yihua-ylwh-2026-01/02/03`（同字节/同图于云南网杨艺华稿）、`yihua-yn-2026-02`（同图于 `bc-yihua26-07`，保留1280×1920高清图）。
- 旧库同画面/同字节典型：`yihua-yn-2026-01/03` 与 round2 38d0/ca57（大理日报2026-06-02杨艺华稿）同画面异字节；`wang-2026-01/02/03` 与 round6 yd-wbx-02/05/04 同画面异字节；`bc-yihua26-05/10/14` 与 round8航拍/round2杨艺华同画面；`fufen-2026-01..12` 与 round8 yff-01..12 同字节；`cnr-ymc-2026` 7图与 round6 cnr-yz 同字节/同画面；`yl-dlzrm-2025` 11图与 round3 yunlongdali 同字节；`lmf-extra-01..12` 与 round9 同字节；`bc-huace-2026-01..32` 为 round4/8/9 旧图。
- 排除68典型：`shida-dali-2024-04` 证书文书（级别/批次已据正文与证书文字入 people/literature）；`shida-dali-2024-12` 下载失败0字节；`wang-2026-05` 为画作；`chinanews-dy-2026-02/03/05` 游客/博物馆场景；`baizu-cixiu-2024-02/03` 线轴/绣花包；`dalidaily-yzr-2025-01` 报纸版面全页；`zhaohuanzhen-2022-01/02` 风景/广场舞远景；`zhaobatuan-2017-01` 绣片作品；`bc28-07..10` 石臼/门锁/食物/石具；`bc28-12..55` 相关推荐/他稿配图；`bc-huace-2026-33..35` 广告/二维码/栏头；`yl-dlzrm-2025-01/02/20/21/22` 图标/广告/声明。
- 身份/年龄/婚况/民族/支系逐图只录原注：施达2000年生/男/邑头村/县级第八批2020-10（图注直接绑定3图）；赵新莲63岁/女/伙山村/已婚/与丈夫捕鱼近10年（图注直接绑定2图）；杨桃应55岁/女/已婚/辛屯街（图注直接绑定2图）；段银开1975.04生/女/已婚/周城村/国家级第五批；段树坤1973.12生/男/已婚/省级第六批；赵焕珍71岁/女/上曲江自然村（2018）与2022图注“省级非遗传承人”；杨艺华1980生/43岁/邑尾村/县级（仅图07同图另页图注绑定，其余不绑定）；刘丽琼45岁/女/施达学员干妈（仅作品署名“刘丽琼 绣”1图）；杨文焕/张岳芳/王秉秀/杨芝雄/杨美池/杨志瑞/杨富芬/李红桃/杨加爱/赵八团/张鸿林等本轮0净新，逐人原注入 `people.tsv`。不据外观推断民族、支系、年龄、婚况、性别；未题名人物一律留空并在 limits 注明。
- 官方名单逐项核对：中国非遗网段银开/张仕绅/白族扎染项目页；云南省第六批省级名单 PDF（PDFKit提取核对第337/514行）；云南省第七批省级名单通知+附件PDF（PDFKit提取核对07-1641/1642/1865/1866）；大理州第六批州级名单（政府公报PDF直链404，表行据公开转载微信检索，标注 verification）；大理州第八批省级拟推荐公示（腾讯正文仅公告，名单表未渲染；微信验证止点）；鹤庆县第十批县级推荐名单（微信验证，表行据公开检索摘要+新华网2026-10-07互证）；项目批次白族扎染2006/白族刺绣2009/白族服饰2022/甸南新娘装2005州级与2017省级。
- 授权边界：所有来源未见开放可分发许可；人物照无肖像同意；严格净增0、可发布净增0。微信验证页（委员风采/社会实践/赵八团/海东宣传/鹤庆第十批）、小红书登录墙、云南台云龙融媒详情页JS空壳“内容正在更新”、大理州政府公报PDF 404、鹤庆县政府2018赵焕珍同文空壳（已换路民族文化资源库镜像并注明）均按规则停止未绕、未登录、未付费、未联系机构。

## 5. 复跑

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-collection
python3 evidence/cache/atlas-collection-round10/build_dataset.py
python3 docs/atlas-collection-round10/build_report.py
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("evidence/cache/atlas-collection-round10/report/atlas-collection-round10-report.html").resolve())) + "; const expectedImages = 49;")'
  cat evidence/cache/atlas-collection-round10/verify_offline_run.js
) | ego-browser nodejs
cp evidence/cache/atlas-collection-round10/report/offline-qa.json evidence/cache/atlas-collection-round10/offline-qa.json
```

重建报告会更新生成时间与报告哈希；重建后须按上文重跑离线脚本并核对 `report-image-map.csv` 的内嵌哈希。
