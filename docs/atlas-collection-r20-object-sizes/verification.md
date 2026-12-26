# verification.md — R20 尺幅专项验收记录

执行环境：macOS，分支 `longmaoxs/jinhua-lane-overseas`，日期 2026-12-26。
所有检查均可由本目录脚本重跑；除取数阶段访问博物馆官网外，生成阶段不联网。

---

## 1. 文件完整性

| 文件 | 应有 | 实测 | 结果 |
|---|---|---|---|
| `object-sizes.csv` | 存在、长表 | 1 表头 + 83 数据行 | ✅ |
| `by-part.csv` | 存在 | 1 + 29 行 | ✅ |
| `sizeless.csv` | 存在 | 1 + 7 行 | ✅ |
| `museum-audit.csv` | 存在 | 1 + 18 行 | ✅ |
| `README.md` / `handover.md` / `verification.md` | 存在 | 存在 | ✅ |
| `report/index.html` | 自包含 | 24.0 KB，无外链 `<img>`/`<link>`/远程 CSS | ✅ |
| `verification-1280.png` / `verification-390.png` | 双视口 | 1280×8535 / 390×11013 | ✅ |

## 2. 数值自检

```
python3 build_tables.py   # 重算 stats.json
```
- 藏品数 35，净新 33，重复 2（E-M001、E-M003），部位记录 83 条
- 通道：`museum_page` 31 / `thirdparty_reprint` 4；等级 A 28 / B 3 / C 4 ✓（31 = 28+3）
- 单位：`cm` 27 / `not-stated` 8 ✓（27+8 = 35）
- `net_new` 合计：yes 33 / no 2 ✓
- 部件对照 29 组，组内 `n` 之和 = 有实测且部位明确的条数（不含 `broad_width`、`waist`、香包/背被等单件字段）
- `strict` = 0、`publishable` = 0，未出现这两个词以外的等级标签 ✓

## 3. 数据真伪抽检

从 CSV 随机抽 6 条，回原页核对「数字是否与页面字面一致」：

| 编号 | 页面原文 | CSV 记录 | 结果 |
|---|---|---|---|
| R20OS-001 | `上衣：通高88 宽117 摆55` | garment_length 88 / broad_width 117 / hem_width 55 | 一致 |
| R20OS-012 | `长47cm@宽54cm@重165g` | apron 47×54 | 一致 |
| R20OS-014 | `长320cm@宽11cm@重145克` | headscarf 320×11 | 一致 |
| R20OS-020 | `长75cm@宽134cm@重295g` | garment_length 75 / broad_width 134 | 一致 |
| R20OS-030 | `长49cm@宽108cm@重210g` | apron 49×108，`net_new=no`（＝E-M003） | 一致 |
| R20OS-034 | `衣长108厘米，褂长61.5厘米，摆宽61厘米，围腰74厘米，摆宽95厘米，鞋通长22厘米` | 6 个部位全部落表 | 一致 |

**未做的处理**：未四舍五入、未把 `88` 改成 `88.0`、未给未标单位的数补 `cm`、未把 `宽` 改写成 `通袖长`。

## 4. 全部引用 URL 可达性

对三张表里的 54 个唯一 URL 逐个 HEAD/GET（`curl -L -A Mozilla/5.0`，20s 超时）：

- **200：49 个**（含贵州省民族博物馆 28 个藏品页、云南省博物馆 4 个页面、云南民族博物馆 4 个页面）
- **403：3 个**——`dlzbwg.com`（Cloudflare）、`britishmuseum.org/collection`（Cloudflare）、
  `m.ef43.com.cn`（对 curl 403；本轮改用浏览器抓取工具读取成功，故数据可用但标注为 C 级转载）
- **000：2 个**——`collections.quaibranly.fr`（连接超时）、`brooklynmuseum.org`（429 限流）

403/000 的站点**均未绕过**，一律在 `museum-audit.csv` 里记为 `blocked-*` / `timeout`，不计入覆盖。

## 5. 双视口渲染验收

| 视口 | 尺寸 | 检查项 | 结果 |
|---|---|---|---|
| 1280 | 1280×8535 | 无横向滚动；内容列 148–1131 px 落在 1040 容器内；6 个 KPI 一行排开 | ✅ |
| 390 | 390×11013 | KPI 转 2 列；标题换行不断词；表格在 `.scroll` 容器内横向滚动，页面本身无横向溢出 | ✅ |

生成方式：`python3 shots.py`（Chrome `--headless=new`；390 用 390px iframe 包一层，避免无头浏览器最小布局宽度把页面强行放大）。
截图按内容高度裁掉尾部空白，`raw*.png` 中间文件已删除。

## 6. 判定口径复核

- [x] 只抄页面印出的数，未换算、未换算市寸
- [x] 单位不明记 `not-stated`，并在 `note` 说明「按字段头推断」而非页面声明
- [x] 逐件区分「衣长／裤长／围腰长／下摆宽／帽径／通袖长」，无法区分的落 `broad_width` 不硬派
- [x] 同部件跨支系对照只列有实测的，n=1 明确标「单条，不足以称区间」
- [x] 仅描述无尺寸单列 7 条，每条给不可用理由与 `code`
- [x] 每表落盘即提交（commit 见 git log）
- [x] 未推送、未联系机构、未登录、未绕墙、未使用代理
- [x] 400px 图片门槛不涉及（本轮无图片采集），未放宽任何门槛
