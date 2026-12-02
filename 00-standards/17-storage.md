# 17 · 存储、目录与命名

> 本规范的立场：**目录本身就是流程的产物。** 一个支系走到第几步，看文件夹就知道；一张图能不能用，看它住在哪个目录就知道。
> 违反本规范最常见的表现不是"文件丢了"，而是"素材、中间物、交付物混在一个筐里"，然后拿错了那张。

## 一、七类目录：按"能不能改"分层，而不是按"是什么文件"分层

| 层 | 目录 | 可改吗 | 里面是什么 | 判定口诀 |
|---|---|---|---|---|
| ⓪ 制度 | `00-standards/` `system/tools/` `system/tests/` `system/renderers/` `qc/rules/` | 走评审 | 规范、闸门阈值、回归断言、渲染器 | 改这里影响所有支系 |
| ① 证据 | `01-evidence/{raw,literature,oral,photos,objects,style-refs,packs}/` | 只增不改 | 原文快照、文献摘录、口述、原图、器物照、证据包 | **不可再生的，住这里** |
| ② 形制 | `02-form/{branches,sources,components,outfits,proportions,drawing,measure,subjects,bases,styles,parts-schema}` | 走闸门 | 支系定义、构件、变体、比例表、骨架、风格 | 用来驱动出图的结构化事实 |
| ③ 出图 | `03-plate/<风格>/{parts/<部件>,figure}/{full,thumb}` ＋ `index.json` | 只由脚本写 | 四视图、人像、双层缩略图、清单 | 别人会拿去用的成品 |
| ④ 封装 | `04-package/{specs,card,assets,registry}` | 只由脚本写 | 卡面 spec、卡面、hero、登记 | 拿去发布的那一层 |
| ⑤ 质检 | `qc/{checks,rules,runs,errata.yaml}` | 只增不改 | 人工自检、闸门阈值、闸门运行记录、勘误 | **"这张图过没过闸"的档案** |
| ⑥ 后台 | `archive/` `docs/` `system/` | 按规矩 | 废弃版、文档与预览、脚本 | 时间轴与工具 |

一条铁律：**②里可重画，③④里不许手改。** 手改过的成品没有可追溯链，下一轮闸门对不上，等于白画。

## 二、出图为什么分 `full/` 与 `thumb/`

`assets` 一词在所有人心里都是"素材"——可以裁、可以压、可以覆盖。四视图和卡面不是素材，是交付物：它们要进 README、进小红书、进书稿、被别人引用。放在 `archive/legacy/cards-v1/` 的后果已经发生过一次：路径一改，README 八张图全断。

```
03-plate/watercolor/
  parts/head/
    full/heqing-dianbei-head-girl-front.png      900×1200，交付与印刷用
    thumb/heqing-dianbei-head-girl-front.webp    长边 480，页面与列表用
    index.json                                   清单：支系/部件/变体/视角/两档路径
  figure/
    full/…  thumb/…  index.json
```

规则四条：

1. **`03-plate/` 里只有成品**，不放过程稿、不放参考图、不放测量图（测量图在 `02-form/measure/`，骨架在 `02-form/drawing/`）。
2. **写入权归脚本**：`system/tools/plates.py` 负责分层与缩略图，`build.py` 负责卡面。人不直接覆盖。
3. **同一张图两档尺寸必须同源**：`thumb` 只由 `full` 缩放生成，禁止单独修一张 thumb。
4. **Web 只读 `thumb`**：`docs/preview` 与未来的站点一律引用 `.webp`；`full` 留给印刷与下载。

## 三、命名：一条路径就该读出"谁、什么部位、哪个角度"

```
<branch>-<part>-<variant>-<view>.png
heqing-dianbei-head-girl-side.png
```

- `<branch>`：支系 id，与 `02-form/branches/` 一致，全小写连字符。
- `<part>`：`head` / `figure` / `card` / `block`（下装）/ `apron`（围腰）。
- `<variant>`：套装变体词（`girl` / `bride` / `married` / `labor` / `funeral`），与 `02-form/outfits/<支系>/` 的文件名一致。
- `<view>`：`front` / `side` / `back` / `three-quarter` / `bust` / `half` / `full` / `ghost`。**四视图制**下这四个词是保留字，不许换同义词（不许 `profile`、不许 `3q`）。

卡片目录里的编号前缀（`07-`）是**版面序号**，跟着 `04-package/registry/` 的登记走，不跟着支系走。序号唯一，永不复用。

