# docs/atlas-frames-linkage-v1 · ① 帧号挂接（只补这一环）

B 案试算（`docs/atlas-form-scenario-b-exec/`）的结论是：全库 **①（同件 ≥2 严格面）几乎为空**。
本轮去查"为什么空"，查出的是——**不是缺照片，是缺帧号**：89 张登记照的 yaml 里 `faces_refs` 普遍为空，
而帧其实在 lane 表里躺得好好的（`figures.tsv` 有 angle、`image-delta.csv` 有 width/height/sha256）。
② 宽松、③ 才是空；本轮只做 ①，不碰 ②③。

净新 **0** 幅；strict／publishable 一律 **0**；只用 `evidence_grade`。不新采、不下载、不改上游 yaml、不合并同名、不用风格推对象。

---

## 五句话

1. **326 行／316 独立的帧**。主库照片 yaml 实为 **89** 帧（上游说的"91 张"把两个 `_index.yaml` 也数进去了）；加 6 个 lane／跨仓登记表，去 10 个跨仓别名后共 316。
2. **同件组 27 组，硬同件 20 组**；**正＋侧＋背三面齐全只有 1 组**（周城新娘冠 Z23 组）。11 组有正＋背，其中 3 组是器物号级（CTCCC `006125`／`001124`／`001126`）、4 组是同框拼版（G09）。
3. **周城冠的背向帧挂上了：`Z23-26`**（双人背向，641×962，本仓 `build/atlas-zhoucheng-wedding/images/Z23-26`，在册于 `figures.tsv`）。**它不在 `atlas-r20-faces`**——上游"背面帧在另一仓"记错了仓。
4. **挂上之后 ① 反而 pass → band。** 原判所据"正面"是 `Z23-25`（正斜，不入 0±10）；真 0° 正面是 `Z23-30`，侧面 `Z23-27`。三面齐，但同件只到"同一新人同一场婚礼"，够不上缝线／破损／编号／同框尺；且正／背都是全身级、冠细部不足 400 px。
5. **① 现在 pass 0／band 7／blank 44。** 另有 3 格 blank → band（周城上衣／下装／鞋，旧判"无帧"不确）。两条"升 pass"的读法待用户裁，我不裁。

## 文件

| 文件 | 内容 | 行数 |
|---|---|---|
| `frame-inventory.csv` | 一行＝一帧；record_id／来源仓／路径／短边像素／角度（正侧背斜）／对象（人物器物群体）／同件键／被哪张 card 引用／`face_usable`／`measure_gate` | 326 |
| `same-object-groups.csv` | 同件组：object_id／支系／帧数／角度覆盖／是否跨源／依据类型与原句／强度／结论／保留意见 | 27 |
| `one-frame-checklist.csv` | 逐 card 的 ①：原判 → 新判／现有严格面／缺哪面／那一面在哪／判据／`alt_reading`（另一种读法会变成什么） | 51 |
| `linkage-rule.md` | 口径：严格面、`face_usable` 四值、① 三档、四类硬标记、400 px 与遮挡、round11 边界、待裁三条 | — |
| `unmatched.md` | 跨仓对不上的 130 帧逐类写原因；两处上游事实更正 | — |
| `verification.md` | 本轮验收记录（断言、双视口、净新 0 的核法） | — |
| `handover.md` | 交接：现状、留给用户的三件事、喂给 B 案的接口 | — |
| `report/report.html` | 单文件离线报告（无图片／无外链／无脚本） | 5 表 |
| `report/review-1280.png`、`report/review-390.png` | 双视口全页截图 | — |
| `report/offline-qa.json`、`report/stats.json` | 验收数据／统计快照 | — |
| `build_tables.py`、`build_report.py`、`verify_viewports.py` | 可复跑：三表 → 报告 → 双视口验收 | — |

## 复跑

```bash
cd atlas-form-pilot                                  # 需要父目录 march-dali-costume 下并存各 lane worktree
python3 docs/atlas-frames-linkage-v1/build_tables.py     # 326／27／51，自带断言
python3 docs/atlas-frames-linkage-v1/build_report.py     # report/report.html + stats.json
python3 docs/atlas-frames-linkage-v1/verify_viewports.py # 1280/390 离线验收（playwright）
```

`build_tables.py` 的断言：卡片数 =51、`cell_id` 无重复、`c1` 取值 ∈ {pass, band, blank}、同件组的帧号都能在帧表里查到。任一不过即 `assert` 失败、不出表。

## 边界（读之前先知道）

- **数据源只读。** 89 个 yaml、`figures.tsv`、两个 lane 的 `image-delta.csv`、`candidates.csv`、`faces.csv`、`evidence.csv`、round11 的 `evidence.csv` 一个字没改。24 张"图在库、yaml 未写 `local_path`"只在本目录补记（`notes` 标"未改 yaml"），**没有回写上游**。
- **round11 只取 1 帧**（兰坪 `gyshang-001`）：那是 290 帧的取景／可辨度账、不含角度带，且与 r7 观远组重叠。
- **平放实物的侧面不算穿戴侧面**（鹤庆 E-P010）；**群体照不因人多算多帧**（周城头帕 E-P047 是两名妇女背面，`face_usable=no-group`）。
- **400 px 与遮挡不放松**：16 帧短边 <400、19 帧短边未知，照旧单列。
- **"对不上"是号不互认，不是图不同**；不据此改写任何上游仓。

## 与 B 案的接口

B 案重算 ① 时，逐格取 `one-frame-checklist.csv` 的 `c1_after`；要依据就连 `basis`／`note`／`alt_reading` 一起取。
**`c1_after` 是本轮按口径算出的值，`alt_reading` 是"若用户改读法会变成什么"**——两条都摆在表里，方便一次重算出两种结果。
