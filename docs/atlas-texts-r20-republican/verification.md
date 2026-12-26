# verification · atlas-texts-r20-republican

本轮校验全部由 `build_report.py` 机械执行，输出 `qa.json`（`status: PASS`，`issues: []`），下面是逐项凭据。

## 一、结构与主外键

| 表 | 数据行 | 列 | 主键唯一 | 外键 |
| --- | ---: | ---: | --- | --- |
| sources.csv | 16 | 13 | ✔ `source_id` | — |
| articles.csv | 24 | 15 | ✔ `article_id` | `source_id` → sources ✔ |
| passages.csv | 12 | 25 | ✔ `passage_id` | `source_id` → sources ✔ |
| criterion3.csv | 12 | 11 | ✔ `c3_id` | `passage_id` → passages ✔ |
| place-mapping.csv | 16 | 9 | ✔ `pm_id` | `passage_id` → passages ✔（4 条 `unknown` 挂在 RP11／RP06） |
| illustrated.csv | 11 | 10 | ✔ `ill_id` | `source_id` → sources ✔ |
| republican-vs-now.csv | 10 | 8 | ✔ `cmp_id` | `republican_ref` → passages ✔ |

`csv` 全部以 `\n` 结尾（`lineterminator='\n'`），无 CRLF 警告。

## 二、原文回查（12 段）

规则：去掉空白后，`quote_verbatim` 必须是 `raw/` 内对应原件正文的子串；遇 `……` 分段核；`translation_zh` 不参与回查。

| 段落 | 原件 | 结果 |
| --- | --- | --- |
| RP01 斯诺 1931 | `snow_kmgov.html` | pass |
| RP02 斯诺（小脚绣鞋） | 无（原页 404，仅快照） | **no-raw** |
| RP03 老舍 1941 | `laoshe_sohu.html` / `laoshe_plain.txt` | pass |
| RP04 老舍（族称） | 同上 | pass |
| RP05 许烺光 1948 | `hsu_via_sachina_snapshot.txt` | pass |
| RP06 许烺光（九村） | 同上 | pass |
| RP07 费子智 1941 | `fei_slzhongdu.html` | pass |
| RP08 费子智（民家的家） | 同上 | pass |
| RP09 大理地理志略 | `dali_two_snapshots.txt` | pass |
| RP10 云南大理风俗谈 | 同上 | pass |
| RP11 1934 边民调查 | `jiang_1934_snapshot.txt` | pass |
| RP12 老舍（官话／民家话） | `laoshe_plain.txt` | pass |

11 pass + 1 no-raw。RP02 已在 `passages.csv` 的 `notes` 里写明“原页 404，仅检索快照，不作缠足判据”，所以在 `criterion3.csv` 里只给“部分（3/4）”，不进合格计数。

## 三、原件哈希（前 16 位）

```
2c050bb69ff6c46d  33609  snow_kmgov.html
d94ae9aaa4c80734  32565  laoshe_sohu.html
55993354c8307a5d  14582  laoshe_plain.txt
4cba5cc0d107afda  71105  minsu_toc_blog.txt
99fae8043efb95d4  51474  fei_slzhongdu.html
58aa294985ddb324    970  hsu_via_sachina_snapshot.txt
bcfa79e8be96701b    654  jiang_1934_snapshot.txt
631141ef474ea0cb    751  dali_two_snapshots.txt
e9b92d14ad49eb89   1635  periodical_toc_snapshots.txt
```

`raw/` 目录本身在 `.gitignore` 内（`evidence/cache/`），只作本地凭据，不进仓库。

## 四、与 r16 的去重

- RP05（许烺光“男女均身穿汉族服装，三十岁以上缠足裹脚”）与 r16 `TX16-24` 同源同句，`net_new = 0`，只作对照与矛盾链的支点，不进净新计数。
- RP01／RP03 等 11 段在 r16 的 `passages.csv` 中无同句（r16 民国期刊为零收获，专著层只到《祖荫下》一条）。
- 净新段落 = 11；**净新图幅 = 0**（`illustrated.csv` 11 条全为重复件或转载图注）。

## 五、硬约束自检

