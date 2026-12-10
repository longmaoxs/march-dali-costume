# 支系清单与覆盖审计

## 以全树为准

支系不是随手起的名字，以项目的支系树为准：`02-form/branches/*.yaml`，三层结构 L1 州域 → L2 县域 → L3 支系。
每条 L3 有 `id / parent / names.zh / status / aliases`。

- 记录里的 `branch` / `branches` 优先写 **L3 id**。
- 只能定位到县的，写县 id（如 `jianchuan`）——审计时算「县级覆盖」，不算讲到这一支。
- 地方叫法写进 `aliases`，查询与统计都能命中（例：`jiuhe` → `lijiang-jiuhe`）。

## 覆盖三档

| 档 | 含义 | 能否说「这一支讲清楚了」 |
|---|---|---|
| 专属 | 有 L3 id 的记录 | 能，但仍要看主题与评级 |
| 县级覆盖 | 只有县 id 的记录 | 不能，只算县域背景 |
| 空白 | 两类都为 0 | 不能，写「待考」 |

## 审计

```bash
python scripts/coverage_gaps.py --tree <项目>/02-form/branches \
    --records <证据库>/01-evidence --out coverage.md
```

输出每支的专属数、县级覆盖数、主题分布与空白清单。**空白清单就是下一轮检索的工单。**

## 维护

1. 新支系先在树里立 yaml（id、parent、names、aliases、status），再收证据。
2. 同一支系换了叫法，加 alias，不改 id。
3. 支系合并或废弃，用 `superseded_by`，不删旧 id。
