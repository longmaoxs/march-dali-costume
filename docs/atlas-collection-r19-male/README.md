# R19 · 大理州白族男性与老年男性服饰证据采集

全库长期偏女性，男性几乎为空。本轮不判形制、不绘图，只补"白族男性与老年男性"的可核验图像证据。

- 采集日：2026-12-25
- 分支：`longmaoxs/atlas-evidence-index`
- 结果：**净新 25 幅**，`strict_delta = publishable_delta = 0`，只给 `evidence_grade`
- 覆盖：大理市、剑川县、鹤庆县、洱源县、云龙县 5 个县市 + 1 条未落县（大本曲采录）

## 一、目标格子与实际收获

任务给定的 7 条线，实际可采到的情况：

| 目标线 | 状态 | 净新 |
|---|---|---|
| 日常对襟衣与包头 | 采到 | 7（含男式包头 4：R19-005、007、008、023） |
| 羊皮褂与麂皮褂 | 部分采到 | 1（R19-022 松鹤村唢呐班白长毛羊皮褂，毛面朝外） |
| 火把节与本主节男性盛装 | 火把节采到，本主节 0 | 2 |
| 赶马人／盐帮／背夫 | 0 | 0，见 handover「走不通」 |
| 木匠／石匠／银匠等工匠 | 木雕＋银匠采到，石匠 0 | 8（木雕 4、银匠 4） |
| 老年男性的帽与长衫 | 1（三月街杨七雨，原文称"老伯""大爷"） | 1 |
| 丧礼男性孝服 | 0 | 0，萂村与喜洲城北村两组全撞旧账 |

## 二、目录内容

### 表格（均 UTF-8，LF 换行，由脚本生成，不手改）

| 文件 | 内容 |
|---|---|
| `evidence.csv` | 25 条入账记录，43 列，字段口径照 r18 |
| `sources.csv` | 14 个来源族（F19-01…F19-26 中实际取到图的） |
| `dedup.csv` | 274 条候选全量判旧台账（57 条旧账近重、27 条本轮内重、165 条主体不符、25 条入账） |
| `image-delta.csv` | 25 条净新增量，含与基线最近邻的 dHash 距离 |
| `review.csv` | 25 条逐图人工判读记录（可见度、身份依据、年龄依据、授权说明） |
| `coverage.csv` | 县／乡／村三级落点与场合 |
| `gap-fill-report.csv` | 14 个目标格子：已补 4、仍为 0 的 10 |
| `search-log.csv` | 43 条检索与取页记录，含失败原因 |
| `literature.csv` | 4 条文本依据（州政府两篇、学术田野笔记、期刊摘要） |

### 图片

`evidence/R19-001.jpg … R19-025.jpg`，与 `evidence.csv` 一一对应，统一 re-encode（quality 94），文件名即记录号。

### 脚本

| 脚本 | 作用 |
|---|---|
| `scan_baseline.py` | 扫 8 个 worktree 的全部 `docs/**/*.csv`，抽 sha256/dhash/url 建基线 |
| `locate_prior.py` | 把 dhash/sha 反查到「文件 + record_id + url」，用于精确报旧账位置 |
| `fetch_page.py` / `probe_page.py` | 取页 HTML；按文档顺序打印每图 src 与前后文字块，判断图属于哪个县／节次 |
| `collect.py` | 26 个来源族取正文图 → 下载 → 算 sha256/64 位 dHash → 与基线比 → 轮内互重 |
| `contact_sheet.py` | 生成联表速览（只用于初筛，性别与结构必须回全尺寸看） |
| `build_tables.py` | 生成 `evidence/sources/dedup/image-delta/review/coverage/gap-fill-report/literature` 与 `evidence/` 图 |
| `build_aux.py` | 生成 `search-log.csv` |
| `build_report.py` | 生成离线报告 `build/…/offline-report/index.html` 与 390 预览框 |

复跑顺序：

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-evidence-index
python3 docs/atlas-collection-r19-male/scan_baseline.py
python3 docs/atlas-collection-r19-male/locate_prior.py
python3 docs/atlas-collection-r19-male/collect.py
python3 docs/atlas-collection-r19-male/build_tables.py
python3 docs/atlas-collection-r19-male/build_aux.py
python3 docs/atlas-collection-r19-male/build_report.py
```

## 三、去重口径

1. **基线**：8 个 worktree（`atlas-evidence-index`、`atlas-index-r2`、`atlas-collection`、`atlas-collection-r7`、`atlas-archive-r8`、`atlas-form-pilot`、`atlas-texts-r8`、`atlas-overseas-r8`）下全部 `docs/**/*.csv`，排除 `evidence/`、`build/`、`.git`。结果：16,990 个 SHA-256、15,068 个 dHash、8,078 个 URL。
2. **判近重**：64 位 dHash 汉明距离 **≤4**。剔除 `0000000000000000` 与 `ffffffffffffffff` 占位值（它们会让任意图"命中"）。
3. **URL 归一**：去 query、去协议，命中基线 URL 的直接排除。
4. **轮内互重**：同一次采集里重复出现的图只留一张。
5. **注意**：`collect.py` 会对图像统一 re-encode，所以 `sha256` 精确匹配恒为 0；**真正的判旧信号只有 dHash 距离**。这条必须在后续轮次继续沿用，否则会误以为"全库无重复"。

## 四、字段口径

- `gender`：只在**原文明确**（"男士服饰""阿鹏"等）或**画面明确**时记"男"。联表缩略图会误判——本轮多次出现"联表像男子、放大是中老年女性"（如 `F19-01-01` 实为白族中老年女性点火把），凡入账图必须回全尺寸确认。
- `age`：不推断。只有原文写出岁数（李根繁 56、董禄龙 35）或称谓（"老伯""大爷"）才登记，其余写 `未述`。
- `locality`：`县|乡|村` 三段。只有正文／图注写出行政村或社区名才落村；否则写 `未注`，**不按猜测定乡定村**。石宝山跨乡，凡只到"石宝山"的一律不落乡。
- `evidence_grade`：A＝服饰结构可辨（多件套、近景或全身）；B＝可辨但受遮挡／远景／局部；C＝仅场合与环境，或演出装与日常关系不明。本轮 A 15 / B 8 / C 2。
- `rights`：媒体公发图，仅内部研究比对；未取得著作权人授权，无人物肖像许可。
- `strict_delta`、`publishable_delta`：**恒 0**。

## 五、局限

- 男性样本高度集中在**满绣对襟领褂（蓝底白花／黑底白花）**这一种形制上：25 幅里 23 幅身上有绣花领褂或对襟马甲，只有 2 幅例外（`R19-021` 素色对襟布衣、`R19-022` 羊皮褂）。麂皮褂、本主节男装、赶马人装束、男性长衫、孝服均无净新。
- 剑川占 14 幅（56%），县分布很不均；漾濞、祥云、弥渡、南涧、巍山、永平 6 县本轮为 0。
- 老年男性仅 1 条，且年龄只到"老年"定性，无具体岁数。
- `R19-025`（大本曲）人物为三位男老师之一，原图未逐幅标注，具体是谁未定，已在 `limits` 标明。
- 演出装与日常装的关系，原文普遍未述，`R19-023` 因此只给 C 级。
