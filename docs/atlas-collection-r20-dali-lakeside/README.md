# atlas-collection-r20-dali-lakeside

**洱海西岸七村逐格补：康廊、才村、桃源、龙龛、西城尾、古生、城北（不绘图）**

v4 缺口表里大理市占 **279 格**，是全州最多；而分数最高的几个村几乎都在洱海西岸。这一轮不铺新县，只按缺口表把这七个村逐格打：

1. **先核 prior_count**——逐格回查 `atlas-index-v4-coverage/records-v4.csv` 与 `atlas-index-v2b/image-ledger.csv`，确认真为 0 或很薄；
2. **日常与赶街**——早市、菜场、村口、铺子、田间归家，四村各两格；
3. **节庆与表演单列**——标 `staged`／`festival`／`performance`，不与日常混；
4. **祭仪／供物**（城北村）——供桌、供品、执事着装；
5. **古生与西城尾只补缺角度**——缺侧面、缺背视、缺细节。

- 基线判重：`atlas-*` 全部兄弟仓 CSV 合并 → **21,149 SHA256 / 17,822 dHash / 12,614 URL**（含 `atlas-index-v2b/image-ledger.csv`、`atlas-index-v4-coverage/records-v4.csv`、r13–r19 全部轮次）。SHA 全同即重；dHash64 汉明距 **≤6** 亦判重；批内互比。
- 与 r20-urban（35 幅，下关／古城日常）**分开计**：本轮的 11 幅全部在洱海西岸村域，与 r20-urban 的 35 幅逐幅比对 dHash 距离，最小 17、多数 22–25，无一张重复。
- 判定：`strict_delta` 与 `publishable_delta` **一律 0**；只用 `evidence_grade`（A/B/C/D）；权利一律 `internal-only`。
- 纪律：不推送、不联系机构、不登录、不绕墙；村籍无原文依据记"未注"不入册；年龄／婚况／族属一律 `未注`，不推断。
- 四类互不折算：演出队服、摆拍盛装、街景建筑**不算** daily。

## 结果

| 指标 | 值 |
| --- | --- |
| 净新幅数 | **11**（daily 7 / festival 1 / performance 2 / staged 1） |
| evidence_grade | A 4 / B 6 / C 1 / D 0 |
| 处理格数 | **16**（7 村 × 日常／赶街／节庆／表演／祭仪） |
| filled | **9** 格 |
| no_source | **7** 格 |
| 候选判重 | 206 件 → 纳入 11、排除 195（dup-sha 批内 32、dup-dhash 基线 22、无着装 141） |
| strict / publishable | 0 / 0（全部 internal-only） |
| 文字依据 | 13 段（逐段原文） |
| 来源家族 | 13 个（入册 10 个，纯文字 3 个） |

### 三条结论

1. **日常还在，但只剩"头帕＋便装"这一层。** 7 幅 daily 里的民族构件几乎全部集中在头饰（方巾、圈状头帕、蓝白包头）与围腰，上衣多已是现代外套、工装马甲或成衣。康廊糕点坊那张 grade A 能看清头帕的粉印花布、白压边与银耳环，但身体以下被柜台切掉——这正是这一轴现在的典型状态：**细节还在，整套不在了。**
2. **男装在日常层面已经看不到。** 龙龛收葱那幅 5 个男人，一件民族构件也没有（grade C，只作"男装退场"的证据）。节庆一侧却完整：古生古戏台的舞狮与扇舞、城北重阳的文艺队，都是成队、成建制地穿。
3. **祭仪／供物这一格仍然为 0。** 城北村的公开图文只有栽秧会插秧与重阳敬老；供桌与执事的近景在人民网、云南网、州政府、搜狐四条线上都没取到。州政府《白族建房习俗》给出了器物清单（公鸡、彩披、八卦、馒头），**缺的是图，不是文**。

## 表清单

