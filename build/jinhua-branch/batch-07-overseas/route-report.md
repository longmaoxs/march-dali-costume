# 路线 D 报告：海外/多语源与地图 POI 用户照片（batch-07-overseas）

- 日期：2026-12-12　执行：Claude（worker，task_faa300d3abff）
- 工作目录：`build/jinhua-branch/batch-07-overseas/`（build/ 整体 gitignored；本报告、manifest、search-log 按协调方规则 `git add -f` 文本提交，原始图片留在工作区不入库）
- 纪律：不登录、不注册、不联系机构、不绕反爬；只写本路线目录，未改 `01-evidence/` 任何正式台账；仅锚“大理地区”的物件照 E10 规则登记对照、不占配额
- 基线：严格合格 13/101（人物 9 全为女性、部件 4 全为鞋），可发布 0

## 1. 结论摘要

| 测量 | 本路线结果 |
| --- | ---: |
| 新增金华镇锚点合格照片 | **0** |
| 县级候选（剑川县内、非金华镇） | 1（Wellcome 马登乡历史绘本 L0031314，CC BY 4.0，非实拍照片） |
| E10 对照件（大理地区/泛白族，不占配额） | 10（已下载 10 个新 SHA，含 4 件 V&A 周城头饰；7 件带开放许可标签，其中 6 件可自由复用、1 件 1963《人民画报》因美国版权状态待核保守标 publishable=false） |
| 排除/不可达线索 | 4（沙溪、鹤庆 Poyi、广西白裤瑶、Met 唯一 jianchuan 命中但详情不可读） |
| 下载并验视图片 | 11（JPEG 全部 `file` 验证，4 张含人物/绘本的已人工开图核对） |
| 新增唯一 SHA256 | 11 |
| 本支系可发布数变化 | 仍为 **0**（开放许可的白族影像存在，但无一锚定金华镇） |
| 成本 | 21 条检索路（见 route-search-log.csv）、130+ 次请求、探测主机 40+；本线程有效作业约 3 小时（含夜间中断与额度恢复等待） |

**一句话结论**：海外开放网络里白族服饰的开放许可影像并不稀缺（PD/CC0/CC 标签共 7 张已落盘，其中 6 张可自由复用、1 张美国版权状态待核），但全部锚定在大理市周城、昆明馆藏或仅到“中国白族”；没有任何一件能锚到金华镇或其村社/具名人物。海外路线在当前网络出口与硬约束下达到路线级饱和，严格计数维持 13/101。

## 2. 网络可达性地图（本出口实测，2026-12-12）

### 2.1 可达且已系统检索（产出为零或对照）

| 源 | 接口/方式 | 关键结果 |
| --- | --- | --- |
| Wikimedia Commons | MediaWiki API（HTTP/1.1 稳定；HTTP/2 偶发超时） | 分类树 9 个 + 全文检索 20 词（中英日历史称谓），81 候选件逐件元数据，零金华锚点 |
| Wellcome Collection | catalogue v2 JSON API（无 key） | Miao album 全 21 件无 Min-chia 白族图版；唯一剑川锚点=马登乡 L0031314 |
| V&A London | api.vam.ac.uk v2（无 key） | 白族女头饰 4 件（FE.148–151/2025），著录逐字锚 Dali City/Zhou Cheng，© V&A 保留权利 |
| Cambridge MAA | collections.maa.cam.ac.uk 站内检索 | bai 383/dali 335 全同音噪声；yunnan 70 件无白族；jianchuan=0、minchia 命中为佛罗伦萨纸牌 |
| 大阪国立民族学博物馆 Minpaku | MCD 服饰库（htq-fs，session 表单） | 白族 60 件，Area 全部只到“中国”，Dali/Jianchuan/Minchia/剣川=0；© All rights reserved |
| J-STAGE | searchapi Atom XML | 白族212/ペー族91 等 580 条首屏，无服饰专题、无剑川（剣川被同音噪声淹没） |
| JEF（Tallinn OJS）/ MAR（IUPUI OJS） | 站内 search | JEF 仅已在册 Kay 2024；MAR 新命中均为同项目无图报告或四川安仁建川博物馆（同名异地） |
| Bing（国内版） | cn.bing.com 网页检索 | 仅回收已知国内源；国际索引 ensearch 在本出口降级为 spam/同音垃圾，不可用 |

