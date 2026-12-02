## 0.9.3 — 2026-12-02

### 网上优先：证据分两条腿走路
- 新增 [`docs/ONLINE-SOURCING.md`](docs/ONLINE-SOURCING.md)：四条来源通道（T1 公有领域 / T2 CC 授权 / T3 机构与地方志 / T4 社交平台与电商）、许可两级判定、Commons 检索 playbook（可直接重跑）、入库五问、首批台账、六个真实踩坑。
- 结论写死：**T3/T4 的图能让笔动，不能让图进书**。

### 证据模型加两个字段
- `photo_type`：`field / museum / archive / web / derived`，区分「我们自己拍的」与「借来的」。
- `license_class`：`redistributable / internal-only`，把许可从自由文本变成机器可判——出书线终于能数「可分发证据」。
- 20 条旧登记回填两字段（全部 `web` + `internal-only`：那 20 张都是公众号/网媒转引），`validate.py` 加校验，非田野来源必须写 `url`。

### 首批 11 张网上证据入库（`01-evidence/photos/dali-yunnan/`）
- 云南民族博物馆女装绣衣、麻布贝壳饰女装（PD，ghost 人台全身）；大阪民博老年男装＋已婚女装（CC BY-SA 3.0）；普洱市博物馆舞台男装（CC BY-SA 4.0）；1963 年白族姑娘（PD，年代维度）；演出版群像（GFDL → 仅内部）；金梭岛扎染、云南省博物馆扎染（textile 槽位）；老年妇女头饰三型（CC BY-SA 2.0，其中两张同人同套只算 1 例）。
- 新增 `01-evidence/raw/S017/`（`files.json` 28 条候选池 + 判读）+ `02-form/sources/S017.yaml`。
- 命名分前缀：`p##` 田野实拍 / `w##` 网上来源，一眼看出哪支系还欠自己的照片。

### 闸门与状态
- `G1.5b` 增 `min_redistributable: 8`（出书要印得出来的图）与 `min_field: 0`（田野下限，现故意不阻塞，过书稿前提到 8）。
- `STATUS.md` 增第五表「来源通道与许可」——立刻暴露三件事：**全库田野实拍为 0**、甸北 12 张可分发 0 张、州域通用层 10 张可分发。
- `data/evidence.csv` 增 `photo_type` / `license_class` / `source` 三列。

### 支系诚实原则
- 网上图定不了村寨，一律落 `dali-yunnan`（州域通用层）并在 `note` 写明「支系待考」，**不许为填格把通用图挂到甸北头上**。迁支系只许移动不许复制。

## 0.9.2 — 2026-12-02

### 实拍登记补齐十项字段
- `E-Pxxx.yaml` 新增 `branch` / `parts` / `variants` / `occasion` / `age_group` / `distance` / `wear_state` / `occlusion` / `width_px` / `phash`，全部 20 条登记补齐（原 16 条 + 补登此前漏登记的 p04 / p09 / 两张 head-detail）。
- `validate.py` 对实拍登记加校验：缺 `branch` / `parts` 记 error，其余按场景 warn。

### 索引与查重
- 新增 `system/tools/photos.py`：生成 `_index-by-part.yaml`、`_index-by-variant.yaml`（按部件槽位与变体聚合），算 dhash 查重（防「同张裁切冒充独立角度」），打印每支系缺角度 / 缺部件 / 缺未穿戴 / 场合与人群不足。

### 出书线闸门
- 新增 `qc/rules/G1.5b.yaml` + `gate.py --tier-b`：≥30 张、四角度齐、局部 ≥10、未穿戴 ≥4、场合 ≥3 类、人群 ≥2 类、部件覆盖 ≥50%。`G1.5` 标注 `tier: a`（开工线）。
- 当前甸北 12 张 / 人群 1 类，G1.5b 如实 BLOCKED——这就是「能发小红书、不能进书」的边界。

### 可见性
- `STATUS.md` 增第四张表：支系 × 部件 × 正/侧/背/近景的证据覆盖格（直接暴露「老年装缺正面」）。
- `data/evidence.csv` 扩到 16 列。
- `qc/runs/` 记录绑定输入 hash（`pack.yaml` / spec 的 sha256 前 16 位），补上「改完图再补记录」的漏洞。

## 0.9.1 — 2026-12-02

