# 公开书刊与图录中的白族服饰图版/书影采集（含受阻URL变体再试）

2026-12-20。独立目录 `docs/atlas-bookplates/`；不动旧账、不改旧目录、不推送。先读 `docs/atlas-collection-archive/blocked-urls.csv` 与 `README.md`，并只读参照 `/Users/louis/orca/workspaces/march-dali-costume/atlas-collection` 各轮台账（round1–9、binchuan）、`atlas-collection-r7`、`atlas-archive-r8` 及并行 `atlas-overseas-r8`/`atlas-texts-r8` 缓存，重建旧库避免重复旧图。

**口径两范围**：A) 公开书刊与图录中的白族服饰图版/书影采集，来源限公开无登录页：孔夫子旧书网公开书影、豆瓣读书公开书影、公共图书馆书目与馆藏展示页、出版社/公开图录简介页（含展览折页）、公开数字化图书预览页（Internet Archive）；逐图记书名、作者/编者、出版社、年份、页码/图版号、来源URL、版权状态与可核出处，仅用于本地研究。B) 对 `blocked-urls.csv` 仍止点项用公开存档的不同URL变体（http/https、www/去www、m/wap移动版、带参数、栏目/上级目录页、不同时间快照；`blocked-urls.csv` 无短链条目，未自行生成短链）经 `web.archive.org` 等公开存档再试，仍无则记最终止点。未登录、未绕访问限制、未联系机构、未上传图片。全部图版/书影仅本地研究：**版权与肖像同意均未核，严格准入净增 0、可发布净增 0**。

## 分别报数

| 口径 | 本轮 |
| --- | ---: |
| 来源路线/家族（共核） | 13 条（10 家书刊/图录有图像；豆瓣/公共馆/范围B 3 条仅书目或不再试） |
| 高清候选全量（逐图复核） | **138 幅**（孔网124 + 豆瓣封面11 + Internet Archive 3页；另以联系表通览孔网46条listing515幅预览） |
| 纳入研究级（净新画面/书影） | **52 幅**（唯一 SHA-256 52、唯一 dHash 52；原件逐字节校验一致） |
| 旧库同图/同字节去重 | **0 幅**（138候选与旧库8,612个SHA无一相同；旧库64位dHash最近距离5者1幅、10者2幅，逐组并排目检均非同画面，另见`qa/near_dhash_pairs.jpg`） |
| 本轮内部同画面/别册重复排除 | **21 幅**（双页跨页与单页翻拍重复、别册同书影/同页翻拍重复、同设计折页另一册） |
| 范围/载体排除 | **64 幅**（非白族/综合封面不可核、其他民族页、非图版/版权页/目录页、现代创意设计、书名误标《四川扎染》） |
| 低元数据排除 | **1 幅**（《中国白族服饰文化》内页服饰细节：页码未见、题注不完整） |
| 严格准入净增 | **0** |
| 可发布净增 | **0** |
| 范围B受阻URL变体再试行 | **93 行**（archive r8已恢复/处理不再试10；截断URL合并1；重试82；累计尝试URL变体773次） |
| 范围B变体恢复可读页 | **1 页**（`www.tcmap.com.cn/yunnan/longyangqu_wayaozhen.html` 20240625164139，瓦窑镇地名页，含白族村寨文字11处、无服饰内容/无服饰图，**不计图**） |
| 范围B最终止点 | 82 行重试中：无快照59、仅原快照/门户9、通用壳页7、仅栏目/上级目录6；**净新图 0** |

## 纳入 52 幅的构成（10 家书刊/图录）

