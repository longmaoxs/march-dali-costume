# 验收记录 · R18 洱源山区与半山区

验收日期：2026-12-25。只采集，不绘图；不推送、不联系机构、不登录。

## 一、结论

- `evidence.csv`：26 行 × 43 列，列序与 r16 模板一致。
- 逐图 sha256 与 `evidence/R18-*.jpg` 实际字节复核：**26/26 一致，0 处不符**。
- `strict_delta`／`publishable_delta`：全 0（唯一值 `{0}`）。
- `evidence_grade`：A 5 / B 11 / C 10，无空值。
- `dedup.csv`：45 条候选全量；`admitted=no` 19 条，均写明 `exclude_reason`（旧账 round9 同图，dHash 0—1）；26 条入账项最近邻距离最小 13。
- `offline-qa.json`：`admitted 26`、`villages_covered ["源胜村","起凤村"]`、`grades {A5,B11,C10}`、`zero_cells 9`、`strict_delta 0`、`publishable_delta 0`。

## 二、双视口

| 视口 | 文件 | 尺寸 | 结果 |
| --- | --- | --- | --- |
| 1280 | `verification/qa-1280.png` | 1280×1500（首屏） | 卡片 4+1 换行正常，表格无溢出 |
| 1280 | `verification/qa-1280-full.png` | 1280×5400（全页） | 26 张卡片全部渲染，缩图加载正常 |
| 390 | `verification/qa-390-a.png` | 400×5100（iframe 390 渲染，上段） | 单列卡片，表格逐格换行，无横向滚动 |
| 390 | `verification/qa-390-b.png` | 400×5100（下段，-4400px 偏移） | 后续卡片与页脚正常 |

窄屏实现说明：Chrome headless 最小布局宽度约 500px，直接 `--window-size=390` 会按 ~500 排版导致右侧截断。因此 390 用 `qa-frame390.html`（390px iframe，整页）与 `qa-frame390b.html`（同宽 iframe 负偏移取下半段），外层窗口 400 宽截图。两文件由 `build_report.py` 与手工各生成一份，`src` 指向 `offline-report/index.html`。

## 三、CSS 修复记录

`*{min-width:0}`；`.cards{grid-template-columns:repeat(5,minmax(0,1fr))}`，窄屏 `repeat(2,minmax(0,1fr))`；`h1/.sub{overflow-wrap:anywhere}`；窄屏表格字号 11.5px；gap 表状态列改中文短标（`0`／`旧账已有／本轮 0 净新`）避免逐字换行。

## 四、已知偏差

1. 页面无发布时间的两族（洱源县政府栽秧节稿、凤凰帽稿）`published_at` 留空，`era` 按正文与页面编号推定（2026-05 / 2025），已在 `limits` 与 `sources.csv` 注明；其中前两组图本轮全判旧图，未入账。
2. 西山乡 6 幅只到乡级，村籍“未注”；其中盛装头饰近彝族支系风格，按正文“白族服饰”入账并在 `limits` 标“形制待核”。
3. 云南网凤羽白族服饰稿 13 张原图全 404，未入账，仅在 `search-log.csv` 留线索。
4. `build/` 下候选原图与接触表被 gitignore，不入库；可复现脚本已入库。
