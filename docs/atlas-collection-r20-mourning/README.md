# r20-mourning · 丧服专项（白族服饰图鉴 · 采集第 20 轮）

> 任务来源：文献总目 v2 的 P1 待补第一项「剑川丧葬仪式与丧服研究」。丧服是全库最薄的一环，
> r19-wedding-funeral 的 O5「孝服」分母为 0。本轮不追「多」，追「把形制与原文立起来」。

## 一、目录

```
atlas-collection-r20-mourning/
├── README.md                  本文件
├── handover.md                交接（末行 WORKER_DONE）
├── coverage.csv               逐县有／无 + 净新数 + 缺口说明
├── evidence.csv               逐帧记档（51 列，沿用 r20-child-deep 表头）
├── objects.csv                孝服件目 16 条（逐件：尺寸／材质／工艺／图／原文依据）
├── roles.csv                  仪式角色 9 类 × 头／衣／腰／足 × 有无记载
├── grades.csv                 服色等级 7 档（白／白+红／红／黄／喜丧／门联色序／从简）
├── text-passages.csv          原文段落 25 段（逐段照录，不作改写）
├── literature.csv             文献 13 条（含 1 条缺口条目 L13）
├── sources.csv                来源 18 条（含 images_seen / admitted）
├── dedup.csv                  6 帧去重比对
├── review.csv                 6 帧评审核查 + 1 条剔除候选
├── evidence/                  入库原图 6 幅
├── report/index.html          离线自包含报告
├── report/thumbs/             报告用缩略图
├── report/acceptance_v1280.png / acceptance_v390.png   双视口验收截图
├── build_r20m.py              帧台账 + 哈希 + 缩略图 + 去重
├── build_tables.py            文字／件目／角色／等级／县域表
├── build_report_r20m.py       报告生成
└── shots.py                   双视口截图（playwright + 系统 Chrome）
```

## 二、口径与门槛（与 r20-child-deep 一致）

| 项 | 口径 |
|---|---|
| 入册门槛 | 最小边 ≥ 400px；sha256 不重复；dHash64 与基线汉明距离 > 4 |
| 去重基线 | `atlas-index-r2/docs/atlas-index-v2b/image-ledger.csv` 全部 sha256／dHash 键 ＋ 各 worktree `docs/**/evidence.csv` 的 sha256／sha_dhash，去重后 6988 条 distinct 键；另并行核对 r19-wedding-funeral 全表 |
| 族属 | 只收白族。鹤庆六合白依人（原文自述「彝族支系」）29 图**全部不入册**，仅作跨族对照（objects O16） |
| 村籍 | 原文无村籍依据的一律记「未注」，不入村统计，不推断 |
| 年龄／婚况／性别 | 仅原文明确时记录；R20M-04 两童性别按画面直读记「男」，年龄记「未注」 |
| 授权 | 逐图记来源与授权状态；本次 6 幅均为公开图文、未见明示授权条款，故一律不入 publishable |
| 计数 | 只计净新幅数；strict Δ = 0、publishable Δ = 0；只用 evidence_grade（B／C） |
| 行为 | 不推送、不联系机构、不登录、不绕墙 |

## 三、本轮结论（要点）

1. **孝服形制靠文字立得住，靠图立不住。** 件目 16 条里，带尺寸的只有孝布：剑川本城「亲女与儿媳八尺、其余六尺」，
   马登「三尺五左右长的白布包头」，通用词条口径 1.8m×0.3m。孝帽「白布或白麻布简单缝制，按辈分略有不同」，
   孝鞋「白色胶鞋」，腰「系细麻绳」，孝男另加「黑色袖圈」——这一整套出自同一篇剑川丧俗研究（S01）。
2. **孝布是「会变形的」物件**：出殡途中由包头解下披在身上，到辞客处孝女折返时再重新系好（P02）。
   这解释了照片里同一人一会儿「包头」一会儿「披白布」的现象，也是此前无法解释的视觉矛盾。
3. **色阶按代际、不按死者年龄**：三代以内白孝、曾孙红孝、重孙黄孝（三处独立记述一致）；
   「喜丧」（八十岁以上）改的是门联与哭丧要求，**不改孝服颜色**。两套规则常被混为一谈。
4. **大理市下关另有一套说法**：孙辈「白孝加点红布」、重孙「小红帽」，且发孝范围扩到同辈晚辈亲戚（P10）。
   与州级泛说的「红孝／黄孝」并存，属地方变体，不合并。
5. **仪式角色里三类是空的**：外家（死主）、道士／阿吒力、洞经会／经帮，只有职能描述，无任何着装记载。
   本轮不填、不推断，在 roles.csv 标 D 级并写明缺口。

## 四、缺口清单（下一轮该补什么）

- **图**：鹤庆、洱源、云龙、宾川四县孝服实景为 0。公开可下载者极少，且大量低于 400px 门槛；
  本次唯一「背棺」实景（孝子覆白布伏地、棺自身上抬过）为 640×382，按门槛剔除，仅记档于 review.csv（R20M-R1）。
  若要真图，需走博物馆藏品或田野授权，公开网页这条线基本挖尽。
- **方志原文**：道光《剑川州志》卷十六旧志「丧服只有简述」，本轮未取得可比对原页文字（L13 记缺口）。
- **乐师与道士的服饰**：洱源松鹤有「羊皮褂」一说（P25），但那是乐师常服标识，不是法衣；
  道士／阿吒力法衣完全空白。
- **女性孝服的完整形制**：孝帕（额顶打结）只有一句描述（州政府页未涉），缺图像与尺寸。

## 五、复现

```bash
cd docs/atlas-collection-r20-mourning
python3 build_r20m.py        # 帧 → evidence.csv / dedup.csv / review.csv，并算哈希
python3 build_tables.py      # sources / text-passages / literature / objects / roles / grades / coverage
python3 build_report_r20m.py # report/index.html
python3 shots.py             # 1280 / 390 双视口截图（需本机 Chrome）
```

候选图缓存位于 `/tmp/mourn/`（临时目录，不入库）；入库图已复制到 `evidence/`，sha256 见 evidence.csv。