| 家族ID | 书刊/图录 | 著者/编者 | 出版/年代 | 来源 | 纳入 | 关键边界 |
| --- | --- | --- | --- | --- | ---: | --- |
| `BAIZU-CULTURE` | 中国白族服饰文化 | 大理白族自治州博物馆 编 | 2014；大理地矿绘图印刷有限责任公司（孔网著录，无ISBN） | 孔网2卖家实拍（含封面/内页/页码） | 12 | 图版题注/p码：p85楚雄双柏、p55宾川萂村、p45祥云、p39周城、p27新娘服饰（题注左端遮挡）、p73少女（题注前部遮挡）、p63无题注、p89发簪配饰、p129无本页题注、p29无本页题注、p73/85等人物姓名/年龄/婚况未注 |
| `BAIZU-PATTERN` | 白族服饰图案 | 云南省民族研究所 编；杨均、李和林、白庆芳 收集整理 | 四川美术出版社 1986-01第1版（印数2700册，书号8373·331） | 孔网多卖家实拍（含版权页/目录照片） | 14 | 封面+白族女服装彩色绘图（页码未显）+12幅纹样/鞋面/抱被/背被图版（p1/5/7/10-11/13/19/20-21/23/33/35/36-37/49）；页码与题注逐页核对；NPM著录1985年版差异照录 |
| `XIONGDI-4` | 兄弟民族形象服饰资料 4：白族、傣族、景颇族、彝族（撒尼） | 云南省工艺美术公司、北京市特种工艺工业公司 编绘 | 1976? 内部资料（孔网多条著录1976；本条著录不详） | 孔网2卖家实拍 | 11 | 黑白线描；白族章节p11/13/17/18/23/27、沙村地区姑娘服饰跨页及3幅无题注章节页；封面含四民族；无ISBN |
| `DALI-FUSHI` | 大理白族服饰 | 大理市非物质文化遗产保护管理所 编著；周丽斌、杨建华 主编 | 云南出版集团/云南美术出版社 2017-03第1版（ISBN 978-7-5489-2529-3，印数1500） | 孔网2卖家实拍（含CIP/版权页） | 5 | 封面+p70绣片（题注模糊）+3幅刺绣纹样局部（无页码/题注，仅据书题与页面）；版权页逐字核对 |
| `IA-1958` | 中国少数民族妇女服饰 | 杨俊生 作 | 上海人民美术出版社 1958（29幅彩图版，27民族） | Internet Archive 公开数字化图书（影印页n16；题名页n1/目录n2核对） | 1 | 图版第14幅题字“白族”；IA未标版权/许可；绘本人像非真人照片；其余28幅为其他民族，范围外 |
| `BAIMIAO-2001` | 云南少数民族头饰服饰（白描） | 戴玉茹 编绘 | 云南美术出版社 2001-12第1版（2002年1月第1次印刷；ISBN 7-80586-830-1/J·503） | 孔网2卖家实拍（含版权页） | 1 | p42-43白族双页（p42头饰头像+尚白/三须五须说明，p43“白族妇女头饰变化”）；其余所拍为基诺/藏/彝/壮/傣/傈僳等页，排除 |
| `SHAOSHU-ZILIAO-1978` | 少数民族服饰资料丛书《白族、彝族服饰资料》 | 美术资料组 编 | 百泉出版社 1978-12第1版 | 孔网卖家实拍 | 1 | 仅取封面书影（四册合售之一）；内页所拍未标明白族页，排除 |
| `ZHANZHE-DALI` | 中国白族服饰展资料折页 | 大理白族自治州博物馆 出品 | 不详（非正式出版物/展览宣传折页） | 孔网公开图录折页实拍（2条listing，同设计另一册作内部去重） | 4 | 封面“大理喜洲白族妇女服饰；穿着地区：云南省大理白族自治州大理市喜洲镇周城村”；内页A剑川金华/洱源腊坪/宾川/元江因远（1幅题注反光遮挡）；内页B周城新娘/新郎+喜洲妇女；zhanzhe_00与zhanzhe_03部分画面重叠已注明 |
| `HUNAN-BAIZU` | 湖南白族风情 | 谷中山 主编 | 岳麓书社 2006-07第1版（ISBN 9787806657997，292页） | 孔网卖家实拍（含封面/内页） | 2 | 封面合影+内页“服饰·男女服装”白族男子白手巾彩照（页码未确证）；书为湖南白族文化专著非专门图录 |
| `YUANJIANG-WENWU` | 元江县白族地区文物普查征集收藏展示（11册） | 元江县因远白族学会 编 | 不详（内部资料，无ISBN/馆藏） | 孔网卖家实拍 | 1 | 第1页“服饰（中老年人）”含老年/中老年妇女服饰1-4与平铺女装；出版年不详已注明 |

**出版社/公开图录简介页说明**：检索未见《白族服饰图案》《中国白族服饰文化》《大理白族服饰》等目标书的出版社官网/独立图录简介页（孔网/豆瓣/OPAC均无出版社页线索）；公开图录简介以大理白族自治州博物馆展览折页（孔网实拍，4幅）与豆瓣小组2014上海纺织博物馆展览报道（仅文献）代替。

