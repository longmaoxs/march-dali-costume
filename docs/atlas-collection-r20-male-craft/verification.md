# R20 验收记录

验收日：2026-12-26　验收人：本轮执行者（自验）　范围：`docs/atlas-collection-r20-male-craft/`

## 一、双视口

离线报告由 `build_report.py` 生成到 `build/atlas-collection-r20-male-craft/offline-report/index.html`（`build/` 在 .gitignore 内，不进仓），截图留档在 `verification/`。

| 文件 | 视口 | 内容 |
|---|---|---|
| `verification/qa-1280.png` | 1280×2000 | 首屏：标题、要点、6 个指标、场合分布表 |
| `verification/qa-1280-full.png` | 1280×6200 | 整页：含落点覆盖、来源族、仍为 0 的格子、24 幅图版、方法与边界（内容实际止于 y≈4600） |
| `verification/qa-390-a.png` | 390×1400 | 移动端首屏：指标卡两列、场合分布表 |
| `verification/qa-390-b.png` | 390×7700 | 移动端整页：表格不横向溢出，图版降为单列 |

生成方式（headless Chrome，不依赖 GUI）：

```sh
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
cd build/atlas-collection-r20-male-craft
"$CH" --headless=new --hide-scrollbars --force-device-scale-factor=1 \
  --window-size=1280,2000 --screenshot=../../docs/atlas-collection-r20-male-craft/verification/qa-1280.png \
  "file://$PWD/offline-report/index.html"
"$CH" --headless=new --hide-scrollbars --force-device-scale-factor=1 \
  --window-size=1280,6200 --screenshot=../../docs/atlas-collection-r20-male-craft/verification/qa-1280-full.png \
  "file://$PWD/offline-report/index.html"
"$CH" --headless=new --hide-scrollbars --force-device-scale-factor=1 \
  --window-size=390,1400 --screenshot=../../docs/atlas-collection-r20-male-craft/verification/qa-390-a.png \
  "file://$PWD/qa-frame390.html"
"$CH" --headless=new --hide-scrollbars --force-device-scale-factor=1 \
  --window-size=390,7700 --screenshot=../../docs/atlas-collection-r20-male-craft/verification/qa-390-b.png \
  "file://$PWD/qa-frame390.html"
```

`qa-frame390.html` 里的 iframe `src` 必须是 `offline-report/index.html`（相对路径）；写成 `index.html` 会白屏。

本轮额外踩到一个坑：390 预览框的原高度 5200px 小于本轮页面实际高度，截图下半段全白；把 iframe 高度改到 7600px 后重拍才正常。下轮换内容长度时必须重看这一项。

## 二、检查项

| 检查 | 结果 |
|---|---|
| 390 下表格是否横向溢出 | 否。表头与单元格强制换行，`word-break: break-word` 生效 |
| 390 下指标卡 | 两列，落点表正常折行（"乡镇／街道"竖排折行，可接受） |
| 390 下图版 | 单列，缩略图等比缩放，图注完整 |
| 1280 下内容是否被截断 | 否，最后一行内容 y≈4600 < 6200 |
| 缩略图是否全部加载 | 24/24，`thumbs/` 与 `evidence/` 同名对应 |
| 页脚文字与 CSV 数字是否一致 | 是。24 幅 / 356 候选 / 47 判旧（含轮内 7）/ 4 县 + 4 条未落县 / 5 落点 / A5 B8 C11 |

## 三、表格自检

| 检查 | 结果 |
|---|---|
| `evidence.csv` 行数与 `evidence/` 图片数 | 24 = 24 |
| `evidence.csv` 列数 | 43（与 r18／r19 一致） |
| `record_id` 唯一性 | 唯一，R20-001…R20-024 连续 |
| `strict_delta` / `publishable_delta` 全为 0 | 是（24/24） |
| `decision` / `status` | 全为 `admit` / `net_new` |
| `locality` 三段完整性 | 24/24 均为 `县|乡|村`，缺失写 `未注` |
| `dedup.csv` 覆盖的候选数 | 356 行（含 285 条主体不符、47 条判旧其中 7 条轮内重、24 条入账） |
| `dedup.csv` 入账数与 `evidence.csv` | 24 = 24 |
| `image-delta.csv` / `review.csv` 与 `evidence.csv` 逐一对应 | 是，`record_id` 一一对应 |
| `coverage.csv` 计数合计 | 24 |
| `gap-fill-report.csv` | 16 个格子，已补 9、仍为 0 的 7，`net_new_added` 合计 24 |
| 换行符 | 全部 LF（`build_tables.py` 末尾统一转换） |

## 四、抽样复核（回全尺寸图确认，不只看联表）

| 记录 | 复核要点 | 结论 |
|---|---|---|
| R20-001 | 是否真有绑腿 | 是，束脚裤外小腿缠绑腿、手持短鞭，图注"（图五）谢阁兰行进于丽江至大理中途" |
| R20-002 | 包头是布巾还是帽 | 白布缠头、前额打结，属布巾；与 R20-001 的宽檐毡帽区分 |
| R20-004 | 是当代还是史料 | 是，当代沙溪驮运者，深色包头／软帽、深色对襟上衣；图注只到"沙溪"，村籍按正文落寺登村，属推定 |
| R20-003 | 三人中哪位是谢阁兰 | 原图未标，只记"同行男性"，不做身份指派 |
| R20-019 | 前排是否男性、是否白族装 | 是，白布包头＋白对襟＋蓝领褂三层可辨，同框有白族女装，场合为集体拉网 |
| R20-021 | 是羊皮褂还是棉坎肩 | 是羊皮褂，长毛朝外、前襟敞开，与正文"男子穿羊皮褂"互证 |
| R20-022 | 骑车者是否穿羊皮衣 | 是，翻毛长褂压叠在骑行姿态，按 B 记；图注与图序不能严格对应，已在 `limits` 写明 |
| R20-011 | 是否石匠 | 否，是石窟文保人员工作服，按"石作现场人员"记 C，不作匠人认定 |
| R20-014 | 人物身份 | 页面无逐图图注，只记"陶坊男性"，不指认董志明／董月畅；县乡村该页未出，记未注 |
| R20-009 | 车间是否男性 | 是，多名男性围案作业；着现代便装（一人系围裙式工作服），无民族要素，按 C 记 |

## 五、未推送与未越界的确认

- 未向任何机构／作者发送邮件或消息，未申请授权。
- 未登录任何站点，未绕付费墙。
- 图片只落本地 `evidence/`，未做任何再发布。
- 弃收记录（不作为净新）：三联"毛皮长大衣男子"（疑藏族商旅，民族归属不能判定）、云南网弥井村"衣子比甲"妇女、双廊背鱼妇女、黑陶坊女工、剑川摄影赛火塘彝族男性、人民画报游客照。
