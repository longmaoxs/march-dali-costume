# r19 验收记录

验收时间：2026-12-25。全部为本机离线核验，未推送、未联系任何机构、未登录、未绕墙。

## 1. 台账自洽

| 检查项 | 方法 | 结果 |
| --- | --- | --- |
| 记录数 | `evidence.csv` 行数 − 表头 | **16** |
| 帧号连续 | 校验 `R19-001 … R19-016` 严格升序无缺号 | 通过 |
| sha256 唯一 | 16 条 sha256 去重计数 | 16（无重复） |
| dHash 唯一 | 16 条 `sha_dhash` 去重计数 | 16（无重复） |
| 覆盖矩阵合计 | `coverage.csv` 的 `images_added` 求和 | **16**，与 evidence 行数一致 |
| 口径字段 | `strict_delta` / `publishable_delta` 取值集合 | 均为 `{0}`，全 0 |
| decision | `decision` 取值集合 | 均为 `admitted` |
| 缺失字段 | `gender` / `age` / `marital_status` 空值扫描 | 无空值（未注明处统一写“未注”） |
| 矩阵规模 | `coverage.csv` 行数 | 96 = 12 村/会场 × 8 场合 |
| 最低分辨率 | `pixel_size` 长边最小值 | 550px（R19-013 火把节，竖幅 550×367；来源图最大可得尺寸） |
| 字段完整 | `evidence.csv` 列数 | 51 列（47 基础 + strict_delta / publishable_delta / evidence_grade / grade_basis） |

## 2. 判重复核

- 基线：`evidence/cache/atlas-collection-r19-shaxi-salt-road/baseline.json`，**18,123 sha / 14,864 dHash**，由 `atlas-index-v2b/image-ledger.csv` + r18 `baseline.json` + 全部兄弟轮 `evidence.csv` 的 sha256/`sha_dhash` 列 + r18 `admitted.json` 合成。
- 16 帧全部 `verdict = nondup`，且这 16 个 sha256、16 个 dHash 与基线集合无交集（生成时逐条比对，`dedup.csv` 中这 16 行为“净新·入册”）。
- 复核性反例（证明判重有效，非盲信）：新浪博客《面面观》23 张全 `dup-sha`；云南网象图乡 11 张全 `dup-sha`（含 2500px 织布妇女）；浙江理工采风展 7 张全 `dup-sha`；新华社同组稿在中国青年网、光明网、人民网的转载帧全部 `dup-sha` 或 `dup-dhash`。

## 3. 逐图目视复核

- 16 张缩略图拼为 4×4 联系表逐格目视，与 `evidence.csv` 中的 `parts` / `detail_review` / `caption` 逐条对齐，未发现图与文错配。
- 逐帧确认要点：R19-001/002 为同一人物何先会两组动作（整理成品／现场制作），配红衣孩童；R19-003 蓝色整套舞服＋围腰下垂白色挑花飘带；R19-004 “福”字影壁前织毛衣，围腰大红挑花；R19-006 头帕为黑底白花多层，耳饰与银饰可见；R19-010 五人持铜钹与小鼓，头帕多层黑底白花＋红蓝领褂＋黑底白点围腰＋挑花飘带；R19-013 两列列队、身后纸扎升斗与彩旗；R19-014 羊皮毛褂毛面朝外、背景为背盐线描壁画；R19-015 白羊皮褂＋蓝上衣＋白围裙＋黑布头帕，为涂红孩童整理头帕。
- R19-014 性别为画面可判（短发男性面孔），非据姓名推断；其余记录一律“未注”。

## 4. 双视口验收（1280 / 390）

| 视口 | 验收壳 | 截图 | 结果 |
| --- | --- | --- | --- |
| 1280 | `report/_v1280.html`（iframe 1280×2400） | `report/acceptance/v1280-top.png`、`report/acceptance/v1280-tables.png` | 版心 1180px 居中；KPI 卡 7 列自适应、卡片两栏（图 260px + 文本）；表格列不挤压，行高正常 |
| 390 | `report/_v390.html`（iframe 390×2400） | `report/acceptance/v390-top.png` | KPI 折为 2 列；卡片改为单栏（图在上、文在下）；表格进入横向滚动容器（`.tw`），页面本身无横向溢出；标题与正文均不截断 |
| gap 定位 | `report/_v_gaps.html` | — | 可直达报告内 gap 段落 |

截图方法：`"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu --hide-scrollbars --window-size=… --screenshot=…`。

> 说明：直接以 `--window-size=390` 截图时，Chrome 无头模式存在最小窗口宽度限制，会把页面渲染到约 500px 宽再裁切，导致右侧被切；因此 390 视口统一经由 `_v390.html` 的 390px iframe 渲染后截图，这才是真实的 390 CSS 像素视口。

## 5. 结构与可读性

- `report/index.html` 为离线单文件（内联 CSS，无外链、无 JS 依赖），缩略图走相对路径 `thumbs/`，可整目录拷走离线打开。
- 表格全部包在 `.tw` 滚动容器内：宽视口铺满，窄视口横向滚动，避免整页横向溢出。
- 缩略图 16 张，长边 ≤900px，总量 1.7MB，报告目录合计 5.5MB。

## 6. 纪律项

- 未 `git push`；仅本地 commit（共 4 次：七表 / 行尾修正 / evidence+coverage+gap / 报告与文档）。
- 未联系任何机构、作者或权利人；未申请任何授权。
- 未登录任何站点；未使用代理、镜像或任何方式绕过付费墙／反爬限制。头条 `m.toutiao.com` 的 JS 壳页按“受阻”记录并放弃，未做规避。
- 未绘图：本目录不含任何形制图、示意图、纹样复原图。
