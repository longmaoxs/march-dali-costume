# 三支系证据、形制与绘图准入总报告

- 报告日期：2026-12-04
- 审计支系：`heqing-dianbei`、`heqing-diannan`、`dali-zhoucheng`
- 原则：最终图必须能回到照片、文献、来源、比例任务和绘图契约；没有同人同套对应角度时，不补出结构、褶数、件数、银饰数量或透视。
- 结论：三支研究审计已经完成，但三支都不能进入出版级正式出图。三支 Gate 均为业务拦截 `10 BLOCKED`，不是脚本崩溃。

## 1. 总结果

| 支系 | 照片 | 角度计数（正/侧/背/斜侧） | 年龄档 | 场合 | 近景 | 未穿戴 | 可分发 | 田野实拍 | Gate |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|
| 鹤庆·甸北 | 21 | 15 / 1 / 2 / 3 | young、middle、elder | 3 类 | 5/10 | 7/4 | 0/8 | 0 | `10 BLOCKED` |
| 鹤庆·甸南 | 4 | 2 / 2 / 0 / 0 | young、middle | 2 类 | 1/10 | 0/4 | 0/8 | 0 | `10 BLOCKED` |
| 大理·周城 | 10 | 6 / 0 / 1 / 3 | young、middle、elder | 3 类 | 4/10 | 3/4 | 0/8 | 0 | `10 BLOCKED` |

三个支系均没有“同一受试者、同一套服饰、同一拍摄场次”的正面、严格侧面、背面和斜侧组照。现有照片只能逐张核对可见局部；不能由一张照片补另一张照片缺失的结构。

## 2. Agent 与工作流结果

| 工作流 | 负责范围 | 结果 |
|---|---|---|
| 甸北证据/形制审计 | 照片、部件、角度、年龄、场合、比例任务 | 完成，21 张照片与 14 槽矩阵落盘 |
| 甸南证据/形制审计 | 新娘头饰、套装层序、缺件、四视图绑定 | 完成，取消固定十层和 6 个不存在的 component 引用 |
| 周城证据/形制审计 | 少女、新娘、婚后、老年与扎染图案 | 完成，确认无严格侧面、无同人同装组照 |
| 来源链修复 | 来源卡、证据主来源、反向引用、综合来源等级 | 完成，新增 3 张来源卡，来源总数 17 -> 33 |
| 比例/绘图契约 | 比例任务、出图准入、禁止外推项 | 完成，三支全部保持 `blocked` / `drawable: false` |
| 独立校验 | 结构校验、冒烟测试、三支 Gate | 完成；冒烟与结构校验通过，三支 Gate 均按业务规则退出 10 |

这里的“完成”指研究审计、证据登记、比例任务和准入契约完成，不等于出版图已经生成。出图仍被真实证据条件阻断。

## 3. 三支共同阻断

1. **没有同人同套四视图。** 正、侧、背、斜侧分别来自不同人物、不同场合或不同局部时，不能拼成一套。
2. **可分发授权为 0。** 现有 35 张三支照片全部为 `internal-only`，不能进入书稿、展览或对外发布。
3. **田野实拍为 0。** 没有可核拍摄日期、地点、受试者年龄档、在场见证、肖像同意和服饰归属的田野组照。
4. **近景与未穿戴结构不足。** 头饰、领口、门襟、围腰系结、裤脚、绑腿、鞋底和银饰背面普遍缺失。
5. **比例表没有正式测量值。** 没有同一画面内两耳外缘 H 与目标主件同框，不能把文献厘米值直接变成画稿参数。
6. **部位级四视图未闭合。** 相邻角度、群体照、器物侧视、裁切近景和其他支系都不能补缺失视角。

## 4. 鹤庆·甸北

### 已核结果

