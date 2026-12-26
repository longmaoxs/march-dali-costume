# verification — R20 va-hats 独立复核

跑于 2026-12-26。全部检查可复现：`python3 build_tables.py all && python3 build_report.py && python3 shoot.py`。

---

## 1 · 材料重取（先重判、后对照）

| # | 检查 | 结果 |
|---|---|---|
| A1 | 四张藏品页重取（O1807536／37／38／39） | HTTP 200，各 51–52 KB，正文可读 |
| A2 | IIIF manifest 重取（iiif.vam.ac.uk/collections/O18075xx/manifest.json） | 200，四份均含 `license`／`attribution`／`metadata` |
| A3 | 逐帧取 20 张 framemark 原图并目视 | 20/20 取得（700px 版用于判读，原图 1875×2500） |
| A4 | 判读顺序 | **先**写定本轮读数（本目录表格初稿），**后**才打开上游 `ready-judgment.md`／四表对照 |

## 2 · 帧归属

| # | 检查 | 结果 |
|---|---|---|
| B1 | 各页 image_id 集合 | 148: 1188–1191（4）／149: 1192–1196＋7860（6）／150: 1197–1200（4）／151: 1201–1205＋7861（6） |
| B2 | 四页 ID 集合两两求交 | **空**——无任何一帧跨登录号 |
| B3 | 与页面「images」计数比对 | 4／6／4／6，与 ID 集合数一致 |
| B4 | 20 帧去重 | 20 个唯一 ID，无重复 |
| B5 | 7861 归属 | **不可判**：绿绒面与其馀五帧藏青扎染毛巾面不同，本件为 2 部件合号 |
| B6 | 面数复算（`build_tables.py` 断言） | 2／3／2／3，合计 10 面，脚本内 `assert` 通过 |

## 3 · 尺寸

| # | 检查 | 结果 |
|---|---|---|
| C1 | 18 个量逐条重抄 | 18/18 数值复现；行数断言通过 |
| C2 | 限定词出现次数 | 全批仅 1 处 `(approx.)`，挂在 `Thickness: 5cm`（脚本 `assert` 只允许 1 行带限定词且为 D-148-4） |
| C3 | 与上游 `dims.csv` 逐格比对 | 18 行中 **2 行不符**（D-148-1 多标 approx.、D-148-4 漏标 approx.），性质为限定词错挂，非数值错误 |
| C4 | 缺项核对 | 149 无 Inner curve length；151 无 Fringe length —— 与上游记载一致 |
| C5 | 第二源检索 | 7 路（`second-source-log.csv`），**0 路构成第二源** |

## 4 · ③ 四项

| # | 检查 | 结果 |
|---|---|---|
| D1 | 四页全文逐句核（summary＋physical description） | 150 全页无 `secured`／发辫／线绳／别针 → 穿法确认缺 |
| D2 | 150 主体色检索 | 全页无正面梅花颜色描述；颜色只有 beads／fringes／stripes → 颜色判 0 |
| D3 | 151 穿法 | `tucked inside`＋`secured with a pin` 有；固定对象未写 → 支持偏弱 |
| D4 | 部位口径 | 四件均为 front／upper edge／top／lower edge／reverse 方位词，无结构部件 → 四项判 4/4 但降级注明 |

## 5 · 支系归属（⑥）

| # | 检查 | 结果 |
|---|---|---|
| G1 | 村名出现位置 | 148/149/150 各 2 次，全部在 `<div class="object-page__summary">` 内；**不在任何 `<td>` 著录字段** |
| G2 | Place of origin 字段性质 | 四页均 `data-field=placesOfOrigin` + `data-id=x29911` → 受控词条 `Yunnan (made)` |
| G3 | Brief description 层级 | 四件均写 `Dali City`（151 为 `Dali City, Yunnan Province`），村名不进 Brief |
| G4 | 151 村名计数 | 全页 `Zhou Cheng` **0 次** |
| G5 | 叙述段句式比对 | 148/149/150 三句结构一致（`Originating from Zhou Cheng village in Dali, Yunnan province, this…`）→ 同模板，按独立性合并计 1 份 |
| G6 | 反推检查 | 151 支系判定中未使用 148/149/150 的村名（`branch-origin.csv` BR-04 已注明禁止反推） |
| G7 | 151 帧数 | 自数 6 帧（1201/1202/1203/1204/1205/7861），与页面 images 计数一致 |
| G8 | 补读帧是否改面数 | 不改，仍 3 面（1204=0／1202=90／1203=180）；7861 不落任何立面 |

## 6 · ④ 许可

| # | 检查 | 结果 |
|---|---|---|
| E1 | manifest `license` | 四份均指 `https://www.vam.ac.uk/info/va-websites-terms-conditions` → **非 CC** |
| E2 | manifest `attribution` | 四份均 `©Victoria and Albert Museum, London` |
| E3 | 下载条款原文 | 非商业研究/私学、教学、非商业出版 ≤A5 且 ≤4000 册、非商业在线 ≤768px 且 ≤5 年；其余走 commercial terms |
| E4 | 文本条款 | 第 2 节：非商业可免费使用，须充分署名；商业化须授权 |
| E5 | `license_class` 断言 | 4/4 行 `internal-only`（脚本 `assert`） |
| E6 | `publishable` 越界检查 | 全目录无任何表把 `publishable`／`strict` 置 1；用等号写法全文检索时，命中项均为禁止性表述，无一处为真值 |

## 7 · 计分自检

| 项 | 值 | 校验方式 |
|---|---|---|
| 矩阵行数 | 66 | 脚本 `assert` + `Counter` |
| 支持／推翻／不可判 | 40 / 22 / 4 | 同上 |
| 帧表行数 | 20 | `assert len==20 and len(set(frames))==20` |
| 尺寸表行数 | 18 | `assert len==18` |
| 许可表行数 | 4 | `assert all(internal-only)` |
| 第二源表行数 | 7 | `assert all(counts=='否')` |
| 支系表行数 | 4 | `assert` 前三行均为「可落周城（叙述层）」、第四行为「只能落大理市」 |

## 8 · 报告与双视口

| # | 检查 | 结果 |
|---|---|---|
| F1 | `report/index.html` 生成 | 33,978 B，自包含（无外链 CSS/JS/图片） |
| F2 | 1280 视口 | 整页截图 `report/viewport-1280.png`；`overflow_x=0` |
| F3 | 390 视口 | 整页截图 `report/viewport-390.png`；`overflow_x=0` |
| F4 | 目视复核 | 两视口标题、指标卡、三态卡、表格均正常；窄屏表格横向滚动不撑破页面 |

## 9 · 边界与残余风险

- **角度为目视估计**，不确定度 ±12–15°，只判带不判 ±10。没有同框参照、无转台刻度、无畸变校正 —— 这是本轮的硬边界，不在本轮解决。
- **量的定义未著录**：Outer/Inner curve length 等五项无量法说明，作比尺反推时属 `inferred`。
- **图录是否有纸本收录无法证伪**：`SS-03` 只记「未获」，不记「不存在」。
- **不接触机构**：馆内量测表、征集档案未申请，属"可查而未查"，不是"不存在"。
- **未采新图**：20 帧全部在册，净新 0；下载仅用于判读，未入库、未登记为证据。