### 闸门从散文变成规则表
- 新增 `qc/rules/`：`G1` / `G1.5` / `G1.6` / `G1.7` / `G1.8` 各一份 YAML，阈值只写这一处；`gate.py` 与 `build.py` 读表执行，规范正文只解释「为什么」。`G1.8` 新增 `view_mode` 校验（`person` / `ghost`）。
- 新增 `qc/runs/`：每次闸门运行自动落盘一份 JSON（跑了哪些规则、PASS/BLOCKED、失败原因原文）。冒烟测试设 `NO_RECORD=1`，不产生假记录。
- `smoke.sh` 三条反向断言、`validate.py`、`check_dirs.py` 全过。

### 总索引与结构化出口
- 新增 `system/tools/index.py` → `INDEX.md`（支系 34 / 部件 14 / 变体 / 风格 / 文档入口，全部可点）＋ `data/{branches,coverage,evidence}.csv`。数字不手抄。

### 出图双层
- 新增 `system/tools/plates.py`：`03-plate/**` 的图收进 `full/`，同源生成 `thumb/*.webp`（长边 480）与 `index.json`（支系/部件/变体/视角/两档路径）。`preview.py` 自动优先用 thumb。
- 规范 `16-three-views.md`（路径改新结构、新增第七节「ghost 无头穿着」）、`17-storage.md`（七类目录、双层图、闸门规则与运行记录的格式）同步。

### 开源三件套
- 新增 `CONTRIBUTING.md`（贡献什么、新增支系八步、PR 必须带什么、别做什么）。
- 新增 `docs/licensing.md` 许可矩阵（代码 MIT / 数据 CC BY 4.0 / 出图 CC BY-NC-SA 4.0 / 实拍按来源 / 字体 / 品牌），并写明出书的版权链注意事项。
- `CITATION.cff` 补真实仓库地址与版本号。

### 对标与扩图
- 新增 `docs/benchmark.md`：GitHub 同类项目对标（结论：白族服饰无同行；方法论学 Moon-shiyue 的规则机器化、工程学 south-china-ethnic-archive、版式学 chinese-dynasty-costumes 的无头穿着）。
- 新增 `docs/PLAN-evidence-expansion.md`：实拍从 10 张/支系 提到 39 张/支系（A 结构 12 ／ B 细节 10 ／ C 解构 6 ／ D 语境 5 ／ E 人群 6），闸门拆 G1.5a 开工线与 G1.5b 出书线。

## 0.9.0 — 2026-12-02

### 目录按流程重排（五段出土 ＋ 四个后台）
- 顶层从 12 个目录收到 **5 个带号流程目录 ＋ 4 个后台目录**：`00-standards` / `01-evidence` / `02-form` / `03-plate` / `04-package` ＋ `qc` / `archive` / `docs` / `system`。编号只给前五段（出土顺序），后台不带号（不参与排序）。
- `data/core` 这层壳去掉，内容进 `02-form/`；`assets/` 拆散（测量图→`02-form/measure/`、骨架→`02-form/drawing/`、印章→`docs/figures/brand/`、v0 旧图→`archive/legacy/`）；`out/` 拆为 `03-plate/`（出图）与 `04-package/`（组装）。
- 出图按风格分系列：`03-plate/<风格>/parts/<部件>/` 单件四视图、`03-plate/<风格>/figure/` 人像；卡面按风格：`04-package/card/<风格>/`。`build.py` 现在**要求 spec 有 `style` 字段**，缺即退出。

### 四根轴
- 部件受控词表 `02-form/parts-schema.yaml`（14 个槽位，含中文名、分组、别名、`variant_scope`）。
- 变体 = 身份 × 场合，写在 `02-form/outfits/<支系>/<变体>.yaml`；路径上只写变体词。
- 组件命名统一为 `<部件>-<支系>.yaml`（head 下 13 个文件已改名）。

### 每个目录都有说明
- 全库 60+ 个目录各有一份 `README.md`（用途／谁写／规矩／上一站与下一站）。
- 新增 `system/tools/check_dirs.py`：缺 README 即 CI 报错。

### 进度总表
- 新增 `system/tools/status.py` → 生成 `STATUS.md`（支系×变体／支系×变体×部件×六段／证据视角三张表），并把按支系聚合的汇总块自动写进 README 的 `<!-- STATUS:BEGIN -->` 区域。**数字不手抄。**

