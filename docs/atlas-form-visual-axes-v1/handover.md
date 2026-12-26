# 交接（handover）

## 一句话

20 条视觉轴、49 张图、980 个判读格全部落盘并提交。图×轴可判率 **25.3%**（对照测量路 7.3%）；严格按"≥3 图 / ≥2 源 / 无相反档"门槛，**只有 6 条轴（8 个支系×轴组合）能定档**，落在喜洲 4、甸南 3、周城 1、甸北 0。

## 本轮做了什么

1. **立轴**：`visual-axis-definition.csv`，五册部件专档（围腰 5 / 上衣 5 / 头帕 4 / 下装 3 / 鞋履 3）共 20 轴，每轴给取值枚举、判读最小可见范围、不可判情形（`OCC/CROP/DIST/BACK/HALF/ID/BLUR`）、上游变体对齐。
2. **定样**：`sample-rule.md` + `sampled-images.csv`，池子 1334 张（`counted_bai=1` + 本地有原图 + 短边 ≥400px），两级分层（支系 × 视图类），层内按 `(sha256, record_id)` 排序连续取，第二波缺口驱动加抽 8 张，剔 1 张非服饰帧。
3. **打标**：`visual-axis-labels.csv` 980 行，逐图逐轴，只标"看得见什么"。
4. **汇总**：`axis-tally.csv` 260 行（12 支系 + 全样本，每 20 轴）。
5. **判定**：`what-photo-can-decide.md`，逐轴回答"能不能定 / 定到哪档 / 差几张"，门槛写死；围腰三态只报图侧倾向。
6. **报告**：`report/report.html` + 1280/390 双视口截图，含 20 张每轴示例裁图。

## 交付目录

`docs/atlas-form-visual-axes-v1/`

## 下一手要注意的四件事

1. **别把"倾向"当结论引用**。围腰 5 张可判外廓全读作"整幅近矩形"，但甸南自身 0 张可判外廓——`what-photo-can-decide.md` §五 已写死"三态仍不定案"。转述成"已证明甸北是整幅"就是误读。
2. **别用"可判率 25.3%"去减 7.3%**。分母单位不同（图×轴格 vs 记录数），只能作结论强度的对照。
3. **头帕（VA-11/VA-12）不要再加抽去"证实"某档**。缺的是分层变量（场合/年龄/年代），不是图数量；同支系多档并存是真实状态。
4. **甸北加抽无解**。record 层只有 2 条白族可用记录，要动甸北必须先解决顶层取材范围（其厚素材在 `atlas-r20-heqing-benzhu/01-evidence/photos/heqing-dianbei` 的 pNN-*.jpg + E-P*.yaml 那条谱系，本轮按纪律未越层）。

## 复核入口

- 结论争议 → 查 `src/labels-src.py` 的 `JUDG`（唯一权威源）；
- 抽样争议 → 查 `sample-rule.md` §三 排序键与 §四 跳过规则，可完整复现；
- 数字争议 → 查 `verification.md` §二（248 + 263 + 469 = 980，tally 聚合自 labels）。

## 纪律状态

不改上游任何表（`docs/atlas-form-register-v1/` 的 5 处改动为前序遗留，本轮未触碰未提交）；strict 0、publishable 0、只用 `evidence_grade`；净新 0（只打形，不计幅）。

WORKER_DONE: yes  0  docs/atlas-form-visual-axes-v1/
