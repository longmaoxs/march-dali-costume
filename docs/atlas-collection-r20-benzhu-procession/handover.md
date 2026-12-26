# 交接 · 第二十轮（本主出巡仪仗器物与队伍角色）

## 本轮做了什么

上一轮（r19）接过本主，28 幅几乎全是人。这一轮把镜头移到队伍里"非人"的部分：轿、舆、伞、旗、法器、香案，以及站在这些器物边上的岗位。目录 `docs/atlas-collection-r20-benzhu-procession/`，净新 **36 幅**，覆盖大理市（周城、海印）、洱源县（西湖六村）、云龙县（宝丰古镇）、剑川县（金华古城·太子会）5 个点位；鹤庆县记 0 并写明原因。

## 交付内容

| 文件 | 内容 |
|---|---|
| `evidence.csv` | 36 帧主账，30 列，含 sha256/dhash/像素/授权/证据等级 |
| `artifacts.csv` | 器物 24 类（有图 20、仅文本 4） |
| `roles.csv` | 队伍角色 14 个（有图 10、仅文本 4） |
| `villages.csv` | 逐村 20 条，含记 0 的村与原因 |
| `literature.csv` | 原文 12 段逐字摘录 |
| `sources.csv` / `search-log.csv` / `blocked.csv` | 来源 30 / 检索 20 / 受阻 7 |
| `dedup.csv` / `review.csv` / `image-delta.csv` | 247 候选逐条判重、逐幅复核、数量收支 |
| `undetermined.csv` | 村籍未注 6 幅，不计净新 |
| `included/` | 36 张 jpg，命名同 code |
| `report/atlas-collection-r20-report.html` | 离线单文件报告，图像 base64 内嵌，3.8 MB，无外链 |
| `qa/` | 1280/390 双视口 8 张截图 + `offline-qa.json` |
| `README.md` / `verification.md` | 口径与覆盖 / 验收记录 |

## 口径要点（下一轮沿用）

1. 只计净新：同 sha、dHash≤6、批内 dHash≤2 一律不计；基线 7133 sha / 6623 dHash / 7814 URL。
2. `strict` 与 `publishable` 恒 0，只用 `evidence_grade`；`rights` 统一 `public-web-research-only`。
3. 村籍只认原文，读不到就进 `undetermined.csv`；族属、年龄、婚况缺写不推断。
4. 器物描述只写画面看得见的形制（顶式、柱数、抬法、握法）；只有文字的器物在图号栏留 `—`，不借图。

## 留给下一轮的三条线索

1. **鹤庆仍是空档**。甸北"春客"轮值表（初二至十九，今仅马厂、新峰、安乐沿袭）、《鹤庆本主风俗记》的仪仗次序（龙狮花灯—彩轿—洞经—长者—巫祝）都只有文字；若后续出现县融媒的现场组图，可直接补进 A03／B12／B13 三行。
2. **回避／肃静牌、金瓜刀矛、令字旗、木轮拖车**四类只有文本（红山、萂村），一旦有队伍正面全景即可升 A。
3. **红山本主庙会**（正月初四）与**沙坪抢本主**两处，公开页配图要么是庙内要么图链加密；可留意次年会期的县级报道。

## 未做与未推

- 未 push（按本轮指令）；本地已按表分次 commit。
- 未联系任何机构、传承人；未登录、未绕墙；7 处受阻已记 `blocked.csv`。
- P07／P08 两页 21 帧缺逐图 `media_url`：重抓时页面已变更导致编号位移，为免图文错位放弃重抓，以 sha256 为身份标识，已在 `note` 列注明。

WORKER_DONE: yes  36  docs/atlas-collection-r20-benzhu-procession/
