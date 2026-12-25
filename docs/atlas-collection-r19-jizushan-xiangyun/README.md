# atlas-collection-r19-jizushan-xiangyun

宾川鸡足山朝山会、宾川平川观音会、祥云禾甸／米甸白族村、弥渡密祉元宵灯会与寅街／红岩赶街的**大面积图片采集（不绘图）**。范围按乡镇铺开：

- **宾川县鸡足山镇**：朝山会（农历正月与二月朝山、香客队伍、朝山调乐队）、沙址村与寺前村的白族香客服饰、白荡坪村本主节
- **宾川县平川镇**：盘谷村（观音寺）二月十九观音会、打歌盛会；州城镇各村本主节（本轮仍 0）
- **祥云县禾甸镇**：大营村（七宣）、新兴、茨芭；**米甸镇**：四方街与各村（本轮仍 0）
- **弥渡县密祉镇**：密祉街（镇区花灯广场）、文盛街村、八士村、兴隆村的元宵灯会与花灯班子；**寅街镇**赶街、**红岩镇**栽秧会（本轮仍 0）

场合覆盖：正月／二月朝山、香客队伍、朝山调、本主节（敬本主／接本主／耍龙／打霸王鞭／打跳）、二月十九观音会与打歌盛会、元宵灯会（灯班出灯、舞龙舞狮、大场）、赶街与栽秧会（后者未取得村图）。

- 基线判重：`atlas-index-r2/docs/atlas-index-v2b/image-ledger.csv` 与同仓 `atlas-collection` / `atlas-archive-r8`（含 **r18-binchuan-xiangyun-midu 同县域 114 幅**）/ `atlas-evidence-index` / `atlas-texts-r8` / `atlas-overseas-r8` / `atlas-form-pilot` 全部 CSV —— 合并 **18,540 SHA256 / 15,231 dHash / 9,114 URL**。判重规则：SHA 全同即重；dHash64 汉明距 **≤6** 亦判重。批内互比，同批同图（SHA 相同）只留一件。
- 判定：`strict_delta` 与 `publishable_delta` **一律 0**；证据强弱只用 `evidence_grade`（A/B/C/D）；权利一律 `internal-only`。
- 纪律：不推送、不联系机构、不登录、不绕墙；无原文村籍依据的图像不入册，不以镇区图充村图、不以邻村图充本村。
- 缺证据写缺：年龄、婚况、族属一律 `未注`，不推断。

## 结果

| 指标 | 值 |
| --- | --- |
| 净新幅数 | **47**（A 4 / B 29 / C 13 / D 1） |
| 目标格 | 18（9 个有图格 + 9 个仍 0 格） |
| 已回填格 | **9** |
| 仍为 0 的格 | 9（逐格写明原因，见 `gap-fill-report.csv`） |
| 候选判重 | 223 件 → 纳入 47、排除 176（prior-sha 31、prior-dhash 13、batch-dup 29、no-dress 102、out-of-scope 1） |
| strict / publishable | 0 / 0（全部 internal-only） |

按乡镇：鸡足山镇 21 幅（5/5 格有图）、平川镇 13 幅（1/1）、密祉镇 13 幅（3/3）。

按场合：**朝山会 8**（寺前村 7 + 沙址村香客队伍 1）、**本主节 13**（沙址村 5 + 寺前村 1 + 白荡坪村 7）、**观音会与打歌 13**（盘谷村观音寺）、**元宵灯会 13**（密祉街 8 + 文盛街村 4 + 八士村 1）。

仍为 0 的村：**祥云禾甸大营村／新兴村／茨芭村、米甸镇各村**；**宾川州城镇各村、平川镇除盘谷村外各村**；**弥渡密祉兴隆村、寅街镇各村、红岩镇各村**。

## 表清单

| 文件 | 内容 |
| --- | --- |
| `evidence.csv` | 47 条入册证据（原文摘句、村籍依据原文、构件、视角、着装状态、判读备注、权利、双指纹、等级、场合格） |
| `image-delta.csv` | 47 条净新增量（`net_new=1`，strict/publishable 均 0，附原图注与村籍原文依据） |
| `dedup.csv` | 223 件候选全量判重（纳入 47 + 排除 176） |
| `review.csv` | 47 条复核（服饰可见度、年龄婚况"未注"、strict/publishable 判定、裁决） |
| `sources.csv` | 9 个入册来源族（作者／媒体／日期／抓取方式） |
| `literature.csv` | 5 条文本依据（不计幅，含 1 条 blocked、1 条已去重） |
| `search-log.csv` | 30 条检索/抓取记录（含 5 条被拦：头条反爬 2、州政府站、宾川县政府站、光明数字报） |
| `coverage.csv` | 9 行乡镇×村×场合格的回填矩阵 |
| `gap-fill-report.csv` | 9 个仍 0 格的逐格原因 |
| `build_report.py` | 离线报告构建器（读本目录 CSV + `report/thumbs/`，输出 `report/index.html` 与双视口验收页） |
| `handover.md` / `verification.md` | 交接与验收 |

## 复现

```bash
cd docs/atlas-collection-r19-jizushan-xiangyun
python3 build_report.py                      # 读 CSV + thumbs，生成 report/index.html 与 _v1280/_v390 验收页
```

重算指纹与判重：`build/atlas-collection-r19-jizushan-xiangyun/` 内 `mkbaseline.py`（合并 18,540 SHA / 15,231 dHash / 9,114 URL 基线）、`core.py`（fetch/read/img_seq/download/sha256/dhash/nearest_base）、`grab.py`（抓页＋下载＋判重）、`sheet.py`（contact sheet）、`gen.py`（`evidence.csv` / `image-delta.csv`）／`gen2.py`（`dedup.csv` / `review.csv` / `sources.csv` / `literature.csv` / `search-log.csv`）／`gen3.py`（`coverage.csv` / `gap-fill-report.csv`）。`build/` 与 `docs/*/report/` 均被 `.gitignore` 忽略。

## 已知局限

- **祥云全境 0 幅**：禾甸大营村 r18 已收 16 幅刺绣与节庆图，本轮公开页未见新增；新兴村仅桃花节（头条反爬）；茨芭村仅 2026-12 院坝会一图（搜狐原图未过源校验）；米甸两张火把节图 dHash 距基线 3 bits，属 r18 同图。
- **宾川州城 0 幅**：r18 已收州城村 11 幅，本轮检索回落到大营镇萂村与春节活动表，无村级新图。
- **平川镇除盘谷村外 0 幅**：本轮新增集中在观音寺（盘谷村木鱼山麓），其余行政村未见带村名的服饰图。
- **弥渡兴隆村 0 幅**：2025 年灯会 18 支灯班名单含兴隆村灯班，但公开报道图未标注该村，只有名单文字。
- **寅街、红岩 0 幅**：寅街仅游记式集市图（无服饰构件）；栽秧会公开图文主体在大理／洱源／剑川，弥渡红岩未见村级栽秧会图像。
- **3 条记录无逐图注**：页面正文有叙述但图无单独图注，已在 `limits` 字段写明"该图无逐图注，正文见 source_url"。
- **八士村 1 幅为角色扮装**：S09-06"大脚婆"为灯班角色扮演，`limits` 已注明非日常民族服饰。
