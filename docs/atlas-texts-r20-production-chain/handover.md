# handover · R20 制作链

**交付目录**：`docs/atlas-texts-r20-production-chain/`
**完成日期**：2026-12-26
**下一轮第一顺位**：把《大理白族自治州志》卷三 第九章 纺织工业 / 第六节 缝纫、《云南省志》卷三十 物价志 第三章第一节 纺织品的**正文页**取下来（本轮只到目录）。

## 一、这次交付了什么

| 文件 | 内容 | 条数 |
|---|---|---|
| `chain.csv` | 制作链：布料来源 11 / 供给制度 7 / 流通 4 / 染整 6 / 缝制 13 / 变与不变 5 | 46 |
| `prices.csv` | 布价、加工费、工价、设备价、资本、倍率、收入参照 | 19 |
| `tickets.csv` | 布票定量、一套衣几尺、收票细则、免票时点（含异说） | 16 |
| `substitution.csv` | 土靛→洋靛、手缝→缝纫机、土布→成衣、手绣→机绣、窄幅→机织 | 13 |
| `sources.csv` | 来源台账（书名卷页或网址；A15/B20/C11） | 46 |
| `review.csv` | 逐条对账（链接、引文、权利、裁决） | 94 |
| `README.md` | 三口径、七段链、缺口与边界 | — |
| `verification.md` | 双视口、链接复测、引文核对、未做到清单 | — |
| `make_tables.py` | 唯一数据源，可离线重算六表 | — |
| `verify/` | `build_report.py`、`report.html`、`linkcheck.csv`、双视口截图 | — |

净新：46 + 19 + 16 + 13 = **94 条**（该主题此前全库零记录）。strict = 0，publishable = 0。

## 二、结论（可直接引用）

1. **布源三次换手**：自织土布（民国—1950 年代，"大理三千户，户户织布"）→ 买纱织布＋供销社买布（清末"每街销售洋纱、土布各百余驮"起，1954 年布票定量后成为主渠道）→ 买成衣（村志原文："已绝大部分购置衣料和成衣"）。
2. **周城不靠自织自足**：1955 年登记染布 317 户 vs 织布 58 户——染布户是织布户的 5 倍多，主业在"染"。
3. **缝制主体四次换形**：副业组（1966 前，50—80 人）→ 私人（1967—71）→ 集体（1971—78）→ 个体专业户（1979—80，1984 年 20 多家专业户、22 台机）。
4. **缝纫机是稀缺物**：1978 年前全村 39 台，1978 年后"基本普及"。1984 年专业户机 22 台、年收入 22,000 元；全套服装加工费约 13 元；日纯收入约 5 元。
5. **染料是唯一全程并行**："土靛（蓝靛）、洋靛（进口）"写在同一张原料清单上；非遗专题另记洋靛"迫使"土靛染布业逐年减少。并行是过程，减少是结果。
6. **买布了，衣服更贵**："一件白族女装的造价相当于同等面料汉族服装的三倍到四倍"。
7. **布票时点三说并存**：1981 年取消布票（州级大事记）/ 1983 年大理县针棉织品免票 / 1984 年大理市取消布票。不择一，三条并列。

## 三、下一轮接手要点

1. **优先级 1｜两部志的正文页**（`S37`/`S38`，`https://dfz.yn.gov.cn/record/pdf?id=new100179` 与 `?id=a52928ae8454482aaa1aece43e3c5ce8`）。阅读器是 SPA，`curl` 404；已确认 552 页与章节目录（第九章 纺织工业：棉纺织/印染/棉絮/棉毯；第六节 缝纫：服装/制鞋/制帽；物价志 第三章第一节 纺织品）。**建议用浏览器渲染后逐页截图或找 JS 取 page 接口**，一旦拿到即可补齐：A 级布价（元/尺）、县属服装厂产量产值、棉布零售价分年表。
2. **优先级 2｜云南省布票分年定量**。现有"每人每年一丈五尺七寸"仅 UGC 一条（`S13`），需用省档案馆/省商业厅档案或省志"商业志·票证"章对上。大理州内各县是否在 1963 年 31 个照顾县名单内，也待查（`S02` 只给省名单总数）。
3. **优先级 3｜8 个零覆盖县**：云龙、漾濞、永平、弥渡、南涧、巍山、宾川、祥云。可行路径：各县《供销合作社志》《二轻工业志》地方志办公室索取（线下）＋县级融媒"老供销社"专题＋县级志书电子版（部分县在云南省数字方志馆有镜像）。
4. **可用但需谨慎的两条**：`S17`（本机 000，引文来自检索快照，未点名县）、`S22`（468 反爬，缝纫机入村年代原文未标）。接手时若能直取，请把 chain 里 CH20-29/CH20-18 的 certainty 升级并补年份。
5. **不要动的东西**：`S39`（《大理统计年鉴 2001》扫描件）表头与数值对位未核，**不要**凭猜读填数；本轮一条数字未引，请保持。

## 四、复现命令

```bash
cd docs/atlas-texts-r20-production-chain
python3 make_tables.py all          # 重算六表（chain/prices/tickets/substitution/sources/review）
python3 verify/build_report.py --links   # 46 条链接复测 → verify/linkcheck.csv
python3 verify/build_report.py           # → verify/report.html
```

双视口截图（本机 Playwright 用 Chrome for Testing 1243，因默认 headless shell 未安装）：

```python
from playwright.sync_api import sync_playwright
exe = "~/Library/Caches/ms-playwright/chromium-1243/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=exe.replace("~", os.path.expanduser("~")))
    for w, h, name in [(1280, 900, "shot-1280.png"), (390, 844, "shot-390.png")]:
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.goto("file://" + os.path.abspath("verify/report.html"))
        pg.screenshot(path="verify/" + name, full_page=True)
```

## 五、纪律记录

- 未推送、未联系任何机构、未登录、未绕墙；`S22` 被 468 拦截后未重试绕过，`S17` 不可达后未换镜像。
- 原文数字零换算（旧币"万元"照录并保留原注；米/尺/丈/匹/驮不折算；价格不做今日价换算）。
- 无出处不进表；只到目录级的两部志，一条数字未引。
- 每表落盘即提交（逐表独立 commit，顺序见 `git log --oneline`；最后补 README、verification、handover 与 verify/ 资产）。

WORKER_DONE: yes  94  docs/atlas-texts-r20-production-chain/