### 顺带
- `proportions`、`E-Pxxx.yaml` 的 `parts/variants` 字段、`claims/`、`qc/runs` 自动留档仍是待办，列在 `00-standards/18-structure.md` 第十节。
- 07 卡已按新路径重出：`04-package/card/watercolor/07-heqing-dianbei.png`；`smoke.sh` 3 条断言、`validate.py`、`check_dirs.py` 全过。

## 0.8.4 — 2026-12-01

### 交付物出 assets，进顶层 `out/`
- 新建 `out/<支系>/{head,figure,card}/`：四视图、人像、卡面全部迁入并改名 `<支系>-<部位>-<视角>.png`（`heqing-dianbei-head-front.png` 等），`assets/` 从此只放可重画的中间物。
- `system/renderers/cards/build.py` 输出改 `out/<branch>/card/<name>.png`，**spec 缺 `branch` 直接报错退出**，不再猜路径；07/08 两个 spec 已补 `branch`。
- 连改 spec 07、`qc/checks/fig-heqing-dianbei-card-v1.yaml`、`04-package/registry/*`、README、案例文档的图片引用；重出 07 卡并复核：`smoke.sh` 3 条全过、`validate.py` sources=16 / evidence=27。
- 新增 `out/README.md`（写清"只由脚本写、不许手改、进这里之前必须过闸"）与 `assets/README.md`。

### 原图搬到登记旁边
- `assets/figures/photos/heqing-dianbei/` → `01-evidence/photos/heqing-dianbei/`：登记（`E-Pxxx.yaml`）与影像不再隔三层目录。

### 原文快照 `01-evidence/raw/`
- 新建 `01-evidence/raw/<来源ID>/{meta.yaml,text.md}`，完整度分 `full` / `excerpt` / `failed` 三档；`sources/*.yaml` 增 `snapshot:` 字段指回。
- 首批落地：S004（期刊正文 2.1/2.2 与已婚段照录，excerpt）、S016（头条正文截 6401/21215，excerpt）、S014（微信反爬返回"环境异常"，**failed**，留待人工 PDF）。
- 新增 `01-evidence/raw/README.md`：只存链接等于没存；`failed` 也要建目录，把缺口变成待办。

### 新规范 `00-standards/17-storage.md`
- 六层目录按"能不能改"分层（制度/证据/数据/中间/输出/归档），一条铁律：③ 可删了重画，④ 不许手改。
- 命名规范 `<支系>-<部位>-<视角>`，四视图视角词是保留字；`out/` 顶层理由；每类文件的格式与理由（YAML/PNG/JPG/MD/HTML/SVG 各自为何）。
- 自查四处结构缺口：claims 无独立目录、原图与登记分裂（已修）、`research/` 三目录空壳、S9 缺 LICENSE 与 alt。
- 优化方向分设计／扩展性／架构三层：支系单入口、spec 与 checks 双向绑定、`out/` MANIFEST、比例表模板、画法参数库（`render-profiles`）、闸门状态机、`tools` 纯函数化、文档生成器、证据包=审查快照。

## 0.8.3 — 2026-12-01

### 换图例 02
- 原 `legend-pipeline.svg` 用的是旧口径（五格、闸门写 `G0–G1…G5–G6`、输出格写「只裁切摆放压字」），与新流程冲突，已重绘：
  - 补上 **⓪ 制度**（规范·闸门·命名·许可·伦理）做地基，六层齐全；
  - 闸门改成真实编号：①证据 `G1／G1.5`、②数据 `G1.6`、③母版 `G1.8／G1.7`、④输出 `G3`、⑤归档 版本·勘误·许可；
  - 「输出」改为「只排列过检的图，不修图」，并补一句「图未过自检，不进版式」。
- README 该节文字改为「六层结构」，并注明：这是分层图，工序看 `PIPELINE.md` 的八段图，避免两张图打架。

## 0.8.2 — 2026-12-01

### 修「图打不开」
- 图片本身与路径均正常（脚本逐条核对了 README 8 张、案例 1 张，全部 `OK`）；问题出在 Markdown 相对路径在部分预览器里不解析。
- 新增**自带内嵌图（base64）**的两个单文件预览：`docs/preview/README.html`（1.0 MB）、`docs/case/2026-12-01-heqing-dianbei-head.html`（70 KB），任何浏览器双击即开，不依赖相对路径。
- README 与案例文档顶部各加一行指路。

