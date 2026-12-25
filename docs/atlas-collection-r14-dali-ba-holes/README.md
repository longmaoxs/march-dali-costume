# R14 · 大理坝区空洞定向补采（drafts/清单，不对外）

本轮不是「重扫全坝区」，而是**按 R13 大理坝区 `coverage.csv` 已暴露的四个空洞定向补采**。
判定口径一句话：只补缺口、只计净新、strict 与 publishable 恒为 0，证据强弱只用 `evidence_grade` 表达。

| 项 | 值 |
|---|---|
| 净新幅数 | **38**（候选 63，落选 25） |
| 坝区账总量 | 70 → **108** 幅 |
| evidence_grade | A 26 / B 11 / C 1 |
| strict / publishable | **0 / 0**（无再发布授权、无身份与肖像授权） |
| 新落点（此前为 0） | 仁里邑、双廊大建旁、双廊长育、双廊红山本主庙、海东镇、喜洲早市 |
| 仍为 0 | 才村、龙龛、桃源、康廊；上关（节庆与日常）；湾桥/银桥（节庆）；开海节（全坝区） |

## 1. 四个空洞的结论

**① 周城村：节庆 1 幅 → 11 幅。** 火把节 1→4（红衣女童、女性群像、扛竹火把行进），本主节 0→5
（盛装女性队伍正/侧、洞经男乐手、篝火围圈、舞龙）。日常 18 幅未动。大理州政府「周城老年妇女」
等 4 幅经 SHA-256 全等判定为旧账同图，未计入。

**② 喜洲村：日常与赶街由 0 起。** 赶街/早市 0→8、日常 0→1（扎染商户侧身）。四家来源
（新浪两篇、喜林苑、云南网）互不重复，dHash 最近距离 ≥12。栽秧会 14 幅保持原样；
本主节、绕三灵仍为 0——没有找到村籍可判的喜洲本村图，不臆造。

**③ 环湖村：由 0 起 5 个落点。** 双廊大建旁（本主节 1，龙身遮挡）、长育（本主节 1＋日常 1，
双人正/侧）、红山本主庙（本主节 4，含莲池会经母背面）、仁里邑（本主节 1）、海东镇（赶会 1，
正/侧双幅＋逐项形制著录）。才村、龙龛、桃源、康廊仍 0；湾桥古生、银桥西城尾只有 R13 的日常。

**④ 上关：本轮净增 0。** 江尾街 3＋沙坪 3（R13 赶街）不变，节庆与日常仍 0。河尾村耆老会
（正月十五送本主）只有文字；「上关镇风土人情 100 幅」在美篇，SPA 正文与图片均不可抽取（已实测）。
结论：**上关的空洞是来源结构问题，不是事实不存在**——这比「又采了一遍还是 0」更重要。

## 2. 文件

| 文件 | 内容 |
|---|---|
| `evidence.csv` | 38 幅净新，42 列同 R13 坝区账 + 第 43 列 `evidence_grade`（本轮唯一 schema 增列） |
| `image-delta.csv` | 38 行净新账；`prior_distance` 记 baseline dHash 最近邻汉明距离 |
| `dedup.csv` | 63 行全量候选（含落选），`exact_old_sha` / `near_distance` / `exclude_reason` |
| `review.csv` | 38 行复核；`strict_ok=NO(strict=0)`、`publishable_ok=NO(publishable=0)` 逐行写明 |
| `sources.csv` | 24 个来源族，含入册数与「为什么别的图没要」 |
| `literature.csv` | 16 条文本依据（沿革、仪程、行政归属、形制著录），`excluded_from_count=yes` |
| `search-log.csv` | 15 步检索/下载/去重日志，含被美篇拦下的条目 |
| `coverage.csv` | 村 × 9 个场合矩阵，每个格子写成 `before→after` |
| `build_tables.py` + `r14_data.py` | 生成 8 张表；数据内嵌，不依赖 `build/`，可离线复现 |
| `build_report.py` | 生成离线单文件报告（缩略图内联 base64） |
| `handover.md` | 下一轮该往哪儿找 |
| `verification.md` | 1280 / 390 双视口实测记录 |

`report/`（离线报告）与 `build/atlas-collection-r14-dali-ba-holes/`（原图、manifest、基线、
截图）均按目录约定不入库。

## 3. 去重基线（比上一轮更严）

- **单张图片 SHA-256：15,171 个；16 位 dHash：13,525 个**（上一层 R13 坝区用的是 6,824 / 5,366）。
- 覆盖 `atlas-index-r2/docs/atlas-index-v2b/image-ledger.csv`（1,256 行）、
  `atlas-evidence-index/.../r13-dali-ba`、`atlas-index-r2/.../r13-south-counties`、
  `atlas-collection/.../r13-jianchuan` 三账，以及 529 个来源 CSV。
- 判定顺序：SHA 全等 → dHash 全等 → hamming ≤4 近重 → 主体筛选（是否可读服饰）→ 尺寸（最长边 ≥400）。
- 结果：SHA 全等 4 幅（c09/c43/c44/c45）、dHash 全等 3 幅（c08/c55/c56）全部剔除；
  组内 hamming ≤4 为 **0 对**；38 幅在册图的 baseline 最近邻 hamming **≥12**。

## 4. 三条硬规矩在本轮的落地

1. **只计净新**：同页同图（含「同图异编码」）一律记 `net_new=0`，宁可少算。
2. **strict / publishable 恒为 0**：全部 38 行 `rights=media-copyright; 未获再发布授权; 肖像权未取得授权`，
   `status=internal-only`。没有出现任何「可用」标记。
3. **强度只走 evidence_grade**：A=结构性可判读（可作单件形制依据）；B=可读但受遮挡/动态/距离限制；
   C=仅群体层面（本轮只有周城本主节俯拍人海一幅）。`review.csv` 的 `clothing_visibility` 用同一套判语。

## 5. 已知不做的

不推送、不联系机构、不登录、不绕墙、不做视频抽帧、不做拼版图（`c28` 二联整幅落选）、
不从图集标题反推单幅村籍（苍洱文苑 6 幅统一记「未注」）。
年龄列严格服从「原文有则记、无则留空」——本轮 38 幅原文**均未著录年龄**，故 `age` 全空、
`marital_status` 记「未注」，不按画面推测。

## 6. 复现

```bash
cd docs/atlas-collection-r14-dali-ba-holes
python3 build_tables.py     # 8 张 CSV
python3 build_report.py     # report/index.html（需 build/.../images/originals/ 有原图）
```
