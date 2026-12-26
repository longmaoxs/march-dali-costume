# handover · atlas-form-terminology

2026-12-26 · 白族服饰**术语与部件清单**（只做术语与部件，不做形制判断）

## 一句话状态

37 件部件、141 条别名、20 条术语冲突已逐件列出并裁定到「项目采用名」；形制判据三条已落成 4 组字段 + 20 条校验规则，并在两条夹具与 8 条反例上跑通。`strict=0`、`publishable=0` 全表恒成立，本轮**没有产出任何形制结论**。

## 交付物

| 文件 | 内容 | 计数 |
|---|---|---|
| `parts.csv` | 部件清单，17 列 | 37 行 |
| `aliases.csv` | 别名账，10 列，每条带 `source_ref / source_locator / quote` | 141 行 |
| `conflicts.csv` | 术语冲突表，10 列，含 `decision_adopted / reason` | 20 行 |
| `field-spec.md` | 判据字段规范：身份／faces／measure／text 四组、40 个字段名、RV-01…RV-20、5 个派生状态、2 条示例 | — |
| `build_terminology.py` | 唯一构建脚本（数据即代码；写三表 + 渲染离线审阅页） | — |
| `validate.py` | 三表自检 + `--record` 判据记录自检（派生 gate1/2/3 与 status） | — |
| `verify_viewports.py` | 1280／390 双视口离线验收，回执写 `build/atlas-form-terminology/offline-qa.json` | — |
| `fixtures/*.json` | 两条可执行判据示例 | 2 条 |
| `verification.md` | 本轮验收记录（含反例抽测与双视口迭代） | — |

## 口径（下一轮必须沿用，否则数字对不上）

- **一行一件，不并同物异称。** 「盘盘帽 vs 土锅帽」「鱼尾帽 vs 凤凰帽」在部件表里各占一行、用 `parent_part` 或同 `group` 表达关系，绝不靠合并行来「简化」。
- **`evidence_status` 四值**：`图文皆有` 18、`仅文` 11、`仅图` 3、`待证` 5（三角围腰、散腿裤、抱裙、项圈、麂皮褂，只有库内词表占位，不留原文字段）。
- **`part_class`**：`部件` 21（真·衣物件）、`形制分档` 14（同一件的型/档，如大裆裤／散腿裤）、`材质支派` 2（羊皮褂／麂皮褂）。
- **`branches_evidence` 只回引已采集帐**，不按村籍重判，不新查网；单件引用最长 85 字符（羊皮褂一栏列到十余县），引不到就留空，不推测。
- **别名 `quote_status` 四值**：`原文逐字` 97、`要点转写` 20、`库内词表（无原文）` 20、`照片观测（非文献）` 4。写稿只能引前两类；第三类只能当「库内叫法」，第四类只能当「图上有」。
- **冲突 20 条：已裁定 16、待判 4**（鼓钉帽是否独立于鱼尾帽、散腿裤是否独立于大裆裤、分头鞋是否等同船形绣花鞋、宾川凤凰帽与洱源凤凰帽是否同型）。待判的**不许**在别处当已定论引用。

## 本轮使用的关键裁定（可直接引用）

| 冲突 | 项目采用名 | 别名 |
|---|---|---|
| C01 | 围腰 | 围裙／围腰布／系腰 |
| C03 | 领褂 | 坎肩／比甲／马甲 |
| C04 | 领褂 / 羊皮褂 / 麂皮褂 三层分立 | — |
| C05 | 头帕 | 「头巾」四类只作分类名 |
| C06 | 盘盘帽（新娘）与土锅帽（中老年）分立 | — |
| C07 | 「民间的格格装」是套名，不入部件表 | — |
| C08 | 鱼尾帽 | 鼓钉帽待判 |
| C10 | 不采用「凤冠」作正名，周城用「新娘冠」 | — |
| C11 | 绑腿（扎脚带束裤脚，不计腰带） | — |
| C12 | 腰带与飘带分立 | — |
| C13 | 长衣（对襟为门襟分档，不另立部件） | — |
| C16 | 绣花鞋；船头鞋＝船型／船形绣花鞋（库内无「船头鞋」三字，故不采作正名） | — |
| C17 | 背被（背扇／裹背为别名；「揹兒帶」是馆方类名） | — |
| C18 | 银三件（三须／五须是件数档，不是另一样东西） | — |
| C19 | 童帽多型不合并（虎头帽、太子帽、紫金冠、八卦帽、童子采莲帽、十二生肖帽各自立） | — |
| C20 | 方巾（件）与挂巾（用法）分立 | — |

## 下一步（建议，不在本轮做）

1. 拿 `field-spec.md` 的字段把 `docs/atlas-branch-dossiers/branch-components.csv` 的 108 格**逐格回填**成 `records/`，让「面数／可量／同代文」从注释变成可跑判定。
2. 全库「可量比例参照 0 条」是当前最大瓶颈：判据二不通过，任何部件都到不了 `confirmed`。补量优先级＝已有正面照且馆方有尺寸著录的件（如甸南盘盘帽 30/15/60、背扇 53×36、围腰带 94.6×15.5）。
3. 4 条待判冲突各自缺一件证据：鼓钉帽需一张侧视、散腿裤需一条裤脚口宽原文、分头鞋需鞋头形制描述、宾川凤凰帽需与洱源同角度对照图。补齐再裁，不要先裁后找。

## 遗留风险

- 97 条「原文逐字」只保证与**库内** excerpts／组件卡 `claims[].quote` 一致；库内本身有 20 条标着「原句待补」（E-L010、E-L011、E-L016 等），那些原页未回核。
- `photo_observed` 4 条（`照片观测（非文献）`）来自 `01-evidence/photos`，其拍摄年代与民族归属未逐张核实，只能当「图上有」，不能当「当地这么穿」。
- 37 件里 `only_text` 11 件没有任何可量参照，`图` 侧全空；`仅图` 3 件没有原文叫法。这两类都不能进形制判断。

## 复现

```sh
python3 docs/atlas-form-terminology/build_terminology.py      # 重建三表 + 审阅页
python3 docs/atlas-form-terminology/validate.py               # 三表自检
python3 docs/atlas-form-terminology/validate.py \
  --record docs/atlas-form-terminology/fixtures/FG-heqing-diannan-part-04-001.json \
  --record docs/atlas-form-terminology/fixtures/FG-yunlong-guanping-part-19-001.json
python3 docs/atlas-form-terminology/verify_viewports.py       # 1280/390 双视口（需本机 Chrome）
```

WORKER_DONE: yes  37  docs/atlas-form-terminology/
