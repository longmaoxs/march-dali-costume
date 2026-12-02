# 图例与图版

README 用的示意图。01 为栅格（真实卡面 + 标注）；02、03 为手写 SVG（可 diff、可改字）。PNG 是同名 SVG 的 2× 渲染，社交发布也用 PNG。

| 文件 | 用途 | 源 |
|---|---|---|
| `branches-map.html` / `png/branches-map.png` | **支系分布图 v3**：27 条落点（含州外三支）+ 县级白族占比 + 三档标识 + 空心圆标县域级待考；邻县（玉龙/永胜/兰坪/隆阳）浅底；右下角项目 logo；PNG 3000×4000 印刷版，`png/branches-map-web.png` 为 1500×2000 网页版 | `system/tools/branches_map.py`（数据 `geo/`、`branches-map-points.yaml`） |
| `png/legend-card.png` | 怎么读一张卡：真实甸南卡 + ①② 引线标注 + 六条释义 | HTML 渲染（源在同目录 `legend-card.html`） |
| `legend-pipeline.svg` / `png/` | 证据→数据→母版→输出的流水线与 G0–G6 闸门 | SVG |
| `legend-status.svg` / `png/` | 支系状态、证据等级、断言置信 | SVG |
| `branches-wall.png` | 六个支系头饰两排对照（README 头图下方） | Pillow 拼版，源图 `archive/legacy/heads/` |
| `png/logo*.png` | 标志预览 | `docs/figures/brand/` |
| `brand/logo-lockup-clear.png` | 支系图右下角落款用的去底 logo（由 `logo-lockup.png` 键出米色底生成） | `brand/logo-lockup.png` |

改图规矩：图里的数字（支系数、状态数）必须与 `README.md` 现状表一致；改数要同时改两处。
