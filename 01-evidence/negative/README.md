# 01-evidence/negative · 反证登记

**用途**：登记那些**结论是"不是"**的证据——某支不属于某系、某张图不是某支、某种形制已消失。正证进 `literature/`、`photos/`；反证放这里，否则会散落在 pack 的 `limits` 里，下次被推翻或忘掉。

**谁写 / 规矩**：一条一文件，`N-###.yaml`；必填 `id / claim / against / basis / confidence / observed_at`。
`confidence` 三档：`settled`（已定，可写进正文）、`open`（存疑，只能写"待考"）、`reversed`（已被推翻，保留痕迹）。

**上一站与下一站**：上一站 核图与对读；下一站 写进 `docs/branches-report.md` 的缺口清单，并作为 `matrix.py` 第十二轴。
