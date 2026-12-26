# R20W 验收记录

采集日 2026-12-26｜目录 `docs/atlas-collection-r20-wenshi/`｜分支 `longmaoxs/atlas-evidence-index`

## 1. 表结构自检

| 表 | 行 | 列数 | 主键唯一 | 无内嵌换行 | 空值处理 |
|---|---:|---:|---|---|---|
| `wenshi.csv` | 42 | 18 | WIT-01…42 连续无重 | 是 | 页码/图版无信息处写“目录未标页”“unk”，不写 0 |
| `village-museums.csv` | 6 | 17 | VM-01…06 无重 | 是 | `evidence_grade` 用 `—`（非评分对象） |
| `genealogy.csv` | 12 | 13 | GEN-01…12 无重 | 是 | `quote_verbatim` 空＝未获原文，`quote_status` 说明原因 |
| `candidates.csv` | 6 | 7 | C-01…06 无重 | 是 | — |
| `sources.csv` | 16 | 9 | W01–W07 / L01–L09 无重 | 是 | `admitted_count` 由脚本按表内引用重算 |
| `review.csv` | 3 | 16 | VR20W-001…003 与影像一一对应 | 是 | 婚况/年龄未述写“未述” |
| `evidence.csv` | 3 | 15 | 与 review 同号 | 是 | — |
| `image-delta.csv` | 3 | 19 | DR20W-001…003 | 是 | — |
| `search-log.csv` | 18 | 6 | seq 连续 1–18 | 是 | 失败与拦截照记 |

校验命令：

```
python3 build_tables.py   # 重新生成全部表，输出行数与分级统计
python3 build_report.py   # 由表生成 report.html，不手写数字
```

`build_tables.py` 统计输出：

```
wrote wenshi.csv 42
wrote village-museums.csv 6
wrote genealogy.csv 12
wrote candidates.csv 6
wrote sources.csv 16
wrote search-log.csv 18
wrote image-delta.csv 3
wrote review.csv 3
wrote evidence.csv 3
wenshi rows 42 | museums 6 | genealogy 12 | candidates 6 | sources 16 | net_new 3 {'A': 0, 'B': 1, 'C': 2}
```

## 2. 净新判定

基线：`scan_baseline.py` 扫描全仓（排除 `build/`、`.git`、本轮目录）得 **399 张**图片，
建 `sha256 -> 路径` 与 `dHash64 -> 路径` 两张索引（`baseline.json`）。

判定规则：`sha256` 相同 → 判旧；否则取 dHash 汉明距离，**≤4 判旧**，≥5 计净新。

| 记录 | sha256 | 距基线 | 最近邻 | 结论 |
|---|---|---|---:|---|
| R20W-001 源胜村田家乐 | d9e36290… | 20 | `docs/atlas-collection-r18-eyuan-hills/evidence/R18-021.jpg` | 净新 |
| R20W-002 1985 三月街 | 2da68fb9… | 22 | `01-evidence/photos/heqing-dianbei/p15-sitting-weaving.jpg` | 净新 |
| R20W-003 桑岭村演出 | ee4a5d11… | 19 | `docs/atlas-collection-r19-male/verification/qa-1280.png` | 净新 |

反向验证（判旧有据）：风花雪月网三月街 14 张中，5 张 `sha256` 与仓内
`evidence/cache/atlas-collection-r13-dali-ba/originals/8a4e734295/` 下的文件**完全一致**（距离 0），
说明该批图早已入账，本轮不重复计。

## 3. 口径复核

- `strict_delta = 0`、`publishable_delta = 0`：三幅均无著作权人授权、无人物肖像许可。
- 只用 `evidence_grade`：A×0 / B×1 / C×2，未使用任何“strict 级可用”表述。
- 村籍：R20W-001 由正文点到“洱源县凤羽镇源胜村”；R20W-003 由正文点到“桑岭村”；
  R20W-002 图注只到“三月街”，故 `locality=大理市|（三月街街场，村籍未注）`，不入村。
- 族属/性别/婚况/年龄：仅按原文与画面可辨记录，婚况与年龄三幅均“未述”。
- 无推送、无联系机构、无登录、无绕墙：`lscangku.com` 直连返回 403 后未换代理、未绕，
  改用 web_fetch 取同一公开页；豆丁仅读预览页版式，未下载正文。

## 4. 双视口验收

| 文件 | 视口 | 尺寸 | 结果 |
|---|---|---|---|
| `verification/qa-1280.png` | 1280 | 1280×2400 | 首屏：题头、四格统计、01 节文字完整，无横向溢出 |
| `verification/qa-1280-full.png` | 1280 | 1280×9367 | 全页：三张影像卡、五张表、尾注全部完整，表头不折行错位 |
| `verification/qa-390-a.png` | 390 | 390×约 7000 | 上半：标题换行正常、统计格转两列、影像卡改为上下叠放 |
| `verification/qa-390-b.png` | 390 | 390×约 7000 | 下半：族谱表、候选表、来源表可读；宽表在容器内横向滑动，不撑破页面 |

390 视口的取图方式说明：Chrome headless 有 500px 最小窗口宽度，直接把 `--window-size` 设成 390
会得到 500px 布局再裁切（首版截图即因此被误判为溢出）。改用 390px 宽 iframe 承载 `report.html`
再整幅截取，媒体查询按真实 390 生效，页面 `innerWidth=390`、`scrollWidth=390`，无横向溢出。

修复过程中的两次退回：① 表宽用 `nth-child` 统一设宽，导致 7 列的族谱表“涉服饰内容”列被压成 56px、
文字竖排；改为每表 `<colgroup>` 单独给宽后正常。② 影像卡 `object-fit:cover` 把 1985 年那张裁成一条，
改为 `object-fit:contain` 并限高 560px。

## 5. 交付物清点

```
wenshi.csv  village-museums.csv  genealogy.csv  candidates.csv
sources.csv review.csv  evidence.csv  image-delta.csv  search-log.csv
README.md  handover.md  verification.md  report.html
evidence/R20W-001.jpg  R20W-002.jpg  R20W-003.jpg
verification/qa-1280.png  qa-1280-full.png  qa-390-a.png  qa-390-b.png
scan_baseline.py  collect.py  collect2.py  contact_sheet.py  build_tables.py  build_report.py
baseline.json  collect-log.json  pairs.json  collect-gov.json
```

所有脚本可重跑；`build/`（联表、锚点图）被 `.gitignore` 排除，不入库。
