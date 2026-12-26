# 验收记录 · r20 童帽与背被深挖

验收日期：2026-12-26｜执行环境：本机 macOS｜脚本：`build_r20.py` + `build_report.py`

## 1. 表结构

| 表 | 数据行 | 列数 | 说明 |
|---|---|---|---|
| objects.csv | 18 | 16 | 含 5 条仅著录件、2 条排除件（`eth=汉族`） |
| material-evidence.csv | 39 | 9 | 一件多要素，要素级证据 |
| text-passages.csv | 24 | 5 | 逐段摘句，含 locator 与用途 |
| evidence.csv | 17 | **51** | 表头沿用 r19，逐列同名同序 |
| image-delta.csv | 17 | 11 | 净新增益 |
| dedup.csv | 22 | 8 | 17 净新 + 5 剔除 |
| sources.csv | 17 | 8 | 来源族 |
| literature.csv | 14 | 5 | 文献 |
| review.csv | 17 | 7 | 逐帧评审 |

`evidence.csv` 51 列与 r19 完全一致（含 `sha_dhash`、`bytes`、`heibupa_flag`、`text_ref` 末四列）。

## 2. 完整性核对

- `record_id` 唯一：17/17，无重复。
- `local_path` 存在性：17/17（`evidence/cache/atlas-collection-r20-child-deep/` 下 17 个文件，与该目录既有约定一致、已被 .gitignore 排除）。
- `sha256` 复算：17/17 与文件实算一致，**0 处不符**。
- `pixel_size` 与文件实尺寸一致；最小边 **433**（R20C-015，650×433），全部 ≥ 400。
- `strict_delta`、`publishable_delta` 全域唯一值 `{0}`，符合「一律 0」。
- 分级分布：A 1（R20C-012 中国美术馆）、B 11、C 5。
- `age` 列取值集合：`2000年生（原文）`、`47（李琴）`、`79`、`79／52`、`婴孩（月龄未注）`、`未注（人物）`、`未注（器物）`、`未注（童）`——**无一处按相貌推断年龄**；`age_band` 全列空。
- 族属：17 帧均标「白族」，依据可溯（机构著录 5 帧、官方媒体原文 12 帧）；跨族件（OBJ-17/18 汉族百家锁）只进 objects.csv 作否定证据，无图、无 evidence 行。

## 3. 去重

- 基线：仓库 `docs/**/evidence.csv` 全部 sha256／sha_dhash（本 worktree 内只有 r19 一份，8 条）＋ r19 种子（54 条 dHash）。脚本已排除本轮自身目录，防自比。
- 判定规则：sha256 相同→重复；dHash 汉明距离 ≤4→近似重复；否则净新。
- 结果：17 帧 0 帧 sha 命中；与 r19 全部 54 条 dHash 的最近距离为 **18**（阈值 4），全部判净新；另 5 条候选因最小边 <400 剔除，未计入净新。
- **限制**：本 worktree 的 `docs/` 只有 r19 一份 `evidence.csv`；其余轮次在其他 worktree／分支，合并后需重跑 `build_r20.py` 完成跨轮全量复核。

## 4. 离线报告与双视口

| 视口 | 截图 | `documentElement.scrollWidth` | 结论 |
|---|---|---|---|
| 1280×900 | report/acceptance_v1280.png | 1280（＝视口宽） | 无横向溢出；全页高 13005px |
| 390×844 | report/acceptance_v390.png | 390（＝视口宽） | 无横向溢出；全页高 29756px |

- 报告外链：`src|href="http…"` 计数 **0**；17 张图全部走相对路径 `thumbs/`，断网可开。
- 首轮 390 视口曾溢出至 `scrollWidth=597`（宽表撑破版面），已用 `table{display:block;overflow-x:auto}` 与 `word-break` 修正，复测回到 390。

## 5. 合规自检

- 未推送、未联系任何机构、未登录任何站点、未绕墙。
- Commons/Wikimedia 在本环境返回 503，**未取得 CC/PD 图**；全部影像标 `internal-only`。
- 未使用推理/生成图；17 帧均为原页面或检索缓存中的实拍原图，`source_media_url` 逐帧可回溯。
- 无年龄推断、无族属推断；名目存疑者（R20C-004 凉帽、R20C-016 凤尾帽）已在 `limits` 与 README 写明「存疑」。

## 6. 未完成项

1. 跨轮全量去重（需合并其余 worktree 后重跑）。
2. 缺口 G01—G07 未闭合（见 README §5），其中 G04 白族长命锁建议改走鹤庆银匠口述与州博未上网藏品。
