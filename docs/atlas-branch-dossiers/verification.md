# 验收记录 · 九支系形制档案

验收对象：`build/atlas-branch-dossiers/report.html`（单文件离线报告，无图片、无外链）。
验收方式：ego-browser CDP，`Network.emulateNetworkConditions {offline:true}` ＋ `setCacheDisabled`，页面复制到 `build/atlas-branch-dossiers/offline-*` 空目录副本后加载（验完即删），在 **1280×900** 与 **390×900** 两个视口各跑一遍。
回执：`build/atlas-branch-dossiers/offline-qa.json`。

## 一 结论

**通过**（passed = true；failedReasons = 0 条）

| 断言 | 期望 |
| --- | --- |
| `navigator.onLine` | false |
| 外部资源请求 | 0 |
| 非 `#` 外链 | 0 |
| 页面图片 | 0（本报告不内嵌任何图） |
| 支系分节 `.branch-section` | 9 |
| 部件行 `.comp-row` | 108 |
| 冲突块 `.conflict-item` | 9 |
| 横向溢出（1280／390） | 无（scrollWidth ≤ viewport） |
| 状态筛选：已可定 | 0 行 |
| 状态筛选：疑似 | 24 行 |
| 状态筛选：全部 | 108 行 |
| 筛选按钮 aria-pressed | 每次恰好 1 个为 true |
| 计数胶囊 #filter-count | 与可见行数一致（`n / 108 行`） |

报告本体：`84,568` 字节，SHA-256 `26a92d826a31e3ee7805af84880bf2a8ddf4e1acc16fdc93e62ff2fc40f5e9b6`。

## 二 双视口版面实测

- **1280×900**：统计块 7 项排成 1 行、导航 1 行；0 张表在表内横向滚动（页面 scrollWidth 1280 ＝ 视口 1280）；冲突块默认收起（open 0 个）；占位溢出元素 0 个。
- **390×900**：统计块 7 项排成 4 行、导航 2 行；10 张表在表内横向滚动（页面 scrollWidth 390 ＝ 视口 390）；冲突块默认收起（open 0 个）；占位溢出元素 0 个。
- 版面数据取自同一次断网会话的实测，不做目测估计；`overflowNodes` 非空即判失败。
- 表格在窄屏靠 `.tablewrap` 的 `overflow-x:auto` 内部滚动，页面本身不横向溢出——这是本档的取舍：8 列部件表在 390 宽度下不牺牲列。
- 断网：无任何 `http(s)://` 请求；样式与脚本内联；无图片、无字体文件。

## 三 数据一致性（构建期断言，`--check` 每次复验）

- 网格行数 ＝ 9 × 12 ＝ 108，其中结构行 C12 共 9 行，可穿戴部件格 99。
- 五类状态计数之和 ＝ 108（confirmed 0／suspected 24／text_only 9／conflict 7／missing 68）。
- confirmed ＝ 0：门禁②在六源内无一条可用记录（唯一数值 2 丈 4 尺已撤回且无图）。
- 每条 CELLS 里引用的 TX16／M／E 编号都能在对应六源中找到；找不到即构建失败。
- 每条 direct 冲突的部件格都带同一 conflict_id，反之亦然。

## 四 已知偏差（写下来，不含糊）

1. **部件层证据只有三个来源**：round11 县级池、sameperson 同人组、文本逐部件条。其余图（喜洲 32、邓川 32、周城 77 的大部分）虽然角度与等级都好，但没有逐图部件标注，本档不据角度数推部件，一律记「缺」——这是口径，不是遗漏。
2. **round11 池是县级，不是支系级**。剑川（金华＋三河＋沙溪）、鹤庆（甸南＋甸北＋松桂）、洱源（凤羽＋邓川＋西山）三县无法拆到支系，本档只在云龙、兰坪两个单支县使用该池。
3. **sameperson 的展陈组不是产地**：G09（张孝雷 12 组正／背）展示地在周城，村籍未注，不并入周城。
4. **历史文本与当代图不同代**：元／明／清条（TX16-01／03／06 等）只登记不互证；鹤庆的三尖布帽（明）与黑布尖尖头（2011）按两代两形分列。
5. **年龄／婚况档位极度单侧**：九支系只有甸南（新娘·婚后）、云龙（少女·未婚）、喜洲（30+）、凤羽／邓川（未注）与鹤庆（邻亚支）入矩阵，没有一支有正反两档。
6. **plates 0 幅可归**：17 幅最高只到「大理附近」或省级，故不支撑任何格。

## 五 复验命令

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-form-pilot
/usr/bin/python3 docs/atlas-branch-dossiers/build_report.py --check
/usr/bin/python3 docs/atlas-branch-dossiers/build_report.py
# 断网双视口：用 inject_verify.py 生成常量前缀，再管道进 verify_offline.js
/usr/bin/python3 docs/atlas-branch-dossiers/inject_verify.py \
  | cat - docs/atlas-branch-dossiers/verify_offline.js | ego-browser nodejs
/usr/bin/python3 docs/atlas-branch-dossiers/build_report.py   # 让本节读入 offline-qa.json
```
