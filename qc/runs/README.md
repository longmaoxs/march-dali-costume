# qc/runs · 闸门运行记录

**用途**：每次 `gate.py` / `build.py` 执行自动落盘一份 JSON（`qc/runs/<packs|cards>/<对象>/<YYYYMMDD-HHMMSS>.json`），记录跑了哪几条规则、每条 PASS/BLOCKED、失败原因原文。

**谁写 / 规矩**：只有脚本写，人不手填、不手改。`system/tests/smoke.sh` 故意制造 BLOCKED，它设 `NO_RECORD=1`，不落盘（避免假记录污染）。

**为什么留着**：这是「质检留痕」的原始证据链——某张卡是什么时候、过没过闸、因什么被拦，可回溯；也是 `qc/checks/`（人工自检）之外的机器侧记录。

**上一站与下一站**：上一站：闸门脚本执行。下一站：`qc/checks/` 人工自检、`ERRATA.md` 复盘。

保留策略：全部入库（体积小，纯文本）；一个对象同一天的多次运行各自成文件，靠 git 看历史。
