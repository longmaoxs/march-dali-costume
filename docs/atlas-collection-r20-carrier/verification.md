# verification.md｜R20 背被与背扇专路

验收日期：2026-12-26　｜　执行环境：macOS 本地 worktree `jinhua-lane-gov`

## 一、双视口验收

| 视口 | 文件 | scrollWidth | 判定 |
|---|---|---|---|
| 1280×900 | `report/acceptance_v1280.png` | 1280 | ok（无横向溢出，全页 20,972px 长） |
| 390×844 | `report/acceptance_v390.png` | 390 | ok（修正后无横向溢出） |

修正记录：首轮 390 视口出现 `scrollWidth 424 / overflow`，定位为“四·形制谱系”七列表的最小内容宽度撑破页面。处理：移动端断点内对 `th,td` 加 `word-break:break-word; overflow-wrap:anywhere`、`table-layout:auto`；**未隐藏任何列、未裁切任何文字**。复测两视口均为 `ok`。

截图命令：`python3 shots.py`（Playwright + Chrome，device_scale_factor=2）。

## 二、计数一致性

| 项 | CSV 实际 | 报告／README 声称 | 一致 |
|---|---|---|---|
| 部件 | 25（CSP-01—25） | 25 | ✅ |
| 系法 | 20（TY-01—20） | 20 | ✅ |
| 支系 | 8（7 州内＋沙朗对照） | 7＋1 | ✅ |
| 馆藏 | 9（白族 5＋跨族 4） | 5 白族 | ✅ |
| 影像 | 6（净新 2） | 2 | ✅ |
| 不可用 | 11 | 11 | ✅ |
| 来源 | 26 | 26 | ✅ |
| 原文 | 25 | 25 | ✅ |
| 复核 | 3 | 3 | ✅ |

列数校验：9 张表全部 `len(row) == len(header)`，无错列。

## 三、门槛与去重核验

- 400px 门槛：`photos.csv` 全部最短边 ≥400（478／468）；`unusable.csv` 中 4 条因最短边 365／390／216／238 剔除，未放宽。
- 去重：`r20car-05`、`r20car-06` 与 r19 基线 `F06-01`、`F05-07` 的 dHash 汉明距离均为 **0**（完全重复），已计 0 净新；`r20car-01`、`r20car-02` 与基线最近距离 25／10，超阈值，计净新。
- 族属：净新 2 帧的图注均明确 “Bai woman / Dali, Yunnan”；四条排除项分别因“族属未注”“器物为竹背篓”“隔柜反光”“器物非主体”。

## 四、可复算

```sh
python3 build_r20car.py   # 9 张 csv
python3 build_report.py   # report/index.html + thumbs
python3 shots.py          # 两张验收图 + scrollWidth 打印
```

三脚本连跑无报错；表内容与报告页均由 CSV 渲染，改 CSV 后重跑即同步。

## 五、未能核验的项（如实记录）

1. **Minden 两帧的拍摄年份与村寨**：图注只到 “Erhai lake, Dali, Yunnan”，另一帧记 2001；拍摄地具体村未注，故 `by-branch` 未按村归入。
2. **interactchina 一段的原始出处**：该英文页未给中文原始来源，无法上溯，故系法“胸前交叉＋绕腰打结”只到 C。
3. **中国妇女儿童博物馆 66×64 的征集地**：馆方页面未标，`catalog-entries` 的 prov 列记“未注”，未按“大理”填。
4. **云南省博物馆 64×43 的馆藏号**：未公开，记“未注”。
5. **沙朗把被与云博背被的实物尺寸**：两帧原图均无尺幅标示，未据图像比例推算。

## 六、纪律核对

- strict＝0，publishable＝0：全表未出现这两个字段的任何非零值，只用 `evidence_grade`。
- 只计净新：2 帧；重复 2、低清 1、题材无效 1、门槛不足 1 均未计入。
- 未推送、未联系机构、未登录、未绕墙：全部素材来自公开页面与公开图库预览，无登录态、无付费墙突破。
- 每表落盘即提交：7 次提交，逐表入库（见 `git log --oneline`）。
