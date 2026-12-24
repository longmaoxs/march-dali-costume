# 验收记录 · R13 大理坝区白族服饰采集

- 日期：2026-12-24（Asia/Shanghai）
- 环境：macOS 本地（`client:1072024:3744261393102579`），Python 3（标准库），Google Chrome（headless）
- 验收对象：`docs/atlas-collection-r13-dali-ba/` 全部表与文档 + `evidence/cache/atlas-collection-r13-dali-ba/report.html`

## 1. 数据完整性

| 检查 | 结果 |
|---|---|
| `evidence.csv` 行数 / 列数 | **70 / 42** |
| SHA256 唯一性 | **70 / 70**（无重复文件） |
| dHash 唯一性 | **70 / 70**（无同轮近似重复） |
| `image-delta.csv` 行数 / 列数 | 70 / 20（`net_new` 全为 1，`strict_delta`、`publishable_delta` 全为 0） |
| `review.csv` 行数 / 列数 | 70 / 17（`strict_ok`、`publishable_ok` 全为 NO） |
| `dedup.csv` 行数 / 列数 | 442 / 18（440 条自动判定 + 2 条代理副本补录；`admitted` YES 70 条与 evidence 70 幅一一对应；含 16 条候选旧库 SHA 命中、17 条同轮 dHash 重复候选，其中流入册的仅 13 + 2） |
| `sources.csv` 行数 / 列数 | 17 / 11（其中 F01、F02 净新 0，已在备注写明） |
| `literature.csv` 行数 / 列数 | 12 / 14（临展展品说明、院校展板、沙坪集市、上关沿革、蝴蝶泉地址等） |
| `search-log.csv` 行数 / 列数 | 30 / 9（含全部撞墙记录） |
| `coverage.csv` 行数 / 列数 | 16 / 10（村×场合矩阵 + 5 条 0 覆盖说明） |
| 登记号连续性 | **R13-001 … R13-070**（去除旧库重合与同轮重复后按序重编，`evidence`/`image-delta`/`review` 三表编号一致） |
| `dedup.csv` ↔ `evidence.csv` 对账 | `admitted=YES` 70 条与 evidence 70 幅逐条对齐（含 F14/F17 两条代理副本补录） |
| `local_path` 指向文件存在性 | **70 / 70 命中**（缓存目录 `originals/` 共 70 个图片文件） |
| 图片是否落在 git 忽略目录 | 是（`evidence/cache/…`，`.gitignore` 含 `evidence/cache/`）；`docs/` 下 **0 个图片二进制** |

## 2. 净新口径复核

- 目检候选 **83 幅** → 剔除 **13 幅**旧库 SHA 重合（F01 3、F02 8、F08 2）→ 再剔除 **2 幅**同轮像素重复
  （F04 `c30`/`c32` 与 `c14`/`c16` 逐像素差 0，仅编码不同）→ **净新 70 幅**。
- 70 幅与旧库的最近 dHash 距离区间 **14–20**（阈值 ≤4 才算近似），全部为净新。
- 口径提示：round12 README 的「12,201 SHA」与本轮基线（`load_baseline` + 仓库 `docs/**/*.csv` 全量 SHA/dHash，
  ≈6824 SHA / ≈2987 dHash）口径不同，**不可直接相减比较**；本轮所有判定以 SHA 硬判 + dHash 近似判两段执行。

## 3. 离线自包含

对 `report.html` 做字符串扫描与渲染双检：

| 检查项 | 结果 |
|---|---|
| `src="http` 外链图片 | **0** |
| `href="http` 外链链接 | **0** |
| `<script>` | **0**（无脚本、无网络请求） |
| 内嵌图片 `data:image` | **70**（与登记数一致） |
| 文件体积 | 41.2 MB（单文件，base64 内嵌） |
| 打开方式 | `file://` 直接打开即可，无需服务器、无外网 |

图片均从 `evidence/cache/…/originals/` 读入并 base64 内嵌；正文中的 URL 仅为**纯文本引注**，不是可点击外链、不触发请求。

## 4. 双视口渲染验收

| 视口 | 方法 | 结果 |
|---|---|---|
| **1280 px** | Chrome `--headless=new --window-size=1280,1500` 直接截图 `file://…/report.html` | 通过：标题/KPI/场合表/村覆盖表/来源族表/逐图卡片均单列对齐，无横向溢出；卡片图片、登记号、地点、场合、部件、人物（含“未具名/未注”）、年代、像素/字节、dHash、授权状态、村籍原文、备注全部完整显示 |
| **390 px** | Chrome headless 对窗口宽有 500px 下限（实测 `window.innerWidth=500`），故改用 **390px iframe 容器**（iframe 版式视口＝390）渲染同一 `report.html` 后截图 | 通过：标题与范围说明自动折行；KPI 变两列；场合表与村覆盖表在手机上只保留“地点/日常/栽秧会/合计”（赶街、三月街、火把节、绕三灵与备注列按移动端规则收起，0 覆盖信息另由警示块承载）；逐图卡片回落为单列（图在上、字段在下），无横向溢出 |

- 1280 截图：页面顶部（KPI + 场合 + 村覆盖 + 0 覆盖警示）与卡片区（F03 逐图 5 幅）分别核过；
- 390 截图：顶部与「来源族 / 逐图」过渡段核过，卡片单列布局正常；
- 两视口均为**断网条件下**（`file://` + 0 外链 + 0 脚本）渲染。

## 5. 逐图目检留痕（本轮纠错记录，供后人复核）

1. F07（1988 沙坪街子）最初按 contact sheet 小标签误记为 `c39/c43/c44`，回原图核对后纠正为 **`c10/c16/c19`**；
   `c40` 为“老人看照片”（非服饰主体）故排除。教训写入 `handover.md`：选片号必须回原图确认。
2. F05（上关）、F06（挖色）候选里混入站点图标（相机 emoji、银杏叶、花朵 SVG），已剔除；
   F05 最终取 `c6/c10/c24`（集市全景、摊主老年女装、做小吃三人组）。
3. F08（新京报）`c3` 为页面横幅「故乡里的中国」、`c9` 为扎染布局部，均不符；改为 `c5/c6/c7`（西城尾村老人）+ `c10/c11`（周城芸作写真）。
4. F10/F12 页内图注连续但未编号，**图注与图位不能一一对应** → 原图注降级为“无（正文无逐图说明）”，并在备注写明原因。
5. 同轮像素重复（F04 c30≡c14、c32≡c16）在计算 dHash 时即暴露（dHash 完全相同），逐像素差 0 后剔除。

## 6. 未做与不能做（如实说明）

- 未联系任何媒体、摄影师、机构；未登录任何站点；未绕反爬（云南网 `/pic/`、美篇、头条、知乎一律记录后放弃）。
- 未取得任何再发布授权与肖像权，故 `publishable_delta` 为 0；本轮**不存在**“可发布件”。
- 离线报告放在 git 忽略目录，未推送、未上传、未分享。

## 7. 复现命令

```bash
python3 docs/atlas-collection-r13-dali-ba/build_report.py
# 1280 验收
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu \
  --screenshot=/tmp/r13_1280.png --window-size=1280,1500 \
  "file://$PWD/evidence/cache/atlas-collection-r13-dali-ba/report.html"
# 390 验收（headless 最小窗宽 500，故用 390px iframe 容器）
```