反面案例（本仓库真实出现过）：`b_dianbei_front_hero.jpg`——三个 `b` 分支开头、`front_hero` 混了两个含义、`b` 到底指哪个支系要靠猜。改名的成本一分钟，猜错的成本是一整轮返工。

## 四、每类文件的格式与理由

| 内容 | 格式 | 为什么 |
|---|---|---|
| 结构化事实（支系/构件/比例/登记） | YAML | 人能 diff、能手改、能注释；比例表要写 `proxy_error` 这种带解释的字段，JSON 写不下注释 |
| 人工自检 | YAML（`qc/checks/*.yaml`） | 要和构件、比例同库同审；是"证据"，不是日志 |
| 闸门阈值 | YAML（`qc/rules/G1.x.yaml`） | 阈值只写一处，脚本读表；规范正文不写数字 |
| 闸门运行记录 | JSON（`qc/runs/**`） | 机器落盘、只增不改、可 diff；人看的摘要另在 checks |
| 出图清单 | JSON（`03-plate/**/index.json`） | 页面与脚本直接读，不必扫目录 |
| 原文快照 | `text.md` + `meta.yaml` | 纯文本可 grep、可 diff、无版权争议；`meta` 记抓取时间与完整度 |
| 原图 | JPEG/TIFF，长边 ≤ 3000 | 原始分辨率是测量的本钱，但不能失控 |
| 测量辅助 | PNG（白底格网） | 网格线要锐利，JPEG 会把线糊掉 |
| 骨架稿 | PNG | 同上，且要能跟四视图逐层比对 |
| 四视图 | PNG 900×1200（`full/`） | 统一尺寸才能拼版、才能做宽高比核对 |
| 缩略图 | WebP 长边 480（`thumb/`） | 体积约为 PNG 的 1/10，页面首屏快 |
| 卡面 | PNG 2160×2880 | 1080×1440 布局 × 2 倍缩放，小红书竖图标准 |
| 网页预览 | HTML（base64 内嵌图片） | 本地 Markdown 预览器不解析相对路径，这是唯一能让图"一定能打开"的形态 |
| 图表 | SVG 源 + PNG 导出 | SVG 可改字改色，PNG 保证任何地方都能显示 |

**一条硬规矩：图片一律进 Git，不做 LFS。** 缩略图与 `full` 同源，不额外引入一套原图；现在全库图 < 60 MB，LFS 会让 clone 变成两段式，反而提高门槛。等 `out/` 里成品超过 300 个再议，届时按 `out/` 单独走 LFS。

## 五、原文快照：只存链接等于没存

`01-evidence/raw/<来源ID>/` 三件套：

```
meta.yaml   url / title / publisher / fetched_at / method / completeness / missing / next
text.md     正文逐段照录
shot.png    首屏截图（版式、图版证据）
```

`completeness` 只有三档：`full` / `excerpt` / `failed`。**`failed` 也要建目录**——目录存在但标 `failed`，比目录不存在诚实得多；它把"这条我没拿到原文"变成一条可跟进的待办，而不是一个会被慢慢遗忘的链接。

`sources/*.yaml` 里必须有 `snapshot:` 指回它。没写 `snapshot` 的来源，G2 一律按"未存原文"处理。

甸北这条支系的实例：

| 来源 | 完整度 | 说明 |
|---|---|---|
| S004 | excerpt | 期刊网正文 2.1 / 2.2 / 已婚段已照录；缺摘要、作者、卷期 |
| S014 | failed | 微信公众号反爬，返回"环境异常"；这是头饰结构与口述的唯一来源，优先级最高，待人工 PDF/长截图 |
| S016 | excerpt | 头条正文 21215 字符，截 6401；余下段待续抓 |

## 六、自查：八步流程下真实存在的四处缺口

盘完 S0–S9 的全部落盘位置后，除本轮修的三处，还有四处结构性问题：

1. **claims 无独立目录。** 论断现在内嵌在 `components/*.yaml` 的 `claims:` 字段里，一条论断支撑几个构件、几个来源，无法反查。建议 `02-form/claims/C-xxx.yaml` + `claims-index.yaml`，因为"这个说法有几条独立来源"是 G1 的核心问题，它必须是一等公民。
2. **原图与登记分裂（本轮已修）。** 原图原在 `assets/figures/photos/<支系>/`，登记在 `01-evidence/photos/E-P0xx.yaml`，两处相隔三层目录。已迁为 `01-evidence/photos/<支系>/`，登记与影像同处。
3. **`research/` 三个目录是空壳。** `reading-notes`、`fieldwork`、`notes` 建了但没内容，且与 `01-evidence/` 职责重叠。建议合并进 `01-evidence/`（阅读笔记→`01-evidence/literature/`，田野→`01-evidence/oral/`），或明确为"私人草稿区，不进闸门"。
4. **S9 缺 LICENSE 与无障碍。** 要开源就得有 LICENSE；卡面 `img alt` 为空，等于对读屏用户关闭。

