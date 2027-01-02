# handover · R25 省博展签全文回填（证据侧）

## 一句话交接

展签全文到手（9 套／37 条），**4 个零格第一次有句**：海东下装（直筒长裤，TR-1）、海东上衣（右祍前短后长长衣，JA-1）建议升半可定；海东围腰、腊坪鞋履只登记不抬。另查实鞋履册 `FE85` 的「展签止于飘带（无鞋）」是截断误记。本轮未动任何计数。

## 下一步落格要动的东西（若批准）

1. **鞋履册 `atlas-part-footwear-v1`**：改 `FE85`——`quote_verbatim` 补足到「腰再系绣花撑腰。脚穿圆口绣花鞋。」，`note` 改为「展签未止于飘带，鞋句在段末；圆口未及鞋头翘法与底结构」，`evidence_kind` 由 `负面` 改为 `文字`（仍 C/B 原级、仍 `strict=publishable=0`）；如需再立一条腊坪鞋履正句，按该册编号规则新起一行。
2. **下装册 `atlas-part-trousers-v1`**：海东新增一条（`dali-haidong`，「下身穿直筒长裤」，E-L015，B），并据 TR-1 重判 `dali-haidong-trousers`。
3. **上衣册 `atlas-part-jacket-v1`（在 `jinhua-lane-overseas` 工作树）**：海东新增一条（右祍前短后长长衣＋黑布条滚边＋右祍领褂，E-L015，B），据 JA-1 重判。
4. **围腰册 `atlas-part-apron-v1`**：海东新增「双面绣花把手的黑色素面围腰」，只登记、不改状态（AP-1 不足）。
5. **总表 `atlas-form-master-v1`**：四态按改判结果重算，`master-parts.csv` 的「证据条数」跟进；`master-gaps.csv` 海东三行的缺口描述要改（围腰／上衣／下装不再「0 句」）。
6. **连带文档**：五册 README／verification／handover 加「R25 补记」，四态与九支／扩支／头帕列计数同步；若半可定 +2，则 25／32／17／46（**这是预期值，真跑之后以实算为准**）。

## 断言清单（落格后必须全绿）

```sh
python3 build_tables.py --check       # 五册各自
python3 build_master.py --check       # assertions 24 条
python3 audit_quotes.py              # 头帕册 59/59 不得因 R25 变动
python3 render_report.py && python3 shoot.py   # 两册报告 + 双视口 overflow 0
```

## 仍待拍板

1. 海东两格是否按建议升半可定（我建议升）。
2. 海东围腰、腊坪鞋履是否维持零（我建议维持，只登记句子）。
3. 甸南头帕（现零）是否接受「展签只有帽、无帕」这一结论长期留零。