- pack 登记 21 张照片、25 个唯一证据 ID、9 个来源卡；照片角度归一为正面 15、侧面 1、背面 2、斜侧 3。
- 唯一侧面 `E-P010` 是卸下平放的器物侧视，不是佩戴侧面，不能算头饰佩戴四视图。
- 年龄覆盖 young、middle、elder；场合覆盖日装、婚礼、劳作，但 7 张没有年龄或场合字段，不能补成独立变体证据。
- 可核内容主要集中在蓝扇包头正面/背面/斜侧、白头巾正面体量、黑长帕正面体量、正面衬衫/领褂叠压、正面围裙与局部饰件。
- `outer-robe` 没有直接照片，只有文献/YAML 转述；`carried` 没有直接证据。两者不能出图。
- 15 个比例任务只登记取点条件，所有未知测量值保持 `unknown`；正式 `drawing_params` 仍为 blocked。

### Gate 实测

```text
[G1] BLOCKED  verdict.drawable = false
[G1.5] PASS
[G1.6] PASS
[G1.5b] BLOCKED
  实拍 21/30
  局部/微距 5/10
  可分发 0/8
EXIT 10
```

`G1.5` 通过只表示当前 pack 的实拍闸满足其规则，不等于 14 个主件都已有四视图。甸北仍不能输出整套人像和任何主件完整四视图。

### 产物

- 形制矩阵：`docs/research/2026-12-03-heqing-dianbei-form-matrix.md`
- 比例任务：`02-form/proportions/heqing-dianbei/proportion-tasks.yaml`
- 绘图契约：`02-form/drawing/contracts/heqing-dianbei.yaml`
- 证据包：`01-evidence/packs/P-2026-1201-heqing-dianbei/pack.yaml`

## 5. 鹤庆·甸南

### 已核结果

- pack 登记 4 张照片、10 个唯一证据 ID、6 个来源卡；照片角度归一为正面 2、侧面 2、背面 0、斜侧 0。
- `E-P001` 至 `E-P003` 只覆盖年轻新娘头部正/侧局部，且不能证明同一人物、同一套服饰、同一场次；`E-P059` 是四位中年龄妇女的低清正面群体全身，不能拆单人。
- 头部正面和侧面可核帽体、帽檐、帽口两层关系与佩戴大类；背面、斜侧、后部固定和帽花背面均 unresolved。
- 文献能提供方领衬衣、四件衬衫、两件比甲、长衣、围腰、裤、绞腿、鞋和方巾的名称或尺寸线索，但没有足够照片证明实际件数、层序和裁片。
- 已删除固定十层、固定层序和 6 个不存在的 component 引用；`lifecycle` 为 `married`，`layer_count` 与 `layer_order` 均为 `unresolved`。
- 15 个比例任务全部 `blocked`，`measurement_values: []`，`drawing_params: {}`。

### Gate 实测

```text
[G1] BLOCKED  verdict.drawable = false
[G1.5] BLOCKED  缺角度 背面
[G1.6] BLOCKED  pack 未挂 proportions
[G1.5b] BLOCKED
  实拍 4/30
  局部/微距 1/10
  未穿戴 0/4
  缺角度 背面/斜侧
  场合仅 2 类
  部件实拍覆盖 2/7，要求 ≥4/7
  可分发 0/8
EXIT 10
```

### 产物

- 形制矩阵：`docs/research/2026-12-03-heqing-diannan-form-matrix.md`
- 比例任务：`02-form/outfits/heqing-diannan/proportion-tasks.yaml`
- 绘图契约：`02-form/outfits/heqing-diannan/drawing-contract.yaml`
- 套装审计：`02-form/outfits/heqing-diannan/women-wedding.yaml`

## 6. 大理·周城

### 已核结果

- pack 登记 10 张照片、15 个唯一证据 ID、8 个来源卡；照片角度归一为正面 6、严格侧面 0、背面 1、斜侧 3。
- 唯一背面 `E-P047` 是少女包头/发式近景，不是全身背面；`E-P073` 归一为斜侧，不是严格背面。
- 新娘正面冠体与垂珠、少女包头背面白绒球/缨须、老年斜侧包头轮廓可局部核对；新娘侧面厚度、后冠、已婚扎染帕、老年单人全身仍缺失。
- 领口、内层、领褂、围腰、腰带、裤脚、绑腿、鞋和银饰背面主要 unresolved；`E-P060` 的新郎三滴水不得移作新娘部件。
- 扎染平铺图可作靛蓝和母题库，但不能指定给某件头帕或围腰，也不能反推幅宽或穿戴结构。
- 7 个比例任务全部 `blocked`；没有正式 `measurement_values` 或 `drawing_params`。

