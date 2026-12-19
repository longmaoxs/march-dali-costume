# 图谱二轮与存量复核

从索引 `86aa6e3` 续接。固定原基线清单，另建续核输出。二轮来自采集 `e17bd1d`，首轮复判来自采集 `ef804ae`，存量复核来自形制试点 `51bfd84`，金华第八批来自 `83d921e`。图片、报告及含逐条出处的生成表存于本地忽略目录。

| 口径 | 基线 | 续核 | 变化 |
|---|---:|---:|---:|
| 输入观测 | 1,188 | 1,228 | +40 |
| 素材—支系关联 | 990 | 1,023 | +33 |
| 素材键 | 915 | 948 | +33 |
| 同画面复核后的索引单位 | 901 | 924 | +23 |
| 独立画面索引键（含候选、插画、展陈） | 743 | 752 | +9 |
| 研究／候选索引单位 | 251／544 | 292／526 | +41／−18 |
| 严格／可发布 | 18／0 | 18／0 | 0／0 |
| 全矩阵格／严格缺口队列 | 5,396／3,110 | 5,429／3,110 | +33／0 |

- 二轮相对固定全库查得 16 个新画面、13 个新来源家族、11 条新文献。校验来源页与媒体入口、原始哈希、人工 `view_id` 和旧 dHash。现有索引的缺图及找不到母图的候选可能漏掉深裁切或旧转载。凯里组图与策展记合并为一个活动家族。九河街子天、银桥西城尾、苍洱婚韵是 3 个旧家族，保留 9 条旧图观测。平女摄九河头饰来自另一采拍链。
- 二轮 9 个指定目标格从未证进入研究。宾川老年、老年正面、老年斜侧、中年斜侧、腰带共 5 格，九河头饰 1 格，挖色领褂、内层、围腰 3 格。全矩阵另展开年龄、人口未知、部件等观测形成的格。凤羽论文整页留在其文献条目下。两张报纸各有一个原始 JPEG 对象与一个 RGB 展示副本，原件及展示哈希分别校验，各计一幅。
- 周城候选／研究从 120／22 到 114／24，甸南从 117／22 到 106／31。7 组旧候选重复刊载或裁切合并，另 3 张异字节重取刊载件并回同一旧画面。10 幅存量图成为研究补证，新增的 AF-201 是文字观察。两支各核清 2 个家族，保留 1 个既有甸南展样家族，发现新刊载页及新画面均为 0。243 条读片观测中，220 条母图未核或缺图，AF-120–122 仅见馆卡。筛选意见保留在逐条复核表。
- 采集首轮复判保留 47 条观察。关坪冬至刊载件按研究插图记录，独立静态摄影出处待核。银桥拼图撤回坎肩及腰带细节。已有 5 对异字节同画面、4 对原始 SHA 相同的旧关联回列至差异表。
- 金华重新运行固定记录与机器审计，18 张通过审计，人物 13、鞋类部件 5、可发布 0。E-LJ017 与 E-LJ018 使正式文献由 5 条／4 家增至 7 条／6 家。金华技术和专业配额以及完整包仍未达标。F99 至 F118 的 20 组候选、文字入口及跨支系对照保留原处置，在独立追源表中可查。

[按可画范围排序的补证表](atlas-continuation-priorities.csv)随报告内嵌，逐路线列来源 ID、可见结构、禁推项、可画范围、已查入口和下一取证点。优先取甸南现成样件的反面及固定点，再查周城三条背面馆卡、萂村童帽实物和挖色原件。实际婚礼双方、少年男、少女、婚后和老年仍分别锁定具名原图、原文或同人同套的可见视角。正式开画沿用项目形制门禁。

## 复跑

在索引工作区根目录执行。沿用 PyYAML、Pillow 和本地三个交接工作区。最后一条验证命令读取指定版本的便携报告，以逐图嵌入哈希验证展件及附页。

```sh
python3 system/tools/atlas_index/build.py \
  --main /Users/louis/project/march-dali-costume --workspaces .. \
  --exchange ../atlas-collection --exchange ../atlas-form-pilot \
  --revisions docs/atlas-index-revisions.json --out build/atlas-index-continuation-baseline
python3 system/tools/atlas_index/build.py \
  --main /Users/louis/project/march-dali-costume --workspaces .. \
  --exchange ../atlas-collection --exchange ../atlas-form-pilot \
  --revisions docs/atlas-index-revisions.json --continuation --out build/atlas-index-continuation
python3 system/tools/atlas_index/verify_continuation.py \
  --baseline build/atlas-index-continuation-baseline --out build/atlas-index-continuation \
  --workspaces .. \
  --round2-report ../atlas-collection/evidence/cache/atlas-collection-round2/portable-verified.eu8kmp93/report-portable.html
python3 -m unittest discover -s system/tests -p test_atlas_index.py -v
```

`build/atlas-index-continuation/` 内的 `evidence-delta.csv` 逐项记录新旧出处、字节与画面关系、研究升级和缺原件。 `coverage-delta.csv`、`matrix-delta.csv` 对照统计与逐格状态。 `round2-branch-scope.csv` 保留采集方对目录各档的原范围。 `stock-review.csv`、`missing-originals.csv`、`search-history.csv` 及 `jinhua-batch08-*.csv` 用于避免重复搜。 `continuation-regression.json`、`jinhua-gates.txt` 和 `offline-qa.json` 保存运行结果。

`research-report.html` 是本地单文件。浏览器验收先复制到空目录，启用断网与缓存禁用，再验证 27 个内嵌图逐一解码、外链和外部资源请求均为 0。使用 ego-browser 时，以下命令将工作区内的绝对路径传入验收脚本。

```sh
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("build/atlas-index-continuation/research-report.html").resolve())) + ";")'
  cat system/tools/atlas_index/verify_offline.js
) | ego-browser nodejs
```

本地实跑中，两次续核的 45 份输出逐字节一致，原索引的 5 份观察、素材、矩阵、覆盖和失败表与重跑基线逐字节一致。11 项索引单元测试通过，原基线的 24 个读图失败事件数维持原值。断网检查覆盖 1280 和 390 像素两种视口，均无页面横向溢出。
