# 04 · 审核与闸门

| 闸 | 环节 | 产出 | 失败 |
|---|---|---|---|
| G0 | 立项 | subject + 目标 | 不建包 |
| G1 | 证据装箱 | `pack.yaml`（≥2 份独立） | 回去找资料，禁止动笔 |
| G1.8 四视图闸：head_views 正面/侧面/背面/斜侧四张齐全且登记在 checks.views | `system/renderers/cards/build.py` | BLOCKED |
| G1.7 成图闸：人像自检记录存在且 verdict.pass、与当前主图一致 | `system/renderers/cards/build.py` | BLOCKED |
| G1.6 比例闸：proportion sheet 存在、unit 定义、≥6 条比值、≥2 角度、drawing_params 可核 | `system/tools/gate.py` | BLOCKED |
| G1.5 | 实拍闸 | 先按 `single_set / composite_verified / partial_visible` 分层：分别检查同人同套、跨人物兼容性、真实锚点、近景/等级与授权 | 当前层合同不满足即不得开画；partial 只能做局部研究图，完整卡仍受 G1.8 约束 |
| G2 | 形制核读 | `claim-sheet.md` | 不许动笔 |
| G3 | 母版生成 | master + alpha + 安全区 | 退回重生成 |
| G4 | 形制复核 | base → `approved` | 不进组装 |
| G5 | 组装 | `composition` 记录 | 只改 layout |
| G6 | 发布 | 规格 + 标注 + 许可 | 不许发 |

双人复核：形制审与出处审不得为同一人；绘制者不得自审形制。
