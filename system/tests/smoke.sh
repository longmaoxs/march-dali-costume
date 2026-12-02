#!/usr/bin/env bash
set -euo pipefail
PY=${PY:-/Users/louis/project/.venv-atlas/bin/python}
cd "$(dirname "$0")/../.."
export NO_RECORD=1   # 冒烟测试故意制造 BLOCKED，不写 qc/runs（避免假记录污染质检留痕）
$PY system/tools/validate.py

# G1.5 实拍闸：当前所有证据包都还没有「≥3 张、≥2 角度、含近景」的实拍，
# 因此闸门必须拦住。拦不住说明闸失效，冒烟即失败。
if $PY system/tools/gate.py 01-evidence/packs/heqing-diannan-bride; then
  echo "SMOKE FAIL：该包尚无多角度实拍，闸门却放行 —— G1.5 失效"
  exit 1
else
  echo "GATE BLOCKED as expected（G1.5 实拍闸生效）"
fi

echo "SMOKE OK"

# G1.7 成图闸反向断言：摘掉 figure_check 必须拒绝出卡
/Users/louis/project/.venv-atlas/bin/python - <<'PY'
import yaml, pathlib, shutil, subprocess, sys
root = pathlib.Path(".")
spec = yaml.safe_load(open("04-package/specs/watercolor/07-heqing-dianbei.yaml", encoding="utf-8"))
spec.pop("figure_check", None)
tmp = pathlib.Path("/tmp/smoke-07-nocheck.yaml")
tmp.write_text(yaml.dump(spec, allow_unicode=True, sort_keys=False), encoding="utf-8")
r = subprocess.run(["/Users/louis/project/.venv-atlas/bin/python", "system/renderers/cards/build.py", str(tmp)],
                   capture_output=True, text=True)
if r.returncode == 0 or "G1.7 BLOCKED" not in (r.stdout + r.stderr):
    print("SMOKE FAIL: G1.7 未拦住无自检的卡"); sys.exit(1)
print("GATE BLOCKED as expected（G1.7 成图闸生效）")
PY
if [ $? -ne 0 ]; then exit 1; fi
echo "SMOKE OK (2)"

# G1.8 四视图闸反向断言：摘掉 head_views 或只摘斜侧，都必须拒绝出卡
/Users/louis/project/.venv-atlas/bin/python - <<'PY'
import yaml, pathlib, subprocess, sys
spec = yaml.safe_load(open("04-package/specs/watercolor/07-heqing-dianbei.yaml", encoding="utf-8"))
cases = {"缺全部": lambda d: d.pop("head_views", None),
         "只缺斜侧": lambda d: d["head_views"].pop("three_quarter", None)}
for label, mut in cases.items():
    spec = yaml.safe_load(open("04-package/specs/watercolor/07-heqing-dianbei.yaml", encoding="utf-8"))
    mut(spec)
    tmp = pathlib.Path(f"/tmp/smoke-07-{label}.yaml"); tmp.write_text(yaml.dump(spec, allow_unicode=True, sort_keys=False), encoding="utf-8")
    r = subprocess.run(["/Users/louis/project/.venv-atlas/bin/python", "system/renderers/cards/build.py", str(tmp)], capture_output=True, text=True)
    if r.returncode == 0 or "G1.8 BLOCKED" not in (r.stdout + r.stderr):
        print(f"SMOKE FAIL: G1.8 未拦住（{label}）"); sys.exit(1)
print("GATE BLOCKED as expected（G1.8 四视图闸生效，含只缺斜侧）")
PY
if [ $? -ne 0 ]; then exit 1; fi
echo "SMOKE OK (3)"
