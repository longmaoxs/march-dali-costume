# -*- coding: utf-8 -*-
"""R22 自检：行数、12 格覆盖、等级取值、禁用词、底册未改。"""
import csv, os, subprocess, sys

D = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(D, "..", ".."))
ok = True


def chk(cond, msg):
    global ok
    print(("PASS  " if cond else "FAIL  ") + msg)
    ok = ok and bool(cond)


sent = list(csv.DictReader(open(os.path.join(D, "sentences.csv"), encoding="utf-8")))
nf = list(csv.DictReader(open(os.path.join(D, "not-found.csv"), encoding="utf-8")))
src = list(csv.DictReader(open(os.path.join(D, "sources.csv"), encoding="utf-8")))

chk(len(sent) == 12, f"sentences.csv 行数 = {len(sent)}（应 12，每格一行）")
chk(len(nf) == 12, f"not-found.csv 行数 = {len(nf)}（应 12，每格一行）")
chk(len(src) == 4, f"sources.csv 行数 = {len(src)}")

# 12 格 = master-parts.csv 里 可定级别 == 只有名 的全部行
mp = list(csv.DictReader(open(os.path.join(ROOT, "docs/atlas-form-master-v1/master-parts.csv"), encoding="utf-8-sig")))
only = [r["cell_no"] for r in mp if r["可定级别"] == "只有名"]
mine = [r["cell_no"] for r in sent]
chk(set(mine) <= set(only), f"12 格全部落在底册「只有名」集合内（底册共 {len(only)} 格，本任务锁定头帕 7＋鞋履 5）")
left = sorted(set(only) - set(mine))
part_of = {r["cell_no"]: r["部件"] for r in mp}
chk(all(part_of[c] not in ("头帕", "鞋履") for c in left),
    "未覆盖的「只有名」格均属其他部件（不越界）：" + "、".join(f"{c}（{part_of[c]}）" for c in left))

chk(sorted(r["cell_no"] for r in nf) == sorted(r["cell_no"] for r in sent), "not-found 与 sentences 格号集合一致")

hit = [r for r in sent if r["grade"]]
chk(len(hit) == 4, f"成格数 = {len(hit)}")
for r in hit:
    chk(bool(r["原句逐字"] and r["URL"] and r["抓取日"] and r["命中要素"] and r["缺的要素"]),
        f'{r["cell_no"]} 四栏齐备（原句/URL/抓取日/命中要素/缺的要素）')
print("      成格：", "、".join(r["cell_no"] for r in hit))

for r in sent:
    chk(r["grade"] in ("A", "B", "C", "D", ""), f'{r["cell_no"]} grade 取值合法 = {r["grade"] or "空（0 格）"}')
    if not r["grade"]:
        chk(r["原句逐字"] == "" and r["URL"] == "", f'{r["cell_no"]} 0 格未塞入任何原句/URL')

# 禁用词：不得出现 strict / publishable 作为等级
alls = open(os.path.join(D, "sentences.csv"), encoding="utf-8").read().lower()
chk("strict" not in alls and "publishable" not in alls, "sentences.csv 内无 strict／publishable 字样")

# URL 与 grade 一一对应
for r in hit:
    chk(r["URL"].startswith("http"), f'{r["cell_no"]} URL 为 http(s)：{r["URL"][:48]}…')

# 底册未改
diff = subprocess.run(["git", "-C", ROOT, "status", "--porcelain", "--",
                       "docs/atlas-form-master-v1", "docs/atlas-part-headwrap-v1",
                       "docs/atlas-part-footwear-v1", "02-form"],
                      capture_output=True, text=True).stdout.strip()
chk(diff == "", "底册与五册目录 git 无改动" + ("" if diff == "" else "：" + diff))

print("\nRESULT:", "ALL PASS" if ok else "HAS FAIL")
sys.exit(0 if ok else 1)
