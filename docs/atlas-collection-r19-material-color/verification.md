# 验收记录 · r19 材料与颜色证据

## 一、构建校验（`build_report.py`，退出码 0）

| 项 | 结果 |
| --- | --- |
| 构建状态 | PASS，0 项错误 |
| `sources.csv` source_id 唯一 | 通过（33 个来源 + 1 个影像平台） |
| `material-evidence.csv` ev_id 唯一 | 通过（50 行） |
| `objects.csv` object_id 唯一 | 通过（18 行） |
| `evidence.csv` cid 唯一 | 通过（7 行） |
| `review.csv` cid 唯一 | 通过（41 行） |
| `literature.csv` record_id 唯一 | 通过（9 行） |
| 材料证据的 source_id 均在 sources.csv | 通过（50/50） |
| review 中“include 且净新”集合 == evidence.csv | 通过（7 = 7） |
| evidence SHA-256 互不重复 | 通过（7 个唯一） |
| 逐图原件 SHA-256 与 evidence.csv 比对 | 7/7 一致 |
| evidence.csv / review.csv 无 strict、publishable、tier 字段 | 通过 |
| 五张表无“已授权”字样 | 通过 |

## 二、断网双视口验收

对象：`evidence/cache/atlas-collection-r19-material-color/report.html`（单文件，7 张图全部 `data:image/jpeg;base64`，无外链 CSS/JS/字体；Git 忽略，可由 `build_report.py` 重生成）。
环境：macOS，Google Chrome headless（`--allow-file-access-from-files`，本地 `file://` 打开，断网状态）。

390 px 视口用 390×844 的 iframe 承载（新 headless 窗口最小宽 500 px，直接 `--window-size=390` 会得到 500 的实际视口）。

| 视口 | 视口宽×高 | 横向溢出 | 文档宽 | 图片解码 | 破图 | 外链资源 | 卡片 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 桌面 | 1280×900 | 0 px | 1280 | 7/7 | 0 | 0 | 7 |
| 手机 | 390×844 | 0 px | 390 | 7/7 | 0 | 0 | 7 |

- 页面内自测（`#qa-out`，隐藏节点）输出：`overflowX=0|docW=390|imgs=7|broken=0|decoded=7|external=0|cards=7`（390）；`overflowX=0|docW=1280|imgs=7|broken=0|decoded=7|external=0|cards=7`（1280）。
- 390 px 下 KPI 由 6 列改 2 列、卡片改单列、图片由 16:10 改 4:3；宽表在容器内横向滚动，不撑破页面。
- 截图：`/tmp/r19-offline/shot-1280.png`、`/tmp/r19-offline/shot-390.png`（临时目录，不入仓）。

## 三、数据核验要点

- 材料证据 50 = 色名 15 + 布料 9 + 工艺 8 + 染料 7 + 银饰 5 + 刺绣 3 + 布扎 3。
- 材料证据等级：A 28、B 21、C 1（C 为“葱绿”非白族语境的对照条，显式标负证据）。
- 影像：候选 247 → 判读 41 → 入选 33（A 12／B 21）→ 净新 7（A 1／B 6）。
- 去重：旧库同字节 12 幅、dHash ≤ 6 近似 105 幅；入选 33 幅中 25 幅旧库已有。
- 授权：净新 7 幅中 PD 1、CC BY-SA 4.0 4、CC BY-SA 2.0 1、CC BY 2.0 1，全部可用（需署名）。
- 原图注：7 幅均有 Commons 原始描述，`caption_original` 照录未译；`caption_review` 为中文判读。

## 四、本轮未取得（如实记录）

- **馆藏号**：云南省博物馆、云南民族博物馆、大理州博物馆的公开藏品页均未给编号；Commons 摄影只拍到展签名称。`objects.csv` 记“未标注”，未编造。
- **大理州博物馆展厅实拍**：官网栏目图有白族服饰，但为馆方版权图，未入 `evidence.csv`。
- **海外馆藏**：仅取得日本国立民族学博物馆（Minpaku）一套白族服装的展柜照；大英博物馆、V&A、大都会的“白族”检索无白族明确命名藏品，未硬凑。
- **白族蜡染**：国家级、省级名录均无“白族蜡染”，公开图文亦无，记负证据（ME24）。
- **白语色名读音**：未能取得《白语简志》原书，记音改由 LangMap 转写，已在 ME44 标注“未核原书”。
- **反爬/超时**：Commons API 与云南民族博物馆页面多次 SSL 握手超时，均重试后取得，未绕过任何验证。
