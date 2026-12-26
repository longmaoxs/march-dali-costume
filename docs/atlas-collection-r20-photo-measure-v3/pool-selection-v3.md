# 进池与判读口径（pool-selection · v3）

本文件只记录**本轮怎么把这 82 张挑出来、按什么顺序判读**。测量方法本身未改，原文见
`docs/atlas-collection-r20-photo-measure/method.md`（六类参照物、同图内换算、误差模型、取整规则、
五条硬规矩、五部位判读定义）；v2 的进池判据见 `docs/atlas-collection-r20-photo-measure-v2/pool-selection.md`。
v3 不重复抄写方法条文，凡与 v1/v2 冲突之处一律以 method.md 为准。

## 一、进池判据（沿用 v2，一字未改）

1. 本地存在、可打开；
2. 非 v1 池文件、非派生目录（crops / thumbs / preview / qc / …）；
3. `min(width, height) ≥ 400 px`（**未放宽**）；
4. 宽高比 1.0–2.2（人像构图）；
5. 去重按 sha256 唯一 + dhash ≤ 6 视为同图只计 1 张；
6. 支系归属：专辑 `group` 字段到县；`gy100-*`（大理/洱源合辑）县级不可分，一律记"未注"。

## 二、本轮锁定：为什么只啃这 82 张

v2 在 2 080 张候选上跑过肤色探针（`tools/autoprobe.py`），把估计瞳距写进 `_work/pool-probed.csv`。
其中 `ipd_est ≥ 50 px` 的有 **82 张**（≥37 有 159 张、≥70 有 45 张）。v2 的交接里写明：
"续扩候选建议只啃这 82 张，其余投入产出比极低"。本轮就只做这一件事。

锁定脚本：`tools/select82.py` → `_work/pool-82.csv`（字段 `cid/ipd_est/relpath/abs/w/h/min_side/ar/branch/album/caption/face_h/box/sha256`），
编号 **V3-C001 … V3-C082**，按 `ipd_est` 降序。索引表：`_work/sheet-v3-01…14.jpg`（6 格/张）。

## 三、三关判读顺序（本轮新增的操作规程，判据本身来自 method.md）

按 method.md 的成立条件，"能不能测"等价于三件事同时成立，故按成本从低到高逐关过：

| 关 | 判什么 | 依据 | 不过时的理由码 |
|---|---|---|---|
| 前置 | 这是不是一张"可为测量对象"的照片 | 非翻拍纸媒、非绘画/图版、画面有人物 | `REPRO_PAGE` / `NOT_PHOTO` / `NO_PERSON` |
| 第一关 | 两眼睁开、瞳孔边界可分、IPD 可读出 | R-A 先验 60–65 mm，要求端点可判 | `NO_PUPIL`（墨镜、闭眼、低头、瞳孔 <8 px、背身） |
| 第二关 | 正面 ≤30° | `u_proj` 分档（0.03 / 0.06 / 0.12 / 0.20） | `SIDE_PROFILE` |
| 参照关 | 同图内存在可用参照（R-A 成立，或 R-E 全身直立） | 六类参照；R-D/R-B/R-C 在本库结构性为 0 | `NO_REF_MANNEQUIN` / `CROP_NO_REF` / `ANATOMY_FAIL` |
| 第三关 | 五个目标部位（头帕宽、围腰高、袖长、裤脚宽、背被长宽至少其一）完整在画 | 五部位判读定义同 method.md | `NO_TARGET_V2` |

三关全过的才入 `measurements-v3.csv`；任一关不过进 `unmeasurable-v3.csv` 并给理由码。

### 本轮读数方式（与 v2 相同，仅记录工具）

1. 1:1 或 2× 网格画布上读端点：`tools/grid.py <CID> "x0,y0,x1,y1" --zoom Z --slug 名字 --step 100`；
2. 瞳心用最暗簇质心复核：`tools/pupil.py <CID> "左眼窗" "右眼窗" 标签`（取最暗 4% 像素质心画十字）；
3. 端点像素坐标写入 `_work/obs.jsonl`（唯一人工输入），`tools/build_v3.py` 一次算出 `s`、`u`、区间、档位、叠图。

## 四、理由码

沿用 v1/v2 的 19 类，本轮**新增 3 类**（均为"照片层面就不具备测量条件"，与"测了但不可靠"不同）：

- **`REPRO_PAGE`** — 翻拍纸媒：书页/画册跨页/报纸版面/海报/九宫格拼版。纸张弯曲、反光、网点使比例尺不可控。
- **`NOT_PHOTO`** — 非摄影：白描图册、古籍版画、石印/珂罗图版、水彩画像、线描稿。比例来自作者取舍。
- **`NO_PERSON`** — 画面无人物：景物、食物、器物、猫、建筑夜景。

本轮分布（76 张）：`NO_PUPIL` 17 ｜ `NOT_PHOTO` 16 ｜ `NO_PERSON` 15 ｜ `REPRO_PAGE` 14 ｜
`NO_TARGET_V2` 6 ｜ `NO_REF_MANNEQUIN` 4 ｜ `SIDE_PROFILE` 3 ｜ `CROP_NO_REF` 1。

## 五、覆盖

- 可测 6 张：宾川 1（E3-001）、剑川 1（E3-006）、未注 4（E3-002/003/004/005）。
- 鹤庆：本轮 82 张内**无一张合格围腰样本**（v2 的 T2-03 因此无法复现，见 triangulation-v3 的 T3-04）。
- 兰坪：本库照片侧仍为 0，不作为支系覆盖计入。
