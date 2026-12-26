# verification.md · 本轮验收记录（自检，2026-12-26）

结论：**PASS**。三张表可复跑、51 格齐全、双视口离线无溢出、上游零改动、净新 0。

---

## 1 · 数对得上（清点闭合）

| 口径 | 数 |
|---|---|
| 主库照片 yaml（E-P） | 89 |
| 周城婚礼 lane（figures.tsv） | 38 |
| 甸南-周城 lane（image-delta.csv） | 59 |
| r7 同人组（candidates.csv） | 37 |
| r20-faces（faces.csv） | 10 |
| 海外仓 r8（evidence.csv） | 92 |
| round11（只取兰坪 1 帧） | 1 |
| **合计** | **326 = 帧表行数** |

`326 − 10 个跨仓别名 = 316 独立帧`。别名 10 对逐条核对，**两侧 `angle_label` 同词**（`Z23-25/26/30/31 ↔ G10-R1..R4`、`C26-01/12/23/28/42 ↔ G11-R1..R5`、`E-P059 ↔ old-115`）。

## 2 · 脚本断言（`build_tables.py` 每次运行即验）

- 51 张卡片全部出格、`cell_id` 无重复（与 `b-cell-matrix.csv` 的 51 行一一对应）。
- `c1_before`／`c1_after` 取值 ∈ {`pass`,`band`,`blank`}，无空值、无拼写变体。
- 同件组 27 组的每一个 `frame_ids` 都能在帧表里查到（`MISSING` 检查返回空）。
- 帧表 33 列、组表 20 列、清单 17 列，列数与写入顺序一致（`csv.DictWriter` 固定 `fieldnames`）。
- 帧表分布核过：按仓 `atlas-form-pilot 187 / r7 37 / r20-faces 10 / overseas 92`；按角度类 `正 124 / 斜 71 / 侧 11 / 背 13 / 特写 10 / 拼版 7 / 未注 90`；`face_usable` `yes 123 / no-group 5 / no-flat-side 1 / no-face 197`（合计 326）。

## 3 · 双视口离线验收（`verify_viewports.py`）

设 1) 断网 `file://` ＋ `set_offline(True)`；2) 1280×900 与 390×900 各量一次；3) 数 DOM 表行与 CSV 对齐；4) 数 `<img>/<link>/<script>/iframe/` 非 `file:` 请求。

| 视口 | clientWidth | scrollWidth | 横向溢出 | 表数 | 行数 | 高 |
|---|---|---|---|---|---|---|
| 1280×900 | 1280 | 1280 | **0** | 5 | `[12, 51, 27, 35, 5]` | 9995 px |
| 390×900 | 390 | 390 | **0** | 5 | `[12, 51, 27, 35, 5]` | 51797 px |

- `img=0`、`link=0`、`script=0`、`iframe=0`、`external_requests=[]` —— 报告是纯静态单文件，断网可读。
- 行数与 CSV 对齐：关键数 12 行、① 清单 51 行、同件组 27 行、门槛不达标 35 行（16 短边不足 ＋ 19 短边未知）、跨仓 5 行。
- 截图：`report/review-1280.png`、`report/review-390.png`；数据：`report/offline-qa.json`（`verdict=PASS`、`failures=[]`）、`report/stats.json`。
- 390 视口用"表转卡片"布局（`thead` 隐藏、每格带 `data-label`），因此 51 行 × 9 列在窄屏仍无横向溢出。

## 4 · 纪律核法

| 要核的 | 核法 | 结果 |
|---|---|---|
| 未改上游 yaml／表 | `git status --porcelain`（本仓）：只有 `docs/atlas-frames-linkage-v1/` 是新增；`git diff --stat` 空 | 0 处改动 |
| 未新采／未下载 | 本轮无网络取图动作；新增文件只有 CSV／MD／HTML／PNG 截图与三个脚本 | 0 张新图 |
| strict／publishable | 三张表**没有这两列**（只用 `evidence_grade`）；`grep -i strict\|publishable *.csv` 无命中 | 均 0 |
| 净新幅数 | 无新增帧入册（24 张"图在库、yaml 未写 local_path"只补记、不新增独立帧） | **0** |
| 不合并同名 | 盘盘帽≠土锅帽、格格装按套名，各自独立 object_id | — |
| 不用风格推对象 | 同件只认器物号／图注原句／同框同件／同框尺；"同背景＋同物序"判 unknown | — |
| 400 px／遮挡不放宽 | `px_gate` 16 fail、19 unknown 单列；`measure_gate` 独立成列 | — |
| 群体照不算多帧 | 5 帧 `no-group`，均不计入严格面 | — |

## 5 · 没验到的（说清楚）

- r20-faces 10 帧、r7 11 帧无 `record_id` 的帧，**只做了帧级登记**，未逐帧目检角度（角度取原表词，原表没词的记未注）。
- 海外 92 帧的 `angle_class` 由英文／中文视图词判定，**未目检**；56 帧无朝向词 → 未注，`strict_face` 记无。
- 周城冠"冠细部不足 400 px 可测"是按 641×962 全身级＋档内"仅见外轮廓"自注推的，**未做像素级细部测量**；若要坐到器物级量目，须另开一次按部位裁切测量。
- 未验上游 `faces_refs` 空字段的真实覆盖率（只说"普遍为空"，未逐 yaml 统计），因为本轮不改上游、也不以它为判据。
