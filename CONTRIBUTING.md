# 贡献指南

本库的准入标准不是「写得好」，而是「有据可依」。一个支系、一件部件、一张图，能不能进，看证据链，不看文采。

## 一、你可以贡献什么

| 类型 | 门槛 | 落到哪 |
|---|---|---|
| 一条实拍 | 原图不裁不压 + 来源 URL + 授权说明 | `01-evidence/photos/<支系>/` + `E-Pxxx.yaml` |
| 一段文献 | 原文照录（不是摘要不是转述）+ `meta.yaml` | `01-evidence/raw/<来源ID>/` |
| 一条形制论断 | 至少 1 条证据 + 置信级别（`recorded` / `inferred` / `unrecorded`） | `02-form/components/<部件>/` 的 `claims:` |
| 一张比例表 | 至少 2 个视角的测绘 + `unit` 基准 + `proxy_error` | `02-form/proportions/` |
| 一张出图 | 过 G1.5 / G1.6 / G1.7 / G1.8，且 `qc/checks/` 有记录 | `03-plate/<风格>/…` |
| 一条勘误 | 指出旧说法、给出新证据、说明影响范围 | `qc/errata.yaml` + `ERRATA.md` |

**不收的东西**：没有出处的「据说」、AI 直出未经核对的图、二手转述冒充原文、裁掉水印的来源图、把演出服当日常服的摆拍照（`staged: true` 只能作参考，不能定形制）。

## 二、新增一个支系的最小路径

1. 建 `02-form/branches/<id>.yaml`（`level` / `names` / `place` / `status: draft`）。
2. 找证据：`01-evidence/raw/` 存原文，`01-evidence/photos/<支系>/` 存原图，逐张登记 `E-Pxxx.yaml`（`angle` / `grade` / `license` / `consent_id`）。
3. 打证据包 `01-evidence/packs/P-<日期>-<支系>/`（`pack.yaml` + `claim-sheet.md`）。
4. 跑 `python system/tools/gate.py 01-evidence/packs/<包名>`，G1 / G1.5 / G1.6 全 PASS 才允许动笔。
5. 写构件：`02-form/components/<部件>/<部件>-<支系>.yaml`（部件词表见 `02-form/parts-schema.yaml`，14 个槽位，不许自造）。
6. 写变体：`02-form/outfits/<支系>/<变体>.yaml`（`occasion` / `lifecycle` / `layers`）。
7. 量比例、画骨架、出四视图，逐层过闸；每过一闸，`qc/runs/` 自动留一份记录。
8. 出卡：`04-package/specs/<风格>/<编号>-<支系>.yaml` → `build.py`。

## 三、PR 必须带什么

- 改了哪些目录、为什么（一句话）。
- 新增的证据 ID 清单，以及每条的来源与授权。
- 跑过的命令与结果：`validate.py`、`check_dirs.py`、`gate.py <包>`、`smoke.sh`。
- 若改了 `qc/rules/` 的阈值，附一条反向断言（证明闸门真能拦住）。

## 四、命名与格式

- 支系 id：全小写连字符（`heqing-dianbei`），与 `02-form/branches/` 文件名一致。
- 部件文件名：`<部件>-<支系>.yaml`；出图 `<支系>-<部件>-<变体>-<视角>.png`。
- 结构化事实一律 YAML；闸门运行记录一律 JSON；图片 JPEG/PNG，原图长边 ≤ 3000。
- 中文正文用全角标点；专名首次出现给白语/英文名。

## 五、审与放行

四种审核角色与放行规则见 [`GOVERNANCE.md`](GOVERNANCE.md)：形制审不能是绘制者本人；`verified` 需 ≥2 份独立证据。许可分层见 [`docs/licensing.md`](docs/licensing.md)。

## 六、别做的事

- 不要手改 `03-plate/**/full|thumb`、`data/*.csv`、`INDEX.md`、`STATUS.md`、`qc/runs/**`——它们由脚本生成。
- 不要为了一张图好看而改比例表；比例表是图的上游。
- 不要把 `archive/legacy/` 的旧图当成品引用；它们没过新闸。