## 0.8.1 — 2026-12-01

### 样板实例
- 新增 `docs/case/2026-12-01-heqing-dianbei-head.md`：把甸北头饰从 S0 到 S9 完整走一遍，逐段写产出、数值、闸门判定与坑；含「八段各交出什么」总表。
- 新增 `docs/figures/png/case-dianbei-head-board.png`：一行看全「三面实拍 → 格网测量 → 骨架稿 → 四视图」。
- `README` 增「一条支系的全流程实例」一节，用甸北作样板并链到案例文档。

## 0.8.0 — 2026-12-01

### 总流程成文
- 新增 `00-standards/PIPELINE.md`（v1.0）：把一条支系拆成 **S0–S9 八段**（定边界 → 收资料 → 找实拍 → 读片与测量 → 定形制 → 定画法 → 出图 → 成图自检 → 版式组装 → 归档发布），每段写明输入、产出物与卡哪道闸；并列出「与你口述五步的对照」及三处补强（支系边界、成图自检、闭环归档）。
- 明确三段拆分：**形制（是什么）→ 画法（怎么画，参数化）→ 风格（水彩/写实/线描，只是皮）**，参数不随风格变。
- 新增流程图 `docs/figures/pipeline-v1.svg` / `png/pipeline-v1.png`（蛇形三行，闸门以红标挂在卡口）。
- `README` 硬原则重排为**七条**（原「六条」里 0 号重复、且还写着旧口径「≥2 个角度」），并加总流程入口。

## 0.7.1 — 2026-12-01

### 四视图制（在 0.7.0 三视图基础上补第四张）
- `00-standards/16-three-views.md` 升为 v2.0：由「三视图」改为「**四视图**（正／侧／背／斜侧）」，并单列「侧面怎么画」的三条易错点（平板只剩边缘、脸必须单眼楔形侧影、写法要用朝向句＋结果句＋反例）。
- `system/renderers/cards/build.py`：G1.8 校验键增加 `three_quarter`，缺一张即 `G1.8 BLOCKED`；卡面右侧改为 **2×2 四格**（正面／侧面／背面／斜侧·出图）。
- 裁切口径统一：四张均为**肩头胸像**（到胸线、双肩入画），斜侧为**加长到腰**的肩头照；统一 900×1200 三比四。
- `system/tests/smoke.sh`：G1.8 反向断言扩为两例（缺全部、只缺斜侧）。
- `00-standards/03`、`04`、`checklists`、`README` 同步为「三面拍照、四面画」；03/04 残留的「≥2 角度」旧口径一并改为「正/侧/背三面齐全」。

### 产出
- `archive/legacy/heads/heqing-dianbei-{front,side,back,three-quarter}.png`（四张 900×1200）。
- 侧面重画：不再把立式蓝板画成锥形/悬空尖角，改为「蓝板平面与脸平行 → 侧面只见红箍外缘一圈窄蓝边（约两指）」。
- 07 卡重出，右侧四格。

## 0.7.0 — 2026-11-30

### 流程重构（三面制）
- `00-standards/12-photo-first.md`：实拍门槛由「≥2 个角度」改为「**正面／侧面／背面三面必须齐全**」，缺一不得开画。
- 新增 `00-standards/16-three-views.md`：主件三视图规范（三面各看什么、命名存放、G1.8 闸）。
- `system/tools/gate.py`：G1.5 增加三面校验（角度自动归一：正/侧/背）。
- `system/renderers/cards/build.py`：photo_refs 须覆盖三面；新增 **G1.8 三视图闸**（`head_views` 三张齐全才允许出卡）。
- `00-standards/03-drawing.md`：顺序改为「实拍三面 → 形制 → 比例 → **三视图** → 人像 → 自检 → 排版」。
- `00-standards/14`、`04-review.md`、`checklists`、`README` 同步更新。

