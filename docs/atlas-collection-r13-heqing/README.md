# 鹤庆县域白族服饰 · 公开来源采集与净新核算（r13）

本轮是**采集轮**，不是绘图轮：只做公开来源的大面积取证、逐图登记、与旧账去重、净新/可发布分列。采集日 2026-12-24。
形制尚未定稿，按项目固定顺序（先收集证据 → 再定形制 → 形制确定后才绘图），本轮**不产出任何绘图成果**。

## 一、范围

鹤庆县域九个镇/村单元，外加两类场地型场合：

| 镇/村 | branch 取值 | 本轮净新 |
|---|---|---|
| 松桂镇 | `heqing-songgui` | 0（仍为 0） |
| 六合彝族乡 | `heqing-liuhe` | 0（仍为 0） |
| 中江镇 | `heqing-zhongjiang` | 0（仍为 0） |
| 金墩乡（甸南） | `heqing-jindun` | 8 |
| 朵美乡 | `heqing-duomei` | 0（仍为 0） |
| 黄坪镇 | `heqing-huangping` | 0（仍为 0） |
| 辛屯镇 | `heqing-xintun` | 0（旧账已有 5 条，本轮无净新） |
| 草海镇（新华村/银匠村） | `heqing-caohai` | 11 |
| 鹤庆县城（云鹤镇） | `heqing-countytown` | 3 |
| 未定位（原文未注村名） | `heqing-unlocated` | 2 |

场合侧线：新华村银饰锻制（银匠劳作、器物特写）、月亮街田野音乐会与第三届银都鹤庆文化艺术周、草海荷花季、群众文艺暨云南舞蹈大家跳、街市赶集与购衣、刺绣陈列与代表作展示、田间日常、手工白棉纸抄纸。马耳山（杜鹃花海/采花节）与草海湿地耍海节只取到风景性、场合性来源，**未取得可读服饰主体**，已在 search-log 与 dedup 中如实记为 0，不以"节庆"名义凑数。

来源类型铺开：县融媒与文旅公开页（鹤庆融媒转载、风花雪月网 dlzrm.cn、大理文旅）、州媒体公开报道（大理日报、云南网、云南日报）、公开摄影图集（大理文旅刺绣图集、今日头条号马雯拼贴）、非遗与传承人公开图文（云南网月亮街、央广网银匠）、公开学术/田野文本（Jim Goodman《Unexplored Lijiang: Heqing》）、公开临展与馆藏图文（昆明信息港白族服饰精品展）、县政府与州政府纯文本页。

## 二、结论（严格口径）

- **净新 24 幅**（strict-only，旧库 SHA-256 / 64 位 dHash 全部不命中）。
- **可发布 0 幅**：13 个来源族均未声明开放许可，含党报"未经授权不得转载"版权页；本轮一律 `internal-only`，不推送、不转载、不对外分发。
- **旧库同图/近似 13 幅**（计入命中但不计净新）。
- **排除 92 幅**：`exclude-no-dress` 63、`exclude-scope` 22、`exclude-dup` 6、`exclude-dup-misattrib` 1。
- 24 幅落点：草海 11、金墩（甸南）8、县城 3、未定位 2。

**仍为 0 的镇村 5 个：松桂、六合彝族乡、中江、朵美、黄坪。** 其中两条需要单独记住：

1. **六合彝族乡不是"没材料"，而是材料不属于白族**：公开可得的服饰影像全部是彝族支系"白依人"火草衣（人民网/云南网/云南日报 2026-11 图组 8 幅），与 `atlas-collection-round6/originals/baiyi-*.jpg` 逐一 dHash=0 同图，round6 已判 `excluded-scope`。本轮沿用该口径，六合白族服饰仍记 0，并留痕防止"外观像白族就并入白族"。
2. **松桂只有文字、无图**：Jim Goodman（destinationlijiang.com，2020-04-17）明确记"松桂妇女进城赶集，除头饰外与县城相同；老幼皆戴大号黑色圆贝雷帽，左檐缀宝石星状饰"，与县城"灰色毛式宽檐帽"形成明确区分；美篇（2023-09-30）另记龙珠村"尖尖帽"（蓝布包头＋白丝线镶边＋包尖髻＋尖角蝴蝶）。两处均为文本，未见可直取的公开图（美篇为 SPA，`IMG=0`）。

## 三、口径纪律（写进表里的硬约束）

- 缺项不写：作者、媒体、日期、原图注、授权状态，原文没有就留空或注明"原文无逐图图注"，不补写、不推测。
- 不推断年龄、婚况、族属。人物只记原文可读的形制与场合；族属以原文表述为准（如"白族服饰"三类并列表述时，按形制判读并在 `identity_basis` 写明依据）。
- 村籍以原文为准，原文未注村名则落 `heqing-unlocated`，不据"某某乡人"反推村名。
- 只计净新：净新与可发布两列分开，可发布为 0 时净新照记但不得混入可发布。
- 图片只进 Git 忽略目录 `build/atlas-collection-r13-heqing/images/originals/`；不推送、不联系机构、不登录、不绕墙。

