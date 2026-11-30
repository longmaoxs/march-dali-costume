# 02 · 断言写法

一个字段一条断言，最少三个元素：

```yaml
- field: head.form.brim_diameter_cm
  value: 30
  src: E-L001
  quote: "帽檐径约三十厘米"      # 原文摘句，便于出处审
  conf: recorded                 # recorded | inferred | unrecorded
  era: {observed_at: 2026-11, period: [2000, 2026]}
```

规则：
1. **不得取整、不得换算单位**；原文 2.4 丈就写 2.4 丈，另附换算字段。
2. `inferred` 必须写推理依据（`note`）。
3. 两份证据冲突时，**并列保留**，写 `conflict: true` 并说明取舍。
4. 没有出处的字段一律 `unrecorded`，不得进发布图。
