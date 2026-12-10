---
name: dali-costume-evidence-intake
description: "Use when building or auditing evidence for a Bai branch or village, including its community, historical origins, costume development, production, customs, texts, oral accounts, photographs, and objects."
source: person-rule
version: "2.7.5"
---

# 白族服饰 · 证据入库

收集白族支系的全证据。先查支系本体、历史渊源、服饰来源和历史演变，再把文献、口述、传说、照片、器物和反证归入九个维度。照片用于核对可见形制、部件和穿着。

适用范围：任何白族支系或村落，五类证据通用。下文「目标支系」= 当前要补的那一支。

## 五类证据

| 类型 | 前缀 | 典型内容 | 关键字段（除公共五项外） |
|---|---|---|---|
| 照片 | `E-P###` | 真人穿着、展柜、平铺、街拍 | 视角、年龄、景别、穿着状态、遮挡、尺寸、phash |
| 器物 | `E-M###` | 头饰、鞋、围腰实物，含测绘 | 持有者、尺寸、材质、工艺、状况、拍摄条件 |
| 文献 | `E-L###` | 论文、方志、档案、图录、标准 | 原文摘录、定位（节/页）、版本、出版信息 |
| 口述 | `E-O###` | 手艺人、村民、老人的讲述 | 讲述人、身份、时间、地点、录音、转写、是否同意公开 |
| 反证 | `N-###` | 「不是某支」「某形制已消失」 | claim、against、basis、confidence（settled/open/reversed） |

公共字段含 `id / type / source / grade / license / observed_at / dimension`。

## 流程（每类同一骨架，不许跳步）

| 步 | 做什么 | 用哪个脚本 | 通过条件 |
|---|---|---|---|
| 0 | 先写清「要证明什么」或「要推翻什么」；按九个维度扫现有证据 | `scripts/check_core_evidence.py`、`scripts/gap_matrix.py` | 四个核心叙述维度及其他维度各有证据或缺口 |
| 1 | 找：按类型走对应检索路（`references/search-routes.md`） | 每类至少两条路跑过 |
| 2 | 登记：先写记录再下载/摘录 | id、source、observed_at、dimension 齐全 |
| 3 | 提取：照片判属性、文献摘原文、器物量尺寸、口述做转写、反证写 basis | 该类型必填字段无空缺 |
| 4 | 评级：A/B/C + 许可（`references/grades.md`） | 评级有依据，不凭感觉 |
| 5 | 交叉核对：同结论最好两条独立来源 | 单条标 `provisional` |
| 6 | 入册：照片走流水线，其它类型用编号器 + 记录器 | `pipeline_photos.py` / `next_id.py` / `new_record.py` | 目录、命名、yaml 三者一致 |
| 7 | 回填：矩阵 / claims / negative；出批次报告 | `gap_matrix.py` + `report_batch.py` | 四件套齐全 |

## Rules