### 2.2 阻断源（多轮实测，按约束不绕墙）

| 源 | 表现 | 处置 |
| --- | --- | --- |
| Flickr（www 与 api） | 4 次连接超时；仅 live.staticflickr 图床 200，无发现入口 | 记阻断；CC 筛选改由 Openverse 亦超时 |
| Internet Archive | 4 次（含 90s）连接失败 | 记阻断；旧游记/传教士期刊路线留续跑队列 |
| Openverse / Google Arts & Culture / Wikipedia(en,zh,ja) | 全部连接超时（Wikipedia 三语各 ≥2 次） | 记阻断；Commons 与 Wikipedia 基础设施在本出口策略不同 |
| Europeana | 网页 403、API demo key 401（注册受约束） | 记阻断 |
| British Museum / Penn / NMAI Smithsonian / Harvard Peabody | 403 或 DNS 失败 | 记阻断 |
| Musée du quai Branly / SMB Berlin / Linden / MARKK / Weltmuseum Wien | 超时、TLS 重置、404、DNS 失败 | 记阻断 |
| ROM Toronto | Cloudflare Turnstile，core.js 403 | 记阻断 |
| Museum Fünf Kontinente（慕尼黑） | 持续 429（09:00–09:50 多次） | 按规则停重试，未烧重试次数 |
| JSTOR | Client Challenge 反爬页 | 记阻断 |
| Pitt Rivers Oxford | 新 Drupal 站无公开可检索目录（站内搜 bai/yunnan 均 No results；照片子域为壳页） | 记阻断 |
| NMVW 荷兰世界文化博物馆 | DEVENTit 连接器需完整客户端态，4 次 searchSpec 探针均 500；Commons 代理检索零云南白族 | 记阻断 |
| NIHU bridge | 检索依赖 Google CSE（不可达） | 记阻断 |
| Met Museum | v1 检索 410 退役；v1.1 检索可用但 /objects 详情对所有 ID（含知名 Van Gogh 45935）均 404，网页超时 | 唯一 jianchuan 命中 839232 留线索 OS-X04 |
| 高德地图 | poiInfo 返回阿里滑块惩罚页；_AMapService 代理 403；移动页客户端渲染 | 记阻断（不绕反爬） |
| 百度地图 | qt=s 返回 need_recaptcha=true 空结果 | 记阻断 |
| 腾讯地图 | WebService 报 JS key 未开通（域锁）；内部接口不存在 | 记阻断 |
| 搜狗/OSM/MapWorld | DNS 死亡或超时；天地图仅底图无用户照片 | 地图 POI 用户照片整条路线不可达 |

事件留痕：09:40 Commons Special:FilePath 六连发触发 upload 突发 429（无 Retry-After），09:45 单请求恢复；已按硬规则 task-update 记录精确时间，改描述性 UA + 5s 间隔后 6 张全部 200 取回，未耗尽重试。

## 3. 发现清单与授权明细（本路线独有价值：逐张授权协议）

### 3.1 县级候选 1 件（不占配额）

| 本地号 | 件名 | 锚点原文（逐字） | 许可 | 为何不合格 |
| --- | --- | --- | --- | --- |
| OS-K01 / wm-01 | Wellcome L0031314 Madeng longjia Maio（两女一男一童手绘彩图） | "Two women and one man with a child, of the Madeng ('Stirr-up') Miao tribe, on their way to the fields" | CC BY 4.0 | 马登乡属剑川但非金华镇（规则4）；百苗图旧分类标“Miao”，族属标注本身不可靠；是手绘不是实拍照片 |

### 3.2 E10 对照 10 件（开放许可标签 7 含 1 张待法务核、保留权利 4，均不占配额）

