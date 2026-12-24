# 验收记录 · A 档 25 格绘图任务书与留空清单

验收分三层：**索引可复现**（不是抄来的 25 格）、**交付物完整性**（每行必填、引用闭合）、**离线双视口**（断网、无图、无外链、1280/390 均无横向溢出）。

## 一、索引可复现（与固定索引逐键对齐）

用 `docs/atlas-index-v2b/readiness_core.py` 现场重算，再与 `matrix-update.csv` 对键，不依赖任何人工誊抄：

| 检查 | 结果 |
| --- | --- |
| `load_records` / `build_evidence_cells` 复现的证据格数 | **25** |
| `matrix-update.csv` 中 `tier=A` 全部 | 36（证据格 25 + 部件级形制格 11） |
| `matrix-update.csv` 中 `tier=A & row_kind=evidence_cell` | **25** |
| 两套 (branch, age, occasion, part) 键集合是否完全相同 | **是** |
| 三档计数（只读复核，未改动） | A=36、B=761、C=467 |

格编号 A01–A25 按索引固定顺序（周城 13 → 凤羽 5 → 甸南 2 → 金华 5），与 `MU-0446..0458 / MU-0594..0598 / MU-0746..0747 / MU-0883..0887` 一一对应，`drawing-tasks.csv` 的 `matrix_row_id` 列逐行回填。

## 二、交付物完整性自检（`verify_spec.py`，脚本退出码 0）

| 项 | 结果 |
| --- | --- |
| `drawing-tasks.csv` 行数 / 引用锚点数 | 55 行 / 108 个锚点 |
| 锚点越界或非影像（越格、`kind` 非影像） | **0 条** |
| 任务行必填字段空缺（10 个必填列） | **0 条** |
| `blank-fields.csv` 行数 / 必填字段空缺 | 103 行 / **0 条** |
| `proportion-refs.csv` 定义 / 被任务书引用 / 缺失引用 | 22 / 22 / **0** |
| `sources.csv` | 25 条 |
| 判定合计（可试画 21 + 必须留空 4） | **= 25** |
| 报告中 `<img>` / `<script>` / `<link>` / `http(s)://` / `data:image/` | **0 / 0 / 0 / 0 / 0** |
| 报告中逐格卡片数 | 25 |

写盘前 `build_spec.py` 另有一道硬门：锚点必须属于本格且为影像记录；格集合必须与取证层完全一致；否则直接退出、不出半成品（本次首次运行即以该门拦下 3 处错锚点并修正：A06 领襟、A15 领襟、A16 袖窿与下摆）。

## 三、离线双视口验收（`run_offline.sh` → `offline-qa.json`）

断网（`Network.emulateNetworkConditions offline:true`）+ 禁缓存（`setCacheDisabled`）+ 强制设备尺寸，逐视口重新 `goto` 后取数：

| 检查项 | 1280 视口 | 390 视口 | 判定 |
| --- | --- | --- | --- |
| `navigator.onLine` | false | false | 断网成立 |
| 图片数 / 内嵌图 / 解码成功 | 0 / 0 / 0 | 0 / 0 / 0 | 无图，符合「图只在忽略目录」 |
| 外链（非 # 的 href） | 0 | 0 | 无外链 |
| 外部资源（`performance` 非 data:） | 0 | 0 | 无外部请求 |
| `<script>` / `<link>` / `<iframe>` | 0 / 0 / 0 | 0 / 0 / 0 | 单文件、无脚本 |
| `documentElement.scrollWidth` == `innerWidth` == 目标宽 | 1280 | 390 | **无横向溢出** |
| 标题 / 逐格卡片 | 1 / 25 | 1 / 25 | 内容完整 |

报告在 390 下依赖窄屏断点（字号、内边距下调）与 `overflow-x:auto` 表格容器，长 id 用 `overflow-wrap:anywhere` 折行，故小视口不产生横向滚动。

## 四、未改动旧账

```sh
$ git status --porcelain
?? docs/atlas-drawing-spec/     # 仅本目录为新增
$ git check-ignore build/atlas-drawing-spec/report.html
.gitignore:1:build/            # 报告与中间文件确在忽略目录
```

`docs/atlas-index-v2b`、`docs/atlas-draw-readiness`、`00-standards` 全库无改动；tier 计数 B=761 / C=467 / A=36 保持原值；未新增任何图片文件，未推送任何图。

## 五、结论与残留

- **25 格：可试画 21 格、必须留空 4 格（A02 / A09 / A17 / A18）**；留空字段 103 条，主因依次为结构不可见 29、比例未测 18、数量不可逐点 16、视角缺失 15、颜色纹样无原文 14、主体错位 5、归属未证 4、尺寸测点未证 2。
- 21 格**全部未达「进入正式绘制」门槛**：无同人同套四视图、无字典级配色表与纹样描稿、可发布许可为 0。本目录因此**不放行绘图**，只交出任务书与留空清单。
- 残留（不计入本次交付，留给下一轮）：凤羽与金华无任何可核 cm/比例记录，须按 13 号规范现场测；全库人物照仍无逐图部件像素框，「像素框位置」一栏因此分「本格自有框（多数=无）」与「形制参照框（辅仁/AF，非本格归属）」两段写；A19 的「帽花在左」方位需逐图核，A14 的蓝/紫红两系配色不得合并。

## 六、复现命令

```sh
cd atlas-index-r2
PYTHONPATH=build/atlas-drawing-spec/.pylibs python3 docs/atlas-drawing-spec/scripts/build_spec.py
PYTHONPATH=build/atlas-drawing-spec/.pylibs python3 docs/atlas-drawing-spec/scripts/build_report.py
PYTHONPATH=build/atlas-drawing-spec/.pylibs python3 docs/atlas-drawing-spec/scripts/verify_spec.py
sh docs/atlas-drawing-spec/scripts/run_offline.sh
```

自检原始数据：`build/atlas-drawing-spec/selfcheck.json`、`build/atlas-drawing-spec/verification-data.json`；离线原始结果：`docs/atlas-drawing-spec/offline-qa.json`。
