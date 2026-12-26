# 交接（handover）

**轮次**：R20 专路｜**主题**：昆明沙朗（西翥）白族——域外支系的服饰与白语“把被”
**日期**：2026-12-26｜**分支**：`longmaoxs/jinhua-lane-gov`｜**目录**：`docs/atlas-collection-r20-kunming-sharang/`

## 一、本轮做了什么

1. 把上一轮（`atlas-collection-r20-carrier` 背被／背扇）里“跨区对照”的沙朗，升为一支独立的**域外支系**档案：定位与人口、迁徙四说（逐条抄原文）、服饰 23 个部件、与大理 15 项逐件对照、白语词表 6 条、影像 11 帧。
2. 落实了“**把被四段 ↔ 大理四段**”的一对一对位：芯↔心（同）、档头↔盖帕（部分同：功能同、结构不同）、背带↔手（部分同）、**底↔脚（尾）对不上**、毛毡夹层↔棕毡（部分同）。结论是“三对一缺一多”，把被是层叠结构，不是分段结构。
3. 复核了 r19 与 r20-carrier 的 5 条既有说法（`review.csv`），其中两条需要改口径：F05-05 不是“平头围腰”而是男用绣包；“沙朗只取典籍作文本依据、无成衣图”不确。
4. 双视口验收通过（1280 scrollWidth=1280、390 scrollWidth=390，溢出元素 0），报告页与截图落盘。

## 二、结论要记住的四句

- 沙朗是白族，**但它的服饰不能拿来当大理的注脚**：把被与大理背扇同源（四要素齐备、硬衬同用毡），却不同型。
- **“把被”这套词是白语**（5 条 + 地名旁证 1 条），这是文化归属的强证据；但它证明不了“从大理哪一支来、哪一年来”。
- 迁徙有**四说**（南诏 794／元代分批／明初沐随／姓氏分时口碑），只有“元代分批”带证据链；四说全部只登记为文献说。
- 文本极全、影像极少：主文本一段话写完一位妇女从头到脚，但全网只有 3 帧达门槛的实拍。

## 三、仍是缺口（下一轮可接）

1. **把被实物只有 1 件**（同一张图的多落点）。需要有第二件、第三件来验证“底用蓝色棉布 vs 实物黑地”的矛盾，以及背带中段的四叶草是否通体。
2. **头饰只有侧背面与正面各一帧**（张菊芳），挑花十字的完整图案无特写；蓝头巾的包法无图解。
3. **男装只有一只绣包**，无成衣；原文提到男用绣包但未写男装形制。
4. **白语标音为零**。若能找到昆明西山白语的记音材料（王锋 2001 原文、地方志语言卷），可考虑补音；在此之前 5 条一律 `unknown`，不得据大理某点补音。
5. **“沙朗”地名＝白语“三浪”**这条只有区融媒与街道文旅口径，学术侧未见专文；可另找语言学者论述。
6. `photos.csv` 的 P-K05／P-K07／P-K10 三帧未达门槛，若日后出现更大原图，按“同图升版”处理，净新仍为 0。

## 四、本轮纪律复述

- strict＝0、publishable＝0；只用 `evidence_grade`；无 A 级。
- 只计净新 3 帧；同图 5 帧（含 3 帧升版）、未达门槛 3 帧均计 0；400px 门槛未放宽。
- 未推送远端（仅本地提交，与兄弟轮一致）、未联系机构、未登录、未绕墙。
- 迁徙传说与形制证据分列：前者只在 `branch-profile.csv` 的族源说行，后者只在 `parts.csv`／`vs-dali.csv`。

## 五、回执投递说明（与 r20-carrier 同一问题）

本轮 `worker_done` 未能通过 CLI 投递给协调者，三条路径均被拒，原因与结论如下：

- `--from orca_session_id:a83cd931-...` → `error: consumer_fenced: This caller is agent session d7779c7f-... and cannot act as orca_session_id:a83cd931-...`（本进程被识别为协调者会话，不能冒充 worker 会话发送）。
- 省略 `--from`、默认收件人 → `error: runtime_error: You are already in that chat; nothing was sent`（worker 与协调者落在同一个 chat：`chat:d7779c7f-...` 即 Home Chat，`orca bot chats` 可复核）。
- `task-update --note`（passive 进度）→ `error: forbidden: Coordinators cannot set worker progress notes`（同一身份判定）。

因此本轮结果以 **本 handover 文件末尾的 `WORKER_DONE` 行 + 三次 git 提交**为准，协调者可按 `git log --oneline -3` 与 `handover.md` 取回。下一次若需正常回执，需让 worker 落在独立 chat（`--chat <id>` 或 `--chat new`）后再派发。

WORKER_DONE: yes  3  docs/atlas-collection-r20-kunming-sharang
