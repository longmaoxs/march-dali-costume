# 验收：r18 剑川山区与半山区大面采集

验收时间：2026-12-25 · 环境：macOS 本机（Python 3 + sips + Chrome headless）

## 1. 表结构与行数

| 表 | 行数 | 结论 |
| --- | --- | --- |
| `evidence.csv` | 32 | 与 `image-delta.csv` 一一对应 |
| `image-delta.csv` | 32 | `net_new=1`；`strict_delta=0`、`publishable_delta=0` 全部成立 |
| `review.csv` | 32 | 裁决全部 `admit-internal`，strict/publishable 全 0 |
| `dedup.csv` | 56 | 纳入 32 + 排除 24 = 56 |
| `coverage.csv` | 21 | 乡镇×村×场合适格矩阵（19 有图/0 格 + 2 全域类） |
| `gap-fill-report.csv` | 17 | 17 个仍 0 格，17 条 `reason_if_zero` 均非空 |
| `sources.csv` | 19 | 14 个入册族 + 5 个留档未入册族 |
| `literature.csv` | 10 | 全部仅作文本依据，不计幅 |
| `search-log.csv` | 36 | 23 条抓取 + 13 条检索（含反爬与失败说明） |

## 2. 数值一致性

- `evidence` 的 SHA256 去重后 = **32**（无重复）；dHash 去重后 = **32**（批内无近似重复）。
- 32 件与基线（跨仓合并 17,592 SHA / 14,377 dHash）最近 dHash 汉明距离 **最小 12**，全部 >4，判净新成立。
- 32 件之间两两 dHash 距离均 >6（同场多帧按不同快门保留，如 JC18-013 与 JC18-017 为同一对歌台不同机位）。
- `sum(evidence.strict_delta)=0`、`sum(evidence.publishable_delta)=0`。
- 等级分布：A 7 / B 12 / C 8 / D 5，合计 32；无其它等级值出现。
- `sum(gap.images_added)=0`（本表只记仍 0 格）；有图格数全部由 `coverage.csv` 的 `added` 承担：`sum(added)=32`。
- 17 个 0 格中 `status`：zero 15、blocked 1（长乐村火把节）、out-of-scope 1（羊岑乡彝族村）。

## 3. 图像与指纹

- 32 幅本地原图存在性检查：`missing local = []`；尺寸 231×169 — 2000×1500；总 10.75 MB。
- 最小两幅（231×169、236×185、263×193）为学术调查附图，已按 D 级存目，不入形制判读。
- 指纹由 `build/atlas-collection-r18-jianchuan-hills/fetch.py` 现场计算：SHA256（全文）+ 16 位 dHash（`sips` 转 9×8 BMP 后按标准 dHash 求差分），可复算。
- 权利字段：全部 `media-credit` + `internal-only`；报告内注明"未获再发布与肖像授权"。

## 4. 离线报告

- `report/index.html` 单文件 91,423 B；`<img>` 32 个，全部指向本地 `thumbs/`；**远程 `<img>` 0、远程 `<script src>` 0、`<link>` 0**。
- 唯一外链为 32 个 `<a href>`（证据原文页），仅点击跳转、不加载资源。
- `report/` 与 `report/thumbs/` 被 `.gitignore`（`docs/*/report/`）忽略；`build/` 亦被忽略。

## 5. 双视口验收（1280 / 390）

Chrome headless 有最小窗宽限制，故用 iframe 定宽做真实视口验收（`report/_v1280.html`、`_v390.html`、`_v_gaps.html`）。

| 视口 | 检查项 | 结果 |
| --- | --- | --- |
| 1280 | KPI 六格单行、卡片三列、按村矩阵不折行、无横向溢出 | 通过 |
| 390 | KPI 两列、卡片单列、文字完整换行、无横向溢出 | 通过 |
| 390 | 仍 0 格表：首版 5 列挤压成单字竖排 → 改为窄屏堆叠块（隐藏表头、逐格成块） | 通过（已修） |
| 390 | 判重表/来源表：保留横向滚动容器，`min-width` 560 px，首屏可读 | 通过 |

修正记录：
1. 首版 KPI 取自 `gap-fill-report.csv` 的 `images_added` 求和，得 0（该表只记 0 格）→ 改为取 `evidence` 行数与 `coverage.added` 求和；
2. `gap-fill-report.csv` 初版 `village/town` 两列互换 → 重写为 `village=村`、`town=乡镇`；
3. 390 下仍 0 格表列被压成一字宽 → 窄屏改为块状堆叠。

## 6. 纪律核查

- 未推送任何内容、未调用发布动作、未联系任何机构、未登录账号、未使用代理或绕墙手段。
- 未把镇区图当村图：马登街天 4 幅一律注"镇区街天，村籍仅到镇级"，等级压 C/D。
- 未把邻村/他族图充数：羊岑乡杨家村、大坪子、大佛殿（彝族）相关图文全部排除并写明 `out-of-scope`。
- 未推断年龄婚况族属：`age` / `marital_status` 全为 `未注`；族属仅在图注或村集体表述处记录，个体不做推断。
- 未猜配图注：新华社沙溪组稿的"北龙村放羊/干农活"两帧，因图注与图无法逐帧绑定，宁记 0 不入册（见 `gap-fill-report.csv` G09）。
- 未重复计旧图：9 件与基线 SHA 完全一致者判 `prior-round`；弥井"衣子比甲"同图异码/异裁两件分别按 `dup-dhash`、`dup-near` 排除。

## 7. 已知局限

- **羊岑乡全乡 0 幅**：公开报道中该乡可视素材集中于彝族村与马帮文旅（兴文村便装劳作、访谈），白族村服饰图未取得。
- **北龙村 0 幅**：有图注无绑定，见上。
- **长乐村火把节 blocked**：今日头条图文反爬返回 0 图。
- **土陶 0 幅**：剑川土陶工坊集中于甸南镇，不属本轮山区范围。
- 学术附图分辨率过低（231–263 px），仅能证"场合存在"，不能用于形制判读。
- 木雕/木作 4 幅均为便装劳作，服饰信息弱，价值主要在"场合 + 村籍"，等级 C/B。
