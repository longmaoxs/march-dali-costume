# 验收记录 · 白族服饰局部形制研究 R11（290 幅）

验收对象：`build/atlas-form-round11/research-page.html`（单文件离线研究页，290 图全部内嵌）
验收方式：ego-browser CDP，`Network.emulateNetworkConditions {offline:true}` + `setCacheDisabled`，
把页面复制到 `build/atlas-form-round11/offline-*` 空目录副本后加载（验完即删），
在 **1280×900** 与 **390×900** 两个视口各跑一遍全量断言。
回执：`docs/atlas-form-round11/offline-qa.json` 与 `build/atlas-form-round11/offline-qa.json`（内容一致）。

## 一、结论

**通过（passed = true，failedReasons = []）**

| 断言 | 1280 视口 | 390 视口 |
|---|---|---|
| `navigator.onLine` | false（断网） | false（断网） |
| 页面图片数 | 290 | 290 |
| `data:image` 内嵌数 | 290 | 290 |
| 图片全部 decode 成功 | 290 | 290 |
| 非 data 源图片 | 0 | 0 |
| 外链 `[href]`（非 # 锚点） | 0 | 0 |
| `<a>` 元素 | 0 | 0 |
| 外部资源请求（performance resource） | 0 | 0 |
| 文档 scrollWidth / 视口 | 1280 / 1280（无横向溢出） | 390 / 390（无横向溢出） |
| 画面卡片 | 290 | 290 |
| 图片容器 `.img-stage` | 290 | 290 |
| 部位框 `.ann-box` | 507 | 507 |
| 框全部落在图片容器内 | 507 / 507 | 507 / 507 |
| 部位标签 `.ann-chip` | 2030 | 2030 |
| 观察表行 `.obs-row` | 2030 | 2030 |

交互断言（取框最多的画面卡片）：点部位标签 → 隐藏该类框 18/18、`aria-pressed=true`、对应观察行变暗 1/1；
再点一次复原；"隐藏本件全部框" → 18/18 隐藏、7 个标签全激活；"显示本件全部框" → 0 隐藏、0 激活、0 变暗。

报告本体：`20,575,895` 字节（约 19.6 MB），SHA-256 前缀 `cd77db9c38d90de1…`（完整值见回执）。

## 二、双视口人工看图复核

- 1280：标题区 6 个统计块一行排开；7 部位汇总表完整显示；卡片图片最大宽 640px，框覆盖层与图片边界对齐。
- 390：统计块折为两列，汇总表与观察表改为横向可滚动的块级表格，图片按容器宽等比缩放，框随图片同比例缩放（框用百分比定位，不再用固定像素），无横向溢出、无裁字。
- 断网状态：页面无任何 `http(s)://` 请求，脚本、样式、图片全部内联或本地系统字体。

快照留档（本机、不进仓库）：`build/atlas-form-round11/qa-1280.png`、`qa-390-top.png`、`qa-1280-item3.png`。

## 三、数据一致性

- 290 张原件副本逐字节 SHA-256 与 `docs/atlas-collection-round11/evidence.csv`、`atlas-index-v2b/image-ledger.csv` 对应行比对，**290/290 一致，0 mismatch**（生成器内置双校验，不符即中断）。
- 观察条 2030 = 7 部位 × 290 幅，无缺行；`status` 计数：可见 907 / 部分可见 267 / 不可见 856。
- 像素框 507，落于 190 幅画面；`crops-index.csv` 507 行，含像素坐标、归一化坐标、裁剪文件相对路径与裁剪 SHA-256。
- `sources.csv` 10 行；`new_fetch_in_batch` 全部为 0。

## 四、已知偏差与仍缺项（写下来，不用模糊话盖掉）

**框精度**

1. 框是"部位候选区"，用面部锚点 + 比例带推出来的，**非量测**；抽样目检 8 轮，头部/领襟命中较好，袖区与下摆存在 ±10–15% 画幅级偏移，个别框会偏到相邻部位（例如袖区框偏到领襟）。
2. 单一画幅里 `belt / apron / back` 只在 6 幅四格上出框。原因：这三类在单人照里既常被遮挡又常在画幅外，硬推框会指向错误对象，故按规则留空，仅在 `box_note` 写明"面部锚点定位误差过大，留空"。
3. 86 幅群像/场景远景不置框（人物尺度不足，框无法锁定单一人物单一部位），只留可见性判定。
4. `hem` 仅 7 个框：多数画面在腰腹处截断，下摆确实不在画幅内。

**仍缺项（本批做不到、也没硬凑）**

1. **背面结构与拼缝**：290 幅里纯背面 4 幅、四格背格 6 幅，其余全无背视；拼缝走向、里布、缝线密度一律留空。要补只能新拍，本批禁止。
2. **系带与腰带的带长/带宽/结法**：可见 10 幅、部分可见 102 幅，均被外衣或手臂遮挡，只能记"见带身一段/见结"。
3. **围腰的系法与内里**：可见 21 幅，全部只见正面片或缘饰。
4. **袖里、袖山、接袖结构**：无一张照片能露出，全部留空。
5. **开衩的有无**：156 幅下摆不可见，判定不了开衩；其余可见者也只能见缘口，不能判"是否开衩、开几处"。
6. **颜色与纹样的原文依据**：10 个来源家族的原文没有逐图颜色/纹样文字（只有专辑题名与图序），因此颜色纹样只能是目视描述，`color_pattern_basis` 一律"原文未注"。这是本批最大的证据缺口，且**无法靠本批来源补上**。
7. **4 幅服饰不可辨**（`gyhq-024 / gyhq-032 / gyx-014 / gyx-015`，现代便服）：7 部位全 0，仅登记不解读。

**未做且不属本批范围**：支系/村籍/年龄/婚况判定、绝对尺寸换算、可发布图输出、任何机构沟通与图片推送。

## 五、复验命令

```bash
/usr/bin/python3 docs/atlas-form-round11/build_report.py
/usr/bin/python3 -c 'import json; from pathlib import Path; print("const reportPath = " + json.dumps(str(Path("build/atlas-form-round11/research-page.html").resolve())) + "; const expectedImages = 290; const expectedItems = 290; const expectedStages = 290; const expectedBoxes = 507; const expectedObservations = 2030; const expectedEvidenceRows = 2030; const qaOutPath = " + json.dumps(str(Path("build/atlas-form-round11/offline-qa.json").resolve())) + "; const docsQaOutPath = " + json.dumps(str(Path("docs/atlas-form-round11/offline-qa.json").resolve())) + ";")' | cat - docs/atlas-form-round11/verify_offline.js | ego-browser nodejs
```