**其余3条来源路线（0图/仅书目）**：`LIBOPAC`（北京服装学院、国家图书馆中阿电子图书馆、上海戏剧学院、上海师范大学、中南民族大学、山口大学、广西桂林图书馆、台北故宫图书馆OPAC/馆藏展示页：用于书名/著者/出版社/年份/ISBN/馆藏字段与可核出处核对；BIFT《云南少数民族服饰》封面与豆瓣` s5739386`同图且封面民族未注明，未取图；云南省图书馆OPAC返回403未绕）；`DOUBAN`（12关键词搜索结果15条/页，11本封面下载候选，综合少数民族封面不可核为白族专属全部排除；subject页302验证墙停止未绕）；`WAYBACK-RETRY`（见下）。

## 范围B：blocked-urls.csv URL变体再试

- 输入：`docs/atlas-collection-archive/blocked-urls.csv` 93行（原记录Wayback无快照73、仅门户快照5、配图未存档/无配图4、error 1、其他已恢复/已处理10）。
- 方法：对仍止点行生成URL变体并经 `archive.org/wayback/available` 与 `web.archive.org/cdx/search/cdx` 查询（本地代理；对503/超时重试3次）：http/https、www/去www、m./wap./mobile.子域、尾斜杠、去query、微信参数顺序/编码与同`__biz` CDX过滤、`_all`/`_1`衍生、腾讯/搜狐/头条/read01域名变体、父目录/栏目/政府`pc/content`栏目页、原始URL CDX全量时间快照。82行重试，累计尝试变体773次。
- 结果（`blocked-urls-retry.csv` 93行逐条记录）：
  - 变体恢复可读文字页 1行：#10 `wap.tcmap.com.cn/yunnan/longyangqu_wayaozhen.html` → `www.tcmap.com.cn/...` 20240625164139；已读取存档页（GBK，瓦窑镇地名介绍），含白族村寨文字11处（如安乐村“该村为白族寨子…”）、img 2为站点图标，**无服饰内容/无服饰图，不计图**。
  - 通用壳/首页 7行：#5–9 微信`/s`空路径返回“参数错误”页（同`__biz` CDX无该mid/idx）；#26 福君中心首页；#36 中读“该文章已被下架”。
  - 仅上级目录/栏目页 6行：#14 宾川融媒2022-08-30栏目页（早于2026文章）；#31 期刊入口（404）；#40 长江网孝感栏目页；#54 央广网云南乡村振兴栏目页；#68 天眼查企业列表登录墙；#69 今日头条文章目录（404页）；均无目标文章正文/配图。
  - 仅原页/门户快照 9行：#4/18/35/58/75 门户；#19/22/25/73 原页已存档但配图未存档（与archive r8一致），变体未带来新增内容。
  - 无快照 59行：全部变体均无公开存档快照。
  - 不再试 10行：archive r8已恢复/处理（#23/30/34/48/57/74/78/86/87/88）；#17截断URL合并至同表完整洱源县政府页。
- `archive.today` 等镜像沿用archive r8验证码页结论，按规则停止，未解验证码/未登录；本轮未新增图版。

## 去重、基线与边界

- 旧库基线：扫描11,423个图像文件，8,612个旧SHA-256、2,589旧URL；对8,105个可解码图像计算64位dHash，5,950个唯一键（3个解码异常）；覆盖atlas-collection 1–9轮+binchuan+r7+archive r8+overseas/texts r8+atlas-evidence-index+atlas-form-pilot+jinhua lanes+主仓01-evidence缓存；并行未提交改动以扫描时点为准。
- 138候选与旧库：`baseline_exact` 全 `no`；旧库dHash最近距离：5者1幅（zhanzhe_00 vs atlas-texts-r8 garnier p096，目检不同画面）、10者2幅（zhongguo_baizu_wenhua_12 vs round9 bc-tongmao25-08；xiongdi4_00 vs 索引缩略图，均目检不同画面）、其余≥11；并排对照见 `evidence/cache/atlas-bookplates/qa/near_dhash_pairs.jpg`。
- 本轮内部：52幅SHA-256与dHash均唯一；另按页面内容人工排除同画面/别册重复21幅、范围/载体64幅、低元数据1幅；52+21+64+1=138候选全量（`dedup.csv`、`review.csv`）。
- 人物/支系只录图注：新娘/新郎/已婚青年用为服式用途类别，不作人物实际婚况；题注遮挡/未注者只按书题/章节归“general-baizu（未落实到具体村寨）”；不据外观推断；卖家实拍水印/反光/裁切均在 `limits` 登记。
- 版权：全部52幅及138候选仅内部研究；书刊/折页/封面/图版版权与肖像同意均未核，**严格0、可发布0**；不创建正式验收记录、不改旧账、不发布/不上传。