| 文件 | 内容 |
| --- | --- |
| `evidence.csv` | 11 条入册证据（原文依据、构件、头饰、视角、staged、判读限度、双指纹、等级、cell_id） |
| `image-delta.csv` | 11 条净新增量（`net_new=1`，strict/publishable 均 0，附 caption 与村籍原文） |
| `dedup.csv` | 206 件候选全量判重（纳入 11、排除 195，逐条写判重依据与不入选原因） |
| `review.csv` | 11 条复核（可见度、年龄婚况"未注"、staged、裁决） |
| `sources.csv` | 13 个来源家族（发布方／日期／入册数／取图方式／权利） |
| `literature.csv` | 13 段文字依据（原文摘句＋在本轮中的用处） |
| `search-log.csv` | 18 条检索与抓取记录（含 8 条失败：简书懒加载、云南网占位图、美篇图床、新浪图床参数） |
| `coverage.csv` | 16 格覆盖矩阵 |
| `gap-fill-report.csv` | **16 格逐格结论**（filled 9 / no_source 7，每格一行） |
| `build_baseline.py` / `dedupe.py` / `harvest.py` / `build_tables.py` / `build_gapfill.py` / `build_report.py` | 可复现管线（build/ 被 gitignore） |
| `handover.md` / `verification.md` | 交接与验收 |

## 双视口验收

`report/index.html`（自适应）、`report/report_v1280.html`（1280px）、`report/report_v390.html`（390px）；截图 `report/_shot_1280.png`、`report/_shot_390.png`、`report/_tail390.png`、`report/_tail1280.png`。

> 注：本机 headless Chrome 的 `--window-size` 对 390px 不生效（页面按 980 布局后裁切）。390 版改为 `html{width:390px}` 固定布局宽度后再截图，必要时用 `report/_frame390.html`（390px iframe）复现。

## 复现

```bash
cd docs/atlas-collection-r20-dali-lakeside
python3 build_baseline.py     # 扫兄弟仓 CSV → build/baseline.json（21,149 SHA / 17,822 dHash / 12,614 URL）
python3 harvest.py <slug> <page_url>   # 抓页＋下原图＋算 SHA/dHash → build/candidates/<slug>.csv
python3 dedupe.py             # 候选对基线 + 批内互比 → dedup.csv
python3 build_tables.py       # 人工选定表 PICKS → evidence / image-delta / review / sources / literature
python3 build_gapfill.py      # 16 格结论 + dedup 补 use/record_id/reason
python3 build_report.py       # report/index.html + _v1280 + _v390（读 report/thumbs/）
```

`build/`（候选图、原图、基线）与 `docs/*/report/` 均在 `.gitignore` 内。

## 已知局限

- **赶街格 4 个里只填了 1 个。** 才村小邑庄菜市场那张是本轮唯一像样的"赶街"；康廊、桃源、龙龛三村的集市图在公开页上没有——康廊的集市照只拍到自设摊位且原文未点集市所在，桃源与龙龛的公开图文以码头、客栈、洱海日出为主。**不用镇级街子充村格。**
- **西城尾净新 0。** 从腾讯抓到 11 幅西城尾春节年照，SHA/dHash 全部命中基线（r13 已收，如同图 1080×1441 版 D13-034），按"只计净新"不入册；这也说明该村 prior 远不止 1 幅。
- **古生"只补缺角度"落空了一半。** 古生 prior 的 3 幅是表演／日常／劳作，本轮补到的仍是表演（节日现场）与日常（客事），侧面与背视角度没有新增。
- **城北村名有歧义。** 重阳稿原文写"喜洲镇沙村村委会城北村"，与传统村落名录里的"喜洲镇城北村"未必是同一自然村，L20-011 的 locality 照抄原文，未强行合并。
- **三处图源被卡**：简书正文图懒加载（HTML 内无图）、云南网图片全为占位、美篇与新浪的图床需要登录态或尺寸参数。均未绕过，已记入 `search-log.csv`。
- `evidence_grade` 以**这张图能读出多少构件**为准，不以媒体级别为准；同一篇文章里的远景舞台照只能给 B 或 C。
