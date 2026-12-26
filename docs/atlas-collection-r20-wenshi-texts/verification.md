# 验收记录 · R20T

日期 2026-12-26　分支 `longmaoxs/atlas-evidence-index`　目录 `docs/atlas-collection-r20-wenshi-texts/`

## 一、双视口

| 视口 | 文件 | 文档宽 | 视口宽 | 横向溢出 |
|---|---:|---:|---:|---|
| 1280×900 | `verification/qa-1280.png`（首屏）、`qa-1280-full.png` | 1280 | 1280 | 无 |
| 390×844 | `verification/qa-390.png`（首屏）、`qa-390-b.png`（中段）、`qa-390-full.png` | 390 | 390 | 无（表格在 `.scroll` 容器内独立横滚，不撑破页面） |

校验方式：Chrome（`channel="chrome"`，DPR 2）加载 `file://…/report.html`，
读 `document.documentElement.scrollWidth` 与 `document.body.scrollWidth` 均为视口宽，判无溢出。

- 1280：卡片两列、统计四列、表格整幅展开，无截断。
- 390：卡片、统计、两栏区全部改单列；表格 `min-width:600px` 走容器内横滚，字号 13px，正文不挤压成竖条。
- 390 中段复查：`index-prev4` 表在窄屏下可读，`已知篇目`／`涉服饰` 两列数字右对齐对齐正确。

## 二、行数与列数

| 文件 | 数据行 | 列 | 说明 |
|---|---:|---:|---|
| `texts-read.csv` | 6 | 16 | 六篇，无缺行 |
| `quotes-verbatim.csv` | **0** | 11 | 仅表头；空表是结论 |
| `not-obtained.csv` | 14 | 10 | 每行字段等长，无截断 |
| `secondary-echoes.csv` | 2 | 10 | 全部 `is_verbatim_of_target = 否` |
| `index-prev4.csv` | 7 | 8 | 辑 1/2/3/4/5/7/8 |
| `vol5-toc.csv` | 49 | 4 | 8+6+2+8+8+9+2+3+3 = 49 |
| `ey-3-toc.csv` | 42 | 5 | 与书目站目次条数一致 |
| `page-proof.csv` | 1 | 9 | — |
| `sources.csv` | 18 | 6 | L01–L13 + W01–W05 |
| `search-log.csv` | 18 | 6 | 18 步，含 3 步失败 |

## 三、口径自查

1. **strict / publishable**：本轮无影像，两值均为 0，符合"一律 0"的硬要求。
2. **净新**：影像 0 幅。未把目次当内容、未把转引当原文，故净新原文段亦为 0。
3. **不冒充原文**：`quotes-verbatim.csv` 零行。唯一一段转引（宋伯胤日记 1951-07-03 条）
   落在 `secondary-echoes.csv`，并写明为何不能入引文表（载体是 2005 年他人文章；
   且第5辑篇名为"工作日记"，与该文所引未必同一文本）。
4. **证据档**：六篇一律 `cat`。全文无一处把 A/B/C 用在只有目次的对象上。
5. **不虚报**：前四辑涉服饰篇名记 0 条，并在 README、handover、report 三处同时写明
   "不是前四辑没有服饰篇，是篇名一条都还没到手"。
6. **纠错留痕**：T2 篇名（小燕飞 / 小飞燕）、栏目（人物春秋·(三)民间艺人）、
   洱源第3辑篇数（42 篇全书 / 6 篇民俗）三处，均在 `texts-read.csv` 的 note 与 README 第七节写明来源与依据。
7. **入口可复查**：`not-obtained.csv` 每条给 url_or_locator 与 evidence_of_block，
   `search-log.csv` 给 18 步流水，均可按行重走。

## 四、复现

```
python3 build.py          # 9 个 csv；数据为脚本内常量，不依赖外网
python3 build_report.py   # report.html（离线、无外链 CSS/JS）
python3 shot.py           # verification/*.png，需本机 Chrome
```

## 五、已知缺陷

1. **`quotes-verbatim.csv` 为空。** 这是本轮核心失败，不是格式问题。六篇正文均未取得，
   下游形制判断不得引用本目录任何"内容"，只能引用其"书目事实"（篇名、作者、栏目、册）。
2. **缺页码。** 第5辑全目只有篇名与作者，页码仍未获（书目站目次不标页）。
   唯一已知页码是内页书影的 170—171（赵藩联语），与目标四篇无关。
3. **第2辑册级未核。** 只能确认它存在于 1—5 合售本中。
4. **`page-proof.csv` 只有 1 条**，且内容与服饰无关；它证明的是渠道与页码存在，不是内容。
5. **未做像素级视觉复核**（本轮无影像，`review.csv` 类流程不适用）。
