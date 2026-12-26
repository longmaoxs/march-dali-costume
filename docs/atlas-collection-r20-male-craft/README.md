# R20 · 大理州白族男性劳作·技艺·渔牧·老年男性服饰证据采集

上一轮（r19）男性只有 25 幅且以节庆为主，日常劳作几乎空白。本轮不判形制、不绘图，只补"男性在劳作现场穿什么"的可核验图像证据。

- 采集日：2026-12-26
- 分支：`longmaoxs/atlas-evidence-index`
- 结果：**净新 24 幅**，`strict_delta = publishable_delta = 0`，只给 `evidence_grade`
- 覆盖：剑川县 12、大理市 5、云龙县 2、鹤庆县 1，另 4 条历史照片未落县
- 落村 5 处：沙溪镇寺登村、羊岑乡兴文村、挖色镇海印村、白石镇云顶村、鹤庆新华村

## 一、五条目标线与实际收获

| 目标线 | 状态 | 净新 | 记录号 |
|---|---|---|---|
| ① 赶马人与盐帮背夫（沙溪／弥沙／乔后盐路） | 赶马人采到，盐帮背夫 0 | 4 | R20-001—004 |
| ② 木匠／石匠／银匠／陶匠 | 木匠 5、银匠 1、陶匠 3、石作 1（非石匠） | 10 | R20-005—014 |
| ③ 山区背运／砍柴／放牧／采药／核桃药材 | 放牧与运木采到，采药、砍柴、采收 0 | 3 | R20-015—017 |
| ④ 渔民（海东／挖色／双廊开海与捕鱼） | 采到 | 3 | R20-018—020 |
| ⑤ 老年男性包头、长衫、羊皮褂、麂皮褂 | 羊皮褂采到 2、包头与长衫只有群体图 | 4 | R20-021—024 |

四条线本轮**仍为 0**：盐帮背夫／盐工、石匠凿石工序、核桃与药材采收、麂皮褂（详见 `gap-fill-report.csv` 与 `handover.md`）。

## 二、目录内容

### 表格（UTF-8，LF，全部由脚本生成，不手改）

| 文件 | 内容 |
|---|---|
| `evidence.csv` | 24 条入账记录，43 列，字段口径照 r18／r19 |
| `sources.csv` | 13 个来源族（实际取到图的） |
| `dedup.csv` | 356 条候选全量判旧台账（47 条判旧、其中 7 条本轮内重、285 条主体不符、24 条入账） |
| `image-delta.csv` | 24 条净新增量，含与基线最近邻的 dHash 距离 |
| `review.csv` | 24 条逐图判读（可见度、身份依据、年龄依据、授权说明） |
| `coverage.csv` | 县／乡／村三级落点与场合 |
| `gap-fill-report.csv` | 16 个目标格子：已补 9、仍为 0 的 7 |
| `search-log.csv` | 23 条检索与取页记录，含失败原因 |
| `literature.csv` | 4 条文本依据（州政府服饰条文、春城晚报羊皮衣条文、三联老照片文献、云南网盐马古道背景） |

### 图片

`evidence/R20-001.jpg … R20-024.jpg`，与 `evidence.csv` 一一对应，统一 re-encode（quality 94），文件名即记录号。

### 验收

`verification/` 下 4 张截图（1280 首屏、1280 整页、390 首屏、390 整页），说明见 `verification.md`。

### 脚本

| 脚本 | 作用 |
|---|---|
| `scan_baseline.py` | 扫 8 个 worktree 的全部 `docs/**/*.csv`，抽 sha256/dhash/url 建基线 |
| `locate_prior.py` | 把 dhash/sha 反查到「文件 + record_id + url」 |
| `collect.py` | 27 个来源族取正文图 → 下载 → 算 sha256/64 位 dHash → 与基线比 → 轮内互重 |
| `contact_sheet.py` | 生成联表速览（只用于初筛，性别与结构必须回全尺寸看） |
| `build_tables.py` | 生成 8 张 CSV 与 `evidence/` 图 |
| `build_aux.py` | 生成 `search-log.csv` |
| `build_report.py` | 生成离线报告 `build/…/offline-report/index.html` 与 390 预览框 |

