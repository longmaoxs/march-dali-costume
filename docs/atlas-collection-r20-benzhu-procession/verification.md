# 第二十轮 · 验收记录（atlas-collection-r20-benzhu-procession）

验收时点：2026-12-26。工具：Playwright + 本机 Chrome（headless），离线模式（路由拦截全部 http/https 请求）。

## 一、计数核对

| 项 | 期望 | 实测 | 结论 |
|---|---|---|---|
| `included/` 文件数 | = evidence 行数 = 36 | 36 | 通过 |
| evidence 行数 | 36 | 36 | 通过 |
| 每张 included 的 sha256 | 与 evidence.sha256 一致 | 36/36 一致 | 通过 |
| 每行 `local_path` 存在 | 36 | 36 | 通过 |
| 最小像素宽 | ≥560 | 652 | 通过 |
| `strict` 列 | 全 0 | 全 0 | 通过 |
| `publishable` 列 | 全 0 | 全 0 | 通过 |
| `rights` 列 | 全部 `public-web-research-only` | 36/36 | 通过 |
| `undetermined.csv` | 6，且不进 evidence | 6 / 0 交叉 | 通过 |
| `dedup.csv` 行数 | = 候选数 | 247 | 通过 |
| 判重分项求和 | 36+6+17+32+4+9+143 = 247 | 247 | 通过 |

判重分项：纳入净新 36、单列未定 6、旧账同 sha 17、旧账 dHash≤6 共 32、批内重复 4、尺寸不达标 9、非仪仗主体（未选）143。

## 二、双视口（1280 / 390）离线渲染

`qa/offline-qa.json` 摘录：

| 视口 | 图像总数 | base64 内嵌 | 解码成功 | 外链 `<a>` | 外链 `src` | 文档宽 / 视口宽 | 表格横向溢出 | 卡片溢出 |
|---|---|---|---|---|---|---|---|---|
| 1280 | 36 | 36 | 36 | 0 | 0 | 1280 / 1280 | 无 | 0 |
| 390 | 36 | 36 | 36 | 0 | 0 | 390 / 390 | 无 | 0 |

- 离线：`navigator.onLine = false` 下加载 `file://` 页面，36 张图全部 `naturalWidth > 0`，无一张坏图。
- 无外链：`a[href^=http]` 与 `[src^=http]` 计数均为 0；报告内全部图像为 base64 内嵌，不依赖网络。
- 无横向溢出：`documentElement.scrollWidth == clientWidth`（两个视口均相等）；5 张表（tc / ta / tr / tv / td2）在 390 下 `scrollWidth == clientWidth`，均已用 `table-layout:fixed` + 断行兜住，靠 `.tw` 容器自身滚动而不是撑破页面。
- 截图 8 张：`report-1280-{top,cards,table,bottom}.png`、`report-390-{top,cards,table,bottom}.png`。

## 三、内容抽检（逐张放大回看后改过的三处）

1. **万民伞 vs 銮驾**：R20-DL-10 原记"两顶銮驾"，放大后确认为两柄长杆绣花伞盖 + 一人抱红鼓；銮驾实为 R20-DL-15/16/17 的琉璃瓦亭轿。已在 `artifacts.csv` 拆为 A01（銮驾）与 A05（万民伞），并在 R20-DL-10 的 note 中写明"修正"。
2. **鼓制**：周城 R20-DL-03 为架鼓（堂鼓）+ 大钹，非挎鼓；已改 `parts_visible` 与 A14。
3. **两处撤账**：
   - `P24-01`（2025 年海印接本主，网易转大理融媒）经 dHash 比对与 r18 账内 `m.yunnan.cn` 同图距离 0，判重复，剔除 → 净新由 37 降为 36。
   - `P06-13`、`P06-16`（观远《本主节全纪实》）村属不可确认，撤出主账；该图集其余非西湖段帧一并单列或未选。

## 四、已知局限（写清不遮掩）

- **21 帧缺 `media_url`**：P07（观远·西湖）、P08（苍山独狼·周城）两页为图集型，逐图直链未在首轮抓取时留存；本轮重抓该两页时页面内容已变（P07 多出 3 张，编号整体位移），为避免"编号错位导致图文不符"，**放弃重抓**，保留原文件并以 sha256 作为身份标识，`note` 列已注明。页面级 `page_url`／作者／日期／标题完整。
- **鹤庆、剑川（本主巡境）净新为 0**：见 README 第五节，属公开图源缺失，不是漏采。
- **剑川 2 幅属太子会**：场合已单列，未与本主巡境混记。
- 观远《本主节全纪实》30 余幅队伍全景（万民伞、执旗、抬轿）质量好但逐图无村名，整组单列 `undetermined.csv` 仅取 5 幅代表帧，其余未入账。

## 五、复核命令（可复现）

```bash
cd docs/atlas-collection-r20-benzhu-procession/scripts
python3 build_ledger.py     # 重生成全部 CSV 与 included/
python3 build_report.py     # 重生成离线单文件报告
python3 qa.py               # 双视口离线渲染 + 重新出 8 张截图与 offline-qa.json
```

脚本依赖：Pillow、playwright（channel="chrome"）。`baseline.py`／`harvest.py`／`dedup.py` 需在仓库根目录的 `build/atlas-collection-r20-benzhu-procession/` 下运行（`build/` 已被 `.gitignore` 忽略，脚本副本随交付目录提交）。
