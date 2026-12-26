# -*- coding: utf-8 -*-
"""原句回查：把 headwrap-evidence.csv 里每条「原文摘录」拿回仓库原文里找一遍。

做法：从每条原句中部取 12 个连续汉字作指纹，在全库 md／yaml／csv／txt 里搜。
找不到的不一定错（可能是从 02-form 台账转述、或原句在未落盘页面），但必须逐条解释。
"""
import csv
import os
import re

D = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(D, "..", ".."))

blob = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in (".git", "node_modules", "report", ".venv")]
    for fn in filenames:
        if fn.rsplit(".", 1)[-1].lower() not in ("md", "yaml", "yml", "csv", "txt", "json"):
            continue
        p = os.path.join(dirpath, fn)
        try:
            blob.append(open(p, encoding="utf-8", errors="ignore").read())
        except OSError:
            pass
BLOB = re.sub(r"[^\u4e00-\u9fff]", "", "\n".join(blob))
print("扫描文本量：%.1f MB（已剔除非汉字，便于跨标点比对）" % (len(BLOB.encode()) / 1e6))


def fp(q, n=12):
    """取中部 n 个汉字作指纹（去标点）。"""
    han = re.sub(r"[^\u4e00-\u9fff]", "", q)
    if len(han) <= n:
        return han
    mid = max(0, (len(han) - n) // 2)
    return han[mid:mid + n]


rows = list(csv.DictReader(open(os.path.join(D, "headwrap-evidence.csv"), encoding="utf-8-sig")))
miss = []
hit = 0
for r in rows:
    if r["quote_kind"] != "原文摘录":
        continue
    q = r["quote_verbatim"]
    f = fp(q)
    if f and f in BLOB:
        hit += 1
    else:
        miss.append((r["ew_id"], r["branch_zh"], f, q[:40]))

print("原文摘录条目：", len([r for r in rows if r["quote_kind"] == "原文摘录"]))
print("指纹命中仓库原文：", hit)
print("未命中：", len(miss))
for m in miss:
    print("  ", m[0], m[1], "│指纹:", m[2], "│句首:", m[3])