1. **先定问题再找证据**：要证明的是「某支头饰三层」还是「某图不属于某支」，先写下来；没有问题的收集不做。
2. **一文件一条，id 唯一**：照片 `E-P`、器物 `E-M`、文献 `E-L`、口述 `E-O`、反证 `N-`；编号不复用。支系 id 以全树为准，优先 L3；只能到县的写县 id，算「县级覆盖」。
3. **来源不可追溯的不入册**：没有页面、没有书、没有讲述人的，最多当线索。
4. **支系只认文字锚点**：标题／正文／图注／文献里明确写出支系或村名；只写到县／州级的标「县域待定」。`branch` 字段只能由锚点核验后写入，模型输出不得直接写 `branch`。
5. **判属性不看支系**：看图只判视角、年龄、人数、景别、穿着状态、颜色形制；不得以「看起来像某支」作为入册理由。
6. **照片与实物分开**：真人穿着进 `photos/`，有 holder＋尺寸的平铺/展柜/实物进 `objects/`。按用户要求保留成衣平铺照时，可放 `photos/` 但必须 `photo_type: object`、`wear_state: flat/display`，并注明“非穿着照”；这类图只补部件/款式，不补年龄与视角，也不能当器物测绘记录。电商图与 AI 图不进证据。
7. **文献必须摘原文 + 定位**：摘录进 `excerpts/`，写明节号/页码；只写「某论文说」不算证据。
8. **口述必须记人、时、地、同意**：讲述人、身份、时间、地点、录音编号、是否同意公开；未同意的只能内部参考，不得引用原话。
9. **反证也要入册**：结论是「不是」的，写 `N-###`；否则下次会重复踩同一个坑。
10. **评级不冒充**：一手可核 A、二手可核 B、转述或口述 C；二手不许标 A。
11. **许可分级**：`public` / `reference-only` / `internal-only` / `unknown`；unknown 一律不可发布。
12. **单一来源标 provisional**：两条独立来源互相印证才写 settled。
13. **不拿别的支系、别的民族填空**：宁可缺，不可错。
14. **收手有判据**：同一支系连续两轮新增可用证据为 0，或八条检索路里连续两轮有六条 0 产出，判饱和，停止该支系检索并写明「此路已尽」。
15. **改记录留痕**：更正旧记录时写 `supersedes: <旧 id>`，旧记录保留并标 `status: superseded`，不删。
16. **照片要记肖像权**：`portrait_rights`（public / consented / internal-only / unknown）；unknown 只能内部参考，不得对外发布。
17. **每条记录记录入者**：`recorded_by`，多人并行时能追责、能合并。
18. **每跑一条检索路记一行日志**：`branch / route / query / hits / usable`，写到 `search-log.csv`，作为判断饱和的依据。
19. **每批交付四件套**：新增清单（含类型与评级）、评级分布、缺口变化、许可状态。
20. **分工不越界**：找图只负责检索、下载、记来源；判别只回答可见属性；汇总与入册由主 Agent 做。三者不得互相代替。
21. **传说只作文化语境**：传说、来历、象征说法写 `genre: legend`、`topic: 传说`，解释「为什么」，不能反推尺寸、层数、结构或年代。
22. **每轮先看空白清单**：用 `coverage_gaps.py` 出空白支系，按清单派活，不凭印象挑。
23. **器物尺寸只认馆方著录或本人实测**：网络文章里的「约」「左右」不作尺寸依据；馆藏记录写清 `measured_by`。
24. **字段用受控词表**：视角、年龄、年代、主题只能写 `assets/vocab.yaml` 里的值；已存在的自由写法用 `normalize_fields.py` 归一，原值留在 `*_raw`。
25. **来源要有登记表并定期体检**：新入口写进 `assets/sources.csv`，跑 `check_sources.py`；403 记「反爬待核」，404 才记「失效换入口」。
26. **批量建记录不手写**：用 `bulk_records.py` 从 CSV 生成，编号自动分配、excerpt 一起落盘。
27. **每条记录必须声明补哪个格子**：写 `fills: <branch>×<age/era>×<view/topic>`，并优先补服饰类格子（头饰/上装/下装/银饰/工艺/礼俗/传说）；只补“支系归属”不算完成一轮，用 `check_batch.py` 验收。
28. **产出目录保持干净**：交付目录只放记录、摘录、日志、报告；`.venv`、`node_modules`、缓存一律不放进批次目录。
29. **抓网页先落盘再抽取**：用 `fetch_page.py` 存 HTML、抽正文，单次进上下文不超过 4000 字；禁止把整页 HTML 或整篇原文直接灌进对话（实测有机器人因此涨到 330 万 token 直接失败）。
30. **单一来源不 settle**：至少两条相互独立（不同机构/作者，非转载）才可 `settled`；只有一条就 `provisional`，并在 note 写「单源」。
31. **没有视觉能力时不猜画面**：照片只登记 URL、图注、页面标题、像素尺寸；`angle / parts / age_group` 留空，标 `candidate_only: true`、`visual_check: pending`，交由有视觉的一步补；禁止按图注猜正/侧/背。
32. **支系完整包有硬配额，不是“有几张算几张”**：**人物照 ≥71 张**（超过 70，目标 90）；**成衣/部件照 ≥30 张**（博物馆/图书馆专业照优先，目标 40）；**总数 ≥101 张**。人物照必须**正面、斜侧、严格侧面、背面、特写各 ≥1**，**年龄 7 档各 ≥1 张**（幼童/儿童/少女/青年/中年/老年/新娘），其中少女、青年、新娘、中年、老年另须达到规则 60 的核心年龄技术配额，**人物穿着 9 类齐全**（头饰/领褂/上衣/围腰/裤/鞋/银饰/腰带/飘带），技术级各 ≥1。成衣/部件照必须覆盖同样 9 类部件；独立鞋、独立腰带只在专业级要求，技术级不强制独立原图。文献 **≥36 条**，含源流/历史、工艺/形制、传承人/当事人具名访谈、礼俗、叙事传说；**口述 ≥1 条**（有讲述人、时间、地点、录音/档案、同意状态）；**叙事传说 ≥1 条**（有情节、有来历，不能拿纹样象征说法冒充）。器物 ≥1，技术验收查持有者，专业验收另查尺寸。按规则 57 运行验收门禁。
33. **同一页面最多 12 张，且必须场景不同**：同一篇报道的组图，只有人物、场景、景别、年龄或部件不同才分别计数；同场景连拍只算 1 张。单页超过 4 张时，报告里标为“同源组”，不计作独立来源覆盖。
34. **上下文预算硬上限（强制闸门，不是嘱咐）**：单轮最多抓 40 页、累计进上下文不超过 15 万字；`fetch_page.py` 默认只回 600 字，读正文用 `--grep` 取命中行，批量抓用 `--quiet`。**所有 shell 命令必须经 `scripts/budget_guard.py --max-bytes 6000 -- ...` 包裹（或至少以 `| head -c 6000` 收尾）；禁止 `cat`、`grep -r`、`find` 扫整个证据库或主库；校验脚本用 `| tail -20` 只留结论。** 每抓一页用 `scripts/checkpoint.py page` 记账；到 60% 预算先写 `HANDOFF.md`；到 80% 只停当前线程，不等于任务收工。若门禁未过，必须立即开下一批新线程继续，禁止交阶段稿。实测三次机器人都在 60～120 次调用时撑爆（150 万～350 万 token），原因都是单次 `cat` 或整库 `grep` 把预算一次击穿。
35. **历史采集范围 web / field**（规则 57 定义当前交付等级）：`web` 级 = 照片 ≥12、文献 ≥6、传说 ≥1、反证有则记（允许缺侧面/背面/器物/口述）；`field` 级 = 再加严格侧面/背面/特写各 ≥1、器物 ≥1、口述 ≥2。网络跑只能报 web 级，不得冒充 field 级。
36. **达不到配额写“证据荒漠”，不许改小配额**：跑满路线仍不足时，写 `gap-<branch>.md`（已跑路线、每路产出、缺口项、可去的线下渠道），并把该支标 `evidence_desert: true`；不得用同页组图、别的支系、别的民族凑数。
37. **照片路要跑满**：图片站、县融媒、抖音/快手、小红书、微博、公众号、旅游攻略、摄影社区、博物馆图录、地方志图版、电商详情，每条都记日志；没跑满不得写“完成”，只能写“缺口＋已跑路线”。
38. **来源经验要沉淀**：新发现的稳定来源、失效的来源、排除误标的词，写进 `references/sources.md`，不要只留在这一次的对话里。

