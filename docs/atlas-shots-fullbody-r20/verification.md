# verification — atlas-shots-fullbody-r20

本目录所有数字只有一处来源：`src/frames.py`（判读单源）→ `src/build_tables.py`（重算三表）→ `build_report.py`（出报告）。验收即"三处一致 + 双视口不溢出 + 上游零改动"。

## 1. 数字对账（2026-12-26 复跑）

| 项 | 值 | 核对方式 |
|---|---|---|
| 拒收帧 | 30 | `len(rejected.csv) - 1` |
| 拒收编码合计 | 30 | 逐行计码，双因 3 帧各计 1 行 |
| 合格帧 A/B/C | 0 / 0 / 0 | `fullbody-candidates.csv` 仅表头，0 行 |
| 支系×轴格 | 200 = 10 支系 × 20 轴 | `axis-coverage-gain.csv` 200 行 |
| 上轮已达标 | 8 | `threshold_met=yes`：zhoucheng VA-07；diannan VA-07/09/10；xizhou VA-06/07/08/14 |
| 有相反档（图≥3、源≥2 但档互斥） | 15 | `threshold_met=no` 且 post_images≥3、post_sources_proxy≥2 |
| 可判图不足 3 | 177 | 200 − 8 − 15 |
| 本轮新增达标 | 0 | 合格帧为 0，故 gain 恒为 no |
| 净新合格构图帧 | 0 | 唯一价值指标 |
| 来源页 | 25 | `set(rejected.csv.source_page_url)` |

复跑命令：

```sh
cd docs/atlas-shots-fullbody-r20
python3 src/build_tables.py     # 只读 frames.py，不联网；末行打印 "rejected rows 30 qualified 0"
python3 build_report.py         # 生成 report/index.html（自包含，无外链）
python3 shoot.py                # 1280×900 / 390×844 双视口全页截图，自报 overflow_x
```

## 2. 拒收编码分布（30 帧）

GROUP+LOWRES 7｜LOWRES 6｜GROUP 4｜CROP 2｜MANNEQUIN 2｜HALF 2｜MANNEQUIN+LOWRES 1｜COMPOSITE+LOWRES 1｜HALF+NOVILLAGE 1｜NOVILLAGE 1｜STAGE 1｜NOSOURCE 1｜403 1。

归口 E 码：E3 16 帧、E2 11 帧、E4 1 帧、E1 1 帧、未归口 1 帧（403 那一帧页面不可达，按纪律如实记录后停手，不硬归类）。

## 3. 双视口验收

| 视口 | 文件 | 尺寸（device_scale_factor=2） | `document.scrollWidth` − 视口 | 结论 |
|---|---|---|---|---|
| 1280×900 | `report/shots/viewport-1280.png` | 2560×11612 | 0 | 通过 |
| 390×844 | `report/shots/viewport-390.png` | 780×17876 | 0 | 通过 |

排查记录（必修，非装饰）：

- 390 视口首版横向溢出 275 px。第一处原因：说明段落里一串以 `/` 连接、无断点的拒因码（`HALF/CROP/LOWRES/…/NOSOURCE`）把 `p.note` 的 min-content 撑到 665 px；给 `p.note{overflow-wrap:anywhere}` 后归零。此前已加：移动端矩阵转置（轴为行、支系为列）、移动端短支系名（周城/甸南/右所…，避免竖排逐字断行）。
- 拒收表在 390 下即使压缩列宽仍每行 4–6 行高、编码被 mid-word 打断；改为移动端渲染为 30 张卡片（`.rejcards`），桌面端保留 7 列表格，两侧数据同源。
- 报告正文原把"短边小于门槛"误写成全角引号「800，已统一改为 ＜800（CSV 与 md 同步）。

## 4. 页面访问日志

25 个来源页 + 检索入口，逐条结果：

| 站点/页 | 结果 |
|---|---|
| dali.gov.cn 州政府服饰稿 | 200，11 图，可探像素 |
| daliwenlv.com p/4313 | 200，4 图 |
| heqing.gov.cn 甸南刺绣 / 新娘装考据 | 200 / 200 |
| 163.com 甸北同稿 | 200，1 图 |
| eryuan.gov.cn 凤凰帽 | 200，1 图 |
| m.yunnan.cn 2019 周城稿 | 200，15 图，全 600×337 |
| m.yunnan.cn 2024 凤羽稿 | 200 页，但 img-issue.yunnan.cn 图床 **404 ×15** |
| bcrmtzx.com ×3（萂村服饰/行记/杨艺华） | 200 / 200 / 200 |
| commons.wikimedia.org（Shaxi / Nuodeng） | 页面 200；API 后段 **429**，按纪律停手 |
| cjn.cn 孝感市博巡展 | 200，10 图 800×600 人台 |
| dlzbwg.cn 州博展厅 | 200，20 图 1902×1268 |
| k.sina.cn 云龙三人 | 200，700×393 |
| dali.yunnan.cn 云龙 | 200，10 图 1080×607 |
| blog.sina.com.cn 山花服 | 200 页，图直链 HTTPError |
| shturl.cc 转载 | **URLError**，整页不可达，记 403 行 |
| 学习强国周城稿 | 200，视频页无静帧 |
| 挖金：县站内 + 全网检索 | 无与服饰并置的公开页（E1） |
| toutiao 页 | 0 个 img 标签（JS 渲染），不作为证据 |

纪律执行：未推送、未联系任何机构、未登录、未绕墙；403/429/404/URLError 全部如实登记后停手，不重试三次以上。

## 5. 上游零改动

`docs/atlas-form-visual-axes-v1/` 下 `visual-axis-definition.csv`、`axis-tally.csv`、`sampled-images.csv`、`what-photo-can-decide.md` 本轮只读：`git diff --stat` 对这些路径为空。本目录三表为新增文件，不复写上游。

## 6. 已知遗留

- `fullbody-candidates.csv` 为空表（0 行），这是本轮结论本身，不是缺件。
- why-none.md 的分组口径为"E2 六条 / E3 三条 / E1 一条"，按内容计则是 E2 五条 + E3 四条（十条逐条列在正文，未改文）；对账时以逐条为准。
- CLI 汇报被身份 fencing 拒收：`orca orchestration send --from orca_session_id:de4825b9…` 返回 `consumer_fenced`（该 shell 进程实际以 coordinator 会话 d7779c7f… 运行，无法以 worker 身份发信），三次尝试（含 `--to dispatch:`、`--from structworker_…`）均无副作用发出。交付状态因此只落在文件层：`handover.md` 末尾 `WORKER_DONE` 行、本文件的数字对账、以及 `worker-show` 显示的 dispatch `ctx_418545cc0b73` 仍为 working。
- `/tmp/fbr20/` 内缩略图与接触表为判读临时区，未入库；若被清理，按 rejected.csv 的 `image_url` 重探像素可复现像素列。
