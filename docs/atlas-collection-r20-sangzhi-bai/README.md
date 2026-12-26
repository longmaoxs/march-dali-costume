# 桑植白族服饰证据采集 R20（支系分叉的边界案例）

大理之外的白族第十轮。对象是湖南张家界桑植县的白族——13 世纪自大理北迁（1258 年“寸白军”后裔）、1984 年被认定的散杂居支系。服饰已高度汉化，本轮只做三件事：把**能看到的影像**摆齐、把**能找到的原文**摘下来、把**每一件**单独记一行。

- 交付目录：`docs/atlas-collection-r20-sangzhi-bai/`
- 主报告：`report.html`（单文件离线，图片 base64 内嵌，1280/390 双视口已验收）
- 口径：`strict_delta = 0`、`publishable = 0`，只用 `evidence_grade`（A/B/C）；只计净新。

## 一览

| 项 | 数 |
| --- | --- |
| 净新影像 | **29**（桑植 25 · 贵州州外 4） |
| 文字原文段落 | **32**（P-01～P-32） |
| 件级条目 | **27**（Q-01～Q-27） |
| 同／异现象 | **19**（F-01～F-19） |
| 来源 | 23（S-01～S-23） |
| 下载候选 / 入表 / 复核剔除 | 97 / 29 / 72 |

## 分乡落点

| 单元 | 净新 | 说明 |
| --- | --- | --- |
| 芙蓉桥白族乡（镇区） | 9 | 2025 第十届、2026 第十一届三月街：巡游、舞龙、鼓队、扇舞、斗笠舞、集市 |
| 芙蓉桥·合群村 | 2 | 新华社 2021 仗鼓舞／九子鞭表演，件级最清晰 |
| 芙蓉桥·梭子丘村 | 2 | 新华社 2021 刺绣基地：绣花头帕＋围裙 |
| 马合口·麦地坪村 | 5 | 2023 首届民俗文化旅游节：舞台、杖鼓列队 |
| 县级（傩戏／表演队／村模秀） | 7 | 傩戏 5（五佛冠、木面具、坛场）、景区表演队 1、村模秀 1 |
| 刘家坪、洪家关 | 0 | 仅有 2025 村模秀（演出装，与他乡混排）与 P-30 文字；不单独计数 |
| 贵州毕节（州外） | 4 | 上小河村群像 2、大方展陈 2 |

## 文件

| 文件 | 内容 |
| --- | --- |
| `report.html` | 主报告（八节：概览／芙蓉桥／麦地坪／县级／件级／文字／同异／州外／方法与限制） |
| `evidence.csv` | 影像证据账（32 列，含 sha256、dhash、去重状态、授权、地名依据） |
| `pieces.csv` | 件级残存清单（件／图证／文证／状态／使用层／与大理现象对照） |
| `text-passages.csv` | 文字原文段落（引文＋出处＋定位＋按语） |
| `form-compare.csv` | 与大理的同／异现象（只记现象，不作结论） |
| `outside.csv` | 州外白族：毕节有、攀枝花（已收）有、保山隆阳有（文字）、施甸无 |
| `sources.csv` | 23 个来源，含可信度与“支持了什么” |
| `dedup.csv` | 101 条候选的去重明细（SHA／dHash／最近邻） |
| `review.csv` | 72 条未计数的逐条理由 |
| `image-delta.csv` | 分单元净新增幅 |
| `search-log.csv` | 11 次检索＋25 次页面抓取的逐条记录 |
| `verification.md` | 验收记录（基线、去重、双视口实测） |
| `d-form-1280.png` / `m-cards-390.png` / `m-pieces-390.png` / `shot-1280.png` / `shot-390.png` | 双视口截图 |

## 一句话结论（只到现象层）

桑植的“白族装”今日可见者，主要来自大理周城回流的款式（P-18）；本地旧制只剩文献里可逐件拆解的**头帕—坎肩—围腰—裹脚—绣花鞋**与**虎头鼓钉菩萨帽**（P-01～P-09）。与大理同向的件多（头帕尺寸、白裤、荷包、裹背、尚白），异的件集中在**坎肩颜色（红 vs 黑）、围腰形制（半圆 vs 长方）、童帽银菩萨组合、以及傩戏这套大理没有的仪式服饰体系**。本轮不做源流判定。

## 复现

```bash
python3 evidence/cache/atlas-collection-r20-sangzhi-bai/baseline_db.py   # 建去重基线（v2b+r8+r9+r18+r19）
python3 evidence/cache/atlas-collection-r20-sangzhi-bai/dedup_r19.py     # 去重
python3 evidence/cache/atlas-collection-r20-sangzhi-bai/build_tables.py  # evidence.csv / review.csv
python3 evidence/cache/atlas-collection-r20-sangzhi-bai/mk_pieces.py     # pieces.csv / form-compare.csv
python3 evidence/cache/atlas-collection-r20-sangzhi-bai/build_report.py  # report.html
```