## 主动压缩协议（防上下文超限）

39. **三段式预算**：40 页是单线程硬顶；到 60% 先写 handoff；到 80% 只停当前线程，不许“再抓一页看看”，但必须把剩余队列交给下一批新线程继续，不能把停批当成任务完成。任何一次工具输出超过 6000 字节都算违规，先截断再继续。
40. **状态落盘，不靠记忆**：每抓一页执行 `python3 scripts/checkpoint.py page --state run-state.json --route <路> --url <URL> --hits <N> --usable <N>`；每建一条记录执行 `record`。对话里只保留计数，不保留整页正文。
41. **换线程不换任务**：接近上限时跑 `checkpoint.py handoff --out HANDOFF.md`；新线程先 `resume` 再读 `HANDOFF.md`，只做剩余队列。禁止重读旧页面、禁止重放旧对话。
42. **爆过的线程直接废弃**：某线程一旦出现 context length exceeded，就不再向该线程派活——它的历史会在每次新任务时被原样重发，派什么都会再爆，只能换全新线程。
43. **抓页只进摘要**：`fetch_page.py` 必须 `--quiet` 落盘，再用 `--grep` 取命中行；图片只登记 URL、像素、图注，不把 base64、整页 HTML 或整篇原文灌进对话。
44. **禁止把二进制/整页读进上下文**：不得对图片、HTML、PDF 执行 `base64`、`xxd`、`cat`、`strings` 或整文件打印；图片只许 `sips -g pixelWidth -g pixelHeight`，看图用缩略图/人工复核。单条命令输出一旦超过 6000 字节即视为违规，立即停，改用 `--grep`、`sips`、`checkpoint` 摘要。

