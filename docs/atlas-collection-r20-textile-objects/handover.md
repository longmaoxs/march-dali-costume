# r20 交接（handover）

## 一句话状态

本轮已完成并落盘：实物藏品 **26 条**、材料证据 **77 条**（色名 17 行合 16 名／纹样 29／材质工艺 31）、工艺环节 **34 条**、影像 **30 幅（净新 8）**、来源 23 条、文献 8 条；表与脚本已进 `atlas-texts-r8`，按“逐表落盘即提交”提交，**未推送**。

## 交付内容

| 项 | 数量 | 要点 |
|---|---|---|
| 实物藏品 | 26 | SMVK 6（2 件 CC0 扎染布明确标 Bai）、Shoes or no shoes 6（InC，仅元数据）、云南省博 4、云南民族博物馆 5、East-West Center 1、大阪民博 1、普洱市博 1、大理州博 1、SMVK 中国织物 4（题注未标族属，B 级） |
| 色名 | 17 行／16 名 | 蓝底白花、青／黄／绿／红底白花、青白、士林兰、粉红桃红大红、翠绿、粉绿雪白、藏青、大红、黑与红、Indigofärgad |
| 纹样名 | 29 | 蝴蝶、蜜蜂、喜鹊、白鹤、凤凰、鱼、叶子花、菊花、郁金香、蝴蝶泉三塔苍山、三角／六角／八角花、八卦图、福禄寿喜、马齿花、蜘蛛花、小蜜蜂、豌豆花、串梅花、合下缝、龙凤、牡丹荷花茶花、凤戏牡丹狮子滚绣球三叶菜、蝴蝶鞋叶、鹭鸶登莲、富贵三多、桂花辫纹、七星、风花雪月、蝴蝶／菊花／梅花挑花（29 条，其中“蝴蝶／菊花／梅花挑花”为挑花旁证） |
| 工艺环节 | 34 | 扎染 10、织造与火草布 7、刺绣 7、布扎 3、银饰 7 |
| 影像 | 30（净新 8） | 见 `evidence.csv`／`dedup.csv`；净新为 SMVK 两件扎染布、民博扭丝银手镯、喜洲染缸、染色、染料原料、扎染工艺品、喜洲扎染 |

## 本轮的关键判断

1. **不要把 Commons 上“白族实物”算成新发现**：30 幅里 22 幅与 r19 基线重复（10 幅 SHA 完全相同、12 幅 dHash 距离 0），真实净新只有 8 幅。r18／r19 已把 Commons 的白族馆藏扫过一遍，本轮价值主要在**新增两馆（省博、民博）的实物细节**与**现场工艺照**。
2. **国内馆方只有大理州博打通**：`http://www.dlzbwg.cn/getAppreciationList.go`（POST `genre=1..8&page&limit`）可全量取 259 条藏品记录，含年代、质地、尺寸、出土地。但织物极少，纺织相关仅“战国铜卷布轴（椱）”一件——这是结论，不是漏抓。
3. **云南省博、云南民族博物馆的官网/数字藏品页在 Mac 网络下仍不可达**（`ynnmuseum.com`、`ynmuseum.org.cn` DNS 无响应），两馆 7 件藏品只能用 Commons 展厅实拍＋题注，馆藏号记“未标注（馆方未公开编号）”。**不要据此在形制定稿时把它们当有编号的一级依据。**
4. **Shoes or no shoes 的 14 条鞋履仍只用元数据**（In Copyright）。鞋面材质（红绸＋丝绣＋多层布底、紫棉、purl 金属线绣、草编、童鞋套鞋）已足够描述，但一张图都不能用。
5. **`commons_harvest.py` 已剔除泛类**（Shibori／Indigo dye／Chinese embroidery）。第一版把这三类也抓了，4040 个候选里绝大多数是日、印、汉地样本，会把台账搅浑；现在只留 9 个定向分类 + 7 条检索，稳定产出约 194 条候选。

## 复现与校验

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-texts-r8
python3 docs/atlas-collection-r20-textile-objects/commons_harvest.py   # 需联网，重下 210 张
python3 docs/atlas-collection-r20-textile-objects/make_tables.py
python3 docs/atlas-collection-r20-textile-objects/build_imagery.py     # 依赖 r19 baseline.json
python3 docs/atlas-collection-r20-textile-objects/build_report.py
```

双视口复核（Mac 上实测 1280/390 均 `scrollWidth == clientWidth`、破图 0）：截图在
`evidence/cache/atlas-collection-r20-textile-objects/shots/`。headless 的 `--window-size=390` 会得到约 500 的 `clientWidth`，**必须用 CDP `Emulation.setDeviceMetricsOverride`**，否则会误判溢出。

## 下一步建议（给 r21）

- 云南省博、云南民族博的**馆藏号**仍是缺口：可试国家文物局“博物馆藏品数据库”、或该两馆的微信公众号图文（需人工取号），拿到号才可以把这两馆的条目从“未标注”升级。
- SMVK `1986.16.*` 一组（围腰、上衣、头带、荷包）题注未标族属，形制与白族高度相似，值得写一封馆藏咨询邮件核对（本轮按要求未联系机构）。
- 织造线索只有战国铜卷布轴与火草布（后者属白依人，非白族），**白族本族的织机实物仍是空白**，建议下一轮专攻“织机／纺轮”实物与《蛮书》《西洱河风土记》的织造记载对照。

WORKER_DONE: yes  8  docs/atlas-collection-r20-textile-objects
