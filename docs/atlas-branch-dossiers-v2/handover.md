# handover · atlas-branch-dossiers-v2

2026-12-26 · 九支系形制档案 v2。上一手：`docs/atlas-branch-dossiers/`（R17，v1）。

## 做完了什么

1. **逐表验收 v1 的全部 evidence_refs**：315 条实例，判真 286／假 7／缺链 22；假与缺链逐条写清差在哪（`evidence-audit.csv`）。v1 原文一字未改、一条未删。
2. **并入术语体系**：v1 的 11 个部件格全部经 `aliases.csv` 落到 37 个 `part_id` 上；袖、下摆开衩两格术语表无正名，改记属性，不造名；背面结构／支系归属标为结构行，不进部件计数。术语声明有、档案无的部件立 gap 34 条。
3. **并入 v4 落位规则**：26 条村级声明逐条查原文，保留村级 11 条、降为镇／县级 13 条（含把活动场地当成村籍的 9 条）。
4. **重算成熟度**：ready 0／partial 6／not-ready 3。
5. **矛盾清单 20 条**，含 v1↔术语、v1↔v4 落位、v1 内部、术语有·档案无四类。

## 下一手要接的

- **可量比例参照**：库内已有 4 组物件尺寸（周城腰带 94.6×15.5、甸南帽 30／15／60 与围腰 72×96、鹤庆中老年黑帕六七尺×六七寸），但都不带同件多面图。要进 ready，必须补「同件同人的另一面 + 同一件上的两个维度」，不是再补一条文献数值。
- **云龙头饰**：v1 的图像依据（round11 云龙池）已判假，该支头饰现只剩 TX16-29 一条文本；要么补云龙本地的女性包头正／侧／背，要么把「菱形大包头」降为「文本待图」。
- **周城**：G10／G11 已降为镇级（婚礼／展演），若要保留周城村级形制，需另找有村籍原文的日常头饰与上衣图。
- **术语表待裁两处**（会卡住下一轮归类）：①大围腰落 part-18 还是 part-19；②袖、下摆开衩需不需要在 37 名之外补槽位。
- **兰坪族属／支系**（拉玛、那马）仍未核定，`X-LP-01` 在 v1 就未解决，v2 未动。

## 不能做的事（口径）

- 不联网、不新增一图一源；不推送、不联系机构。
- 不绘图：形制未定，按项目顺序不开画。
- strict 与 publishable 一律 0，只用 evidence_grade。

## 复现

```sh
python3 docs/atlas-branch-dossiers-v2/build_v2.py --check
python3 docs/atlas-branch-dossiers-v2/build_v2.py
python3 docs/atlas-branch-dossiers-v2/inject_verify.py \
  | cat - docs/atlas-branch-dossiers-v2/verify_offline.js | ego-browser nodejs
```

WORKER_DONE: yes  9  /Users/louis/orca/workspaces/march-dali-costume/atlas-form-pilot/docs/atlas-branch-dossiers-v2