## 报告固定顺序（v2.7.0）

45. 报告固定为 **1 支系与历史 → 2 维度覆盖 → 3 照片**。附录收验收记录、文献全表、来源与排除清单。按规则 66 和[报告模板](references/report-template.md)编排。
46. 第 2 段给九维覆盖表，逐维写记录数、独立来源数、证据等级和缺口。年龄×视角、部件、许可、来源的数值矩阵空格写 0；完整照片索引放第 3 段。
47. 照片证据每张给：id、标题、视角、年龄、部件、像素、穿着状态、来源、图注/锚点；文献每条给：id、标题、来源、定位、原文摘录、评级、许可。
48. **成衣平铺/展柜要单独统计**：报告的照片总览里必须标出 `photo_type: object` 的成衣平铺/展柜照数量与占比；它们不计入“真人穿着”的年龄/视角覆盖，但必须出现在照片证据里。
49. **三类照片分开登记与统计**：每条照片必须写 `subject_type: person | garment | part`。`person` 按年龄×视角统计；`garment`/`part` 按部件×正/侧/背统计；三类不得混算，也不得用成衣/部件照补人物照的年龄/视角缺口。
50. **达不到阈值就标“证据荒漠”，不许凑数**：公开网络跑满仍达不到人物 71、成衣/部件 30、总数 101、文献 36、口述 1、叙事传说 1 时，写 `gap-<branch>.md` 并标 `evidence_desert: true`。不得用同页连拍、别的支系、generic 博物馆图、同文转载或象征说法冒充；同形参照只能单列附录，不计入本支门槛。
51. **图片检索按固定阶梯，不在一个引擎死磕**：先跑 360 图片接口（`image.so.com/j`）发现页面，再跑文章页全文收图，再跑县融媒/州日报/云南网/博物馆展讯；百度、搜狗、必应图片接口常返回 `Forbid spider access`/`forbid`，记一行日志就换路，不换 UA 反复试。只搜图片不抓正文，是这次前面找不到、后面才找到的主因。
52. **文章页全文收图，不许只拿封面**：每篇候选页先落 HTML，再抽 `<img src>`、`data-src`、`data-original`、`data-lazy-src`、`background-image:url()`、JSON `"img/image/pic/url"`；处理 `//cdn` 和相对路径；下载带页面 `Referer`；过滤 logo/icon/qrcode/beian。一篇本地活动稿常有 10–25 张，只抓 `og:image` 会漏 90%。
53. **每张图必须过视觉审计，未审不计**：用 `build_audit_sheets.py` 做 10 张一版、带 `E-P###` 标签的审计页；视觉模型逐格返回 `ID|类别|视角|问题`，类别只许 `人物-传统服饰 / 人物-非传统服饰 / 只有成衣 / 只有部件 / 图标或食物或风景 / 看不清`；问题写 `重复场景 / 低清 / 遮挡 / 裁切 / 无关内容 / 无`。用 `check_image_audit.py --strict` 对记录；人物记录被审成非传统服饰/图标/食物/风景、成衣照有人物、重复场景，都是错误，必须换图或删，不能带病计数。
54. **计数前先做语义去重，再分三类**：SHA-256 去重之后，同场景/同姿势连拍只留 1 张；每条照片写 `subject_type: person|garment|part`；`reference_only: true` 的馆藏/图库图只补形制，单列，不计入本支系配额。报告里必须同时写“总数”和“关坪专属数”，例如“101 张 = 71 人物 + 24 关坪物件 + 6 同形参照”。
55. **reference_only 永不进入支系配额**：`reference_only: true` 的照片、器物、文献只作形制参照，不能计入人物 71/成衣部件 30/总数 101/器物 1。`check_photo_quota.py` 与 `check_package.py` 必须排除 reference，并打印 `reference_excluded`；任何 `branch` 名含 `comparison` 或 `package` 的整包口径直接 FAIL，不能当支系 PASS。
56. **PASS 必须写清口径**：验收先跑真实 branch id（如 `eryuan-fengyu`），不得用临时合并分支；报告必须分“支系专属 / 同形参照”两行。把 reference 并入 101 后跑出的 PASS 一律无效；支系专属数达标后注明通过的是哪一级。


