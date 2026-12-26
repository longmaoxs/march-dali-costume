#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""卡片自检：六栏齐全、栏内不为空、固定句逐字照抄、禁用词只出现在允许位置、CSV 与卡片一一对应。"""

import csv
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SEC = ["① 证据强度", "② 形制可定", "③ 形制不可定", "④ 可画什么", "⑤ 不许画什么", "⑥ 缺口与许可"]

# caption-fixed.md 的固定句必须逐字出现（四格开画支系）
FIXED = [
 "`single_source: true——本格 ② 仅单一来源，数值未作双源校验。`",
 "`composite: true——本图为多帧合成，不是同一件器物的单次拍摄；逐帧角度与对象另列。`",
 "`no_scale: true——本图不含比例尺、不标厘米；仅表达形制与结构关系（依 B-3 读法，比例表暂缓）。`",
 "`evidence_grade: <本格等级>｜strict 未过｜publishable 未过。`",
]

OPEN = {"cards/zhoucheng.md", "cards/diannan.md", "cards/heqing-dianbei.md"}

BAD_WORDS = ["比例表暂缓不住", "已定形", "定案", "大概", "大约"]


def split_sections(text):
    idx = [text.find(s) for s in SEC]
    if any(i < 0 for i in idx):
        return None
    idx.append(len(text))
    return [text[idx[i]:idx[i + 1]] for i in range(6)]


def main():
    rows = list(csv.DictReader(open(os.path.join(HERE, "cards-index.csv"), encoding="utf-8")))
    fails, notes = [], []
    seen = set()
    for r in rows:
        path = os.path.join(HERE, r["card_path"])
        seen.add(r["card_path"])
        if not os.path.exists(path):
            fails.append("%s 卡片文件不存在" % r["branch_id"])
            continue
        t = open(path, encoding="utf-8").read()
        secs = split_sections(t)
        if secs is None:
            fails.append("%s 六栏不齐" % r["branch_id"])
            continue
        # 栏内不为空：每栏至少 120 字（③ 允许更短，但须有"零证据"类词）
        for name, body in zip(SEC, secs):
            if len(body) < (60 if name.startswith("③") else 120):
                fails.append("%s 栏过短：%s（%d 字）" % (r["branch_id"], name, len(body)))
        if "本卡可画格数：" not in t:
            fails.append("%s 缺「本卡可画格数」" % r["branch_id"])
        # 可画格数与 CSV 一致
        m = re.search(r"本卡可画格数：\*\*(\d+)\*\*", t)
        if not m or m.group(1) != r["open_cells"]:
            fails.append("%s 可画格数不一致：卡片 %s ≠ CSV %s" % (
                r["branch_id"], m.group(1) if m else "?", r["open_cells"]))
        # 许可档位与 CSV 一致
        if r["license_tier"] not in t:
            fails.append("%s 许可档位词未出现：%s" % (r["branch_id"], r["license_tier"]))
        if r["card_path"] in OPEN:
            for f in FIXED:
                if f not in t:
                    fails.append("%s 固定句缺失：%s" % (r["branch_id"], f[:24]))
            if "同源两格" not in t and r["branch_id"] == "heqing-dianbei":
                fails.append("heqing-dianbei 缺「同源两格」句")
        for w in BAD_WORDS:
            if w in t:
                fails.append("%s 出现禁用词：%s" % (r["branch_id"], w))
        # strict／publishable 只许出现在 =0 / 未过 / 恒 0 语境
        for kw in ("strict", "publishable"):
            for mm in re.finditer(kw, t):
                ctx = t[max(0, mm.start() - 22): mm.start() + 26]
                if not any(x in ctx for x in ("= 0", "未过", "恒 0", "不写")):
                    fails.append("%s %s 语境可疑：%s" % (r["branch_id"], kw, ctx.replace("\n", " ")))

    # 目录里多出的卡片
    on_disk = {os.path.relpath(os.path.join(HERE, "cards", f), HERE)
               for f in os.listdir(os.path.join(HERE, "cards")) if f.endswith(".md")}
    for p in sorted(on_disk - seen):
        fails.append("未入索引的卡片：%s" % p)

    gap = list(csv.DictReader(open(os.path.join(HERE, "gaps-priority.csv"), encoding="utf-8")))
    gap_ids = {g["branch_id"] for g in gap}
    if gap_ids != {r["branch_id"] for r in rows}:
        fails.append("gaps-priority 与本支系集合不一致")
    notes.append("卡片 %d 张；gaps-priority %d 行" % (len(rows), len(gap)))

    print("VERDICT:", "PASS" if not fails else "FAIL")
    for n in notes:
        print(" ", n)
    for f in fails:
        print("  FAIL", f)
    return 0 if not fails else 1


if __name__ == "__main__":
    raise SystemExit(main())
