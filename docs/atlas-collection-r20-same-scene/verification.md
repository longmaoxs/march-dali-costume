# 验收记录 · r20-same-scene

验收时间：2026-12-26　执行：Orca worker（task `task_b8c847a8ef53`，dispatch `ctx_c7b95aa45cef`）
交付目录：`docs/atlas-collection-r20-same-scene/`

## 1　机器可核项（脚本核对，非目测）

| 检查项 | 期望 | 实测 | 结论 |
|---|---|---|---|
| `same-scene.csv` 行数 | — | **23** | 与 README/report 一致 |
| `frame-diff.csv` 行数 | >0 | **95** | 每帧 3–6 项，无 0 项帧 |
| `unusable.csv` 行数 | >0 | **29** | 12 类原因码 |
| `dedup.csv` 行数 | = 23 + 29 | **52** | 净新 23 + 不可用 29，逐帧都有判重记录 |
| `tourist-rental.csv` 行数 | 0（本轮无可证租赁） | **0** | 表头保留 |
| 每帧图片存在 | 23/23 | 缺 0 | `images/` 与 CSV `filename` 一一对应 |
| sha256 唯一 | 23 | 23 | 无重复帧进账 |
| dHash 唯一 | 23 | 23 | 同上 |
| 入账帧判重结论 | 全为 `new` | 23/23 `new` | 无 `old-sha`/`old-url`/`old-near` 混入 |
| `strict` / `publishable` | 全 0 | 全 0 | 违规 0 行 |
| `evidence_grade` 取值 | 仅 A/B/C | A=4 / B=13 / C=6 | 未出现 strict/publishable 式评级 |
| `caption_basis` 空值 | 0 | 0 | 每帧都有原文依据 |
| 最小图像尺寸 | ≥420×300 | 640×426 | 全部达标 |
| 覆盖场次 | — | S1 S2 S3 S5 S6 S7（S4=0） | 6/7，缺口已写明 |

复核命令：

```bash
cd docs/atlas-collection-r20-same-scene
python3 - <<'PY'
import csv,os
sc=list(csv.DictReader(open('same-scene.csv',newline='',encoding='utf-8')))
dd=list(csv.DictReader(open('dedup.csv',newline='',encoding='utf-8')))
assert all(os.path.exists('images/'+r['filename']) for r in sc)
assert all(r['strict']=='0' and r['publishable']=='0' for r in sc)
assert all(r['verdict']=='new' for r in dd if r['kept']=='yes')
print(len(sc), len(dd), 'ok')
PY
```

## 2　去重可追溯

- 基线三路：sha **8561** / dHash **8100** / URL **9259**（扫 415 个 CSV、33593 行，覆盖 atlas-index-v2b 与 atlas-collection、r7、evidence-index、archive-r8、texts-r8、overseas-r8、form-pilot、jinhua-* 各 worktree，**含 r20-staged 的 evidence.csv**）。
- 扫描为只读，未写入任何旧账目录；基线文件 `.baseline-sha.txt` / `.baseline-dhash.txt` / `.baseline-urls.txt` 随册提交，可复核。
- 典型判重：海印村 T07 四帧、双廊 T08 两帧、光邑村 T06#12/#13/#14 全部 `old-near`（dhash 距离 0–4），故 S2 只余 4 帧净新；T14#03/#12 为 `old-sha` 精确同图。

## 3　双视口验收（1280 / 390）

`report/index.html` 为离线自足页面（无外链、无 JS），图片走相对路径 `../images/`。

- **1280**：`qa/verify-1280.png`（1280×2500）。检查通过：KPI 行 5 列不折行；卡片左图右文两栏；差值表 5 列完整、`可见差值` 列以强调色标出；场次覆盖表 5 列可读。
- **390**：`qa/verify-390.png`（390×1700）。检查通过：标题两行内换行；KPI 折为 2 列；`frame3` 左中右三段纵向堆叠；表格进入横向滚动容器，不再撑破视口；卡片改为图上文下。

> 390 视口的取法：Chrome headless 在 macOS 上会把窗口宽度夹到 500px 最小，直接 `--window-size=390` 会得到"500px 布局被裁成 390px 图"的假结果（首次截图即出现此现象）。改用 500px 窗口内嵌 `width:390px` 的 iframe 渲染同一页面，再裁切到 390×1700，得到真实 390 CSS px 布局。此坑已记录，避免后续误判。

## 4　内容抽查（三次回看图）

| 帧 | 抽查点 | 结果 |
|---|---|---|
| `AC20-SS-014`（T13#07） | 八名演员 vs 五名拍摄者是否真在同一光位 | 是。同一阴天散射光，前后两排亮度一致；鞋、道具、头部高度都能同帧对比 |
| `AC20-SS-023`（T15#22） | "日常装即演出服"是否成立 | 成立。黑领褂＋蓝染大围腰＋白头帕，无亮片无彩绣；与围观者饱和度接近，已在 `review.csv` 记为修正项 |
| `AC20-SS-008`（T09#11） | 夜景帧是否该降级 | 是。主体靠闪光灯、围观者只剩头顶，差值只能单侧成立，已写进 `visible_delta` 并定 C 级 |

## 5　未做与不能做

- **赛装 S4 净新 0**：不是检索不足，是该场次公开图在拍摄方式上不产生同框（舞台/观众分离、广角俯拍、仅人群）。已在 README §6 与 report §6 写明。
- **游客租赁 0 条**：无店家招牌/化妆台/摄影师引导等可核线索，故不硬算。`tourist-rental.csv` 仅留表头。
- **未做转载**：只记录可视图注与部件，不复制整图进正文；`rights=public-page-citation`。
- **未推送、未联系机构、未登录**：全程只读公开页面。

## 6　结论

本册可支撑的论断只有一句：**在同一帧、同一光、同一景深内，盛装/演出队伍与日常装旁观者之间存在系统性、可见的部件差值**（头饰高度与层数、银饰件数、颜色饱和、鞋型、道具），因此 staged-vs-daily 的差值不能用"拍摄条件不同"解释。
不能支撑的论断：任何关于"哪种更正统""哪种更古老"的价值判断——本册只记看得见的，不做形制断代。
