# 验收（verification）

日期 2026-12-26 · 目录 `docs/atlas-collection-r20-closure-exec/`

## 一、结构与口径

| 验收项 | 方法 | 结果 |
|---|---|---|
| 行数对齐输入 | `executed.csv` 行数 vs `closure-recommendation.csv` 的留观 169 + 待核 1 | 170 = 170 ✅ |
| 一格一记 | 170 个 `cell_id` 去重后等于行数 | 170 唯一 ✅ |
| 四件事齐备 | 每行 `entries_searched`（搜了哪些入口）、`key_sources`（看到什么）、`image_seen`+`image_px`（有无影像）、`caption_village`（图注是否写村） | 空值 0 行 ✅ |
| 净新纪律 | `net_new` 全为 0；`evidence_grade` 全空（无入账帧）；strict = publishable = 0 | 相符 ✅ |
| no_source 明细 | `no-source.csv` 169 行，每行有 `no_source_kind` + `need_material` | 空缺 0 行 ✅ |
| 待核格处置 | `CE-251`（康廊村 本主节）标 `cell_undefined`、`not_collected`，理由写在 `note` | 1 行 ✅ |

## 二、判据执行抽查

| 判据 | 抽查样例 | 结论 |
|---|---|---|
| 图注必须写村 | 挖色村 火把节：正文只写“挖色镇各村” → `image_no_caption` | 未放宽 ✅ |
| 图注落村但场合不符 | 沙坪村 火把节：唯一落村图为 1988 沙坪集市赶街 → `occasion_mismatch`，不入本格 | 未硬塞 ✅ |
| 400px 门槛 | 萂村 刺绣 450×253、古生村 火把节截屏 660×256、文兴社区 553×312/553×257 —— 均判不合格，未入账 | 未放宽 ✅ |
| 私域仪礼不冒充 | 丧葬/祭仪/婚礼 57 格：`image_seen=no`、`caption_village=n/a`，注明“同村仅见”何种场合 | 未冒充 ✅ |
| 族属/格定义先核 | 文盛街（官方名录为汉族保护区）、大营七宣（彝族哑巴节）、康廊（待核） | 写入 note，未采集 ✅ |

## 三、去重与存量

- 去重底表：73 个 `records-v5.csv` / `evidence.csv`，合计 3886 个 `sha256`。
- 命中存量 1 例：**化龙村** 杨文焕着甸南装持童帽（600×689，sha256 `ae58a477c6a82abe806132500cdf53f51246d43c98f5770c048a95899952fc73`）→ 已在 `records-v5` 登记为“展览/陈列”，故 **不入净新**，只记“改挂候选”。
- 未验 1 例：**大城村** 择菜图；`p-doubao-search-sign.bytedance.net` / `aka.doubaocdn.com` 取图均返回 `http=000`，无法算 sha → 不判净新（`note` 已写明）。守“未验不进账”。

## 四、双视口验收

| 视口 | 文件 | 尺寸 | 横向溢出 |
|---|---|---|---|
| 1280 | `report/acceptance/atlas-r20-closure-exec__1280.png` | 1280×2 dpr 全页（3065 CSS 高） | `scrollWidth = clientWidth = 1280` ✅ |
| 390 | `report/acceptance/atlas-r20-closure-exec__390.png` | 390×3 dpr 全页（4788 CSS 高） | `scrollWidth = clientWidth = 390` ✅ |

缩略图在 `report/thumbs/`（900 宽 / 390 宽），供快速翻阅。

## 五、纪律自查

- 未推送、未联系任何机构、未登录、未绕墙：全程仅对公开页面做检索与读取，无写操作。
- 未使用 `strict` / `publishable` 字段；未把 E2/E3/E4 格塞图（本轮目标仅 E1 留观 + 1 待核）。
- 一图不入两格：所有“图注落村”的帧均单格登记，跨格情形只写“存量可关/改挂”。

## 六、已知限制（如实列出）

1. 图片 CDN 取图两处失败（见上），大城村一帧 sha 未验；不因此降标准、也不因此改为“目测净新”。
2. 部分来源为转载页（网易转大理融媒、腾讯转云南文旅厅），发布时间以页面标注为准；原发稿日期可能早于转载日期。
3. R20 torches 轮的火把节“未注”帧不计入本表（另账），本表只引用其已落账的 2 幅古生村火把节（C 级）作“存量可关格”依据。
4. 未覆盖的入口类型：村史馆/地方志纸质件、摄影者个人授权、海外馆藏编号追查——均属“换渠道”范畴，本轮按任务边界未做。
