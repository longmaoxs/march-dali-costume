# 01-evidence/photos · 实拍原图与登记

**用途**：`<支系>/<前缀><nn>-<部件>-<视角>-<场合>.jpg` 原图 ＋ `E-Pxxx.yaml` 登记（支系 / 可见部件 / 变体 / 场合 / 人群 / 距离 / 穿戴状态 / 遮挡 / 分辨率 / 感知哈希 / 来源通道 / 许可）。

**两种前缀，别混用**：

| 前缀 | 含义 | 能否进书 |
|---|---|---|
| `p01-…` | **田野实拍**：自己拍的、能签授权、能再补角度 | 能（我们是权利人） |
| `w01-…` | **网上来源**：Commons / 博物馆 / 档案 / 媒体转引 | 看 `license_class` |

分开的理由：`p` 是资产，`w` 是借来的证据。看目录就知道哪一支系还欠自己的照片。

**谁写 / 规矩**：原图不裁不压（长边超 3000 的入库前缩到 3000，原图留在来源链接）；登记与影像同处；`_index-by-part.yaml`、`_index-by-variant.yaml` 由 `system/tools/photos.py` 生成，不手写。裁切件必须在 `note` 里写「裁切」，不计独立角度。

**登记字段（缺一不可，`validate.py` 会警告）**

| 字段 | 取值 | 为什么 |
|---|---|---|
| `branch` | 支系 id；**定不了就写 `dali-yunnan`** | 没有它，证据归不到支系；宁可落通用层，也不许猜 |
| `parts` | 受控词表 14 槽位（可多值） | 支撑「支系 × 部件」覆盖统计 |
| `variants` | 变体词，`[]` = 全变体通用 | 支撑「新娘装有没有背面」 |
| `occasion` | `daily/festival/wedding/mourning/labor/stage` | 场合覆盖 |
| `age_group` | `child/girl/young/married/elder` | 人群覆盖（老年装最缺） |
| `distance` | `full/half/close/macro` | 判能否量比例 |
| `wear_state` | `worn/flat/inside_out/detail_only` | 解构组：怎么立住、怎么系；博物馆人台记 `flat` |
| `occlusion` | 0.0–1.0 | >0.4 不得用于测量 |
| `width_px` | 入库图长边 | 判是否够分辨率 |
| `phash` | dhash 64 位十六进制 | 查重，防「同张裁切冒充多角度」 |
| `photo_type` | `field/museum/archive/web/derived` | 来源通道；出书时「博物馆照」与「我们拍的」不是一回事 |
| `license_class` | `redistributable` / `internal-only` | **机器可判的许可档**：前者能印进书，后者只能核形制 |
| `url` | 文件页（不是图片直链） | 非田野来源必填，将来复核许可、找回作者 |

**为什么 `license_class` 不能只写自由文本**：甸北 12 张全是公众号转引，`license` 写着 `reference-only`，但机器不知道这意味着「一张都进不了书」。加上这一档后，`G1.5b` 能直接数「可分发证据够不够 8 张」——甸北现在就是 0 张，卡得明明白白。

**上一站与下一站**：上一站：S2（找实拍，网上优先序见 `docs/ONLINE-SOURCING.md`）。下一站：G1.5 三视角闸 / G1.5b 出书线 → 02-form 量比例。

**看缺口**：`python system/tools/photos.py` 打印每个支系缺哪个角度、哪个部件、有没有未穿戴平铺、几类场合与人群。
