# handover — atlas-shots-fullbody-r20

一句话：能定的轴都是对构图不敏感的轴，判不动的全是要"正面全身、含下摆、含脚"的轴；所以下一步不是加抽，是定向采"看得见的构图"。本轮十条优先支系翻了一遍公开池，净新合格全身帧 **0** 幅，支系×轴新增达标 **0** 格——这不是失败，是把"为什么一张都没有"逐帧钉住了。

## 本轮做完的事

1. `fullbody-spec.md`：三类构图（A 正面全身含脚 / B 正面含下摆到膝 / C 侧身全身含脚），最低像素短边 ≥800（多人并列按单人可判区域 ≥400 计）、遮挡规则（面部可、部件不可）、必拍五件（头/袖到腕/围腰全形/裤脚/鞋）、四类不收（拼图分格、人台衣架平铺橱窗、舞台扮相、玻璃柜展品）、轴支撑矩阵（对齐 `visual-axis-definition.csv` 的 VA-01…VA-20）与拒收码。
2. 定向检索 10 个优先支系（周城、甸南、甸北、喜洲、凤羽、邓川右所、挖金、萡村、沙溪、云龙），25 个来源页，逐帧登记。
3. `rejected.csv` 30 帧、`fullbody-candidates.csv` 0 帧、`axis-coverage-gain.csv` 200 格（10×20）、`why-none.md` 十条归口。
4. `report/index.html` 自包含报告（KPI、支系×轴矩阵桌面/移动双版、三类构图规格、8 条已达标、30 帧拒收（桌面表格 / 移动卡片）、十条 why-none、口径脚注），双视口截图 `report/shots/`。

## 关键结论（可直接引用）

- 上轮 200 格里已达标 8 格，全部是构图不敏感轴：zhoucheng VA-07；diannan VA-07/09/10；xizhou VA-06/07/08/14。这 8 格只依赖领口、袖、门襟、覆额、衣长与下摆线——半身与合影就能判。
- 另有 15 格卡在"有相反档"（图≥3、源≥2，但档值互斥）：再多同类图也不会翻盘，需要的是能判档值的构图。
- 其余 177 格是"可判图不足 3"，其中挖金、萂村、沙溪上轮连 scope 行都没有（prior=0）。
- 30 帧拒收的主因是形态而非像素：GROUP+LOWRES 7、LOWRES 6、GROUP 4；纯 CROP 只有 2。即"图很多、人很多、全身少"。

## 判读口径（改判读只改一处）

`src/frames.py` 是唯一数据源（REJECTED 30 条、QUALIFIED 空、BRANCHES 10、NEAREST_MISS、WHY_NONE）。改它 → `python3 src/build_tables.py` → `python3 build_report.py` → `python3 shoot.py`。不要手改 CSV。

直接照抄的边界：strict 与 publishable 全库 0；只用 `evidence_grade`；许可只抄 on-page 原文，`license_state` 一律 `registered-only`；村名须在题注原文或正文，county 级不入册；编号 `FB-<branch>-<A|B|C><两位序>`；指纹 `sha256(url|pixels)`，basis=`url+pixels`（原图未落盘）。

## 没做完 / 交接给下一轮

- 本轮合格帧为 0，`axis-coverage-gain.csv` 里 `gain` 全为 no——这是结构性的，不是漏算。
- 已被验证的死路，勿重试：Commons API 429（"suspected automated"）后已停手；m.yunnan.cn / 云南网图床 `img-issue.yunnan.cn` 404；`shturl.cc` URLError；新浪博客与搜狐原图取不到；toutiao 页无 img（JS 渲染）。
- 下一轮唯一值得做的方向：按 `fullbody-spec.md` 的 A/B/C 去"能出全身的地方"找——县级融媒的人物专访、非遗传承人报道、节庆巡游的单人特写、博物馆开放许可里的单人全身照；仍按本目录四表口径登记，不新造分类。
- `docs/atlas-form-scenario-b-exec/b-license-gate.md` 存在非本 worker 的未提交改动，未纳入本次提交。

## 复现

```sh
cd docs/atlas-shots-fullbody-r20
python3 src/build_tables.py
python3 build_report.py
python3 shoot.py            # 自报 1280 / 390 的 overflow_x，均为 0
```

验收与页面访问日志见 `verification.md`；README 是给读报告的人看的入口。

WORKER_DONE: yes  0  docs/atlas-shots-fullbody-r20/