## 文件与导入

- [evidence.csv](evidence.csv)：52行×48列（沿用交换表48列），`record_id=ABP-<SHA-256前16位>-<支系串SHA-256前6位>`；逐图含书名/页码/题注/来源URL/媒体URL/版权/边界/可核出处/旧库dHash最近距离；`strict_delta`/`publishable_delta`全0；分支：general-baizu 42、dali-zhoucheng 3、hunan-baizu 2、dali-binchuan 1、dali-xiangyun 1、chuxiong-shuangbai 1、yuxi-yuanjiang 1、multi-branch 1（另dali-jianchuan/eryuan/xizhou仅见于multi-branch折页内页A，未单列图幅）。
- [bookplates-records.csv](bookplates-records.csv)：52行×18列；逐图记书名、著者/编者、出版社、年份、ISBN/书号、版次、页码/图版、题注、来源类型、来源URL、媒体URL、持有人/卖家、版权状态、可核出处URL、访问日期与边界。
- [image-delta.csv](image-delta.csv)：52行×25列，逐图SHA-256/dHash/尺寸/字节/来源/页码/分支/题注。
- [dedup.csv](dedup.csv)：138行×20列（52纳入+21内部重复+64范围排除+1低元数据）；含旧库完整SHA命中（全no）、dHash最近距离与最近旧文件、决定与原因。
- [review.csv](review.csv)：138行×19列，逐候选复核（纳入52逐图原注/依据/边界/可见结构；排除86记原因）。
- [sources.csv](sources.csv)：13条来源家族/路线；`literature.csv`：38条 `ABP-L-` 文献/出处（含版权页/目录/OPAC/馆藏页原文摘录及排除书刊记录）。
- [search-log.csv](search-log.csv)：31项路线/公开状态/候选/净新/止点/换路。
- [branch-scope.csv](branch-scope.csv)：11档支系/语境口径；[blocked-urls-retry.csv](blocked-urls-retry.csv)：93行范围B结果；[report-image-map.csv](report-image-map.csv)：52图原件/内嵌哈希与来源URL。
- [build_report.py](build_report.py)：可复跑单文件图报生成脚本（嵌图来自忽略目录原件等比显示副本）；[offline-qa.json](offline-qa.json)：断网双视口验收回执；[verification.md](verification.md)、[handover.md](handover.md)：核验与交接。

## 离线单文件报告

- 报告（忽略目录）：`evidence/cache/atlas-bookplates/report/atlas-bookplates-report.html`；52幅原件在 `evidence/cache/atlas-bookplates/originals/`，显示副本在 `report/display/`。最终大小/哈希与逐图哈希核对见 [verification.md](verification.md)。
- 报告复制到新建空目录、Chrome CDP 断网并禁用缓存下，1280 与 390 视口均 `navigator.onLine=false`、52/52 为 `data:image` 内嵌并逐一 `img.decode()` 成功、外部链接0、外部资源请求0、无横向溢出；回执见 `offline-qa.json`。

## 复跑

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-archive-r8
python3 evidence/cache/atlas-bookplates/baseline_db.py
python3 evidence/cache/atlas-bookplates/baseline_dhash.py
python3 evidence/cache/atlas-bookplates/build_dataset.py
python3 docs/atlas-bookplates/build_report.py
(cat evidence/cache/atlas-bookplates/verify_offline.js) | ego-browser nodejs
cp evidence/cache/atlas-bookplates/report/offline-qa.json evidence/cache/atlas-bookplates/offline-qa.json
cp evidence/cache/atlas-bookplates/report/offline-qa.json docs/atlas-bookplates/offline-qa.json
```

重建报告会更新生成时间与报告/内嵌哈希；重建后须重跑离线脚本并核对 `report-image-map.csv` 与 `verification.md`。图片、预览、联系表、显示副本与报告均留在Git忽略目录 `evidence/cache/atlas-bookplates/`，本目录仅安全文本，不入库图片、不推送。
