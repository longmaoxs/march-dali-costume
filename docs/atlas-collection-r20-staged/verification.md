# 验收记录 · r20-staged

## 双视口

| 视口 | scrollWidth | body 高 | 图片数 | 破图 | 横向溢出 |
|---|---|---|---|---|---|
| 1280 × 900 | 1280 | 20461 px | 54 | 0 | 无 |
| 390 × 844 | 390 | 44902 px | 54 | 0 | 无 |

取法：Chromium（ms-playwright chromium-1243，`Google Chrome for Testing`）headless，`file://` 打开 `build/atlas-collection-r20-staged/report/index.html`，等 2.5 s 后取 `documentElement.scrollWidth` 与 `document.images` 的 `complete && naturalWidth>0`，再整页截图。

- `scrollWidth` 在 390 视口等于 390，说明无横向溢出；表格用 `.tw{overflow-x:auto}` 独立滚动，不撑破页面。
- 54 幅图全部 `data:` 内联（报告单文件自包含），破图 0。
- 首屏发现的问题与修法：初版图片带 `loading="lazy"`，整页截图时 46 幅未进视口未解码，报告里显示空白；已去掉 lazy，重截后破图数归 0，body 高由 16386 变 20461（图全展开）。
- 截图：`qa/verify-1280.png`（1280×20461）、`qa/verify-390.png`（390×44902），均为整页 fullPage 截图。

## 台账自检

| 检查 | 结果 |
|---|---|
| `evidence.csv` 行数 = 净新数 | 54 = 54 |
| `record_id` 连续无重复 | AC20-ST-001…054 连续；判重项另记 AC20-ST-DUP-01…13，不混入证据 |
| 每条 15 个必填字段齐 | 是：`organizer`／`year`／`occasion`／`style_tag`＋`style_basis`／`near_form`＋`near_form_basis`／`caption`／`caption_basis`／`rights`／`rights_note` |
| 主办方 | 1 个来源族（S11）有原文点名；其余 16 族原文未点名，一律 `未注` 并附可核的供图／发布／场地方 |
| 风格标注 | 每条的 `style_tag` 都带“原文标注”或“原文未标，按形制判”的注明，不冒充官方分类 |
| strict / publishable | 全 0（`rights=public-web-research-only`） |
| `evidence_grade` | A 15 · B 33 · C 6，无空值 |
| 尺寸门槛 | 入账最小 500×463（《蝴蝶之梦》剧照）；小于 420×300 一律不取 |
| sha256 / dhash64 | 每条齐全，与 `dedup.csv` 同值 |

## 逐图复核抽样

- AC20-ST-024（婚庆新娘特写）：冠式头饰＋银流苏＋通身彩绣，肉眼可辨；`grade_note` 走“原文图注标婚庆服饰” → A。
- AC20-ST-034／035（《回到大理》）：远景，部件只能到“浅色长摆舞衣”一级，档压到 C 并在 `grade_note` 写明“不可逐件辨读”。
- AC20-ST-041／042（踩高跷、大头娃娃）：原图疑似属正文“凤仪春醮会”段而非古城巡演段；已按图片在文中位置改标 `venue=大理古城复兴路／凤仪`、`occasion` 并列两项，图注与 `caption_basis` 同步改写。
- AC20-ST-051／052（朋友圈海报）：海报为多图拼合，服饰仅作背景，档 C；不当作“着身样本”用于部件统计。
- AC20-ST-030（云龙少女服并列图）：原文对该套的描述是“黑色包头、白色羊皮披肩、大团花刺绣”，画面左例可对上黑包头与大团花围腰，该套的白色羊皮披肩在画面中被遮挡，故 `parts` 只写可见件，未把披肩写进部件。

## 未纳入但看过的

- 巍山火把节民族时装秀（S09，2 幅）：以彝族服饰为主，与本册“白族展演”不同族，未入账，已记入 `search-log.csv`。
- 喜洲 2023 非遗大秀（S12）：页内只取到活动海报（无着身服饰），不计数。
- 《五朵金花》1959 电影海报（S30）：页面图走 CDN 直链，落地为无关图片，全部弃用。
