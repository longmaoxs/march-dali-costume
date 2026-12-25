# 验收：r16 喜洲片区 P1 空格定向补采

验收时间：2026-12-25 · 环境：macOS 本机（Python 3 + sips + Chrome headless）

## 1. 表结构与行数

| 表 | 行数 | 结论 |
| --- | --- | --- |
| evidence.csv | 10 | 与 image-delta 一一对应 |
| image-delta.csv | 10 | `net_new=1`；`strict_delta=0`、`publishable_delta=0` 全部成立 |
| review.csv | 10 | 裁决全部为 `admit-as-evidence-not-publishable` |
| dedup.csv | 22 | 纳入 10 + 排除 12 = 22 |
| gap-fill-report.csv | 50 | 格数与 gaps-priority.csv 的 P1 喜洲片区 50 格一致 |
| sources.csv | 12 | 6 个入册族 + 6 个留档族 |
| literature.csv | 8 | 全部 `excluded_from_count=yes` |
| search-log.csv | 26 | 含 1 条基线扫描、23 条检索/探测、2 条批量下载与页面探测 |

## 2. 数值一致性

- `evidence` 的 SHA256 去重后 = 10（无重复）。
- `dedup` 中 `admitted=1` 的 10 件，与既有账（baseline 15,171 SHA / 13,525 dHash + R14 候选 63 件）最近 dHash 汉明距离 **最小 14**（>4 判定线），故 10 件全判净新。
- 10 件之间两两 dHash 距离 >10（无同场次近似重复；R16-004 与 R16-007 为同场景不同快门/不同构图，已保留并各自标注）。
- `sum(gap.images_added) = 10 = len(evidence)`；`filled=yes` 的格数 = 4。
- 50 格 `prior_count` 全为 0（v3-coverage 中喜洲村火把节虽记 1 幅，但不属该村 11 个 P1 格之一，故各格前值均为 0）。
- 46 个 0 格全部有 `reason_if_zero`（空值检查：0 条缺失）。
- 每村格数：仁里邑 13、城北 10、喜洲 11、桃源 4、古生 6、西城尾 6 = 50。

## 3. 图像与指纹

- 10 幅本地原图存在性检查：`missing local = []`；尺寸 315×489 — 4800×3202，均为单幅原图（非拼版、非截图）。
- 指纹由 `hashutil.py` 现场计算：SHA256（全文）+ 16 位 dHash（sips 转 9×8 BMP 后按标准 dHash 求差分），与账内字段一致，可复算。
- 权利字段：10 行均为 `media-copyright; 未获再发布授权; 肖像权未取得授权` + `internal-only` + "不得再发布/不得对外分发/不得用于生成式训练"。

## 4. 离线报告

- `report/index.html` 单文件，44373 B；`<img>` 10 个且全部指向本地 `thumbs/`；**远程 `<img>` 0、远程 `<link>` 0、远程 `<script src>` 0**。
- 唯一的外链是 10 个 `<a href>`（证据原文页），仅作点击跳转、不加载资源；离线打开不受影响。
- `report/` 与 `report/thumbs/` 被 `.gitignore`（`docs/*/report/`）忽略；`build/` 亦被忽略。

## 5. 双视口验收（1280 / 390）

Chrome headless 存在最小窗口宽度限制（约 500 px，直接 `--window-size=390` 会把 500 px 布局裁到 390），因此改用 **iframe 定宽**做真实视口验收：

```bash
# 1280 视口
Chrome --headless=new --window-size=1300,2400 --screenshot=/tmp/v1280.png file://…/report/_v1280.html   # iframe width=1280
# 390 视口（整页 / 逐格表 / 判重表 / 来源族分别锚定）
Chrome --headless=new --window-size=400,2000  --screenshot=/tmp/v390.png   file://…/report/_v390.html
Chrome --headless=new --window-size=400,1500  --screenshot=/tmp/s390_gaps.png  file://…/report/_v_gaps.html
```

| 视口 | 检查项 | 结果 |
| --- | --- | --- |
| 1280 | 卡片三列自适应、KPI 六格单行、无横向溢出、表格列不换行错位 | 通过 |
| 390 | 标题/KPI/说明块/卡片文本均完整换行、无横向溢出、卡片降为单列、KPI 降为两列 | 通过（首版有三处溢出，已修） |
| 390 | 逐格表 9 列：单元格 `nowrap` + 表 `min-width` 置于横向滚动容器内，首屏可读，不挤压成单字竖排 | 通过（首版竖排不可读，已修） |

修正记录：
1. 首版 390 整页出现右侧裁切 → 判定为 headless 最小窗宽导致的假象，改用 iframe 定宽复核；
2. 逐格/判重表在 390 下每列被压成一个汉字宽 → 给表加 `min-width:700px`；
3. 仍竖排 → 单元格加 `white-space:nowrap`，长文本列（依据/原因）单独设 `white-space:normal` + `min/max-width`，由滚动容器承担横向浏览。

## 6. 纪律核查

- 未推送任何内容、未调用发布动作、未联系机构、未登录账号、未使用代理绕墙。
- 未把"未注"塞进村：x04（光明日报火把节段配图，正文未落村名）记 `exclude-unattributed`，不入任何格。
- 未把镇区图当村图：喜洲村两格已注明"镇区=喜洲村"的判定依据，并把演出主体（沙村文艺队、省级展演）写入 `identity_basis`，等级压到 B/C。
- 未重复计旧图：C07 与 R14 候选 C16 同 SHA256，判 `exclude-prior-round`；R16-007（人民网 800×600）与 R16-004（云南网 1000×1333）虽同场景，dHash 距离 >10，按不同快门各自入册。

## 7. 已知局限

- 新浪博客（仁里邑本主节、桃源火把节）正文图走 JS 摘要，60 余幅编号图**未取得直链**，是本轮仁里邑 13 格全 0 的主因。
- 微信公众号（古韵喜洲等）落地页为 SPA，图片不可取（search-log seq 9，`blocked_by=wechat_spa`）。
- 城北村、桃源村、西城尾村在公开报道中极少以"村"为单位出现，属**素材供给侧空白**，非检索不到；下一轮应从村委/老协口径切入。
