# R19 验收记录

验收日：2026-12-25　验收人：本轮执行者（自验）　范围：`docs/atlas-collection-r19-male/`

## 一、双视口

离线报告由 `build_report.py` 生成到 `build/atlas-collection-r19-male/offline-report/index.html`（`build/` 在 .gitignore 内，不进仓），截图留档在 `verification/`。

| 文件 | 视口 | 内容 |
|---|---|---|
| `verification/qa-1280.png` | 1280×1900 | 首屏：标题、要点、6 个指标、场合分布表（上段） |
| `verification/qa-1280-full.png` | 1280×5400 | 整页：含场合分布、落点覆盖、来源族、仍为 0 的格子、25 幅图版、方法与边界（页面内容实际止于 y≈4173） |
| `verification/qa-390-a.png` | 390×1400 | 移动端首屏：指标卡两列、场合分布表 |
| `verification/qa-390-b.png` | 390×5200 | 移动端整页：表格不横向溢出，图版降为单列 |

生成方式（headless Chrome，不依赖 GUI）：

```sh
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CH" --headless=new --hide-scrollbars --force-device-scale-factor=1 \
  --window-size=1280,1900 --screenshot=qa-1280.png "file://$PWD/offline-report/index.html"
"$CH" --headless=new --hide-scrollbars --force-device-scale-factor=1 \
  --window-size=390,1400 --screenshot=qa-390-a.png "file://$PWD/qa-frame390.html"
```

`qa-frame390.html` 里的 iframe `src` 必须是 `offline-report/index.html`（相对路径）；写成 `index.html` 会白屏——这是 r18 记下的坑，本轮复核确认仍然成立。

## 二、检查项

| 检查 | 结果 |
|---|---|
| 390 下表格是否横向溢出 | 否。表头与单元格强制换行，`word-break: break-word` 生效 |
| 390 下指标卡 | 两列（≥420px 宽），落点表正常折行 |
| 390 下图版 | 单列，缩略图 120px 高，图注完整 |
| 1280 下内容是否被截断 | 否，最后一行内容 y≈4173 < 5400 |
| 缩略图是否全部加载 | 25/25，`thumbs/` 与 `evidence/` 同名对应 |
| 页脚文字与 CSV 数字是否一致 | 是。25 幅 / 274 候选 / 84 判旧（含轮内 27）/ 5 县 + 1 未落县 / 6 落点 / A15 B8 C2 |

## 三、表格自检

| 检查 | 结果 |
|---|---|
| `evidence.csv` 行数与 `evidence/` 图片数 | 25 = 25 |
| `evidence.csv` 列数 | 43（与 r18 一致） |
| `record_id` 唯一性 | 唯一，R19-001…R19-025 连续 |
| `strict_delta` / `publishable_delta` 全为 0 | 是（25/25） |
| `decision` / `status` | 全为 `admit` / `net_new` |
| `locality` 三段完整性 | 25/25 均为 `县|乡|村`，缺失写 `未注` |
| `dedup.csv` 覆盖的候选数 | 274 行（含 165 条主体不符、57 条旧账近重、27 条轮内重、25 条入账） |
| `dedup.csv` 入账数与 `evidence.csv` | 25 = 25 |
| `image-delta.csv` / `review.csv` 与 `evidence.csv` 逐一对应 | 是，`record_id` 一一对应 |
| `coverage.csv` 计数合计 | 25 |
| `gap-fill-report.csv` | 14 个格子，`net_new_added` 合计 25 |
| 换行符 | 全部 LF（`build_tables.py` 末尾统一转换） |

## 四、抽样复核（回全尺寸图确认，不只看联表）

| 记录 | 复核要点 | 结论 |
|---|---|---|
| R19-003 | 原文"头戴八角帽、身穿马甲的老伯……这位大爷叫杨七雨" | 帽为宽檐缀彩球彩带，非八角毡帽；按画面记"宽檐帽"，原文"八角帽"作引文保留 |
| R19-005 | 男式包头颜色 | 蓝底红缨、尾端垂落，与 R19-007 的白包头、R19-008 的蓝包头分属不同样式 |
| R19-013 | 董禄龙是否男性、是否村内 | 原文"35岁的董禄龙……教村里的小孩"，图为男性教唱，村籍由正文石龙村确认 |
| R19-020 | 群像中是否全为男性 | 是，5 名男性围砧木作业，黑底白花领褂同款 |
| R19-022 | 是否真为羊皮褂（非棉坎肩） | 是，长毛朝外、无袖、长过臀，四人同款 |
| R19-019 | 图注是否逐幅对应到寸发标 | 原页未逐幅标注，正文顺序与画面推定，已在 `limits` 记 |
| R19-025 | 具体是哪位男艺人 | 无法确定（杨正华／赵福坤／张亚辉），已在 `limits` 记 |
| R19-021 | 是否算白族男装 | 素色对襟布衣，无绣花，只作劳作旁证，给 C |

## 五、未推送与未越界的确认

- 未向任何机构／作者发送邮件或消息，未申请授权。
- 未登录任何站点，未绕付费墙。搜狐两页（F19-09、F19-17）图片为加密串，直接放弃；光明网（F19-15）与大理文旅移动页（F19-20）取不到可用原图，已在 `search-log.csv` 记明原因。
- 图片只落本地 `evidence/`，未做任何再发布。
