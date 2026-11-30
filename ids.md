# 全局 ID 规范

| 前缀 | 实体 | 谁生成 | 示例 |
|---|---|---|---|
| `E-L` / `E-P` / `E-O` / `E-S` | 文献 / 照片 / 实物 / 风格参考 | 人工登记 | `E-L001` |
| `P-` | 证据包 | 人工 | `P-2026-1201-heqing-diannan-bride` |
| `S-` | 数据来源 | 人工 | `S001` |
| `subj-` | 主体（画什么） | 人工 | `subj-heqing-diannan-bride-head` |
| `sty-` | 风格（怎么画） | 人工 | `sty-watercolor-19c` |
| `base-` | 母版 | 生成 | `base-heqing-diannan-bride-head__sty-watercolor-19c` |
| `fig-` | 发布级图 | 生成 | `fig-heqing-diannan-bride-head` |
| `comp-` | 组装记录 | 生成 | `comp-2026-12-ep01-r1` |
| `outfit-` / `head-` / `apron-` … | 套装 / 部件 | 人工 | `outfit-heqing-diannan-bride` |

规则：
1. **永不复用、永不删除。** 被取代者移入 `archive/`，标 `superseded_by`。
2. **改名只改 `names`，不改 id。**
3. slug 一律 `县-乡镇`，防止鹤庆甸南与剑川甸南同名；中文只出现在字段里，不进路径。