| 本地号 | 件名/机构 | 锚点粒度 | 许可（逐件记录） | 可补的形制认知 |
| --- | --- | --- | --- | --- |
| OS-C01 wm-02 | V&A FE.148-2025 女头饰，Duan Piyong 制，2000 | "Zhou Cheng village in Dali" | © V&A 保留所有权利，internal-only，publishable=false | 新月形白头流苏头饰（风花雪月帽）正面结构 |
| OS-C02 wm-03 | V&A FE.149-2025 已婚女头饰，2020 | "married Bai woman … Dali City" | © V&A，同上 | 玻璃珠亮片绣、填充弧形帽 |
| OS-C03 wm-04 | V&A FE.150-2025 已婚女头饰，2015 | "punch-needle embroidery … Dali City" | © V&A，同上 | 针绣工艺 |
| OS-C04 wm-05 | V&A FE.151-2025 祖母头饰，1980s | "worn by a Bai grandmother … Dali City" | © V&A，同上 | 蓝染头巾+针绣，组内最早年代 |
| OS-C05 wm-06 | 大阪民博 老年男+已婚青年女全套，2001 收集 | 仅"中国、ペー（白）族"，无省县村 | CC BY-SA 3.0（展陈照片） | 男对襟蓝棉衫裤、女玫红马甲白绣袖+围腰+花头饰+绣花鞋全套并置 |
| OS-C06 wm-07 | 云南民族博物馆 DSC04341 女刺绣衣 | Kunming 馆藏，无采集地 | PD-self（Daderot） | 刺绣女装正面 |
| OS-C07 wm-08 | 云南民族博物馆 DSC04339 麻料贝饰衣 | Kunming 馆藏 | PD-self | 早期麻/贝饰形制 |
| OS-C08 wm-09 | 上海博物馆 白族刺绣缎领 | "Bai Dali, Yunnan, 2nd half 20th c." | CC0 1.0 | 领部刺绣部件（非鞋部件对照） |
| OS-C09 wm-10 | East-West Center 白族背被（棉/马毛/毡） | 仅到 Yunnan | CC0 1.0 | 儿童背被部件 |
| OS-C10 wm-11 | 《人民画报》1963-07 白族姑娘（黑白） | 无任何地名 | PD China（含"Works copyrighted in the U.S."分类，跨境状态待法务）；肖像权 unknown，保守 publishable=false | 1960 年代包头/侧光形象，历史对照 |

### 3.3 排除与不可达线索（manifest OS-X01~X04）

- 沙溪老妇盛装（CC BY-SA 4.0）：沙溪镇非金华，规则13 排除，许可再开放也不占额。
- Wellcome Poyi L0031303 + 鹤庆地图 L0031302（CC BY 4.0）：鹤庆/丽江府方向，排除。
- V&A FE.152/153-2025：广西南丹白裤瑶（瑶族支系），"Bai" 误命中，排除。
- Met objectID 839232：v1.1 检索 jianchuan 唯一命中，但本出口详情 API 全 404、网页超时，内容未知；只登记线索，不计数，留可访问 Met 的网络续核。

完整逐件字段（URL、像素、SHA256、锚点原文、主体/视角/性别/年龄/部件、portrait_rights、理由）见 `manifests/findings-manifest.csv`（15 行，UTF-8 BOM 便于表格软件）。

## 4. 对既有空白格的覆盖判断

| 空白格 | 海外源是否可补 | 证据 |
| --- | --- | --- |
| 男性传统服 | 不能补配额；仅形制对照 | Minpaku 人偶男套装（OS-C05）与 MCD H020787601 勒墨白男外衣均无金华地名；Met 线索不可读 |
| 儿童 | 不能补 | 仅马登绘本含童（OS-K01，非实拍、非金华）与背被物件（OS-C09）；无金华儿童传统服实拍 |
| 新娘/婚服 | 完全未发现 | 全部海外源零婚服条目；NMVW 唯一 bridal costume 为欧洲藏品 |
| 严格侧面/纯背面 | 无 | 馆藏件均正面展陈；绘本/1963 照片为 3/4 面 |
| 非鞋部件七类 | 对照丰富、配额仍零 | 头饰×4、领×1、背被×1、全套衣装×3 可作形制参照，但全部 E10 级；本支系非鞋部件仍 0 合格 |
| 历史形制/老照片 | 仅非金华样本 | 1963 人民画报（无地名）、1980s V&A（大理市）、百苗图绘本（马登）；M21"可归村社的1970前原照"依旧空白 |
| 可发布破零 | 本路线不能破 | 7 张带开放许可标签的影像全部不满足金华锚点（其中 1963 画报一张另需法务核美国版权）；**破零的必要条件是金华镇锚点 × 开放许可两者同时成立，当前海外开放网络不存在这种交集** |