### 产出
- 甸北头饰三视图：`archive/legacy/heads/heqing-dianbei-front.png` / `-side.png` / `-back.png`（900×1120 同尺寸），分别对应 E-P012／E-P010+E-P013／E-P009。
- 07 卡右侧三枚缩略图改为「正面／侧面／背面」头饰三视图。
- 侧面视图首次呈现「折起后只见一道竖立窄边」的结构：宽约 0.1H、高约 0.7H。

## 0.6.5 — 2026-11-30

### 加入
- `00-standards/15-generative-drawing.md`：生成式作画操作规范（尺寸不交给形容词／物理关系句＋反例／参考图按视角分工／一次只改一个变量／读片分层／人像→自检→排版）。
- `00-standards/13` 硬化 H 取法：只许两耳外缘、同图内量、禁用箍宽/肩宽代用。
- `00-standards/14` 增加 A0「三层读片」前置检查。
- `checklists/figure-checklist.md` 增三条：物理关系句、尺寸来源、参考图分工。

### 变更
- `docs/lessons-2026-11-30.md` 重写为完整复盘：七次错误链 + 四条起效方法 + 每支系固定动作 + 未闭合项。

# 变更记录

## [0.1.0] - 2026-11-30
- 建立六层结构：制度 / 证据 / 数据 / 中间 / 输出 / 归档
- 落地 schema 草案与首个纵向切片（鹤庆·甸南 新娘头饰）
- 引入 era、errata、glossary、core-derived 分离、ID 规范

## 0.6.2 — 2026-11-30

### 加入
- **头肩像**：`archive/legacy/figures/b_dianbei_bust.jpg`（3/4 视角，头饰占画面上部 60%），卡面缩略图换用它，专供看头饰结构。
- **结构骨架稿生成器** `system/tools/sketch.py`：按 `proportions` 比值画正面结构线稿（扇宽 1.1H、可见高 0.34H、箍 0.3H、齿 11），比例由代码保证；产出 `02-form/drawing/_legacy/heqing-dianbei-front.png`。
- `docs/lessons-2026-11-30.md`：本轮经验与下一步打法（含"AI 不能守尺寸、改走骨架→上色"的结论）。

### 变更
- 07 卡主图改为 3/4 站姿全身（正面全身模型反复失守，暂缓），缩略图三枚＝背面圆盘／头肩像／实物平放。
- 自检记录补到 9 轮：正面全身第 5 版再次把背面圆盘画到正面（fail）；3/4 版结构成立但扇面可见宽 1.6–1.8 H（pass_with_gap，列为已知缺陷）。

## 0.6.1 — 2026-11-30

### 修复
- **正面像画错视角**：原主图把只能在背面看到的折扇圆盘贴到正面人物头上，整卡返工。正面只应出现「扇顶蓝边＋白齿＋红箍」三样。
- 正面像按成图自检四轮返工：视角错 → 蓝弧宽 1.36 H → 白齿 0.06 H → 定稿蓝弧 1.11 H、红箍 0.27 H、扇顶可见高 0.34 H。
- 排版裁切：主图 3:4 放进 660×718 画框时 cover 把扇顶裁掉，改为等比放入＋两侧补纸纹，全幅可见。

### 加入
- `00-standards/14-figure-check.md` 成图自检规范（视角可见性／成图复量比例／计数／画风四组）。
- **G1.7 成图闸**：`system/renderers/cards/build.py` 渲染前强制读 `qc/checks/<id>.yaml`，未通过或与主图不一致即拒绝出卡。
- `qc/checks/fig-heqing-dianbei-card-v1.yaml`：六轮记录（含两次比例超差与一次裁切失败）。
- `head-heqing-dianbei.yaml` 增加 `views` 段：正／背／侧三视角的可见件清单。
- `docs/postmortem/2026-11-30-heqing-dianbei-view.md`：本次错误的四条原因复盘。

### 变更
- 绘制顺序固定为：实拍 → 形制 → 比例 → 绘人像 → 自检 → 返工 → 通过后才编排图文。

## 0.5.0 — 2026-11-30