## 七、优化方向（设计 / 扩展性 / 架构）

### 设计

- **一个支系一个目录树。** 现在查甸北要看五处（branches / components / proportions / checks / out）。中期目标：`branches/heqing-dianbei/` 下挂 `photos` `components` `proportions` `checks` `out` 的软链接索引，人只认一个入口，脚本仍读原处。
- **卡片 spec 与 checks 的双向绑定。** spec 里已有 `figure_check:`，让 build.py 校验"checks 里该图的 `verdict.pass` 且 `views` 四键齐全"——现在的 G1.7/G1.8 已做到一半，缺"checks 的图路径必须等于 spec 的图路径"，防止自检的是 A、出的是 B。
- **`out/` 每支系加一张 `MANIFEST.yaml`**：列出该支系所有成品、尺寸、生成命令、依赖的 checks 与 spec、sha256。让"这张图是哪来的"永远能答。

### 扩展性

- **多角度实拍的命名约束。** 新支系进来，`01-evidence/photos/<branch>/` 必须有 `p*-front.*`、`p*-side.*`、`p*-back.*` 三类，文件名带视角词，G1.5 直接按文件名点检，不用人肉读 yaml。
- **比例表模板化。** `proportions/*.yaml` 现在字段自由生长。抽 `00-standards/templates/proportion.yaml`，固定 `unit / px_per_H / 各构件比值 / proxy_error / gaps`，新支系填空即可，也让跨支系横向比较成为可能（"甸北 1.50H vs 甸南 ?"）。
- **画法库。** `drawing_params` 里的 `fan_folds_visible: 26`、`teeth_count: 11` 这类"画几道褶"的数字，本质是可复用的画法参数。抽 `02-form/render-profiles/*.yaml`（`fan-crown-26`、`flat-band`…），同形制支系复用，避免每支系重调一遍。
- **语言字段。** 若要出双语书稿，`title` / `desc` 现在单语。YAML 里留 `title_en:`、`desc_en:` 空位，等到真要出书再填，比事后翻译重建省事。

### 架构

- **闸门从"脚本"升级为"状态机"。** `00-standards/PIPELINE.md` 的 S0–S9 + 六闸现在是文档约定；把它落成 `02-form/state/<branch>.yaml`（`stage: S6`、`gates: {G1: pass, G1.5: blocked}`），`build.py` 读状态而不是读人脑。这样"这个支系能不能出图"变成一次查询。
- **`system/tools/` 只做纯函数，`system/renderers/` 只做呈现。** 现在 `build.py` 同时管找图、拼 HTML、起 Chrome、截图、落盘。中期拆成 `resolve.py`（图与路径解析）、`compose.py`（HTML）、`shoot.py`（渲染），任一段可测、可换。
- **一切"人能读的入口"由一个生成器产出。** README、案例文档、自包含 HTML 现在三处手写路径，断了三次。目标：`system/tools/docgen.py` 从 `04-package/registry/` 与 `out/` 的 MANIFEST 生成这三份，人不动手写路径。
- **证据包的边界 = 一次审查的范围。** `01-evidence/packs/P-<date>-<branch>/` 现在是清单；让它同时承载"这一轮闸门的输入快照"（哪些照片、哪些来源、哪些 checks），闸门结果可复现。

## 八、还欠的事项（写在规范里，别写在脑子里）

- `02-form/sources/S014.yaml` 的 `published_at: 待补`。
- `errata` 三条 open：绣四只白蝴蝶 vs 六银簪、扇形围腰＋彩毛线把手 vs 满绣盖膝围裙、背面 1.16H vs 正面 1.50H 的差异解释。
- 甸南只有一张侧照，G1.5 必然 BLOCKED——补拍前不许出图。
- 甸北四视图成图仍偏大 1.3–1.4 倍（`checks` 的 gaps）——下一步走"骨架稿锁比例再上色"，不靠形容词压尺寸。
- `archive/legacy/heads/` 里另有 10 个旧支系 v0 头图未迁 `out/`：等它们各自过 G1.7/G1.8 再迁，避免把不合格品搬进交付目录。
