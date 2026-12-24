# 交接（docs/atlas-bookplates）

2026-12-20 CST。独立轮次目录；不动旧账、不改旧目录、不推送。图片、预览、联系表、显示副本与单文件报告均在Git忽略目录 `evidence/cache/atlas-bookplates/`；本目录仅安全文本。

## 本轮完成

1. **只读前置**：读 `docs/atlas-collection-archive/blocked-urls.csv`（93行）与 `README.md`；只读参照 `atlas-collection/docs/atlas-collection*`（round1–9、binchuan）、`atlas-collection-r7`、`atlas-archive-r8` 与并行 `atlas-overseas-r8`/`atlas-texts-r8` 缓存。
2. **旧库基线**：扫描11,423个图像文件，8,612个旧SHA-256、2,589旧URL；8,105个图像算64位dHash，5,950唯一键（3个异常）。脚本：`evidence/cache/atlas-bookplates/baseline_db.py`、`baseline_dhash.py`。
3. **范围A（书刊图录图版/书影）**：孔网15关键词公开检索→46条listing详情+515幅预览通览→138幅高清候选逐图目检；接入豆瓣读书公开搜索页/封面CDN（11封面候选全排除）、公共图书馆OPAC/馆藏展示页8家（书目与可核出处核验，0图可取）、公开展览折页（4幅）、Internet Archive公开数字化图书1部（白族1幅）。纳入研究级 **52幅**（唯一SHA 52、唯一dHash 52；严格0、可发布0）；138候选=52纳入+21内部同画面/别册重复+64范围/载体排除+1低元数据排除。旧库同图/同字节0；旧库dHash最近5者1幅、10者2幅并排目检均非同画面（`qa/near_dhash_pairs.jpg`）。
4. **范围B（blocked-urls.csv仍止点URL变体再试）**：93行逐条分类；10行archive r8已恢复/处理不再试、1行截断URL合并、82行重试，累计尝试变体773次。仅1行变体恢复可读文字页（#10 tcmap.com.cn www桌面版，20240625164139，瓦窑镇地名页，含白族村寨文字11处、无服饰内容/无服饰图，不计图）；其余归最终止点（无快照59、仅原快照/门户9、通用壳页7、仅栏目/上级目录6）。结果全表 `blocked-urls-retry.csv`（93行）。
5. **交付安全文本**：`evidence.csv`(52×48)、`bookplates-records.csv`(52×18)、`image-delta.csv`(52×25)、`dedup.csv`(138×20)、`review.csv`(138×19)、`sources.csv`(13)、`literature.csv`(38)、`search-log.csv`(31)、`branch-scope.csv`(11)、`blocked-urls-retry.csv`(93)、`report-image-map.csv`(52)、`offline-qa.json`、`README.md`、`verification.md`、`handover.md`、`build_report.py`。
6. **离线单文件图报**：`evidence/cache/atlas-bookplates/report/atlas-bookplates-report.html`；1280/390双视口断网并禁用缓存下52/52 `data:image` 内嵌解码成功、外链0、外部资源0、无横向溢出；原件52幅/显示副本逐一哈希核对0差异（最终大小/哈希见 `verification.md`）。

## 数据口径要点

- 全部图像为内部研究级（internal-only），版权与肖像同意均未核，**严格准入净增0、可发布净增0**；不得据本轮图开正式四视图/卡面/发布或创建正式验收记录。
- 人物姓名/年龄/婚况/民族/支系只录图注原文：新娘/新郎/已婚青年用为服式用途类别，不作人物实际身份/婚况；题注遮挡/未注者只按书题/章节上下文归 `general-baizu`，不据外观落实到村寨；卖家实拍水印/反光/裁切在 `limits` 登记。
- 书刊著录差异已照录：①《白族服饰图案》版权页1986年1月第1版、印数2700册、书号8373·331（NPM图书馆OPAC著录1985年版；孔网多条有1984/1986差异）；②《大理白族服饰》CIP著录2016-10、版权页2017年3月第1版第1次印刷；③《中国白族服饰文化》孔网著录承印为大理地矿绘图印刷有限责任公司、无ISBN；④《湖南白族风情》内页插图页码未确证（页眉装饰疑为111，未作确证）；⑤《元江县白族地区文物普查征集收藏展示》出版年不详、内部资料。

## 待办/最小续跑路径

1. **版权/发布**：本轮52幅书刊图版/书影均未取得可分发许可与肖像同意，严格/可发布仍为0；后续如需发布须逐书逐图取得权利人与肖像授权（本轮未联系任何机构）。
2. **书目补证**：①《中国白族服饰文化》（2014）补正式版权页/ISBN或馆藏记录（当前仅孔网著录）；②《元江县白族地区文物普查征集收藏展示》补出版年/册次；③《兄弟民族形象服饰资料4》无题注页（p17/27等3页）需借阅实体核对目录/页码；④《大理白族服饰》3幅刺绣纹样局部（无页码/题注）补页码；⑤《白族服饰图案》1985/1986版次差异复核；⑥《云南少数民族服饰：云南省博物馆馆藏服饰精品》（2002）等综合书若有可公开的“白族”标注页，可按同法补采（本轮封面未注明白族，仅书目）。
3. **范围B**：其余最终止点行可等待原站公开或未来新增公开存档后再试（勿绕访问限制/勿登录/勿联系机构）；`archive.today` 仍验证码页停止。
4. **索引/矩阵并入**：本轮未改旧账、未重算矩阵格；索引侧如需并入，按 `evidence.csv`/`review.csv`/`bookplates-records.csv` 字段重算，严格/可发布仍为0。

## 文件位置

- 安全文本：`docs/atlas-bookplates/`（提交本地Git，不推送；图片均忽略）。
- 原件52：`evidence/cache/atlas-bookplates/originals/ABP-...jpg`。
- 报告与显示副本：`evidence/cache/atlas-bookplates/report/`；离线回执：`evidence/cache/atlas-bookplates/offline-qa.json` 与 `docs/atlas-bookplates/offline-qa.json`。
- 预览/联系表/核验裁图：`evidence/cache/atlas-bookplates/contact/`、`qa/`、`kfz_b/`、`kfz_n/`、`db_covers/`、`ia_pages/`、`ia_hi/`、`pages/`、`lib_pages/`、`pages_archive/`。
- 构建脚本：`evidence/cache/atlas-bookplates/baseline_db.py`、`baseline_dhash.py`、`fetch_kfz_pages.py`、`fetch_kfz_slow.py`、`parse_kfz_pages.py`、`download_kfz_preview.py`、`download_kfz_hi.py`、`fetch_douban.py`、`retry_blocked.py`、`build_dataset.py`、`verify_offline.js` 及 `docs/atlas-bookplates/build_report.py`。
