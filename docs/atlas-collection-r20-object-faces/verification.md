# verification.md — R20 对象面部专项验收记录

执行环境：macOS，分支 `longmaoxs/jinhua-lane-overseas`，日期 2026-12-26。
除取数阶段访问博物馆站点外，生成阶段不联网；所有检查可由本目录脚本重跑。

---

## 1. 文件完整性

| 文件 | 应有 | 实测 | 结果 |
|---|---|---|---|
| `object-faces.csv` | 逐视角长表 | 1 表头 + 34 数据行 | ✅ |
| `faces-check.csv` | 一件一行 | 1 + 7 行 | ✅ |
| `single-face.csv` | 可锚不可用 | 1 + 9 行 | ✅ |
| `no-multiview.csv` | 逐馆审计 | 1 + 14 行 | ✅ |
| `stats.json` | 计数 | 存在，与表一致 | ✅ |
| `README.md` / `handover.md` / `verification.md` | 存在 | 存在 | ✅ |
| `report/index.html` | 自包含 | 22.7 KB，无外链 `<img>`／`<link>`／远程 CSS | ✅ |
| `verification-1280.png` / `verification-390.png` | 双视口 | 1280×5249 / 390×6462 | ✅ |

## 2. 数值自检

```
python3 build_tables.py
```
- 多视角对象 7（白族 6／彝族 1）；逐图判读 34；计面视角 12；去重后可计严格面 10
- 满足 ≥2 严格面 4 件；不足 3 件 → 4 + 3 = 7 ✅
- 面数合计 2+3+2+3+0+0+0 = 10 ✅
- 带尺寸对象 4 件、量数 18（5+4+5+4）✅
- `net_new` 合计 yes 7 / no 0（与 `01-evidence/objects` 逐条比对，无重复）✅
- 逐馆判定：会多视角 2／无对口对象 1／不给多视角 3／无公开库 1／有库无接口 1／拦截 2／不可达 4 = 14 ✅
- `strict` = 0、`publishable` = 0，未出现这两个词以外的等级标签 ✅

## 3. 数据真伪抽检（回原页/原 API 核对）

| 编号 | 页面/接口原文 | 表中记录 | 结果 |
|---|---|---|---|
| R20OF-001 | `images: 2026PP1188,1189,1191,1190`；physicalDescription「The front is hand-embroidered in white cross stitch… The reverse is covered with …red- and green-striped」 | 1191＝正面 0°、1190＝背面 180°、1188/1189＝3/4 不计 | 一致 |
| R20OF-002 | `Length 54 / Thickness 8 / Height 12 / Length 20`；「front … coloured silks」「reverse … red and green stripes」 | 54/8/12/20；正 1195、侧 1193、背 1194 | 一致 |
| R20OF-004 | `Length 56 / Length 37.5 / Height 14 / Thickness 5.5` | 同值，未四舍五入 | 一致 |
| R20OF-005 | `FE.263:1 to 3-2018`，6 图，无 `dimensions`；「two jackets with different sleeve lengths and one sleeveless outer jacket」 | 6 图全平铺、0 面、`dims_hits=0` | 一致 |
| R20OF-007 | SMVK `2012.02.0002`，5 图（_3–_6） | 整幅平铺 1 + 局部 4，0 面 | 一致 |
| R20OF-006 | SMVK `2012.02.0001`，4 图（_3–_5） | 整幅平铺 1 + 局部 3，0 面 | 一致 |

**未做的处理**：未把「Length」自行指派到具体部位；未把未注明测点的 5 个／4 个量并入比例表；
未把「Yunnan」升格为村；未把 `FE.263:1 to 3-2018` 六图当成单件三视图。

## 4. 全部引用 URL 可达性

对 `faces-check.csv` / `single-face.csv` 里 13 个唯一 `page_url` 逐个 GET（`curl -L -A Mozilla/5.0`，20s）：

- **200：13 个**（V&A 5、SMVK 2、云南省博 4、云南民族博 2）
- 403／000：0 个

机构站点可达性另记在 `no-multiview.csv`：大英 403、大理州博 403、Brooklyn／quai Branly 超时、
贵州省博／广西民族博 DNS 不可解析、Rietberg 无公开库入口、Pitt Rivers 有库无接口。
**以上均未绕过**，未登录、未使用代理。

## 5. 双视口渲染验收

| 视口 | 尺寸 | 检查项 | 结果 |
|---|---|---|---|
| 1280 | 1280×5249 | 无横向滚动；6 个 KPI 一行排开；表格列宽不挤压 | ✅ |
| 390 | 390×6462 | KPI 转 2 列；标题不断词；宽表落在 `.scroll` 容器内横向滚动，**页面本身无横向溢出** | ✅ |

生成方式：`python3 shots.py`（Chrome `--headless=new`；390 用 390px iframe 包一层）。
宽表在 390 下设 `min-width:760px`，靠容器滚动而非压缩列宽——这是本轮唯一为移动端加的样式。

## 6. 判定口径复核

- [x] 严格面＝可判读立面 ＋ 角度落 0±10／90±10／180±10
- [x] 平铺、俯视、45°/135°、局部细节一律 `counts_as_face=0`
- [x] 每个 `counts_as_face=1` 都给了 `judge_note`（页面原文或人台朝向）
- [x] 同一性依据＝同页同号；一页多件的（FE.263）明确标注只能锚到「套」
- [x] 只单面的与「多图 0 面」的分列 `single-face.csv`，给 `code`，不硬凑
- [x] 逐馆审计含「不给多视角」3 家，写明是结构缺图位而非未找到
- [x] 尺寸只抄页面值、标单源、未换算、未指派测点
- [x] 每表落盘即本地提交（见 git log）
- [x] 未 push、未联系机构、未登录、未绕墙、未使用代理
- [x] 400px 图片门槛未放宽（判读用 1000px 宽原图）
