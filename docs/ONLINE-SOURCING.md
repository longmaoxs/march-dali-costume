# 网上优先：先把网上能找的找干净，田野只补网上没有的

> 结论先行：**这条路走得通，但边界很硬。**
> 2026-12-02 首批实测：Wikimedia Commons 一个平台就拿到 **11 张能入书的图**（含云南民族博物馆、云南省博物馆、大阪国立民族学博物馆藏品照，以及 3 张 4000px 级老年妇女头饰人像），
> 一次补齐了「未穿戴人台／ghost 全身／老年／已婚／男装／鞋／扎染面料／年代照」这些**田野一趟也未必拍得到**的格子。
> 但它**补不了支系归属**——28 条候选里没有一条写明村寨或支系，最细只到「Yunnan」。

出远门成本高，所以顺序改成：**网上能拿到可分发图 → 先入库、先补维度；网上没有的（本支系当代穿搭、村寨级归属、可授权同套组照）→ 再排田野或机构调阅。** 找图放宽的是人物与来源，不放宽视角：不同人的照片可以进入 `composite_verified`，局部只能进入 `partial_visible`，未见结构仍不许补。
田野任务书（`docs/fieldwork/`）不废，但它从「什么都得拍」变成「只拍网上没有的」。

## 一 · 四条通道，按「能不能进书」排序

| 通道 | 典型来源 | 许可 | 能不能进书 | 补什么 |
|---|---|---|---|---|
| **T1 公共图库·公有领域** | Wikimedia Commons 的 PD / CC0；大都会、克利夫兰、史密森 Open Access | PD / CC0 | **能**，无需署名（仍会署名） | 博物馆解构照、藏品照、历史照片 |
| **T2 公共图库·CC 授权** | Commons 的 CC BY / CC BY-SA；Flickr CC | CC BY / BY-SA | **能**，须署名（BY-SA 还须同协议） | 当代穿着实拍、人像、生活场景 |
| **T3 机构与地方志数字化** | 云南省非遗中心、州县文化馆、地方志扫描、学术论文图版 | 多为「保留所有权利」 | **不能**，只作形制核对 | 支系归属、年代、工艺描述 |
| **T4 社交平台与电商** | 小红书、抖音、公众号、淘宝 | 不明 | **不能**，只能「指路」去找原作者授权 | 当代流行款、配色、场合 |

规矩一句话：**T3/T4 的图能让笔动，不能让图进书。** 这两类一律 `license_class: internal-only`，且必须写 `url`（将来好回去找人授权）。

## 二 · 许可判定：机器可判的只有两级

`E-Pxxx.yaml` 里两个字段分工：

```yaml
photo_type: museum        # field 田野 / museum 博物馆 / archive 档案 / web 网络转引 / derived 派生·裁切
license_class: redistributable   # 或 internal-only
```

| 常见许可 | license_class | 备注 |
|---|---|---|
| Public domain / CC0 | redistributable | 最省事，优先找这类 |
| CC BY 2.0–4.0 | redistributable | 必须署名 + 标许可 + 标是否修改 |
| CC BY-SA 2.0–4.0 | redistributable | 出书要注明「本章图片以 CC BY-SA 4.0 提供」，**别和全书版权声明打架** |
| CC BY-NC / BY-ND | internal-only | NC 挡住商业出版，ND 挡住裁切与重绘 |
| GFDL / GFDL 1.2 | internal-only | 与 CC 不兼容，条文沉重，出书一律不用 |
| 「保留所有权利」/ 未标 | internal-only | 默认最严 |

**三个容易漏的雷**：

1. **Personality rights（肖像权）**——Commons 的 `Category:Bai people` 人像多带 `Personality rights warning`。许可允许你复制，不代表允许你商业出版某人的脸。**进书用 ghost 画法（`00-standards/16-three-views.md` 第七节）绕开脸**，或另行取得肖像授权。
2. **博物馆藏品的版权是两层**：藏品本身可能已过版权期（PD），但**展陈照**的版权归拍摄者。Commons 上 Daderot 那批是 PD（作者放弃），换一家博物馆的官网图就不一定。
3. **藏品编号缺失 → 只能 B 级**。`00-standards/01-evidence.md` 规定 A 级要求「博物馆藏品（有编号）」。这批图只有馆名没有藏品号，所以全部记 B，并在 `note` 写明「补到编号可升 A」。

## 三 · 检索 playbook（可直接重跑）

### 3.1 Wikimedia Commons（已验证，主力）

