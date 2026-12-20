# 存档补采交接断点

2026-12-20 CST。独立补采目录 `docs/atlas-collection-archive/`；原账未动；仅安全文本在本目录，原件/页面快照/联系表/显示副本/图报均在 Git 忽略目录 `evidence/cache/atlas-collection-archive/`。

## 断点记录

| 阶段 | 内容与保存位置 |
| --- | --- |
| 规范与旧账汇总 | 只读 `00-standards/01-evidence`、`05-output`、`06-ethics-consent`、`17-storage`；只读 `../atlas-collection/docs/atlas-collection*` 1–6 轮 search-log/README/handover 与 `../atlas-evidence-index/docs` 既有索引；汇总受阻/失效 URL 81 条+示例变体 12 条 → `blocked-urls.csv`（93 行） |
| 旧库重建 | 扫描 round1–6 docs/cache、index build、form-pilot、主仓 01-evidence，重建 7,102 SHA / 1,793 URL / 4,738 dHash（6,335 图像；排除并行未提交 round8/9 与本轮 archive）；脚本 `baseline_db_archive.py`/`baseline_dhash_archive.py` 在忽略目录 |
| 存档服务核查 | Wayback availability 对 81 条受阻 URL 逐条查询（`probe_blocked.py`、`wayback_blocked.json`）；有快照 16 条；archive.today 5 镜像返回验证码页止；CDX/availability 对示例变体补查（`asset_probe.json`） |
| 历史页与原图获取 | 11 个历史页快照存 `pages/`；对齐 6 个来源页取存档图 37 幅 → `originals/`，`candidate_manifest.json` 记录原URL/存档URL/时间/尺寸/字节/SHA；37 幅全部可解码 |
| 去重与复核 | `dedup_archive.py` 计算 37 幅 SHA-256/64位 dHash 对照旧库；联系表 `qa/{WL721779,HH739622,YNMINZU2020,YNSOC2021,RMPL2024}.jpg`；并排目检 `qa/pair-*.jpg`；判定 24 纳入 + 8 旧库同图/同字节 + 5 范围排除 → `candidate_dedup.json`、`docs/.../dedup.csv`、`review.csv` |
| 数据与报告生成 | `build_dataset.py` 生成 evidence/image-delta/dedup/review/sources/literature/branch-scope/people；`build_blocked_and_log.py` 生成 blocked-urls/search-log；`build_report.py` 生成单文件图报并写 `report-image-map.csv` |
| 离线验收 | 报告 `evidence/cache/atlas-collection-archive/report/atlas-collection-archive-report.html` 复制到新建空目录；Chrome CDP 禁用缓存+断网，1280/390 双视口 `navigator.onLine=false`、24/24 data:image 内嵌并逐一 `img.decode()` 成功、外链0、外部资源0、无横向溢出；回执 `offline-qa.json`（docs 与 cache 各一份） |
| 文本与提交 | 写 README/handover/verification；本地提交 `docs/atlas-collection-archive/` 安全文本；不推送、不改旧账 |

## 已完成的采集（净新 24 图，研究级）

- **文旅头条·云龙梨花节民族服饰大秀（2023-03-18，首轮 TLS 失败）9 图**：存档页 2025-10-23；正文述云龙山地白族服饰走秀，文末署兰庆枫、孙兵 图；9 幅无逐图题注，归云龙县层级；第10幅页尾小图排除。
- **红河州政府/红河州博物馆·白族服饰精品展展讯（2022-07-13，首轮 TLS 失败）4 图**：存档页 2026-01-24；5 配图中海报排除；展柜头饰围腰绣件/人台多套/绣花围腰局部/室外人群4幅；无逐图题注。
- **云南网·云南省博物馆白族服饰精品展（2020-06-10，首轮17图403）3 图净新**：存档页 2026-02-16；7 供图取回，3 同字节（周城新郎服/剑川金华新娘服/绕三灵服装）+1 同画面（洱源腊坪新娘服，旧库 culture.yunnan.cn 同源图）排除；净新周城白族新娘服/海东老年赶会服/上关鱼尾帽金花服。
- **云南网转新华网·宾川刺绣（2021-07-09，round2两图403/未取）2 图净新**：存档页 2021-07-12；6 配图中4幅与round3宾川融媒同画面（dHash0–3）排除；净新绣花鞋一对、拱形绣花件一对（品类未确认）。
- **人民网云南·白族扎染（2024-06-08，首轮TLS主机名不匹配）6 图净新**：存档页分页1–9（2026-11-26）；9 配图取6（扎染布料晾晒1、扎染店服饰提包1、段银开晾晒2、段银开与师傅1、作坊教学1）；玩具/壁画/巨幅作品3幅范围排除。
- **仅文字恢复 6 篇（0 图）**：文旅头条张胜温画卷展演2023（9图404）、新浪博客2008（配图无存档）、云南网王秉秀2021（版面图无存档）、中国国家地理白族2011（4图无存档）、鹤庆县政府杨芝雄2022（无配图）、开远民族服饰展2026（无白族，范围排除）。

