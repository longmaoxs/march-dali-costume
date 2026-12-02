# 01-evidence/raw/S017 · Wikimedia Commons 白族服饰批次

**用途**：2026-12-02 从 Wikimedia Commons 检索白族服饰图，留下的**元数据快照**（不是压平的文章）。

**为什么「原文」在这里是 JSON**：Commons 每条来源的「原件」是**文件页 + extmetadata**（许可、作者、像素尺寸）。要核许可、要找回作者，靠的是这份元数据，不是图片本身。所以本目录存 API 返回，不存正文。

| 文件 | 内容 |
|---|---|
| `meta.yaml` | 检索时间、入口分类、抓取方式、完整度 |
| `files.json` | 28 条候选池：分类、文件页标题、许可、作者、像素尺寸、文件页地址 |
| `text.md` | 检索式（可直接重跑）、分类清单、逐条判读（入 / 不入 / 待补）与理由 |

**规矩**：任何一张要从这里走进书稿，必须回到 `files.json` 里的 `descriptionurl` **复核当下许可**——Commons 的许可可能被上传者事后修正。人像类还要看 `Personality rights warning`。

**上一站与下一站**：上一站：无（平台直取）。下一站：`01-evidence/photos/dali-yunnan/`（入库的原图与 `E-Pxxx` 登记）→ `02-form/sources/S017.yaml`。
