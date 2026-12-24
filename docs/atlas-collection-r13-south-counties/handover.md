# 交接 · atlas-collection-r13-south-counties

## 一句话现状

六县公开免登录图源采集完成：**74 条登记 / 净新 62**，证据A 20（其中净新 12），**严格 0 / 可发布 0**；单文件离线报告已出并通过 1280/390 断网双视口验收。不绘图、未做形制收口。

## 交给谁、先看什么

1. 先看 `README.md` 第一节表：`strict_delta` 与 `publishable_delta` 的定义，别把「证据A」误当授权。
2. 再看 `verification.md` 第 4 节：12 条原 strict 降 0 的理由（证据在、权利不在）。
3. `evidence.csv` 是唯一逐图台账（35 列），`image-delta.csv` 是唯一净新判定表；两者 `record_id` 一一对应。

## 可继续做（下一轮，无需授权即可做）

| 目标 | 可试路径 | 为什么本轮没拿到 |
|---|---|---|
| 弥渡红岩镇 / 寅街镇 | 弥渡县融媒体中心站内栏目页、镇村新时代文明实践图文、村史馆临展报道 | 检索命中的页面为纯文字通稿 |
| 巍山庙街镇 / 大仓镇 | 巍山县委宣传部/文旅号的节庆通稿附图、庙街"接官厅"一带民俗报道 | 站点图文空 |
| 祥云云南驿镇 | 云南驿古镇活动通稿、州媒"云南驿"专题 | 图片走 JS 渲染 |
| 永平杉阳镇 / 厂街乡 | 永平县政府网文旅栏目、博南文化节分场报道 | 仅取到博南文化园 2 幅 |
| 宾川州城镇 / 平川镇 | 州城镇历史文化名镇活动图集 | 未见公开图集 |
| 「绣苍洱」特展 8 幅补村籍 | 州融媒/党媒展签图文、上海时尚周通稿 | 现仅有"出处县巍山"，形制来源未注 → 停在证据B |

## 禁做清单（硬边界）

- 不登录、不绕墙：超星门户（宾川文化馆"年味宾川"摄影展）必须放弃，别再试。
- 不推送、不发布、不联系机构或传承人：本轮全部素材 `rights=public-web-research-only`。
- 不用"画面清晰"充抵授权；不推断年龄、婚况、族属；族属无原文就写"未注"并记证据B。
- 不把 74 幅里的证据A 当形制证据用——它们只证明"这个村的白族群众穿这样的服饰出现在这个场合"。

## 工作区与复现

- 交付目录：`docs/atlas-collection-r13-south-counties/`（7 张 CSV + `build_report.py` + 3 个 md）。
- 忽略目录：`build/atlas-collection-r13-south-counties/`（`included/` 原件 74、`candidates/`、`qa/offline-qa.json` + `contact-*.jpg`、`pages/`、`report/`、`scripts/`、`curation.json`、`dataset.json`）。
- 复现：`/usr/bin/python3 build/atlas-collection-r13-south-counties/scripts/build_dataset.py` → `build_report.py` → `(cat pre.js && cat verify_offline_run.js) | ego-browser nodejs`。
- 依赖：`/usr/bin/python3`（带 Pillow 11.3.0）、ego-browser + node v22。

## 已知坑

1. `task.close()` 在 ego-browser nodejs 里不存在，脚本里别调；否则报 `TypeError` 但不影响已完成的检查。
2. 390 视口若再出现 `scrollWidth > clientWidth`，先查表格长串（`table-layout:fixed` + `overflow-wrap:anywhere` 已在 `build_report.py` 里）。
3. `build/` 与 `/tmp` 的写入在某些会话被客户端拒绝过；本会话已恢复可写，若再被拒，把脚本放 `docs/` 同目录或申请权限，不要盲重试。
4. 报告哈希是内容指纹：报告重出后必须复核 `bytes/hash` 并回填 `verification.md` 与 `qa/offline-qa.json`；本轮重建两次，字节与 SHA 稳定（4,372,432 / `77f5e4d4…b511`）。
