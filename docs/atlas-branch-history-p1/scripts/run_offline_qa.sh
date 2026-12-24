#!/bin/sh
# 断网双视口（1280 / 390）离线验收。
# 依赖：ego-browser、python3。
# 产物：offline-qa.json（本目录）；截图写入 ../../build/atlas-branch-history-p1-qa/（Git 忽略目录）。
set -eu
HERE="$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)"
QA_DIR="${HERE}/../../build/atlas-branch-history-p1-qa"
mkdir -p "$QA_DIR"
RUNNER="${QA_DIR}/runner.js"
OUT_JSON="${HERE}/offline-qa.json"
python3 - "$HERE" "$QA_DIR" "$OUT_JSON" "$RUNNER" <<'PY'
import json, sys
base, qa, out_json, out = sys.argv[1:5]
with open(out, "w", encoding="utf-8") as fh:
    fh.write("const baseDir = " + json.dumps(base) + ";\n")
    fh.write("const qaDir = " + json.dumps(qa) + ";\n")
    fh.write("const outJson = " + json.dumps(out_json) + ";\n")
    fh.write(open(base + "/scripts/offline_qa.js", encoding="utf-8").read())
PY
ego-browser nodejs < "$RUNNER"
python3 - "$OUT_JSON" <<'PY'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
print("offline-qa ok:", d.get("ok"), "| failures:", d.get("failures"))
for c in d["checks"]:
    print(f"  {c['viewport']}px: entries={c['entries']} visible={c['visibleEntries']} externalLinks={c['externalLinks']} externalResources={c['externalResources']} images={c['images']} broken={c['brokenImages']} overflow={c['overflow']} onLine={c['onLine']} shotsJson={c['shotsJsonOk']}({c['shotsJsonCount']})")
it = d["interaction"]
print("  interaction:", {k: it[k] for k in ("total", "tierShiLiao", "branchZhoucheng", "queryFenghuang", "afterReset")})
sys.exit(0 if d.get("ok") else 1)
PY