57. **首页给三项结论**。按真实支系运行 `check_professional_gate.py`，写「核心 PASS/FAIL / 技术 PASS/FAIL / 专业 PASS/FAIL」。核心口径见规则 65–70。技术级核配额、视角、七档年龄、五个核心年龄各档的数量和正侧背、人物穿着 9 类、字段和逐图审计。专业级须先过技术级，再核规则 58–63。延用 `--level web/field` 的旧调用只代表采集范围。
58. **实物原图与裁切分开**。成衣或部件带 `derived_from`、裁切信息或 `independent_capture: false`，计 `derived_crop`。独立鞋（`shoes`）和独立腰带（`sash`）只在专业级各需 ≥1 张独立原图；技术级人物穿着的鞋、腰带各 ≥1 即可。`subject_type` 限 `garment/part`，无 `derived_from`、无 `crop`，且 `independent_capture` 不为 `false`。人物穿着照、裁切与同形参照均排除。专业级 `independent_object` 总数须 ≥8 张，领褂、围腰、鞋、银饰、腰带、飘带、裤七类须覆盖 ≥5 类。头饰计独立原图张数；指定七类覆盖单独统计。
59. **逐张核图像使用权**。分别填写 `license`、`reference_only`、`publishable` 和 `portrait_rights`。报告单列通过许可与肖像权校验的可发布张数，零张时写明照片仅供内部研究。核对用途、限制和授权出处后方可标 `publishable: true`。商用另按许可范围核实。
60. **分别核技术覆盖和专业代表性**。本支系人物照的幼童、儿童、少女、青年、中年、老年、新娘七档，技术级各 ≥1 张，专业级各 ≥3 张。女性服饰的「少女」指青春期未婚女性，「青年」指年轻成年女性，「新娘」是婚礼身份，无男性档。**技术级另要求少女、青年、新娘、中年、老年各至少 10 张本支系实拍人物原照，每档正面、侧面、背面各 ≥1 张；斜侧或严格侧面均计侧面。** 检索与审计按[核心年龄技术配额](references/core-age-quota.md)执行。逐张核对支系锚点、穿着者与身份；婚礼现场仅见西式婚纱时，只作婚俗线索。第 2 段列核心年龄专表，报数量、各视角、缺口和 PASS/FAIL。专业表列每档 n，1–2 张标「FAIL（薄）」。混合与未标合计 ≤人物照的 20%。
61. **文献同时报两数**。写 `records / independent`，专业独立来源 ≥36 个。人工回查转载、分摘和共用底稿，给同源文献登记原出处或一致的 `source_family`。已复核的独立来源代表条目标 `independent: true`。不足时明确写「记录达标、独立来源不足」或「记录和独立来源不足」。
62. **器物尺寸和口述授权必须有凭据**。器物写 `holder` 和可复核的正数尺寸，附单位、测量人或馆方著录定位。仅在可定位的正式测绘已核实且尺值另存时登记 `dimensions_verified: true`。待补测归专业缺口。口述以 `consent: known/authorized` 记录有凭据的公开许可，写授权范围和凭据定位；`unknown` 仅供内部引用。
63. **核对来源集中度**。按照片发布页 `source` 统计，前三域名超过 70% 或单页超过 12 张标「来源集中」并判专业 FAIL；补博物馆著录或田野记录。来源家族标记用于识别发布者和转载链，保留原出处可供复核。
64. **专业版沿用规则 45 的三段式**。第 2 段分别列七档技术覆盖、核心年龄技术配额和专业代表性，并列版权与可发布性、独立物件与细节裁切及来源家族。文献报条目与独立来源两数，专业缺口列尺寸和授权未核的 ID。按[专业审核例与复现命令](references/professional-audit.md)操作。