| 约束 | 实际 |
| --- | --- |
| `strict` 全 0 | passages 12 行 `strict` 均为 0 ✔ |
| `publishable` 全 0 | 12 行均为 0 ✔ |
| 只用 `evidence_grade` | 分布 B 6 / C 3 / D 3；无自造等级 ✔ |
| 只计净新 | RP05 net_new=0，其余 11 段 =1；合计 11 ✔ |
| 不推送 | 本轮未 `git push`（任务明写不推送）✔ |
| 不联系机构 | 无邮件、无表单、无电话 ✔ |
| 不登录、不绕墙 | 大成／cnbksy／CADAL／NLC／省图／CNKI 一律停在登录墙外 ✔ |
| 地名不硬套 | 4 行 `unknown`（九村、上甸中类、蒙化、浪穹）✔ |
| 矛盾不裁 | 缠足三方原文并列于 `republican-vs-now.csv` C05 ✔ |

## 六、双视口验收

Chrome for Testing 无 headless shell 时改用系统 Chrome 无头渲染（`/Applications/Google Chrome.app/Contents/MacOS/Google Chrome --no-sandbox`），`file://` 加载本地 `report.html`：

| 视口 | innerWidth | scrollWidth | clientWidth | 页高 | 表数 | 横向溢出 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1280×900 | 1280 | 1280 | 1280 | 6486 | 6 | 无（sw = cw） |
| 390×844 | 390 | 390 | 390 | 10034 | 6 | 无（sw = cw） |

窄屏下宽表在容器内横向滚动（`table{min-width:660px}` + `.scroll{overflow-x:auto}`），页面本身不产生横向滚动条。

截图：`evidence/cache/atlas-texts-r20-republican/report/report-1280.png`、`report-390.png`（整页）。

## 七、来源可达性复核（逐条）

| 来源 | 状态 | 依据 |
| --- | --- | --- |
| 昆明市文联网（斯诺中译） | 可读 | HTTP 200，正文含“民家族”“裹腿”原句 |
| 搜狐（老舍《滇行短记》） | 可读 | 正文含第（二十五）节喜洲段 |
| 豆瓣／QQ阅读（同篇重印） | 可读 | 与搜狐版逐字一致（抽样比对 12 处） |
| 三联中读（费子智《五华楼》中译） | 可读 | 含鱼潭会长段与照片图注 |
| sachina.edu.cn（许烺光 PDF） | 快照 | PDF 直下 30s／60s 超时，仅得检索快照，标 snapshot-only |
| 国图社《民俗》周刊影印总目（博客转录） | 可读 | 31,901 字符总目，云南条目 6 条 |
| 云南省图书馆《云南地方期刊目录》 | 可读 | 西南边疆 15 册馆藏号 3/1011 |
| 大成老旧刊 | 需机构权限 | 检索即跳登录，停 |
| 全国报刊索引 cnbksy | 需机构权限 | HTTP 412 |
| CADAL | 需机构权限 | 302 跳登录 |
| 国家图书馆 民国期刊／数字方志 | 需机构权限 | 读者卡登录 |
| CNKI／万方／读秀 | 需机构权限 | 机构 IP；只读公开论文页脚注 |
| archive.org | 不可达 | 20s／25s 连接超时（curl 000） |
| 《大理县志稿》民国六年铅印本 | 未读 | 仅见商业站（487.8MB／¥10／10 文） |

## 八、止点（写清停在哪里，不假装读过）

1. 期刊全文层：10 种刊报只核到总目／篇目，除《滇行短记》外无一篇读到全文；西南边疆 3 期以上的正文、语史所周刊 129–132 合刊正文均在馆藏墙内。
2. 方志层：《大理县志稿》民国铅印本未取得；《新纂云南通志》1949 年 NLC 扫描件在 Commons 有 PDF，但民族风俗卷号未定位，未采用（且属旧志层，净新≈0）。
3. 专著层：《大理地理志略》《云南大理风俗谈》只见 2021 年论文转引，版本页次待核，grade 只能 D。
4. 图版层：本轮无新图幅；`illustrated.csv` 的 11 条要么是 r14/r15 重复件，要么是转载者自加图注。
5. RP02 无原件，永久标 `no-raw`，不进判据③合格数。
