# S017 · Wikimedia Commons 白族服饰批次（2026-12-02 检索）

**为什么从 Commons 起手**：它是唯一同时满足「开放许可可机器核验 + 有博物馆藏品级分辨率 + 有稳定直链」的公共图库。别的渠道（公众号、小红书、马蜂窝）图多但许可不可考，只能当 C 级旁证。

## 检索式（可直接重跑）

```bash
# 分类成员 + 许可 + 尺寸（一次拿全）
curl -s -m 50 -A "march-dali-costume/0.9.3 (research)" -G https://commons.wikimedia.org/w/api.php \
  --data-urlencode action=query --data-urlencode format=json \
  --data-urlencode generator=categorymembers --data-urlencode gcmtitle=Category:Bai_clothing \
  --data-urlencode gcmtype=file --data-urlencode gcmlimit=50 \
  --data-urlencode prop=imageinfo --data-urlencode "iiprop=url|size|extmetadata"

# 全站搜文件（ns=6）
# gsrsearch 试过的词：Bai clothing / 白族 服饰 / 白族 / 大理 白族 / Dali Bai / 鹤庆 / 甸北 / 扎染
```

**取图必须用这个地址**（`Special:FilePath` + `width`）：

```
https://commons.wikimedia.org/wiki/Special:FilePath/<文件名>?width=3000
```

不要用 API 返回的 `thumburl`——它有时直接指回原图，且带 `?utm_source=` 查询串，`curl` 会拿到 0 字节（本批次踩过，4 张空文件）。

## 命中分类

| 分类 | 文件数 | 内容 | 判读 |
|---|---|---|---|
| `Category:Bai clothing` | 18 | 云南民族博物馆 2 件女装、云南省博物馆扎染 3 张、童背带 2 件、大阪民博「老年男+已婚女」、普洱市博物馆男装、金梭岛扎染、日文标题的大理白族蓝染 2 张 | **主力**，许可干净、分辨率高 |
| `Category:Bai people` | 12 | Rod Waddington 2018 年云南人像（3 张 4000px 级）、集市、节庆、火塘 | 人像与生活态，`Personality rights warning` 需注意 |
| `Category:Portraits of Bai people` | — | 子分类，同上摄影师 | 见上 |
| 搜索额外命中 | 4 | 1963 年白族姑娘（PD）、Bai female costumes（GFDL）、Yunnan, Bai、Xizhou Town | 1963 那张是年代维度唯一来源 |

## 逐条判读（28 条候选 → 11 张入库）

入库判据：**能指向一个具体部件 + 分辨率够画 + 许可允许进书**。三缺一就不入。

| 判读 | 文件 | 理由 |
|---|---|---|
| 入 | 云南民族博物馆·白族女装绣衣（PD, 3240×4320） | 无头人台全身，正好是 G1.8 的 ghost 画法；上装/领褂/围腰/裤/头帕一次齐 |
| 入 | 云南民族博物馆·白族女装麻布贝壳饰（PD, 3240×4320） | 贝壳饰工艺罕见，补 sash / carried / 裙摆织带 |
| 入 | 大阪民博·老年男 + 已婚青年女（CC BY-SA 3.0, 3096×4128） | 唯一能同时补「老年」「男装」「鞋」的藏品照 |
| 入 | 普洱市博物馆·白族男装（CC BY-SA 4.0, 1647×3424） | 舞台化男装，只作 stage 参考 |
| 入 | 1963 年白族姑娘（PD, 1413×1698） | 年代维度唯一证据，包头形态与当代不同 |
| 入 | Rod Waddington《Bai Woman》44667303672 / 45390759314（CC BY-SA 2.0, 4200×5846 / 3490×3912） | 老年妇女头饰的正面 + 近景，同人同套 |
| 入 | Rod Waddington《Bai Minority》31175686177（CC BY-SA 2.0, 3577×5360） | 老年妇女头饰另一种（桃红长穗 + 银圆片耳坠） |
| 入 | 金梭岛扎染布（CC BY-SA 4.0, 3008×4000） | textile 槽位，纹样可数 |
| 入 | 云南省博物馆扎染（PD, 4320×3240） | 馆藏基准，与民间扎染对照 |
| 不入 | `Bai female costumes.JPG`（GFDL） | 许可不与 CC 兼容，进书麻烦 → 只登记为内部核对（E-P026） |
| 不入 | `Winter Pantry, Bai Minority`（火腿房）、`Selling for ethnic group's goods`、`Bai in china`（地图）、自治州位置图 | 与形制无关 |
| 待补 | 童背带 2 件（PD/CC0）、`Embroidered satin collar`（CC0）、`Fabric - Yunnan Nationalities Museum`（PD）、日文标题蓝染衣 2 张（仅 896×960） | 部件槽位对得上（carried / textile），但分辨率或用途待定，下一批再收 |

## 三条硬结论

1. **Commons 能补的**：博物馆解构照（未穿戴、人台、平铺）、年代照、老年/已婚人群、扎染面料、男装、鞋。这些**实拍一趟也未必拍得到**（老年不愿露脸、博物馆不让人碰）。
2. **Commons 补不了的**：支系归属。28 条里没有一条写明村寨或支系（最细只到「Yunnan」）。所以这批全部落在 `dali-yunnan`（州域通用层），**不许冒充甸北或甸南**。
3. **所以网上优先不是替代田野**，是把田野从「什么都得拍」压缩成「只拍网上没有的」：同一人同套的正/侧/背三面、本支系当代穿着状态、村寨级归属。