65. **按九个维度收完整支系证据**。逐项核支系本体、历史渊源、历史演变、服饰来源与制作、形制与部件（照片、器物）、礼俗与使用、文献、口述与传说、权利与来源。照片配额与核心维度各自验收。按[核心证据口径](references/core-evidence.md)安排档案、方志、田野访谈、图录与照片路线。
66. **按用户指定顺序写三段**。第 1 段先介绍支系基本情况、历史渊源与时间锚点、服饰来源与制作、历史演变、关键文献口述及传说。第 2 段写哪些维度覆盖了、覆盖多少、还有哪些没覆盖到，附专业审核统计。第 3 段最后列照片统计、矩阵、物件原图和裁切、逐图索引，并在 **3.5 图版**嵌入实际照片。每页 10 张，末页可少于 10 张，每图配 `E-P` 编号和图注。交付 PDF 前实际打开并翻查图版，确认编号、图注和图像可读。
67. **先核材料年代再写历史**。历史渊源写证据所指的时间和定位。允许以 `anchor_kind: earliest_available` 登记本包现存最早可核的文献记录，正文写明「这是现存最早可核记录，族源及服饰最早年代未证」。缺可靠时间写「无可靠年代」。历史演变分「有证据」「推测」「缺口」，至少对照同一 `aspect` 的两个不重叠时期。只有两点时写「两个时间点对照」，分别说明两个来源实际记录了什么。按时间、地点、对象和出处核同题异说，将确有冲突的结论登记反证并按规则 30 复核。
68. **交付运行核心门禁**。用 `check_core_evidence.py` 输出九维覆盖表，再用 `--report` 核三段的章节顺序和历史段引用。支系概况、历史渊源、历史演变、服饰来源四项缺一即核心 FAIL。历史材料只有线索或无法定位年代时保留记录，登记核心缺口。以核心和专业均 PASS 为交付目标，按缺口补证并复验，未通过项保留在报告。
69. **结论就地引证**。支系、历史和服饰来源的关键判断给证据 ID，历史段至少出现可定位的 `E-L…`、`E-O…` 或 `E-P…`，另按需附器物 `E-M…`。文献注明页节，口述注明时间码，照片注明图注或支系锚点。
70. **新记录填写 `dimension`**。用单值或多值标记证据支持的维度，`topic` 保留具体主题。旧记录只有 `topic` 时允许按对照表归类；模糊主题留待人工复核。历史时间锚点登记 `historical_anchors`，逐项写 `when`、`locator` 和必要的 `aspect`。以文献可核日期作历史渊源锚点时另填 `anchor_kind: earliest_available`。这项日期属于文献记录。
71. **口述和传说分开入证据表**。口述写讲述人、身份、时间、地点、时间码和授权。传说写情节、来历和出处，标 `genre: legend`；象征说法单列为文化解释。历史事实仍按规则 67 取证。
72. **权利与来源逐条可追溯**。分别记录 `license / reference_only / publishable / portrait_rights`，对应证据类型附定位、原出处、授权范围和来源家族。器物与裁切保留溯源，按规则 59–63 报可发布性及来源集中度。图版按用途核实许可和肖像权，内部研究版的照片与对外发布版分别验收。

