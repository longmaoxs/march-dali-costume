# 支系关键问题验收

## 开跑前冻结

按用户要完成的支系研究或图鉴页选有代表性的问题。先定支系、地点与年代、年龄或身份、场合、部件或套装，再逐问题列证据要求和必答性。场合分别核日常、婚礼、丧葬，以证据指向的实际场合为准。活动、展演与摆拍限于对应场合。没有材料的场合照实留缺；不适用的范围写原因。至少一个问题必答。每个要核的视角写一个要求，具体结构所需的严格侧面用 `严格侧面`，一般侧视可用 `侧面`。

复制 [计划模板](../assets/questions.template.yaml)，用 `python3 scripts/check_questions.py freeze questions.yaml questions.frozen.yaml` 生成冻结副本。保存冻结副本、打印的 SHA-256 和开跑时间到运行记录及交接文件。新增发现可作为附录；需改变原目标时另冻新版本并保留旧版及变更原因。冻结时间是工作流记录，脚本核对结论引用的计划摘要，无法证明文件实际在何时写成。

## 逐项核验

复制 [结论模板](../assets/answers.template.yaml)。要求和结果通过 ID 对齐。每条证据附实际支持范围及原件定位，照片写可见位置和图注锚点，文献写页节，口述写时间码。复核地点、年代、年龄或身份、场合和部件的实际匹配，不能从一个观察推广到整套、全村或其他时段。要求可按现有 `dimension`、`view`、`age_group`、`occasion`、`part` 约束记录。后三者分别匹配 `age_group`、`occasion` 和 `parts`，填实际记录使用的值。文献、口述和传说可以说明背景或用法，缺失的可见视角应另列 `type: photo` 要求并保留缺口。

逐项用 `met: true/false` 陈述要求是否完整满足。有证据只支持一部分时，保留证据和支持范围，仍写 `met: false`。未满足项填 `gap` 和 `offline`。无可引用的证据填 `evidence: []`。脚本检查清单完整性、证据 ID 与字段、类型及视角匹配，按要求推导问题状态。所有要求都满足为已证；部分要求满足或有部分支持为部分已证；无合格支持为未证。任何必答为部分已证或未证，技术 FAIL。归属、内容和能支持的范围仍须对照原件审核。

```bash
python3 scripts/check_professional_gate.py --records "$records" --branch "$branch" \
  --audit "$audit_csv" --questions questions.frozen.yaml --answers answers.yaml \
  --search-log search-log.csv --expect technical \
  --continuation output/acceptance-run --out output/acceptance.md
```

## 图鉴生产的判定

| 判定 | 交付与复核 |
|---|---|
| 证据档案 | 按冻结问题列已证、待核、未证与线下补证，记录引用限制。技术 PASS 只说明必答问题在冻结范围内已有合格证据。 |
| 形制定稿与绘画准入 | 复用项目 `00-standards/12-photo-first.md`、`13-proportion-sheet.md`、`03-drawing.md`、`16-three-views.md` 和 `14-figure-check.md`。完整部件与套装依项目闸门核同人同套或经核兼容的实拍锚点、比例和出图。局部可见只产局部研究图，未知结构与缺视角留白。水彩和写实共用同一形制、比例及可见件。 |
| 公开发布 | 按项目 `00-standards/06-ethics-consent.md` 和 `checklists/publish-checklist.md` 逐图核原许可、授权范围和肖像权，逐条核口述转载授权。档案可交付和技术 PASS 都不授予公开发布许可。 |

## 批次和检索终点

验收 FAIL 进入[验收续跑](acceptance-retry.md)。技术目标已证可交目标范围的结果。用户要求整包时沿完整包缺口继续补证。

只有日志覆盖下列八条路线，且最后连续两轮均已结束、每轮新增唯一 SHA 和可用记录都为 0，才记公开检索饱和。路线使用下列名称：360、县融媒、州日报/云南网、博物馆/展讯、地方文献/方志、短视频/社交、论坛/问答、馆藏/档案。日志逐路记录查询、命中、可用数、相对已见材料新增的唯一 SHA 数。轮次从 1 顺序登记，实际完成一轮再用 `log_search.py --log search-log.csv --branch "$branch" --round N --close-round` 追加结束行。有新增时继续计轮。旧日志可用于盘点，缺轮次或 SHA 的日志无法证明饱和。

饱和后可交有边界档案。随附冻结清单与结论、已证材料和定位、待核候选或授权、未证与完整包缺口、原检索日志、可执行的线下补证对象和方法。保留各门禁的实际结果；仍缺核心或整包证据时，可在 `gap-<branch>.md` 记录本次公开检索范围及 `evidence_desert: true`。档案交付不触发 PASS，也不等同于公开发布。
