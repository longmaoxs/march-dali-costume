# 许可矩阵

本项目不是「一个 LICENSE 打天下」：文字、数据、图像、字体、代码各有各的规矩。出书、开源、被引用时，按下表逐层看。

## 一、分层许可

| 层 | 覆盖范围 | 许可 | 能不能商用 | 署名要求 |
|---|---|---|---|---|
| 代码 / 脚本 | `system/**`、`*.py`、`*.sh` | MIT（[LICENSE](LICENSE)） | 可 | 保留版权声明 |
| 数据 / 形制 | `02-form/**`、`data/**`、`INDEX.md`、`STATUS.md` | CC BY 4.0（[LICENSE-DATA.md](LICENSE-DATA.md)） | 可 | 「march · 大理白族服饰图鉴」＋版本号 |
| 出图 / 卡面 | `03-plate/**`、`04-package/card/**`、`docs/figures/**` | CC BY-NC-SA 4.0（[LICENSE-ASSETS.md](LICENSE-ASSETS.md)） | **不可** | 同上＋「非实物照片」标注 |
| 实拍原图 | `01-evidence/photos/**` | 依来源，逐张登记在 `E-Pxxx.yaml` 的 `license` | 多数 `reference-only`，不可 | 引用须回原站 |
| 字体 | `LICENSE-FONTS.md` 所列 | 各自许可 | 依字体 | 依字体 |
| 品牌资产 | 印章、签名、`docs/figures/brand/**` | 保留所有权利 | 不可 | — |

## 二、三条硬规矩

1. **图不是照片。** 所有 AI 辅助复原图必须标「AI 辅助复原 · 非实物照片」，位置在卡脚或图注，不许只写在 README 深处。这是许可要求，也是诚实要求。
2. **实拍不转授。** `reference-only` 的原图只证明「我们核过」，不授予再利用权；第三方要用，必须自己去原站拿。原图不进发行包。
3. **人像要同意。** 带可识别面孔的实拍必须有 `consent_id`；没有的只能内部核对，不得进 README、卡面、书稿。

## 三、出书时的额外注意

- 出版社通常要求**图像版权链完整**：每一张进书的图要能追到「谁拍的 / 谁画的 / 授权到哪一步」。本库的追溯路径是 `卡面 spec → qc/checks → 构件 claims → 证据 ID → 来源 / 授权`。
- CC BY-NC-SA 的图像**不能直接给商业出版物**用；出书需：(a) 换成自有绘制且版权归项目的图，或 (b) 逐张取得权利人书面授权。这一条要在选题阶段就定，不要等到排版。
- 文字与数据部分（CC BY 4.0）可用于书的附录、索引、表格，署名即可。

## 四、引用格式

见 [`CITATION.cff`](CITATION.cff)。文字引用建议：

> march 项目.《大理白族服饰图鉴》(march-dali-costume)，版本 vX.Y.Z，2026。https://github.com/longmaoxs/march-dali-costume

图引用须加图 ID（如 `03-plate/watercolor/parts/head/full/heqing-dianbei-head-girl-front.png`）与「AI 辅助复原」标注。
