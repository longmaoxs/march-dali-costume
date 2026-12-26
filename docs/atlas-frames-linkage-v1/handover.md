# handover.md · ① 帧号挂接交接

日期 2026-12-26 ｜ 目录 `docs/atlas-frames-linkage-v1/` ｜ 净新 0 幅 ｜ strict／publishable 均 0

---

## 1 · 这轮干了什么（一句话）

把"① 全库为空"从"缺照片"改成"缺帧号"：清点 316 帧、按硬依据归并 27 组同件、把跨仓 9 帧挂上 record_id、逐格重算 51 格 ①。

## 2 · 四个数（回报用）

| 项 | 值 |
|---|---|
| 清点帧 | 326 行／**316 独立帧** |
| 同件组 | **27 组**（硬同件 20、unknown 7） |
| 正＋侧＋背齐全 | **1 组**（`OBJ-Z23B-CROWN` 周城新娘冠 Z23 组） |
| 跨仓对上 | **9 帧**（sha256 同值）；**对不上 130 帧** |
| 周城冠背向帧 | **挂上了：`Z23-26`**（641×962，本仓 `build/atlas-zhoucheng-wedding/images/Z23-26`，在册于 `figures.tsv`） |
| ① 现在 | **pass 0 ／ band 7 ／ blank 44**（原 pass 1／band 3／blank 47） |

## 3 · 三个判断，用户可能要改（都写在 `alt_reading` 列）

1. **周城冠 pass → band。** 挂上背向帧后三面齐，但同件只到"同一新人同一场婚礼"（Z23 组同组对读），未达缝线／破损／编号／同框尺；且正／背全身级、冠细部不足 400 px。若用户认"同人同场算同件可核" → 回 pass（+1 格）。
2. **周城上衣 blank → band。** 新娘红绣衣的正是 Z23-30、背是 Z23-26；另有三对器物号级正＋背（CTCCC `006125` 中年女盛装上衣／`001124` 老妇背心／`001126` 老妇长衫），硬同件但**不是新娘变体**。若认"同支系同部件他变体也算" → pass（+1 格）。
3. **band 接受"正＋背"。** B 案原文只写"正面类帧与侧面类帧同时存在"。本轮把"正＋背"也计入 band，因此周城冠／上衣／下装／鞋 4 格从 blank 变 band；不接受 → 这 4 格只能 blank（band 回到 3）。

## 4 · 两处事实更正（不是读法，建议直接采）

- **"背面帧在 atlas-r20-faces 仓"记错仓。** 该仓全仓无 `Z23` 资产；`SP-G10` 只出现在主库 dossier 与 B 案正文。真帧在本仓周城婚礼 lane。
- **B 案判冠 pass 所据"正面"是正斜。** 那是 `Z23-25`（`G10-R1`，双人正斜接亲前），不入 0°±10°；真 0° 正面是 `Z23-30`。

## 5 · 没做的事（本轮明确不做，等用户拍板）

- **没回写上游 yaml 的 `faces_refs`。** 89 个 yaml 一个字没改；24 张"图在库、`local_path` 缺失"只在本目录补记。要让照片册真正带上帧号，需要另开一次"写 yaml"任务（本轮纪律不允许）。
- **没动 B 案目录**（`docs/atlas-form-scenario-b-exec/` 只读）；重算由 B 案那边取 `one-frame-checklist.csv` 的 `c1_after`。
- **没做器物级细部测量**（冠／鞋的 400 px 可测性只是按帧级像素＋档内自注推的）。
- **没碰 round11 的 289 帧**（取景／可辨度账，不含角度带；只取兰坪 1 帧）。

## 6 · 下游怎么接

- 喂 B 案：逐格读 `one-frame-checklist.csv` → `c1_after`；要依据连 `basis`／`note`／`alt_reading` 一起读，能一次算出两种读法的结果。
- 要帧级细节：`frame-inventory.csv` 按 `referenced_by_cards` 过滤即得某格的帧集合；`face_usable≠yes` 的帧一律不许当严格面。
- 要同件链：`same-object-groups.csv` 的 `basis_type`／`basis_quote`／`caveat`；`verdict=unknown` 的 7 组**不许**拿去充 ① 的第二面。
- 要跨仓：`unmatched.md` §1 的 9 对是唯一可挂的；其余 130 帧是"号不互认"，不许据画面相似度挂。

## 7 · 复跑

```bash
cd atlas-form-pilot
python3 docs/atlas-frames-linkage-v1/build_tables.py
python3 docs/atlas-frames-linkage-v1/build_report.py
python3 docs/atlas-frames-linkage-v1/verify_viewports.py
```

WORKER_DONE: yes  0  docs/atlas-frames-linkage-v1/
