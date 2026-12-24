# 第九轮验收记录（verification）

对象：`evidence/cache/atlas-overseas-r9/report/atlas-r9-offline.html`（单文件离线嵌图报告，5,338,931 字节）
机器结果：`offline-qa.json`（同目录）

## 一、断网双视口验收

方法：Chrome headless 159 + CDP。先 `Emulation.setDeviceMetricsOverride` 固定视口，再
`Network.emulateNetworkConditions(offline=true)` 断网，并 `Network.setBlockedURLs(["http://*","https://*","ws://*","wss://*"])`
阻断一切网络请求，随后 `Runtime.evaluate` 读取真实 DOM 度量（非人工估算）。

| 检查项 | 1280×900 | 390×844 | 判据 |
| --- | --- | --- | --- |
| 在线状态 | offline（模拟断网） | offline | 浏览器报告离线 |
| `window.innerWidth` | 1280 | 390 | 视口按目标宽度生效 |
| `document.scrollWidth` | 1280 | 390 | **等于 innerWidth → 无横向溢出** |
| 图片总数 | 56 | 56 | 与嵌入数一致 |
| 强制解码成功（`img.decode()`，naturalWidth>0） | 56 / 56 | 56 / 56 | 全部可显示，无破图 |
| 外链（`a[href]` 指向 http/https） | 0 | 0 | 正文无外链 |
| 外部资源（img/script/link/iframe/source 指向 http/https） | 0 | 0 | 无外部字体/脚本/样式/图片 |
| 越界元素（右边界 > 视口 +1px 或 左边界 < -1px） | 0 | 0 | 逐元素核对无溢出 |

结论：两档视口均 **通过**——断网可完整打开、56 张图全部由 data URI 内嵌解码、外链 0、外部资源 0、无横向溢出。

补充说明：首轮测量曾得到 `decoded=0`。排查为 `setBlockedURLs(["*"])` 把 `data:` URI 也一并拦截，导致图片加载被阻断，
属测量方法问题而非报告缺陷。改为止拦 http/https/ws/wss 并开启 offline 模拟后，56/56 全部解码，报告未作任何改动。

## 二、单文件自包含核对

- 文件为单个 `.html`，无同级资源依赖；样式内联在 `<style>`，无 `@import`、无外链字体。
- 图片一律 `data:image/jpeg;base64,`，显示副本按最长边 720px（对照卡 560px）、JPEG q74 生成，仅用于展示，不外传。
- 正文出现的 `https://…` 字样只存在于 `sources.csv` 转录的端点文本（纯文本，非 `href`/`src`），不发起请求；
  自动化检查按可点击/可加载属性统计，结果为 0。
- 报告与原件同在 `evidence/cache/atlas-overseas-r9/`，被 `.gitignore` 的 `evidence/cache/` 覆盖，不随提交外泄。

## 三、数据一致性核对

| 核对 | 结果 |
| --- | --- |
| `evidence.csv` 行数 | 131 = 净新 124 + 判重 7 |
| `dedup.csv` 行数 | 142 = 净新 124 + 判重 7 + 目检剔除 10 + 解码失败 1 |
| `image-delta.csv` 合计行 | 试取 142 / 取得 131 / 判重 7 / 净新 124 / 可发布 112 / 待肖像 5 / 仅内部 6 |
| `publishable-candidates.csv` 行数 | 112 = 124 − InC 6 − GFDL 1 − 待肖像 5 |
| `is_bai` 分层 | 是 6 / 否 45 / 待核 61，合计 112 |
| 净新许可分布 | PD 84 / CC0 26 / CC BY 4.0 3 / CC BY-SA 4.0 1 / CC BY-SA 2.0 3 / InC 6 / GFDL 1，合计 124 |
| 净新肖像标记 | 无 119 / 有（可辨识）5 |
| `review.csv` 队列 | 28 条（R9-Q-001…028），全部 `status=待复核` |
| `sources.csv` 入口 | 14 条，可用 6 类、不可用 8 类 |

## 四、红线复核

- 未修改 `docs/atlas-overseas-r8/`、`evidence/cache/atlas-overseas-r8/` 任何内容（只读参照）。
- 未推送、未上传图片；未联系任何机构；全程无登录、无 cookie、未用镜像或代理。
- 现代可辨识人像 5 条只进 `review.csv` 与报告「待肖像复核」区，未进 `publishable-candidates.csv`。
- EFHA 白族绣鞋 6 条（InC 1.0）标 `research_only`，报告内明示「仅内部比对，不发布」。
