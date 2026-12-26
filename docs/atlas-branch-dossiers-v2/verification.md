# 验收记录 · 九支系形制档案 v2

验收对象：`build/atlas-branch-dossiers-v2/report.html`（单文件离线报告，无图片、无外链、无外部资源）。
验收方式：ego-browser CDP，`Network.emulateNetworkConditions {offline:true}` ＋ `setCacheDisabled`，页面复制到 `build/atlas-branch-dossiers-v2/offline-*` **空目录副本**后加载（验完即删），在 **1280×900** 与 **390×900** 两个视口各跑一遍，并逐个点击七个状态筛选核对可见行数与计数胶囊。
回执：`offline-qa.json`（同时写 build/ 与 docs/ 两份）。

## 一 结论

**通过**（passed = true；failedReasons = 0 条）


报告 SHA-256 前 12 位：`3769b76e9d55`（147067 字节）。

## 二 两个视口的实测

| 视口宽 | navigator.onLine | 页面图片 | 外部资源请求 | 非 # 外链 | 文档宽 / 视口 | 溢出节点 |
| --- | --- | --- | --- | --- | --- | --- |
| 1280 | 否（断网） | 0 | 0 | 0 | 1280 / 1280 | 0 |
| 390 | 否（断网） | 0 | 0 | 0 | 390 / 390 | 0 |

结构计数（两个视口一致）：

| 项 | 实测 | 期望 |
| --- | --- | --- |
| 支系分节 `h3[id^=b-]` | 9 | 9 |
| 部件行 `.comp-row` | 108 | 108 |
| 其中正名部件行 `data-slot=部件` | 80 | 80 |
| 结构／支系行 | 18 | 18 |
| 矛盾块 `.conflict-item` | 20 | 20 |
| 矛盾块双向（A/B 各一） | 20 | 20 |
| 矛盾块带处理意见 | 20 | 20 |
| 筛选按钮 | 7 | 7 |
| 成熟度表行 | 9 | 9 |
| 村籍表行 | 26 | 26 |
| 引用验收表行 | 315 | 315 |

## 三 筛选点击（@1280px）

| 筛选 | 可见行 | 计数胶囊 | 唯一按下按钮数 |
| --- | --- | --- | --- |
| confirmed | 0 | 0 / 108 行 | 1 |
| suspected | 25 | 25 / 108 行 | 1 |
| text_only | 11 | 11 / 108 行 | 1 |
| conflict | 7 | 7 / 108 行 | 1 |
| missing | 31 | 31 / 108 行 | 1 |
| gap | 34 | 34 / 108 行 | 1 |
| all | 108 | 108 / 108 行 | 1 |

## 四 报错与限制

- 表格在窄屏下靠 `.tablewrap` 自身横向滚动，页面整体不出横向溢出（两个视口都已断言）。
- 报告不含任何图片，故 `document.images` 恒为 0；这是设计选择，不是漏图。
- 本验收只证明「离线能开、结构对、筛选对」，不证明内容正确；内容正确性由 `evidence-audit.csv` 与 `conflicts.csv` 承担。

## 五 复现

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-form-pilot
python3 docs/atlas-branch-dossiers-v2/build_v2.py
python3 docs/atlas-branch-dossiers-v2/inject_verify.py \
  | cat - docs/atlas-branch-dossiers-v2/verify_offline.js | ego-browser nodejs
python3 docs/atlas-branch-dossiers-v2/build_v2.py   # 再跑一次，让本文件读入回执
```

