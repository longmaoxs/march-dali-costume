# 验收记录（R20 当代逐部件文本）

验收日期：2026-12-26。所有命令在 `/Users/louis/orca/workspaces/march-dali-costume/atlas-form-pilot` 下执行，Python 一律用 `/usr/bin/python3`。

## 1. CSV 完整性与条数

| 文件 | 期望 | 实测 | 结论 |
| --- | --- | --- | --- |
| contemporary-parts.csv | 21 合格 | 21（表头＋21 行＝22 行） | 通过 |
| rejects.csv | 24 被拒 | 24（25 行） | 通过 |
| sources.csv | 13 来源 | 13（14 行） | 通过 |
| by-branch.csv | 4 支系 | 4（5 行） | 通过 |

支系分布（`branch_id`）：周城 4 / 喜洲 0 / 鹤庆 5 / 甸南 12 = 21。
部件分布：part-01 头帕 5、part-02 扇面包头 2、part-04 盘盘帽 2、part-08 新娘冠 2、part-11 长衣 1、part-12 领褂 2、part-15 袖套 1、part-18 围腰 1、part-22 飘带 1、part-24 方巾 1、part-25 大裆裤 1、part-30 船头鞋 1、part-33 银三件 1。

## 2. 判据纪律（脚本断言，不是人眼）

`build_r20.py --check` 硬断言，全部通过：

```
OK 合格 21 条 / 被拒 24 条；四要素断言全过。
```

断言项：
- 合格行必须 `has_part & has_material & has_color & has_wear` 全为真；21/21 通过。
- 被拒行标为「部件不全」的，必须至少缺一条；无一例四要素已齐却仍被标缺项。
- 拒收类型只能取 `泛述无部件 / 部件不全 / 非当代 / 同源不独立` 五个枚举值。
- `strict` 与 `publishable` 全表恒为 `0`，21/21、13/13 来源皆 0，**无一条被标可发布或可开画**。
- rid 无重复；每条 `src_id` 都能在 sources.csv 里落到行。

字段空值：`contemporary-parts.csv` 空单元格 **0**（首次生成有 4 个 note 空值，已补齐，非漏填）。原文 `quote` 长度 30–139 字，最短一条是省博展签短句，最长一条是州级女装整段。

拒收类型分布：部件不全 18、泛述无部件 3、非当代 2、同源不独立 1。
缺项分布：材质 11、材质＋颜色＋穿法 3、颜色 2、材质＋颜色 2、颜色＋穿法 2、材质＋穿法 2。

## 3. 报告自包含（断网可用）

```
build/atlas-texts-r20/report.html   26,005 bytes
sha256 3e8cb327ccd1476c3a8afda525254ee6113b8fc6bbd633c4c0980cb0195beace
```

离线渲染断言（`verify_offline.js`，网络真断，非推断）：

| 项 | 1280 | 390 |
| --- | --- | --- |
| `navigator.onLine` | false | false |
| images | 0 | 0 |
| 外链 href | 0 | 0 |
| 外部资源请求 | 0 | 0 |

报告刻意不含任何图片：本轮是文本轮，配图属另一条线；无图即无外链风险。

## 4. 1280 / 390 双视口验收

| 视口 | 截图 | 尺寸 | `docWidth` | 溢出节点 | 结论 |
| --- | --- | --- | --- | --- | --- |
| 1280 | `build/atlas-texts-r20/shot-1280.png` | 1280×4385 | 1280 | 0 | 通过：标题、6 张统计卡、支系汇总表 4 行、合格表 21 行、被拒表 24 行完整可读 |
| 390 | `build/atlas-texts-r20/shot-390.png` | 390×6000 | 390 | 0 | 通过：标题与导语正常折行；表格在 `.tablewrap` 内横向滚动，不撑破文档 |

DOM 计数与 CSV 逐项对齐：合格行 21、被拒行 24、统计卡 6、合格表里出现的支系 3 个。
**「3 个支系」是刻意的**：喜洲本轮 0 条，合格表里就不应出现喜洲。若日后喜洲补上条目，该断言会失败并强制同步修改，防止数字漂移。

截图说明：macOS 版 Chrome headless 会把窗口宽度钳到约 500px，用 `--window-size=390` 拍出来是**裁切**而不是重排（第一版截图即如此，文字被切在右边）。故 390 档改用 `shoot.js` 走 CDP `Emulation.setDeviceMetricsOverride` + `Page.captureScreenshot`，才是真实 390 重排。

## 5. 复现

```bash
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-form-pilot
/usr/bin/python3 docs/atlas-texts-r20-contemporary-parts/build_r20.py --check   # 断言
/usr/bin/python3 docs/atlas-texts-r20-contemporary-parts/build_r20.py           # 出表 + 报告

/usr/bin/python3 docs/atlas-texts-r20-contemporary-parts/inject_verify.py \
  | cat - docs/atlas-texts-r20-contemporary-parts/verify_offline.js | ego-browser nodejs
```

结果：`"passed": true`，`"failedReasons": []`。QA 明细同时写入 `build/atlas-texts-r20/offline-qa.json` 与本目录 `offline-qa.json`。

## 6. 未验项（如实记）

- **未做原文逐字的人工二次校对**。21 条 quote 全部照抄抓取到的页面正文或搜索摘要，`……` 标删节；但未对每一条回原页逐字比对（时间成本），若有引文级引用需求，须回原页核对。已用 `src_url` 全部留痕，可复核。
- **S07 鹤庆县政府页的 URL 为站内内容页路径**，抓取时由搜索引擎索引提供，未逐级回溯栏目页确认仍在架；若失效，同文另见 S08（传承人口述）与州政府页，形制描述可互证。
- **未验证许可**。全部 13 源一律 `reference-only`，未做版权状态判定，也未向任何机构申请授权。