## 5. 饱和评估

判定：**路线级饱和成立**（在不登录、不联系、公开网络、当前出口四项约束下）。

依据：
1. Commons 分类树（Bai people→culture→clothing→portraits→Jianchuan 全县/镇/人物）与 20 组全文检索（中英日 + 6 个具名人物/村社词 + 历史称谓 Minchia/Min-chia/Minjia/Pai）两轮零金华命中，且中文检索被 CADAL 古籍噪声占满的现象可复现。
2. 所有可达馆藏 API 的 Jianchuan/Minchia 精确检索均为 0（V&A、MAA、Minpaku、J-STAGE、JEF、MAR、Wellcome）；Wellcome 21 件 Miao album 全列出无白族图版。
3. 不可达源均经 ≥2 次多形态验证（网页/API/备用主机/备用域名），阻断性质明确（超时/403/反爬/验证码/域锁），不是检索方法问题。
4. 地图 POI 三平台数据接口统一由验证码/key 域锁把门，网页壳可达而数据不可得，与第六批社交登录墙结论同构。
5. 新增 SHA 全部来自对照下载；合格增量 0，与第五、六批的递减趋势（3→2→1→0→0）衔接。

未宣布全源饱和：若出口或授权变化（见续跑队列），Flickr/IA/Openverse/GAC/Wikipedia 与 Met 详情、地图 POI 仍有理论增量，但预期同样受"无金华锚点"的结构性限制——海外机构著录普遍只到 Dali/Yunnan/China 三级，镇籍信息天然缺失。

## 6. 续跑队列（交给协调方/后续线程）

1. **换非中国大陆出口**后重跑：Internet Archive（查询词 minchia、"min-chia"、minkia、"pai people"、Jianchuan、Dali Bai costume；目标旧游记/传教士/百苗图扫描）、Flickr CC 与 Openverse、Google Arts & Culture、en/zh/ja Wikipedia 条目配图及其 Commons 归因链、Europeana（需项目级 API key 注册，先获主人授权）。
2. **Met 839232**：在可访问 metmuseum.org 的网络读详情，确认是否服饰、是否含 Jianchuan 采集地名；若是再按规则4判级。
3. **M5K 慕尼黑**：429 解除后补跑在线馆藏 Bai/Minchia 检索（本出口 09:00–09:50 持续限流）。
4. **地图 POI（对应 gap 文档决策 C）**：若主人授权使用其已登录浏览器 profile，再核高德聚艺轩/传习所、赵怀珠工作室、县民族博物馆 POI 的用户相册；当前不登录约束下三平台数据 API 全阻断。
5. **Minpaku MCD 白族 60 件**：已确认无镇籍，无需续跑；若后续取得馆方征集档案（线下/授权，决策 B），可反向核对 H0226720/H0226739 系列来源是否涉及剑川。
6. V&A 四件周城头饰可作"白族头饰标准形制"比对参照写入正式报告的对照章节，但入正式台账与否由协调方决定（本路线不代填 branch）。

## 7. 产出文件

```
build/jinhua-branch/batch-07-overseas/
├── manifests/
│   ├── findings-manifest.csv      # 15 行：1 县级候选 + 10 对照 + 4 排除/线索，含 license/SHA256/锚点原文
│   └── route-search-log.csv       # 24 行：逐路查询词、命中、可用、成本（页数/时间/词数）、新SHA
├── raw/                            # gitignored 留工作区：11 张 JPEG + MAR33568.pdf
├── pages/                          # gitignored：API 原始 JSON/HTML 证据快照
└── scripts/                        # 检索/下载/解析/建表脚本（可复跑）
```