### Gate 实测

```text
[G1] BLOCKED  verdict.drawable = false
[G1.5] BLOCKED  缺角度 侧面；无近景照
[G1.6] BLOCKED  pack 未挂 proportions
[G1.5b] BLOCKED
  实拍 10/30
  局部/微距 4/10
  未穿戴 3/4
  缺角度 侧面
  可分发 0/8
EXIT 10
```

### 产物

- 证据矩阵：`docs/research/2026-12-03-dali-zhoucheng-evidence-matrix.md`
- 形制矩阵：`docs/research/2026-12-03-dali-zhoucheng-form-matrix.md`
- 比例任务：`02-form/proportions/dali-zhoucheng/proportion-tasks.yaml`
- 绘图契约：`02-form/drawing/contracts/dali-zhoucheng.yaml`
- 证据包：`01-evidence/packs/P-2026-1201-dali-zhoucheng/pack.yaml`

## 7. 来源链修复结果

本轮不是只改照片计数，还修掉了会污染来源独立性的历史写法：

- 新增 `S026`、`S034`、`S035`，来源卡总数从 17 增至 33。
- `S018` 改为快照批次卡：`archive-batch`、`composite: true`、C 级、`url: unresolved`、`evidence: []`，不再冒充单篇政府来源。
- `S032` 改为综合来源，仅承载 `E-L025`，不再承载服饰照片来源。
- 证据重归档：`E-L014 -> S034`、`E-L015 -> S035`、`E-L016 -> S028`、`E-L017 -> S003`、`E-L024/E-L027 -> S013`、`E-P067 -> S029`、`E-P072 -> S026`、`E-P073/E-P080 -> S023`。
- 甸南套装中的照片 ID 冒充来源已删除；套装 `sources` 只能引用真实来源卡。
- 校验器现在拦截：缺失来源、来源未回挂、综合/无 URL 来源标 A、文献缺 locator 或 excerpt、套装引用假来源。

## 8. 还不能交付什么

- 不能交付三支完整人像图或四视图。
- 不能交付任何没有对应角度实拍的背面、侧面、顶部或内部结构。
- 不能把文献厘米值、褶数、四件衬衫、两件比甲、银饰数量直接写进画稿。
- 不能把群体照拆成单人四视图，不能把器物侧视当佩戴侧面，不能把斜侧当严格背面。
- 不能把 `internal-only` 网络转载图标成可出版授权。

## 9. 进入出图阶段的最低补证条件

每支、每个目标年龄档至少需要：

1. 同一受试者、同一套服饰、同一拍摄日期的正面、严格侧面、背面和斜侧全身照。
2. 头饰正/侧/背/顶部、领口、门襟、袖口、围腰正背与系结、裤脚、绑腿、鞋和银饰的独立近景。
3. 头帕/围腰等布件的穿戴态与展开态同框比例尺。
4. 同一照片内两耳外缘 H 与目标主件同框，至少两个独立角度形成区间。
5. 摄影者、地点、日期、年龄档、场合、见证人、肖像同意、出版许可以及署名方式齐全。
6. 每件主件至少达到 G1.5、G1.6 和四视图逐件绑定要求，不能只凭 pack 总体通过。

## 10. 验收与 QC

最终验收命令：

```bash
PY=/Users/louis/project/march-dali-costume/.venv-atlas/bin/python \
  bash system/tests/smoke.sh
.venv-atlas/bin/python system/tools/validate.py
.venv-atlas/bin/python system/tools/check_dirs.py
git diff --check
```

三支 Gate 最新记录应读取：

- `qc/runs/packs/P-2026-1201-heqing-dianbei/20261204-000421.json`
- `qc/runs/packs/heqing-diannan-bride/20261204-000421.json`
- `qc/runs/packs/P-2026-1201-dali-zhoucheng/20261204-000421.json`

Gate 的 `10` 是业务拦截，表示输入有效但证据不足；只有输入/运行错误才应返回 `2`。
