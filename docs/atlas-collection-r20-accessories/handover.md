# 交接 · 第二十轮 · 随身器物与附件

## 本轮做了什么

上一轮（r19 背夫）看到的是人怎么背东西，但器物本身没落账；r20-benzhu 收了仪仗器物，r20-male-craft 收了男装。这一轮把"人身上除衣之外的那套东西"拉成六类：背负系统、头戴附件、雨具、随身皮具与包、劳作附件、节庆附件。目录 `docs/atlas-collection-r20-accessories/`，**净新 15 幅**、器物 28 条（有图 25 / 仅文本 3），覆盖大理市（喜洲、庆洞）、剑川县（沙溪）、宾川县（萂村、拉乌）、云龙县（关坪）、漾濞县 6 个县市。

## 交付内容

| 文件 | 内容 |
|---|---|
| `evidence.csv` | 32 帧逐幅主账（净新 15），含 sha256/dhash/像素/授权/证据等级 |
| `artifacts.csv` | 器物 28 条：名称、别称、形制、材质、使用方式、见于、原文依据、图号、等级 |
| `villages.csv` | 逐村净新与器物分布 |
| `literature.csv` | 原文 20 段 |
| `sources.csv` / `pages.csv` | 来源 17 / 页面 15 |
| `dedup.csv` / `review.csv` / `image-delta.csv` | 逐帧判重、逐幅复核、收支 |
| `undetermined.csv` / `blocked.csv` | 村籍未注、受阻来源 |
| `included/` | 15 张净新 jpg |
| `report/atlas-collection-r20-accessories.html` | 离线单文件报告（1.72 MB，图像内嵌） |
| `qa/` | 1280/390 双视口 8 张 + `offline-qa.json` |

## 口径要点（下一轮沿用）

1. 只计净新：sha256 / dHash64 / media_url 任一命中基线即不计；基线 8223 sha / 7700 dHash / 9013 URL。
2. `strict` 与 `publishable` 恒 0，只用 `evidence_grade`；`rights` = `public-web-research-only`。
3. 村籍只认原文，读不到进 `undetermined.csv`；器物只写看得见或原文写明的形制与用法。
4. 图号带 `†` = 前轮已入账，本轮判重不计净新，仅作对照，不重复计数。
5. 拍品页/博物馆页下载到占位图或截断图的，整帧丢弃（本轮弃 1 帧、1 馆）。

## 本轮踩到的坑

- **搜狐 / 新浪博客 / 今日头条 m 页图片域名 403 或 JS 壳**：文字可取，图取不到；改用同稿转载页（关注森林、文旅头条）取图。
- **headless Chrome 最小窗口 500px**：390 视口必须用 390px iframe 渲染再截，否则得到的是 500px 布局被裁到 390，会误判"有溢出"。
- **孔夫子拍品页 og:image 是站点占位图**：下载成功、尺寸达标但内容不是照片，靠人眼复核才发现，已删。
- **r19-shaxi（背夫）与 r20-male-craft 构建时不在树内**：本轮判重靠全线 sha/dhash/url 基线兜底，两目录合并后需按 code 复判一次（背篓、背带、绑腿三处重叠风险最高）。

## 仍缺（下一轮直接接）

蓑衣（现代影像零命中，仅文本）、绑腿（萂村原文有、图未取到）、背被/背扇（云南民族博物馆藏品页图片截断）、灯笼、镰刀架、砍刀带、袖套、背板。

WORKER_DONE: yes  15  docs/atlas-collection-r20-accessories/
