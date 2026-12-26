# 验收记录 · atlas-collection-r20-film-stills

- 验收时间：2026-12-26
- 验收环境：macOS（本机），Python 3，Google Chrome headless（`--headless=new`）
- 交付目录：`docs/atlas-collection-r20-film-stills/`

## 1. 链接连通性（逐条 curl，HTTP 状态码）

| 表 | 条数 | 200 | 非 200 | 处理 |
| --- | --- | --- | --- | --- |
| `films.csv` | 29 | 29 | 0 | F20-29 原用繁体网关地址（返回 000），已改为 `https://tv.cctv.com/2012/12/15/VIDA1355568396930867.shtml`，复核 200 |
| `sources.csv` | 12 | 11 | 1（403） | SRC20-08 中国民俗学会页面拒绝脚本访问，浏览器可正常打开；`status` 已注明 |

说明：B 站、腾讯视频、州融媒页面多为前端渲染，curl 只能确认 HTTP 200 与页面可访问；**播放可用性未经实际播放验证**，`films.csv` 的 `playable` 表示“地址公开可访问”，不表示已看过片。

## 2. 字段完整性

- `stills.csv` 19 行：每行均有 `url` 与 `tc`；`tc` 取值仅 `cover-frame`（11）与 `unknown`（8），**无自造秒数**。
- `actions.csv` 28 行：每行均有 `tc`、`basis`、`visible_evidence`、`evidence_grade`；`film_id` 为空的行（围腰、背被、耳饰手镯）已在 `note` 注明“未定位到公开视频”。
- `films.csv` 29 行：`url`、`publish_date`、`producer` 无空缺；`duration` 未知者写 `unknown`。
- `sources.csv` 12 行、`review.csv` 26 行：主键连续无重复。
- 交叉引用：`stills.film_id` 全部命中 `films.film_id`；`stills.url` 与对应影片 `url` 一致（S20-011 例外，其依据为同页站方缩略图，已在 `tc_basis` 说明）。

## 3. 双视口检查（1280 / 390）

| 视口 | 方法 | 结果 |
| --- | --- | --- |
| 1280×9000 | Chrome headless 全页截图 | 通过：表头粘性、无横向溢出、地址列可换行不截断 |
| 390 | 390px iframe 内渲染后裁切（headless 视口最小宽 500，直接 `--window-size=390` 会得到 500 宽布局，截图被裁切，故改用 iframe 固定 390 视口） | 通过：表格转为卡片式（每字段带标签），无横向溢出 |

截图：`build/atlas-collection-r20-film-stills/report/shot-1280.png`、`shot-390.png`（`build/` 已忽略，不入库）。

修复记录：
1. 首轮 1280 截图表格右侧被截断 → 改 `table-layout:fixed` + `overflow-wrap:anywhere`。
2. 首轮 390 截图整体溢出 → 首因是 headless 最小视口 500，改用 iframe；次因是 `td{display:flex}` 使长 URL 撑开，改为块级 + 标签另起一行。
3. 步骤编号重复（`1. 1.`）→ 列表由 `ol` 改为无序号 `ul`，编号由数据列生成。

## 4. 计数

```
films   29   （cctv 14 / dlzrm 11 / bilibili 2 / yntv 1 / tencent 1）
stills  19   （frame_confirmed=yes 11 / no 8）
actions 28   （头帕 7 / 银饰 5 / 扎染 6 / 围腰 5 / 背被 5；A 5 · B 10 · C 13）
sources 12
review  26
```

执行方式：`python3 - <<'PY'` 读五张 CSV 统计，与 `README.md` 所列数字一致。

## 5. 禁止项自查

| 约束 | 状态 |
| --- | --- |
| 不下载视频、不截取视频帧 | 遵守：仅取站方已发布的封面帧／缩略图用于描述核对 |
| 不转录音频 | 遵守：无任何音频转写 |
| 不登录、不绕墙 | 遵守：全部为公开页面，无登录、无代理 |
| 不推送、不联系机构 | 遵守：无任何外发动作 |
| 不虚构年代与地点 | 遵守：不确定处写 `unknown` 或“（节目语境）”“待核” |
| strict / publishable | 均记 **0** |
| 只用 evidence_grade | 遵守：无其他分级字段 |

## 6. 已知缺陷（不掩盖）

1. **片内时间点全部未核**：本轮不播放，`tc` 只有 `cover-frame` 与 `unknown` 两种。要做成真正的秒级时间点，需下一轮逐片播放打点。
2. **8 条画面记录（S20-012…S20-019）依节目简介推定**，`frame_confirmed=no`，`review.csv` 结论为 `keep-pending`。
3. **围腰系法、背被背法无公开视频**：10 个步骤只有文字依据，grade C。
4. **1949 前后活动影像为 0**：洛克 1932 年影片、杨光海 1990 年影片均无公开在线播放，已记入 `review.csv` 拒收。
5. `duration` 普遍为 `unknown`：州融媒与部分央视页面不暴露时长，未测。
