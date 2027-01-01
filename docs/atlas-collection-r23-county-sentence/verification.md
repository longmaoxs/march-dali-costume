# R23-W2 验收与回查记录

> 核验日：2027-01-01 · 对象：`docs/atlas-collection-r23-county-sentence/` 全部 8 个产出文件（含 2027-01-01 裁决落地补入的 `verdict.md`）
> 方法：CSV 结构断言脚本 ＋ 保存页面逐字子串比对 ＋ 人工抽检 ＋ 提交后 git 核对

## 一、断言总表

| # | 断言 | 结果 |
|---|---|---|
| 1 | 3 个目标格全覆盖（`jinhua-headwrap`、`binchuan-headwrap`、`dali-shangguan-headwrap`），`anchors.csv` 一行一格 | PASS（3 行） |
| 2 | `candidate-sentences.csv` 行数／分格：金华 5、宾川 6、上关／双廊 8，共 19 行，id 无重复 | PASS（19 行，19 个唯一 id） |
| 3 | `sentence_level` 只取 `county|type|town|village`；`evidence_grade` 只取 A/B/C/D | PASS（county 3／type 4／town 6／village 6；A 2／B 4／C 13／D 0） |
| 4 | `anchors.csv` 行数＝3；`anchor_type` ∈ {1,2,3,none}；`verdict` ∈ {可下沉,不可下沉,无候选句}；可下沉恰 1 格 | PASS（none/不可下沉；none/无候选句；1/可下沉） |
| 5 | `search-log.csv` 无空单元格；`result` ∈ {found,not_found,blocked}；3 格各有检索流水 | PASS（42 行＝14/14/14；found 20／not_found 12／blocked 10） |
| 6 | `sources.csv` 行数＝19，无空单元格，grade ∈ A/B/C/D | PASS（A 1／B 7／C 11） |
| 7 | 所有候选原句均实际打开页面读到，无编造／拼接／改写 | PASS（19/19 逐字子串命中，见 §二） |
| 8 | 所有写入 `candidate-sentences.csv`／`anchors.csv`／`sources.csv` 的 URL 均于 2027-01-01 实际打开（HTTP 200／web_fetch 可读） | PASS（19 个来源 URL＋候选/锚点 URL 全部已开；被拦 URL 只出现于 search-log） |
| 9 | 无 `strict`／`publishable` 非 0：四张 CSV 均无这两列，正文仅声明二者为 0 | PASS（四张 CSV 表头断言通过） |
| 10 | 提交只含本产出目录，工作区无其他改动 | PASS（提交后以 `git show --name-only`／`git status --porcelain` 核对；见 handover） |

## 二、原句逐字回查

把 2027-01-01 实际抓取的页面 HTML 存到临时目录，去标签、反转义、去空白后，用每行 `sentence_verbatim` 做子串比对：**19/19 HIT**。其中 3 条人工抽检：

| 抽查 id | 页面 | 原句（节录） | 结果 |
|---|---|---|---|
| `R23-SG-01` | 新浪博客《双廊古镇》 https://blog.sina.com.cn/s/blog_4a3130270102y9kk.html | 「……双廊女人的衣服以蓝色为主调，系一条围腰，包一块深蓝的扎染头巾，简洁朴实。」 | 逐字一致（HIT） |
| `R23-JH-03` | 大理州政府《白族服饰》 https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html | 「剑川三河白族少女服饰，头戴用多层布将发辫包住后扎成兔子耳朵形状的包头，然后在多层布的头巾外缠玫瑰红的毛线将头巾缠住。」 | 逐字一致（HIT） |
| `R23-BC-05` | 宾川融媒《萂村白族丧葬习俗》 http://www.bcrmtzx.com/folder50/folder103/2026-05-07/ywOQ2d7qKfFcSw42.html | 「亲属们身着传统孝服，依古礼“披麻戴孝”，头裹绵长的白孝帕，一身素洁在古村街巷中格外沉静。」 | 去空白后逐字一致（HIT；原 HTML 在「白孝帕」前后有换行） |

另 `R23-SG-07`、`R23-BC-06`、`R23-JH-04` 等含页面换行／标签空格的引文同样去空白后命中。

## 三、被拦入口（未作候选，只记 search-log）

- 微信验证码（HTTP 200 但为「环境异常／去验证」页）：`mp.weixin.qq.com` 5 条（剑川白族服饰、早安剑川两篇、民族服饰白族服饰、纸老虎74）。
- 超时／失败：`zh.wikipedia.org` 剑川县（curl 25s／web_fetch 10s 超时）；`www.dalibaizu.com`（30s 超时）；`www.360doc.com`（连接超时）。
- 拦截／错误码：`www.jianchuan.gov.cn` 金华镇页 403；`www.yndali.gov.cn` 白族头巾页 403；`baike.baidu.com` 403；`main.dmctv.com.cn`（萂村页）WAF／证书拦截；`www.ynich.cn/item/92.html` 404；`www.neac.gov.cn` 返回空正文。
- 以上均未作为候选原句；`candidate-sentences.csv` 的 19 条引文全部来自实际读到的页面。

## 四、纪律核对

- 未改 `docs/atlas-part-headwrap-v1/`、`docs/atlas-form-master-v1/`、底册计数、4 格口径、`02-form/` 任何 yaml（本工作区未触碰这些路径；改动只在本目录）。
- 未新增支系、未新增格号、未抬格；「可下沉」仅表示有可核的村级／镇级锚点，是否抬格由协调方判。
- `strict`／`publishable` 未作为证据等级或列出现，恒为 0。
- 未联系任何机构、未登录、未绕墙、未购买；图片未下载／未推送。

## 五、R23-W2 裁决落地补录（2027-01-01）

- 新增 `verdict.md`（协调方裁决）：金华不可下沉（维持只有名）、宾川无候选句（维持只有名）、上关／双廊可下沉成立 → 抬格 **只有名 → 半可定（1 格）**。
- 底册 v4.3：**全表 25／30／17／48**（120 格）；**九支 16／11／8／10 不变**；**扩支 9／19／9／38**；**头帕列 7／5／5／7**；可定仍 **25**；底册冲突仍 **9 条**（总表原有 11 条）；**4 格部件级／0 器物级／0 可印／ready 0** 不变；`strict`／`publishable` 恒 0。
- 四分支落地 commit 与计数断言、双视口结果见 `handover.md` §五；本目录提交仍只含 `docs/atlas-collection-r23-county-sentence/`。