## 图片一次性找全（v2.5.0）

这一步的目标是**一轮找够**，不是“先搜图片，发现不够再回来抓正文”。

1. **发现页面**：360 图片接口跑 8–12 组词（支系×场合/工艺/人群/机构），按 `link` 聚合；百度/搜狗/必应被拒就记日志换路。
2. **正文收图**：`harvest_page_images.py` 对候选页落 HTML、抽全部图片 URL、带 Referer 下载、SHA 去重；优先县融媒活动稿、云南网/大理日报图片专稿、搜狐/网易转载、博物馆展讯。
3. **语义去重**：SHA 相同的删；同场景连拍只留 1 张；同页最多 12 张且场景不同。
4. **视觉审计**：`build_audit_sheets.py` 出 10 张/版审计页；视觉模型逐格判六类 + 视角 + 问题；`check_image_audit.py --strict` 对记录；人物非传统服饰、图标/食物/风景、成衣照有人物、重复场景都要修。
5. **计数**：人物/成衣/部件三类分开；`reference_only` 单列；最后跑 `check_professional_gate.py`；用 `check_photo_quota.py --matrix` 排查覆盖缺口。

详细命令、查询矩阵和关坪实测数字见 `references/image-sourcing-playbook.md`。

## 脚本与模板

| 文件 | 用途 |
|---|---|
| `scripts/budget_guard.py` | 包裹任意命令，硬截断输出（默认 6000 字节） |
| `scripts/checkpoint.py` | 进度落盘、60%/80% 预算提示、handoff / resume |
| `scripts/new_record.py` | 按类型生成 yaml 记录（带必填校验） |
| `scripts/check_records.py` | 批量校验已有记录：缺字段、评级、许可、id 重复 |
| `scripts/harvest_page_images.py` | 文章页全文收图：抽 img/data-src/background/JSON，带 Referer 下载，SHA 去重 |
| `scripts/build_audit_sheets.py` | 10 张/版、带 id 的视觉审计页（HTML/PNG） |
| `scripts/check_core_evidence.py` | 九维覆盖、历史证据及正式报告结构与引用 |
| `scripts/check_professional_gate.py` | 核心／技术／专业三项结论及审核表 |
| `scripts/check_image_audit.py` | 视觉审计 CSV 对记录，严格标错（人物非传统、重复、图标/食物/风景） |
| `scripts/collect_images.py` + `extract_image_urls.js` | 图片直链落 `candidates.jsonl` |
| `scripts/dedupe.py` | sha256 + dhash 去重（照片） |
| `scripts/intake.py` | 照片候选入册、写 manifest |
| `scripts/make_contact_sheet.py` | 复核缩略图墙 |
| `assets/record.template.yaml` | 五类证据的统一记录模板 |
| `assets/vocab.yaml` | 受控词表（视角／年龄／年代／主题／服饰类主题） |
| `assets/sources.csv` | 来源登记表（id／名称／URL／类型／备注），供存活检查 |
| `assets/matrix.template.csv` | 缺口矩阵 |
| `assets/candidates.template.csv` | 照片候选清单 |

## 一键流水线（固定步骤用脚本，别手搓）

### 新收一批照片
```bash
python scripts/pipeline_photos.py --in ./downloaded --branch <支系代码> --code <两位码> \
    --out <证据库>/01-evidence/photo-candidates/<支系> --query "<查询词>"
# 去重报告在 ./downloaded/_dups/，缩略图墙 review.jpg，manifest 在输出目录
python scripts/report_batch.py --manifest <输出目录>/manifest.yaml --out report.md
```

### 新建一条证据
```bash
python scripts/next_id.py <证据库>/01-evidence --type literature   # 取下一个编号
python scripts/new_record.py --type literature --id E-L028 --branch <支系> \
    --title "..." --source <来源编号> --grade B --license reference-only \
    --field locator="第2节" --field excerpt=excerpts/E-L028.md --out <证据库>/01-evidence/literature
```