### 加入
- **甸北实拍入库 8 张**（`01-evidence/photos/heqing-dianbei/`，E-P009–E-P016）：背面佩戴 2、实物近景 1（可数褶与银簪）、正面 3、3/4 侧 1、五人合影 1、新娘合影 1；新增来源 S014（公众号实物照＋手艺人董塘秀口述）、S015（图虫组照）、S016（头条）。
- **形制按照片重建**：甸北包头不是缠头巾，而是**立式折扇冠**——深蓝布折密褶展开成扇面圆盘立于脑后、下缘白色连续锯齿、再下红毛线宽箍压额、箍上六枚银花簪、右侧红毛线穗。
- 07 卡按实拍重绘（正面倾斜扇面＋背面圆盘＋实物平放对照），状态 `reviewed`；旧文字想象版归档 `archive/rejected/2026-11-30-textonly/`。

### 变更
- `head-heqing-dianbei` 重写（11 条 claims，含照片观测句与两处文献—照片冲突）；`vest` 改为黑色圆领；`apron` 改为黑底满绣盖膝围裙；新增 `outfit-heqing-dianbei-girl`。
- errata 新增 3 条：缠头巾→折扇冠（fixed）、白蝴蝶 vs 六银簪（open）、扇形围腰 vs 满绣围裙（open）。
- `P-2026-1201-heqing-dianbei` 过 G1.5（照片 3 条 / 3 角度 / 含近景），`drawable: true`。

## 0.4.0 — 2026-11-30

### 加入
- **硬规范 `00-standards/12-photo-first.md`（实拍先行）**：动笔前须有同一支系、同一档次的 ≥3 张、≥2 角度、含关键件近景、≥1 张 A/B 级的实拍；文字只定「有哪些件」，照片定「长成什么样」；照片未拍到的部位不许补想象。
- **G1.5 实拍闸**（`system/tools/gate.py`）：照片数量、角度、近景、等级、文件与 url 逐项校验，不达即 BLOCKED。
- **出图闸**（`system/renderers/cards/build.py`）：spec 必须带 `photo_refs`（≥3、≥2 角度），否则拒绝渲染。
- `04-review.md` 增加 G1.5 一行；`03-drawing.md` 在「形制」段置顶实拍前置，禁项新增第 0 条「不凭文字想象补画面」；`01-evidence.md` 照片要求升级为数量＋角度＋等级底线。

### 变更
- 试点两张 v1 卡（07 甸北、08 甸南）**打回 `draft` + `needs_rebase`**：甸北零实拍、甸南仅 1 张侧面照；`errata` 新增「甸北整卡凭文字想象补画」一条。
- `P-2026-1201-heqing-dianbei`、`heqing-diannan-bride` 两包 `verdict.drawable` 置 false 并注明 `blocked_by`。
- `system/tests/smoke.sh` 改为「闸门必须拦住」的断言：现有包无多角度实拍，若放行即冒烟失败。
- README 三条硬原则 → 四条，样板段改为「流程试跑，卡暂时打回」。

## 0.3.0 — 2026-11-30

### 加入
- 鹤庆两支系全链路跑通（试点）：甸北从 `reviewed` 升 **`verified`**（S004 期刊 + S005 腾讯新闻，两份独立）。
- E-L002 / E-L003 **原句补齐**：`excerpts/E-L002.md`、`E-L003.md` 逐段 verbatim；`claim-sheet.md` 不再有「原句待补」。
- 部件 12 → **27**：甸北 8 类（衬衣鸡冠领 / 长衣 / 领褂一对 / 扇形黑围腰 / 宽腰大裆裤 / 绑腿 / 绣花鞋 / 银链银饰），甸南 6 类（方领衬衣 / 三扣坎肩 / 前系围腰 / 扎脚裤 / 鞋颜绣鞋 / 玉耳环）。
- 新绘 4 张（甸北少女·新娘·婚后、甸南少女），头饰特写 4 张（`archive/legacy/heads/07–10`）。
- **数据驱动出卡**：`system/renderers/cards/build.py` + `specs/*.yaml`，产出 v1 卡两张（2160×2880）：`07-heqing-dianbei`、`08-heqing-diannan`。
- 试点记录 `docs/pilot/2026-11-30-heqing.md`：五步各环节的产物、偏差与坑。

### 变更
- `outfit-heqing-dianbei-bride`：删掉无文献依据的「腰带（sash）」一层，改为 7 层并补银饰；注记改为「当晚由婆婆换已婚头饰」。
- `errata` 新增 3 条：狗牙边齿形待实拍、甸南 v1 主图 3/4 侧脸待重绘、腰带误加（已 fixed）。
- README 增「已经跑通的两条支系（v1 样板）」，现状表更新到 v0.3.0。

