# verification · atlas-texts-r20-ethnographic-survey

机械校验由 `build_report.py` 执行，输出 `qa.json`（`status: PASS`，`issues: []`）。下面是逐项凭据。

## 1. 结构与主外键

| 表 | 数据行 | 列 | 主键 | 外键 |
| --- | ---: | ---: | --- | --- |
| `survey-sources.csv` | 11 | 15 | ✔ `source_id` | — |
| `by-county-section.csv` | 26 | 13 | ✔ `sec_id` | `source_id` → survey-sources ✔ |
| `passages.csv` | **0** | 19 | —（无行） | — |
| `vs-modern.csv` | 7 | 11 | ✔ `cmp_id` | `vintage_side_ref` 内 `BSxx` → by-county-section ✔（7 行共 11 处引用全部命中） |
| `no-access.csv` | 17 | 7 | ✔ `na_id` | `source_id` → survey-sources ✔（含 `ES01–ES04` 区间展开后逐个核） |

五个 CSV 全部 `CRLF = 0`、文件末有换行、UTF-8。

## 2. 纪律闸门（build_report.py 内硬判）

| 闸门 | 结果 | 说明 |
| --- | --- | --- |
| `access_status` 取值合法 | PASS | 只允许 能读正文／只有目录／无／付费／需注册 |
| “不可读正文的源不得有已读小节” | PASS | 11 个源全不可读，26 个小节 `body_status` 全为“未读” |
| `strict` / `publishable` 必须为 0 | PASS | `passages.csv` 0 行，规则无对象，保持 0 |
| `verdict` 取值合法且不得裁“一致／不一致” | PASS | 7 行全为“未能比对”；机械禁止在无原句时判一致/不一致 |

## 3. 目录级事实的回查

| 事实 | 写入位置 | 核对源 | 结果 |
| --- | --- | --- | --- |
| 四辑出版年 1983 / 1987 / 1991 / 1991 | ES01–ES04 | 国学大师丛刊书目页 + 北大医学部／山西医科大／广西艺院／盐城幼专 OPAC | 一致 |
| 一辑 7 篇、二辑 6 篇、三辑 22 篇 | ES01–ES03 | 三家 OPAC 的“目录”页（逐篇目抄录） | 一致 |
| 二辑有“洱源县西山地区白族习俗调查·三 服饰和婚姻” | BS07 | 广西艺院 OPAC 目录页（与玉溪师院、盐城幼专三处互证） | 一致 |
| 三辑有“勒墨人·四 物质生活”“周城镇·四 习俗” | BS12 / BS13 | 盐城幼专 OPAC 目录页 | 一致 |
| 州志卷九“白族·第四节 生活方式·一 服饰 = p.91–92” | BS23 | dfz `getBookInfoByBookId?bookId=new100182` 返回的 `pageNum` 字段（正文页 92 起、下一节“二 饮食”= 93） | 一致 |
| 州志卷九 totalPage = 664、出版时间 2001-03 | ES10 | dfz `bookShelf/read` 返回字段 | 一致 |

页码来源是平台字段而非目视书页，已在 `by-county-section.csv` 的 `notes` 里写明“目录与页码已确证；正文页图 403”。

## 4. 可达性探测（HTTP 级）

详见 `raw/probe-log.txt`，摘要：

```
dfz  /api/record/pageAndCatalogInfo/getBookInfoByBookId?bookId=new100182   200 309067B
dfz  /api/record/bookShelf/read?bookId=new100182                           200  71190B（无正文、无 pageUrl）
dfz  OSS 页图 5 种路径写法                                                  403 ×5
dfz  /api/readRight/path/new100182                                          500
chaoxing /search                                                           404
duxiu /search                                                              204
docin  检索                                                               204
doc88  检索                                                               302 → 用户主页
book118 检索                                                              200，全部下架
wenku  检索 / gsearch api                                                 200 SPA / 302 跳登录
kongfz 详情页                                                             200，图=站标占位
lscangku                                                                  200，¥10 付费
archive.org / hathitrust / googleapis                                     000 ×3
```

## 5. 双视口验收（1280 / 390）

```
1280: tables=5 images=0 broken=0 small=0 scrollWidth=1280 clientWidth=1280 height=5666
 390: tables=5 images=0 broken=0 small=0 scrollWidth=390  clientWidth=390  height=10949
PASS 1280/390
```

- 横向溢出：两档 `scrollWidth == clientWidth`，页面本身不撑破。
- 宽表（15 列）在 390 档由容器横滑承载；已裁 390 顶部 1500px 目视，标题、KPI、表头均正常，无重叠、无截字。
- 本页无图片元素，故“图片最小宽度 ≥400px”一条不适用（`images=0`）。
- 截图：`qc/report-1280.png`（1280×5666）、`qc/report-390.png`（390×10949）、目视裁剪 `qc/crop-1280-top.png`、`qc/crop-390-top.png`。
- 浏览器：本机 Google Chrome（Playwright `channel="chrome"`，headless）。

## 6. 原件哈希（前 16 位）

```
b3ad30ef5733cc8f  309067  raw/dfz_bookinfo_new100182.json
88be2b6ce29043ca   71190  raw/dfz_read_new100182.json
35e73d9906ff03f9    3527  raw/probe-log.txt
bcd47f23cb578414   20882  report.html（构建产物，随 CSV 变化）
```

## 7. 与上游的关系

- 未修改任何上游表（`00-standards/`、`01-evidence/`、`02-form/` 全无 diff）。
- 本轮 0 段，故无与既有 `passages.csv` 的去重对象；净新段落 = 0，净新图幅 = 0。
- 唯一与上游相接的引用是项目既有 `01-evidence/.../E-L002`（2010s 期刊），只作为“转述层”在 `vs-modern.csv` 的 VM03 里被点名，不升格、不替代。
