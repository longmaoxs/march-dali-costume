# 01-evidence/photos · 实拍原图与登记

**用途**：`<支系>/p<nn>-<部件>-<视角>-<场合>.jpg` 原图 ＋ `E-Pxxx.yaml` 登记（支系 / 可见部件 / 变体 / 场合 / 人群 / 距离 / 穿戴状态 / 遮挡 / 分辨率 / 感知哈希 / 许可）。

**谁写 / 规矩**：原图不裁不压；登记与影像同处；`_index-by-part.yaml`、`_index-by-variant.yaml` 由 `system/tools/photos.py` 生成，不手写。裁切件必须在 `note` 里写「裁切」，不计独立角度。

**登记字段（缺一不可，`validate.py` 会警告）**

| 字段 | 取值 | 为什么 |
|---|---|---|
| `branch` | 支系 id | 没有它，证据归不到支系 |
| `parts` | 受控词表 14 槽位（可多值） | 支撑「支系 × 部件」覆盖统计 |
| `variants` | 变体词，`[]` = 全变体通用 | 支撑「新娘装有没有背面」 |
| `occasion` | `daily/festival/wedding/mourning/labor/stage` | 场合覆盖 |
| `age_group` | `child/girl/young/married/elder` | 人群覆盖（老年装最缺） |
| `distance` | `full/half/close/macro` | 判能否量比例 |
| `wear_state` | `worn/flat/inside_out/detail_only` | 解构组：怎么立住、怎么系 |
| `occlusion` | 0.0–1.0 | >0.4 不得用于测量 |
| `width_px` | 原图长边 | 判是否够分辨率 |
| `phash` | dhash 64 位十六进制 | 查重，防「同张裁切冒充多角度」 |

**上一站与下一站**：上一站：S2 找实拍。下一站：G1.5 三视角闸 / G1.5b 出书线 → 02-form 量比例。

**看缺口**：`python system/tools/photos.py` 打印每个支系缺哪个角度、哪个部件、有没有未穿戴平铺、几类场合与人群。