## 四、交付物

| 文件 | 行（不含表头） | 列 | 说明 |
|---|---|---|---|
| `evidence.csv` | 24 | 42 | 逐图证据主表，沿用 round7 schema（record_id…quote、branch/locality/era/kind、sha256/local_path、person_or_object、gender/age/marital_status、role/occasion/parts/view/wear_state、rights/status/limits、published_at/pixel_size、prior_*、detail_review、family_id/item_no/item_title/caption/source_media_url/attribution/identity_basis/sha_dhash/bytes/source_credit/decision/strict_delta/publishable_delta） |
| `image-delta.csv` | 24 | 20 | 净新拆解（与 evidence 一一对应） |
| `dedup.csv` | 116 | 18 | 24 include + 92 exclude，逐条 decision/include/reason/exclusion_reason |
| `review.csv` | 24 | 17 | 复核级别、复核结论、限制 |
| `sources.csv` | 13 | 11 | 来源族级台账（family_id、channel、source_urls、net_new_images、strict、publishable、notes 等） |
| `literature.csv` | 16 | 14 | 可引文献（LIT13-01…16）：题名、出版、日期、可引原文、适用范围 |
| `search-log.csv` | 33 | 8 | 检索与抓取日志：general_search 14、direct_fetch 17、local_scan 1、local_check 1 |
| `build_tables.py` | — | — | 由 manifest + probe 生成 evidence/image-delta/dedup/review |
| `build_tables2.py` | — | — | 补 quote/bytes，写 sources.csv |
| `build_ledgers2.py` | — | — | 写 literature.csv + search-log.csv |
| `build_report.py` | — | — | 生成单文件离线报告（图片 base64 内嵌、零外链） |
| `README.md` | — | — | 本文件 |
| `handover.md` | — | — | 交接：结论、未决口径、下一轮线索 |
| `verification.md` | — | — | 验收：断网、双视口、单文件自洽、七表交叉一致性 |

## 五、目录分工

```
docs/atlas-collection-r13-heqing/       # 入库：七表 + 脚本 + 三份说明
build/atlas-collection-r13-heqing/      # 全部 Git 忽略，不入库
├── baseline-image-index.tsv            # 同级工作区图像基线 8,677 个文件 / 5,596 个唯一 SHA-256
├── download-manifest.tsv               # 117 条下载候选（含 status）
├── dedup-probe.tsv                     # 117 条最近邻比对结果
├── images/originals/                   # 117 张原始图，不推送
├── report/atlas-collection-r13-heqing.html   # 单文件离线报告 1,687 KB
└── report/qa/                          # 1280 / 390 断网双视口截图与 iframe 验收页
```

`build/` 已在仓库 `.gitignore` 第 1 行覆盖（`git check-ignore` 已验证）。

## 六、去重基线

- 旧账对应物：`evidence/cache/atlas-sameperson-angles/v2b-image-ledger.csv`（1,256 行）。仓库内不存在名为 `docs/atlas-index-v2b` 的同名路径，本轮以该 ledger 为准；若项目另有同名目录，需重新比对（见 `handover.md`）。
- 本地图像基线：扫同级 13 个工作区，8,677 个图像文件，逐图 SHA-256 + 64 位 dHash，写 `build/atlas-collection-r13-heqing/baseline-image-index.tsv`。
- 判重三级：SHA-256 完全相同 → `exclude-dup`；dHash ≤ 阈值近似 → 计入"旧库同图/近似"（不计净新）；多来源同图取最早或最清晰的原始页登记，其余在 `dedup.csv` 留痕。

## 七、复现

```sh
# 1) 下载 + 算 SHA-256 / dHash / 尺寸（需外网；本轮已跑完，产物在 build/）
/usr/bin/python3 build/atlas-collection-r13-heqing/dl.py
# 2) 与本地基线比对最近邻
/usr/bin/python3 build/atlas-collection-r13-heqing/probe.py
# 3) 重新生成证据表与台账（在 docs/ 目录下执行）
cd docs/atlas-collection-r13-heqing
/usr/bin/python3 build_tables.py && /usr/bin/python3 build_tables2.py && /usr/bin/python3 build_ledgers2.py
# 4) 重建单文件离线报告
/usr/bin/python3 build_report.py
```

环境说明：系统 Python 只有 `/usr/bin/python3` 带 PIL（11.3.0）；`python3` 默认无 PIL、无 requests，图像处理与 dHash 全部用 `/usr/bin/python3`。

## 八、明确没做的事

- 没绘图、没生成任何形制示意图（形制未定，暂停绘图）。
- 没登录任何站点、没绕任何付费墙/反爬、没联系机构或个人索取图片。
- 没把图片放进非忽略目录，没推送、没上传、没对外分发。
- 没把"节庆/风景"来源当服饰证据凑数；没把白依人火草衣并入白族支系。