### 每批交付前
```bash
python scripts/check_records.py <证据库>/01-evidence        # 必填/评级/许可/重号
python scripts/gap_matrix.py --records <证据库>/01-evidence  # 出前后矩阵
python scripts/report_batch.py --manifest ... --before before.csv --after after.csv --out report.md
```

### 支系整包交付前

```bash
python3 scripts/check_professional_gate.py --records "$records" --branch "$branch" \
  --audit "$audit_csv" --report "$report_md" --out output/professional-audit.md
```

## 参考文档

| 文件 | 内容 |
|---|---|
| `references/core-evidence.md` | 九维取证与归类、历史锚点、凤羽正反例 |
| `references/report-template.md` | 三段式正式报告模板 |
| `references/professional-audit.md` | 专业审核口径、凤羽正反例和复现入口 |
| `references/search-routes.md` | 按证据类型分的检索路与顺序 |
| `references/image-sourcing-playbook.md` | 图片一次性找全：360→文章页收图→SHA 去重→视觉审计→三类计数 |
| `references/photos.md` | 照片：视角判定、覆盖目标、质量门槛 |
| `references/literature.md` | 文献：来源层级、摘录规范、定位写法 |
| `references/objects.md` | 器物：测绘字段、拍摄条件、持有者 |
| `references/oral.md` | 口述：访谈提纲、伦理与同意、转写格式 |
| `references/negative.md` | 反证：claim 写法、confidence 三档 |
| `references/grades.md` | A/B/C 评级与许可分级 |
| `references/keep-drop.md` | 留剔：通用三道门 + 各类型理由码 |
| `references/matrices.md` | 四类矩阵的统计口径（照片/文献/器物/口述） |
| `references/branches.md` | 支系全树、覆盖三档、覆盖审计方法 |
| `references/legends.md` | 来源与传说：采集渠道、记录方式、能用来做什么 |
| `references/sources.md` | 来源目录与命中经验：哪类站点能拿到什么、怎么排除误标 |

## 备注

- 判图细则见 `references/photos.md`（视角判定、覆盖目标、质量门槛）；本 skill 负责「找、记、评、验、存」。
- 换地区最需要重做三件事：部件词表、当地媒体与档案馆清单、该支系标志性特征。
- 规模量级供参考：单轮全量检索通常产出数千条原始记录、数十条可用候选；以实际批次为准。

73. **独立鞋与腰带只在专业级**。技术级人物穿着九类中的鞋、腰带各 ≥1 即可；独立鞋、独立腰带各 ≥1 只作为专业级要求，且专业级仍须独立物件 ≥8 张、指定七类 ≥5 类。专业级 PASS 不作为技术 PASS 的前置条件。
74. **核心年龄五档**。技术级核心年龄为少女、青年、新娘、中年、老年五档，各 ≥10 张实拍人物原照，且每档正面、侧面、背面各 ≥1；幼童、儿童仍按七档各 ≥1。报告第 2 段必须用五档专表列 n/正面/侧面/背面/缺口，不得把中年、老年放回普通七档一笔带过。

75. **门禁不过必须续跑**。每批结束先跑 core/technical 门禁；未过就生成下一批查询/来源队列并立即开新线程，不得以“阶段稿”“资料饱和待核”“达到单批预算”收工。只有规则 77 的饱和判据成立，才可写证据荒漠。
76. **40 页是线程上限，不是任务终点**。单线程到 80% 写 HANDOFF 并停；下一线程从 HANDOFF 继续。不得等用户催、不得把批次报告当最终交付。每批报告首页写“批次 N / 未完成 / 下一批入口”。
77. **饱和判据**。至少跑完八条检索路（360、县融媒、州日报/云南网、博物馆/展讯、地方文献/方志、短视频/社交、论坛/问答、馆藏/档案），连续两轮新增唯一 SHA 和可用记录均为 0，才可判饱和；只跑到一个预算线不算饱和。
78. **失败报告必须带续跑队列**。报告/验收若 core 或 technical FAIL，必须附下一批的查询词、目标来源类型、缺口数字和接手线程；没有续跑队列的 FAIL 报告视为未完成。