复跑顺序：

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-evidence-index
python3 docs/atlas-collection-r20-male-craft/scan_baseline.py
python3 docs/atlas-collection-r20-male-craft/locate_prior.py
python3 docs/atlas-collection-r20-male-craft/collect.py
python3 docs/atlas-collection-r20-male-craft/build_tables.py
python3 docs/atlas-collection-r20-male-craft/build_aux.py
python3 docs/atlas-collection-r20-male-craft/build_report.py
```

## 三、去重口径

1. **基线**：8 个 worktree（`atlas-evidence-index`、`atlas-index-r2`、`atlas-collection`、`atlas-collection-r7`、`atlas-archive-r8`、`atlas-form-pilot`、`atlas-texts-r8`、`atlas-overseas-r8`）下全部 `docs/**/*.csv`，排除 `evidence/`、`build/`、`.git`。本轮实扫 534 个 CSV：**17,531 个 SHA-256、15,498 个 dHash、8,854 个 URL**（含 `atlas-index-r2/docs/atlas-index-v2b/image-ledger.csv` 的 1,256 条主轴账）。
2. **判近重**：64 位 dHash 汉明距离 **≤4**，并剔除 `0000000000000000` / `ffffffffffffffff` 占位值。
3. **URL 归一**：去 query、去协议，命中基线 URL 直接排除。
4. **轮内互重**：同一次采集里重复出现的图只留一张（本轮 7 条）。
5. `collect.py` 统一 re-encode，`sha256` 精确匹配恒为 0，**真正的判旧信号只有 dHash 距离**。

## 四、字段口径

- `gender`：只在**原文明确**或**画面明确**时记"男"。群体图（人群、列队、车间）按"男（群体）"记并在 `limits` 写明个体不可逐一读图。
- `age`：不推断。只有原文写岁数或称谓（"老伯"、须发皆白等画面明确特征）才登记，其余 `未述`。
- `locality`：`县|乡|村` 三段；只有正文／图注写出行政村才落村，否则 `未注`，**不按猜测定乡定村**。历史照片图注不落村者一律 `未注|未注|未注`。
- `evidence_grade`：A＝服饰结构可辨（多件套、近景或全身）；B＝可辨但受遮挡／远景／局部；C＝仅场合与环境，或演出装与日常关系不明。本轮 **A 5 / B 8 / C 11**。
- `rights`：媒体公发图，仅内部研究比对；未取得著作权人授权，无人物肖像许可。
- `strict_delta`、`publishable_delta`：**恒 0**。

## 五、局限

- **A 级只 5 条**：段四兴创作、寸发标錾刻、杨瑞兴下网、双廊拉网、云顶村羊皮褂老人。劳作类的多数公开图是"现代便装＋工序可辨"，按口径只能记 C，本轮 C 占 11 条。
- **"服饰"与"劳作"没能同时满足**：木匠／陶匠／石作 8 条里只有 2 条（段四兴创作、寸发标錾刻）同时具备民族服饰与劳作现场，其余是工序证据。
- **老年男性**只有 2 条可读（云顶村羊皮褂老人 A、骑摩托羊皮衣 B），长衫只有教堂庭院人群（C，个体不可读）。包头只有寺登村集会群体图（C）。
- **历史影像占比高**：谢阁兰马帮三图、滇缅公路、教堂运木、教堂庭院共 6 条为 1909—1940 年代影像，图注不落县村，只能记 `未注`。
- 剑川仍占一半（12/24），县分布不均；洱源、漾濞、永平、弥渡、巍山、南涧、祥云、宾川 8 县本轮 0。