## 审核边界（不得在后续被放大）

1. 全部 24 图仅内部研究；无许可/肖像同意，严格与可发布 0；不得据本轮图开正式四视图/卡面/发布。
2. 人物姓名/年龄/婚况/民族/支系只录原注：段银开（女，周城村，国家级非遗传承人，图注绑定图04/05/06）；杨雅莉、杨菊梅仅正文引语；董孟良为摄影署名非人物；其余人物图一律不填姓名/年龄/婚况。
3. 省博展 3 图只按图注展签地名归周城/海东/上关；展签服式用途类别（老年/金花）非真人年龄/身份；展示者是否真人/人台未注。
4. 红河展讯 4 图无逐图题注，仅展陈/活动语境；不据展柜外观落实到具体支系或展品编号。
5. 云龙 9 图为节庆走秀/展台服饰，归云龙县层级，不落实到村，不等同日常穿戴。
6. 宾川 2 图无逐图题注，归报道语境；图04具体品类（童帽/挂饰）未确认。
7. 周城扎染 6 图中图01为布料晾晒、图07为作坊教学，仅研究语境；图03店内陈列无逐件题注；段银开年龄/婚况未注，画中服饰逐件归属与形制未注。
8. 报告内嵌显示副本与原件哈希分开；原件在忽略目录，不入库。`report-image-map.csv` 的 `embedded_sha256` 对应最终报告；重建报告须重跑校验并更新 verification.md。
9. 本轮未重算矩阵格/未提交 matrix-delta，避免改动旧账；索引侧如需并入按 evidence/review 字段重算。
10. archive.today 5 镜像验证码页、微信验证页、小红书/天眼查登录墙、搜狐/头条/丽江融媒/凤羽页/大理日报数字报无快照等止点均未绕、未联系机构、未引用未读正文作图像证据。

## 未完成/下一站

| 优先 | 路线 | 最小可核路径 | 备注 |
| ---: | --- | --- | --- |
| 1 | 云南网/中华网凤羽白族服饰 2024 | 其他公开存档服务/可读公开镜像；凌峰凤凰帽原刊新帧与授权 | Wayback 各变体无快照；archive.today 验证码页；县政府3图旧库同字节；本轮凤羽净新0 |
| 2 | 洱源县政府凤凰帽页 | Wayback无快照；live 3图旧库同字节；寻原刊新帧与授权 | 本轮无新增；文字别名/形制已见round3/5 |
| 3 | 微信公开文章5篇 | 公开无登录可读存档版本（当前Wayback无快照、archive.today验证码） | 内容线索：大理新娘/凤羽、杨芝雄2022配图、阿石寨瓦窑三寨、龙下登香龙、河东团结村；未绕过验证墙 |
| 4 | 今日头条·鹤庆甸南新娘装 | 公开无登录存档/可读版本 | Wayback无快照；原轮次JS壳；未取图 |
| 5 | 丽江融媒九河 | 公开无登录存档页 | ljw.e.lijiang.cn与www.lijiang.cn均无快照；403止 |
| 6 | 大理日报数字报/版面图 | 其他公开存档或原刊授权 | 3条live可读页有快照且round1/2已处理；dlzrm.cn页面与附件无快照 |
| 7 | 文旅头条张胜温展演2023/新浪博客2008/王秉秀2021/中国国家地理2011 | 原图存档或原刊授权 | 本轮仅恢复文字，配图未存档或404 |
| 8 | 红河/开远/保山/武汉等跨地展览 | 原展陈图录/馆方公开页 | 开远为彝/苗/壮服饰范围外；保山/武汉页无快照 |

## 复跑与校验

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-archive-r8
python3 docs/atlas-collection-archive/build_report.py
(
  cat evidence/cache/atlas-collection-archive/verify_offline.js
) | ego-browser nodejs
cp evidence/cache/atlas-collection-archive/report/offline-qa.json evidence/cache/atlas-collection-archive/offline-qa.json
cp evidence/cache/atlas-collection-archive/offline-qa.json docs/atlas-collection-archive/offline-qa.json
```