```bash
# ① 分类成员 + 许可 + 尺寸，一次拿全
curl -s -m 50 -A "march-dali-costume/0.9.3 (research)" -G https://commons.wikimedia.org/w/api.php \
  --data-urlencode action=query --data-urlencode format=json \
  --data-urlencode generator=categorymembers --data-urlencode gcmtitle=Category:Bai_clothing \
  --data-urlencode gcmtype=file --data-urlencode gcmlimit=50 \
  --data-urlencode prop=imageinfo --data-urlencode "iiprop=url|size|extmetadata"

# ② 全站搜文件（命名空间 6）
#    试过的词：Bai clothing / 白族 服饰 / 白族 / 大理 白族 / Dali Bai / 鹤庆 / 甸北 / 扎染
#    —— 结果：前四个有货，鹤庆/甸北全空（支系级的图 Commons 没有）

# ③ 下载（必须用 Special:FilePath，不要用 API 的 thumburl）
https://commons.wikimedia.org/wiki/Special:FilePath/<文件名>?width=3000
```

有用的分类：`Category:Bai clothing`（18 个文件，主力）、`Category:Bai people`（12）、`Category:Portraits of Bai people`、`Category:Culture of Bai people`。

### 3.2 下一批该去的地方（按性价比）

| 站点 | 有什么 | 怎么拿 |
|---|---|---|
| **Met / Cleveland / Smithsonian Open Access** | 中国西南民族服饰藏品照，PD/CC0 | 站内搜 "China, Yunnan, Bai"，有开放数据 API |
| **Flickr（CC 筛选）** | 旅行者拍的白族日常与节庆，量大 | 搜 "Bai Yunnan"，许可筛 CC BY / BY-SA；Commons 上 Rod Waddington 那批就是从这来的 |
| **Picryl / Europeana** | 早期来华摄影集、传教士相册（1900–1940） | 关键词 "Yunnan" "Bai" "Likiang"，补年代维度 |
| **云南省非遗中心 / 大理州文旅** | 支系级说明、非遗名录图 | 网页可作 T3；图要单独谈授权 |
| **中国少数民族影像资料库（学术库）** | 50–80 年代民族识别调查照 | 多为机构版权，走「申请使用」而不是下载 |

### 3.3 入库五问（全过才收）

1. **部件明确吗**——这张图到底能证哪个槽位（`02-form/parts-schema.yaml` 的 14 个之一）？证不了就别收，收进来只是占硬盘。
2. **够画吗**——长边 ≥1600 才算能用；局部/微距要能数清条纹或褶数。
3. **许可可分发吗**——见第二节。不可分发的照样登记（当核对证据），但 `license_class: internal-only`。
4. **能回溯吗**——`url` 必须指到文件页（不是图片直链），将来复核许可与作者。
5. **能定支系吗**——**定不了就不许写支系**。落 `dali-yunnan`（州域通用层），`note` 里写清「支系待考，勿作支系断言」。

### 3.4 命名与存放

```
01-evidence/photos/<支系>/
  p01-back-worn.jpg        # 田野实拍：p 开头（自己拍的）
  w01-ghost-full-front.jpg # 网上来源：w 开头（w = web）
```

`w` 与 `p` 分开，是为了**一眼看出哪些图是我们自己能再拍、能签授权、能随便用的**。`p` 是资产，`w` 是借来的证据。

## 四 · 首批台账（11 张，2026-12-02 入库）

全部来自 `S017`（Commons），落 `dali-yunnan` 通用层。

| ID | 文件 | 内容 | 许可 | 补了哪格 |
|---|---|---|---|---|
| E-P021 | `w01-ghost-full-front.jpg` | 云南民族博物馆·女装绣衣，无头人台全身 | PD | **ghost 全身**、上装/领褂/围腰/裤/头帕一次齐 |
| E-P022 | `w02-ghost-full-front.jpg` | 云南民族博物馆·麻布贝壳饰女装 | PD | 贝壳腰饰、满绣围腰、百褶裙、绣花挎包 |
| E-P023 | `w03-mannequin-full-front.jpg` | 大阪民博·老年男装＋已婚青年女装（2001 大理采集） | CC BY-SA 3.0 | **老年**、**男装**、**鞋**、已婚女头帕 |
| E-P024 | `w04-mannequin-full-front.jpg` | 普洱市博物馆·白族男装（舞台化陈列） | CC BY-SA 4.0 | stage 场合男装（不作日常依据） |
| E-P025 | `w05-1963-side.jpg` | 1963 年白族姑娘，侧面 | PD | **年代维度**（1960s 包头低平缠绕） |
| E-P026 | `w06-group-full-front.jpg` | 白族群像（演出/接待） | GFDL → 仅内部 | 多支系头饰并置对照 |
| E-P027 | `w07-textile-flat.jpg` | 金梭岛扎染布 | CC BY-SA 4.0 | **textile** 槽位、纹样单元 |
| E-P028 | `w08-textile-flat.jpg` | 云南省博物馆·扎染布 | PD | 馆藏纹样基准 |
| E-P029 | `w09-elder-close-a.jpg` | 老年妇女·头帕变体 A（黑包头＋桃红长穗＋银圆片耳坠） | CC BY-SA 2.0 | 老年头饰 **近景**、银耳饰 |
| E-P030 | `w10-elder-half-b.jpg` | 老年妇女·半身（彩条卷边包头＋玫红上衣＋银背带围腰） | CC BY-SA 2.0 | **老年＋日常＋半身** |
| E-P031 | `w11-elder-head-close-b.jpg` | 同 E-P030 同一人·头饰近景 | CC BY-SA 2.0 | 包头四层结构可数 |