## 0.2.0 — 2026-11-30

### 加入
- 支系从 2 条扩到 **35 条**（L1 2 / L2 6 / L3 27），含鹤庆甸北、洱源腊坪、洱源西山·乔后、剑川金华、宾川、云龙关坪、丽江九河，以及 8 条 C 级「有差异但未录」占位（祥云、漾濞、弥渡、巍山、鹤庆六合、剑川沙溪、云龙白石、大理银桥等）。
- 头饰部件 13 条（六大卡 + 甸北 + 六个补漏支系）。
- 套装 16 条：含甸北 4 档（新娘/婚后/劳作/丧葬）、九河未婚档、剑川新娘存疑档。
- 来源 13 条（政府 4、博物馆 1、期刊 2、媒体 6），证据 19 条（文献 12 / 实拍 7）。
- 证据包 7 个，全部过 G1 闸门；`claim-sheet.md` 由组件 claims 自动生成。
- 素材入仓：v0 六卡成品（2160×2880）、首图、30 张纸色人物图、印章；设计文档 8 篇入 `docs/design/`。
- 发布台账 `archive/releases/2026-11-30-xhs-6cards/`（含 known_issues）。

### 变更
- `figures` 增加 `legacy_asset` 通道：v0 成品卡登记为 `legacy` 并标 `needs_rebase`，不当母版用。
- 甸南 base 降为 `superseded`，指向 v0 卡片，等母版重出。
- `validate.py` 增加 figures 与素材引用检查；`branches/_tree.yaml` 改为由分支文件自动生成。

### 落实
- 勘误表录入 4 条：剑川新娘口径混用（open）、云龙黑布筒、周城无垂穗、甸南厚檐。

## 0.2.1 — 2026-11-30

### 加入
- 标志 `docs/figures/brand/logo.svg`（横版）、`logo-mark.svg`（方标）、`logo-mono.svg`（单色）：一轮月＋宽檐浅顶＋一点朱。
- 三张说明图例（手写 SVG，含 2× PNG 预览）：`docs/figures/legend-card.svg`、`legend-pipeline.svg`、`legend-status.svg`。
- `00-standards/10-visual-identity.md` 补「标志」使用规则（最小尺寸、净空、颜色、禁用）。
- `system/tools/validate.py` 增加 README 图片引用存在性检查。

### 变更
- README 重排：logo 置顶 → 一句话定义 → 流水线图例 → 读卡图例 + 真实卡 → 状态图例 → 硬原则 → 现状 → 校验。

## 0.2.2 — 2026-11-30

### 变更（推翻 0.2.1 的抽象标志）
- 标志重做为**最典型的白族女子头饰**：侧面包头巾＋盘辫＋鬓边朱花，裁进朱红圆环，底部自然截断成圆章。旧「月＋宽檐帽」三版 SVG 归档到 `archive/brand/legacy-svg/`。
- 输出四种：`logo-lockup.png`（2480×760）、`logo-mark.png`、`logo-mark-transparent.png`、`logo-mono.png`。字标与中文名改为 `march-dali-costume` 为正式项目名。
- 新增 `docs/figures/branches-wall.png`：六支系头饰特写两排（3×2），取自六张 v0 卡的新娘档，源图落 `archive/legacy/heads/`。
- 图例 01 重做为真实卡版：以甸南卡为底，①② 引线标注，六条释义＋三个不。源文件 `docs/figures/legend-card.html`。
- README 重排：组合标置顶 → 六支系墙 → 流水线 → 读卡 → 状态 → 硬原则 → 现状。
- `docs/figures/brand/README.md` 记录标志含义与用法。

## 0.2.3 — 2026-11-30

### 变更（标志改为具体头饰）
- 图形换成**周城少女满月帕**：绣花环帕＋白绒线＋盘辫红绳＋右侧垂白纱。取消圆环套壳（头饰本身成环），方标改用朱线细框。旧「侧面包头巾女子」圆章版归档 `archive/brand/legacy-v1/`。
- 交付 `logo-lockup.png`（2480×800）、`logo-mark.png`（1024）、透明版、单色墨稿。
- `00-standards/10-visual-identity.md` 与 `docs/figures/brand/README.md` 同步改写，记录四件部件的出处口径。
