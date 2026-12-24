# round12 验收记录

验收对象：`docs/atlas-collection-round12/report.html`（单文件离线嵌图报告，54 幅内嵌）。

## 1. 交付清单核对

| 项 | 期望 | 实测 |
|---|---|---|
| 净新原件落盘（git 忽略目录） | 54 | 54（`evidence/cache/atlas-collection-round12/originals/`，11 MB，`git check-ignore` 命中 `.gitignore:3 evidence/cache/`） |
| evidence.csv | 54 行 × 42 列 | 54 × 42 |
| image-delta.csv | 54 行 × 20 列 | 54 × 20 |
| dedup.csv | 268 行（include 54 / exclude 214） | 268 行，include 54 / exclude 214 |
| review.csv | 268 行 | 268 行 |
| sources.csv | 15 家族，net_new 求和 = 54 | 15 行，求和 54 |
| literature.csv | 14 条 | 14 条 |
| search-log.csv | 25 条 | 25 条 |
| branch-scope.csv | 9 支系，net_new 求和 = 54 | 9 行 |
| build_report.py / report.html | 可重建 | 已生成，脚本可重跑 |
| 旧账未被改动 | `git status` 仅新增 round12 目录 | `?? docs/atlas-collection-round12/`，无 M／D |

report.html：14,731,550 字节，`sha256 3a14584452012f488919e9b38a4ee452a9e174f8c390ad669c965fe5af0135eb`，
`grep -o 'http[s]*://[^"]*' report.html` 返回 **空**（文内无任何 http(s) 字面量）。

## 2. 断网双视口验收

方法：Chrome headless + `--host-resolver-rules="MAP * 127.0.0.1"`（把所有域名解析到本机黑洞，模拟断网），
通过 CDP 的 `Emulation.setDeviceMetricsOverride` 强制真实 CSS 视口（headless 窗口本身最小 500px，
直接 `--window-size=390` 会被钳到 500，故必须走 Emulation）。脚本：`evidence/cache/…/qa_cdp.py`。

页面自带内联自检脚本，实测输出：

| 视口 | 横向溢出 | 外链资源 | 内嵌图 | 截图 |
|---|---|---|---|---|
| 390 × 844（mobile=true） | **0 px** | **0 项** | 54 幅 | `qa/report-w390.png`（390×12,172） |
| 1280 × 900 | **0 px** | **0 项** | 54 幅 | `qa/report-w1280.png`（1280×4,338） |

断网有效性反证：同一会话内 `fetch('https://example.com/')` 返回
`FAIL Failed to fetch`，说明 host-resolver 黑洞生效，页面外部资源若存在必然取不到；
而两视口下 54 幅图全部渲染完成（内嵌 data URI），横向溢出均为 0。

版面目检（截图裁切 `qa/crop-w390.png`、`qa/crop-w1280.png`）：
1280 下 KPI 六宫格一行、卡片 4 列自适应；390 下卡片单列、KPI 两列、标题字号收敛，均无横向滚动、无截断。

## 3. 计数一致性核对（严格 vs 可发布）

- `evidence.csv` 的 `strict_delta`／`publishable_delta`：全部 0。
- `image-delta.csv` 同上：全部 0。
- `branch-scope.csv` 同上：全部 0。
- 净新 54 与三路线 18／32／4 之和一致（18+32+4=54）。
- 严格准入 0、可发布 0 的判定依据：54 幅的 `rights` 分别为"媒体版权，未获书面授权"（F01/F05/F06/F07/F08）、
  "个人博客版权，未获授权"（F02/F04）、"政府网站资料图，未获授权"（F03/F09）；
  无任何一张附带授权声明或肖像同意书，故不得计入严格／可发布。

## 4. 纪律自查

| 纪律 | 自查结果 |
|---|---|
| 不推送图片 | 全程未上传、未发送任何图片或文件；无对外提交 |
| 不联系机构 | 无任何邮件／私信／表单提交动作 |
| 只公开无登录来源 | 15 个来源页均为公开可读（政府门户、媒体页、个人博客、美篇）；遇登录墙／验证码／反爬空壳一律止住并记录（search-log 第 6、7、13、14、21 条） |
| 不绕登录墙与验证码 | 小红书、百家号、微信验证页均未尝试绕过 |
| 不以外观推断年龄／婚况／族属 | `review.csv` 中 `age_attested=是` 仅 3 幅；`marital_attested=是` 仅限原文"新娘／新郎"直说；族属仅凭页内"白族"表述 |
| 原图注不冒充 | 无逐图图注的页面，`caption` 一律"无（正文无逐图说明）"，场景写入 `occasion`／`role`／`wear_state` |
| 不改旧账 | 旧库基线只读扫描，未写入任何旧文件 |
| 不虚构来源 | 萂村丧葬页因未留存 URL 而不登记（search-log 第 25 条），人民网代理图取回失败即记为 0 不补造 |

## 5. 已知局限（供审计）

1. F04 为 2001 年胶片翻拍，sina `bmiddle` 仅 440px，3 幅 440×289，人物细节不达"可放大考据"级，只作仪程参证。
2. F02 为手机相册原图（1500×1125），非专业器材，暗部噪点明显。
3. 全部 54 幅无授权，report.html 仅供内部研究；对外使用需逐图取得授权与肖像同意。
4. `branch-scope.csv` 的 `r11_scope` 列语义为本轮范围（已在 README 与 sources 注明）。