判读口径：E-P030 / E-P031 是**同一人同套**（同日拍摄），合计只算 1 例人群样本——不许拿同人同套两张充两个证据点。这条已写进 `note`，`photos.py` 的 dhash 查重也会盯着。

## 五 · 这批图改变了什么（对账）

| 维度 | 网上优先之前 | 现在 | 说明 |
|---|---|---|---|
| 甸北可分发证据 | 0（全是公众号转引） | 0 | 无授权转载过不了 G1.5b；须找到可追溯的原作者并取得许可，或安排田野同套装补拍 |
| 州域通用层 | 无 | 11 张（10 可分发） | 跨支系共性形制有了底座 |
| 老年人群 | 0 | 4 张（博物馆 1 + 人像 3） | 老年不愿露脸的老问题，用 ghost/侧后角度部分解决 |
| `textile` 部件 | 1 张 | 3 张 | 扎染纹样可数 |
| 鞋 / 男装 | 0 | 3 张 | 之前的空白槽位 |
| 全身（full） | 4 张（甸北） | 9 张 | ghost/人台全身足够开「全身四视图」 |

**一个重要结论**：这批图的价值不在「多」，在于**它们落在原来根本没有格子的地方**（未穿戴、老年、男装、鞋、面料、年代）。
实拍扩量方案里说的「问题不是张数少，是取样维度少」，网上优先正好补维度，田野补归属。

## 六 · 踩过的坑（都真实发生过）

1. **`thumburl` 会返回 0 字节**。API 给的 `thumburl` 有时直接指回原图并带 `?utm_source=`，`curl` 拿到空文件。**一律改用 `Special:FilePath/<文件名>?width=3000`**。
2. **文件名截断就 404**。`Bai woman hemp, shell-ornamented clothes - … DSC04342` 看起来对，实际是 `DSC04339`。**标题必须从 API 的 `title` 字段原样复制**，不能凭屏幕截断的字符串拼。
3. **`curl` 不设 `-m` 会挂死**。Commons 偶尔慢，命令会拖进后台；`-m 40` 起步，取图 `-m 120`。
4. **同一人同套会被当成两条证据**。靠 `phash` + 同日时间戳 + 人工看图三者一起判，`note` 里必须写「与 E-Pxxx 同一人同套」。
5. **`width=` 参数有时不生效**（返回原图，比申请的还大）。入库前必须查实际像素，超长边 3000 就自己缩，别让仓库被一张 5000px 的图撑大。
6. **GFDL 混进来最麻烦**——看着像自由许可，实际与 CC 不兼容。发现是 GFDL，直接降 `internal-only`。

## 七 · 下一步

1. **第二批（10–20 张）**：Commons 已锁定待收——童背带 2 件（PD/CC0）、`Embroidered satin collar`（CC0，领饰）、`Fabric - Yunnan Nationalities Museum`（PD）、大阪民博另几张藏品。日文标题那两张蓝染衣只有 896×960，**不够画，不收**。这批只能补州域通用层，不能替代三支系本支照片。
2. **三支系先追原作者，不先存图**：甸北的 S004/S014/S015/S016、甸南的 S013/S028/S035、周城的 S003/S020/S023/S035 逐张回找摄影者、发布日期、原图和许可；先登记 `url` 与联系状态，拿到书面许可再升级 `redistributable`。公众号转载、聚合页和无署名短视频只作线索。
3. **机构调阅优先于漫搜**：云南省博物馆、云南民族博物馆、大理州非遗中心、鹤庆县文化馆和图书馆，按藏品号/展签申请藏品背面、里侧、平铺、细节与授权照；这类图最可能补 G1.5b 的解构组和年代组。
4. **同套组照只向现场拿**：三支各要一组同套正/侧/背/斜侧及头饰、领口、围腰、裤脚、鞋、银饰背面近景；不同人物的补充照分别登记 `age_group / variant / occasion / era`，满足 `composite_verified` 才可合成，否则退回 `partial_visible`。
5. **开一个「支系归属」专线**：网上补不了归属，那就从文献补——逐条抽「村寨 + 服饰特征」的对应句，把 `dali-yunnan` 的图往具体支系上挂。定不了村寨的图继续留在通用层。
6. **田野任务书瘦身**：甸北仍要补佩戴侧面与全身解构，甸南补背面/斜侧、衣身、鞋和银饰，周城补严格侧面、婚后/老年单人及围腰系结。州域通用照可作背景比较，但不能充本支系比例锚点。
