#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."

if [[ -n "${PY:-}" ]]; then
  PYTHON="$PY"
else
  PYTHON=python3
  if ! "$PYTHON" -c 'import yaml' >/dev/null 2>&1; then
    for candidate in "$PWD/.venv/bin/python" "$PWD/.venv-atlas/bin/python" "$PWD/../.venv-atlas/bin/python"; do
      if [[ -x "$candidate" ]] && "$candidate" -c 'import yaml' >/dev/null 2>&1; then
        PYTHON="$candidate"
        break
      fi
    done
  fi
fi

if ! "$PYTHON" -c 'import yaml' >/dev/null 2>&1; then
  echo "SMOKE FAIL：$PYTHON 缺 PyYAML；请设置 PY=<python> 或安装 system/requirements.txt" >&2
  exit 1
fi

TMP_DIR=$(mktemp -d)
trap 'rm -rf "$TMP_DIR"' EXIT
export NO_RECORD=1

"$PYTHON" system/tools/validate.py

# 严格 schema：必填字段缺失必须退出 2 并报 ERROR，不能只给 WARN 后放行。
STRICT_ROOT="$TMP_DIR/strict-schema"
"$PYTHON" - "$STRICT_ROOT" <<'PY'
import pathlib
import sys

import yaml

root = pathlib.Path(sys.argv[1])
photos = root / "01-evidence/photos"
photos.mkdir(parents=True)
source = pathlib.Path("01-evidence/photos/E-P009.yaml")
photo = yaml.safe_load(source.read_text(encoding="utf-8"))
photo.pop("distance")
(photos / source.name).write_text(
    yaml.safe_dump(photo, allow_unicode=True, sort_keys=False),
    encoding="utf-8",
)
PY
set +e
ATLAS_ROOT="$STRICT_ROOT" "$PYTHON" system/tools/validate.py >"$TMP_DIR/validate-missing.log" 2>&1
code=$?
set -e
if [[ $code -ne 2 ]]; then
  echo "SMOKE FAIL：实拍缺必填字段应退出 2，实际 $code" >&2
  cat "$TMP_DIR/validate-missing.log" >&2
  exit 1
fi
if ! grep -Fq 'ERROR' "$TMP_DIR/validate-missing.log" || ! grep -Fq 'distance' "$TMP_DIR/validate-missing.log"; then
  echo "SMOKE FAIL：实拍缺必填字段没有成为 ERROR" >&2
  cat "$TMP_DIR/validate-missing.log" >&2
  exit 1
fi

# 来源链：缺失来源、未回挂、A 级综合/无 URL、套装假来源都必须是 ERROR。
LINK_ROOT="$TMP_DIR/strict-sources"
"$PYTHON" - "$LINK_ROOT" <<'PY'
import pathlib
import sys

import yaml

root = pathlib.Path(sys.argv[1])
for path in (
    root / "02-form/sources",
    root / "01-evidence/literature",
    root / "02-form/outfits/test",
):
    path.mkdir(parents=True, exist_ok=True)

source = {
    "id": "S900",
    "kind": "composite",
    "title": "invalid source",
    "grade": "A",
    "url": "unresolved",
    "composite": True,
    "evidence": ["E-L900"],
}
(root / "02-form/sources/S900.yaml").write_text(
    yaml.safe_dump(source, allow_unicode=True, sort_keys=False), encoding="utf-8"
)
literature = {
    "id": "E-L900",
    "type": "literature",
    "source": "S999",
    "grade": "B",
    "locator": "",
    "excerpt": "excerpts/E-L900.md",
}
(root / "01-evidence/literature/E-L900.yaml").write_text(
    yaml.safe_dump(literature, allow_unicode=True, sort_keys=False), encoding="utf-8"
)
outfit = {
    "id": "outfit-test",
    "branch": "missing-branch",
    "gender": "women",
    "occasion": "daily",
    "lifecycle": "married",
    "layers": [],
    "sources": ["S998"],
}
(root / "02-form/outfits/test/outfit.yaml").write_text(
    yaml.safe_dump(outfit, allow_unicode=True, sort_keys=False), encoding="utf-8"
)
PY
set +e
ATLAS_ROOT="$LINK_ROOT" "$PYTHON" system/tools/validate.py >"$TMP_DIR/validate-sources.log" 2>&1
code=$?
set -e
if [[ $code -ne 2 ]]; then
  echo "SMOKE FAIL：来源链错误应退出 2，实际 $code" >&2
  cat "$TMP_DIR/validate-sources.log" >&2
  exit 1
fi
for needle in \
  'source=S999 未登记' \
  'composite=true 的来源不得标 A 级' \
  'url=unresolved 的来源不得标 A 级' \
  'sources 引用的 S998 未登记' \
  '文献缺有效 locator'; do
  if ! grep -Fq "$needle" "$TMP_DIR/validate-sources.log"; then
    echo "SMOKE FAIL：来源校验漏掉「${needle}」" >&2
    cat "$TMP_DIR/validate-sources.log" >&2
    exit 1
  fi
done
if grep -Fq 'Traceback' "$TMP_DIR/validate-sources.log"; then
  echo "SMOKE FAIL：来源校验出现 traceback" >&2
  cat "$TMP_DIR/validate-sources.log" >&2
  exit 1
fi

# 覆盖矩阵：三支系输出必须稳定，实际缺口不能被包装成 PASS。
set +e
"$PYTHON" system/tools/evidence_matrix.py --json >"$TMP_DIR/evidence-matrix-1.json"
code1=$?
"$PYTHON" system/tools/evidence_matrix.py --json >"$TMP_DIR/evidence-matrix-2.json"
code2=$?
set -e
if [[ $code1 -ne 10 || $code2 -ne 10 ]]; then
  echo "SMOKE FAIL：三支系当前有覆盖缺口，矩阵应退出 10，实际 $code1/$code2" >&2
  exit 1
fi
cmp -s "$TMP_DIR/evidence-matrix-1.json" "$TMP_DIR/evidence-matrix-2.json"
"$PYTHON" - "$TMP_DIR/evidence-matrix-1.json" <<'PY'
import json
import pathlib
import sys

matrix = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
expected = {"heqing-dianbei", "heqing-diannan", "dali-zhoucheng"}
if set(matrix["branches"]) != expected:
    raise SystemExit(f"SMOKE FAIL：矩阵支系不稳定：{sorted(matrix['branches'])}")
if matrix["diagnostics"]["errors"]:
    raise SystemExit(f"SMOKE FAIL：当前证据出现结构错误：{matrix['diagnostics']['errors']}")
for branch, data in matrix["branches"].items():
    gaps = data["g1_5b"]["gaps"]
    if gaps["total"] <= 0 or gaps["redistributable"] <= 0:
        raise SystemExit(f"SMOKE FAIL：{branch} 的现实缺口没有被如实输出：{gaps}")
if not matrix["branches"]["heqing-diannan"]["angle"]["missing"]:
    raise SystemExit("SMOKE FAIL：甸南未被识别出缺角度")
if not matrix["branches"]["dali-zhoucheng"]["angle"]["missing"]:
    raise SystemExit("SMOKE FAIL：周城未被识别出缺角度")
print("SMOKE OK：三支系覆盖矩阵稳定输出现实缺口")
PY

# 重复 phash 与未知照片引用必须成为数据完整性 ERROR，而不是被静默计数。
MATRIX_ROOT="$TMP_DIR/matrix-integrity"
"$PYTHON" - "$MATRIX_ROOT" <<'PY'
import pathlib
import sys

import yaml

root = pathlib.Path(sys.argv[1])
(root / "qc/rules").mkdir(parents=True)
(root / "01-evidence/photos").mkdir(parents=True)
(root / "01-evidence/packs/unknown-pack").mkdir(parents=True)
source_rule = pathlib.Path("qc/rules/G1.5b.yaml")
(root / "qc/rules/G1.5b.yaml").write_text(source_rule.read_text(encoding="utf-8"), encoding="utf-8")

photos = []
for name in ("E-P009.yaml", "E-P010.yaml"):
    source = pathlib.Path("01-evidence/photos") / name
    data = yaml.safe_load(source.read_text(encoding="utf-8"))
    (root / "01-evidence/photos" / name).write_text(
        yaml.safe_dump(data, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )
    photos.append(data)
photos[1]["phash"] = photos[0]["phash"]
(root / "01-evidence/photos/E-P010.yaml").write_text(
    yaml.safe_dump(photos[1], allow_unicode=True, sort_keys=False),
    encoding="utf-8",
)

pack = {
    "pack": "unknown-pack",
    "branch": "heqing-dianbei",
    "photos": ["E-P999"],
}
(root / "01-evidence/packs/unknown-pack/pack.yaml").write_text(
    yaml.safe_dump(pack, allow_unicode=True, sort_keys=False),
    encoding="utf-8",
)
PY
set +e
"$PYTHON" system/tools/evidence_matrix.py --root "$MATRIX_ROOT" --branch heqing-dianbei --json >"$TMP_DIR/matrix-integrity.json" 2>"$TMP_DIR/matrix-integrity.err"
code=$?
set -e
if [[ $code -ne 2 ]]; then
  echo "SMOKE FAIL：矩阵完整性错误应退出 2，实际 $code" >&2
  cat "$TMP_DIR/matrix-integrity.err" >&2
  exit 1
fi
"$PYTHON" - "$TMP_DIR/matrix-integrity.json" <<'PY'
import json
import pathlib
import sys

matrix = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
codes = {item["code"] for item in matrix["diagnostics"]["errors"]}
if not {"duplicate_phash", "unknown_photo_ref"} <= codes:
    raise SystemExit(f"SMOKE FAIL：矩阵没有识别重复 phash/未知照片：{sorted(codes)}")
print("SMOKE OK：矩阵识别重复 phash 与未知照片引用")
PY

# 正向控制：用显式 drawable=true 的临时副本验证完整通过路径。
# 真实证据包的 drawable 必须反映当前证据状态，不能为了冒烟测试被强行置真。
PASS_PACK_DIR="$TMP_DIR/positive/P-2026-1201-heqing-dianbei"
mkdir -p "$PASS_PACK_DIR"
cp 01-evidence/packs/P-2026-1201-heqing-dianbei/claim-sheet.md "$PASS_PACK_DIR/claim-sheet.md"
"$PYTHON" - "$PASS_PACK_DIR" <<'PY'
import pathlib
import sys

import yaml

source = pathlib.Path("01-evidence/packs/P-2026-1201-heqing-dianbei/pack.yaml")
target = pathlib.Path(sys.argv[1]) / "pack.yaml"
pack = yaml.safe_load(source.read_text(encoding="utf-8"))
pack.setdefault("verdict", {})["drawable"] = True
target.write_text(yaml.safe_dump(pack, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY
set +e
"$PYTHON" system/tools/gate.py "$PASS_PACK_DIR" >"$TMP_DIR/gate-pass.log" 2>&1
code=$?
set -e
if [[ $code -ne 0 ]]; then
  echo "SMOKE FAIL：合格证据包应退出 0，实际 $code" >&2
  cat "$TMP_DIR/gate-pass.log" >&2
  exit 1
fi
if ! grep -Fq '[G1.5] PASS' "$TMP_DIR/gate-pass.log"; then
  echo "SMOKE FAIL：合格证据包没有通过 G1.5" >&2
  cat "$TMP_DIR/gate-pass.log" >&2
  exit 1
fi
if grep -Fq 'Traceback' "$TMP_DIR/gate-pass.log"; then
  echo "SMOKE FAIL：合格证据包出现 traceback" >&2
  cat "$TMP_DIR/gate-pass.log" >&2
  exit 1
fi

# 反向控制：业务 BLOCKED 必须是退出码 10，且有明确规则结果。
set +e
"$PYTHON" system/tools/gate.py 01-evidence/packs/heqing-diannan-bride >"$TMP_DIR/gate-blocked.log" 2>&1
code=$?
set -e
if [[ $code -ne 10 ]]; then
  echo "SMOKE FAIL：业务 BLOCKED 应退出 10，实际 $code" >&2
  cat "$TMP_DIR/gate-blocked.log" >&2
  exit 1
fi
if ! grep -Fq '[G1.5] BLOCKED' "$TMP_DIR/gate-blocked.log"; then
  echo "SMOKE FAIL：甸南反例没有触发 G1.5 BLOCKED" >&2
  cat "$TMP_DIR/gate-blocked.log" >&2
  exit 1
fi
if grep -Fq 'Traceback' "$TMP_DIR/gate-blocked.log"; then
  echo "SMOKE FAIL：业务 BLOCKED 中出现 traceback" >&2
  cat "$TMP_DIR/gate-blocked.log" >&2
  exit 1
fi

# 输入结构错误：非法照片条目必须退出 2，不能伪装成业务 BLOCKED。
"$PYTHON" - "$TMP_DIR/invalid-photo" <<'PY'
import pathlib
import sys
import yaml

source = pathlib.Path("01-evidence/packs/P-2026-1201-heqing-dianbei/pack.yaml")
pack = yaml.safe_load(source.read_text(encoding="utf-8"))
pack["photos"] = [{"angle": "正面"}]
target = pathlib.Path(sys.argv[1])
target.mkdir(parents=True, exist_ok=True)
(target / "pack.yaml").write_text(
    yaml.safe_dump(pack, allow_unicode=True, sort_keys=False),
    encoding="utf-8",
)
PY
set +e
"$PYTHON" system/tools/gate.py "$TMP_DIR/invalid-photo" >"$TMP_DIR/gate-invalid.log" 2>&1
code=$?
set -e
if [[ $code -ne 2 ]]; then
  echo "SMOKE FAIL：非法照片条目应退出 2，实际 $code" >&2
  cat "$TMP_DIR/gate-invalid.log" >&2
  exit 1
fi
if ! grep -Fq '输入错误' "$TMP_DIR/gate-invalid.log"; then
  echo "SMOKE FAIL：非法照片条目没有明确报输入错误" >&2
  cat "$TMP_DIR/gate-invalid.log" >&2
  exit 1
fi
if grep -Fq 'Traceback' "$TMP_DIR/gate-invalid.log"; then
  echo "SMOKE FAIL：输入错误中出现 traceback" >&2
  cat "$TMP_DIR/gate-invalid.log" >&2
  exit 1
fi

# 渲染器与 gate.py 共享 G1.5；07 对象写法与字符串写法都必须通过。
"$PYTHON" - <<'PY'
import pathlib
import sys

import yaml

root = pathlib.Path.cwd()
sys.path.insert(0, str(root / "system/tools"))
sys.path.insert(0, str(root / "system/renderers/cards"))
import build

spec = yaml.safe_load(
    (root / "04-package/specs/watercolor/07-heqing-dianbei.yaml").read_text(encoding="utf-8")
)
build.check_photos(spec)
spec["photo_refs"] = ["E-P009", "E-P010", "E-P012"]
build.check_photos(spec)
spec["photo_refs"] = ["E-P009", "E-P009", "E-P010", "E-P012"]
try:
    build.check_photos(spec)
except build.GateBlocked as exc:
    if not any("重复引用" in failure for failure in exc.fails):
        raise SystemExit(f"SMOKE FAIL：重复实拍没有被识别：{exc.fails}")
else:
    raise SystemExit("SMOKE FAIL：重复实拍被当成多张证据")
spec["photo_refs"] = ["E-P009", "E-P010", "E-P012"]
results = build.run_gates(spec)
if not all(item["status"] == "PASS" for item in results):
    raise SystemExit(f"SMOKE FAIL：07 正向闸门未全过：{results}")
print("SMOKE OK：共享 G1.5 兼容两种写法，并拒绝重复实拍")
PY

# G1.7 成图闸反向断言：摘掉 figure_check 必须拒绝出卡。
"$PYTHON" - <<'PY'
import copy
import os
import pathlib
import subprocess
import sys
import tempfile
import yaml

root = pathlib.Path.cwd()
base = yaml.safe_load(
    (root / "04-package/specs/watercolor/07-heqing-dianbei.yaml").read_text(encoding="utf-8")
)
with tempfile.TemporaryDirectory() as temp_dir:
    spec = copy.deepcopy(base)
    spec.pop("figure_check", None)
    path = pathlib.Path(temp_dir) / "07-no-figure-check.yaml"
    path.write_text(yaml.safe_dump(spec, allow_unicode=True, sort_keys=False), encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "system/renderers/cards/build.py", str(path)],
        capture_output=True,
        text=True,
        env={**os.environ, "NO_RECORD": "1"},
    )
output = result.stdout + result.stderr
if result.returncode != 10 or "G1.7 BLOCKED" not in output or "Traceback" in output:
    print("SMOKE FAIL：G1.7 未按业务拦截退出 10", file=sys.stderr)
    print(output, file=sys.stderr)
    raise SystemExit(1)
print("SMOKE OK：G1.7 成图闸生效")
PY

# G1.8 四视图闸反向断言：摘掉 head_views 或只摘斜侧，都必须退出 10。
"$PYTHON" - <<'PY'
import copy
import os
import pathlib
import subprocess
import sys
import tempfile
import yaml

root = pathlib.Path.cwd()
base = yaml.safe_load(
    (root / "04-package/specs/watercolor/07-heqing-dianbei.yaml").read_text(encoding="utf-8")
)
cases = {
    "缺全部": lambda spec: spec.pop("head_views", None),
    "只缺斜侧": lambda spec: spec["head_views"].pop("three_quarter", None),
}
with tempfile.TemporaryDirectory() as temp_dir:
    for label, mutate in cases.items():
        spec = copy.deepcopy(base)
        mutate(spec)
        path = pathlib.Path(temp_dir) / f"07-{label}.yaml"
        path.write_text(yaml.safe_dump(spec, allow_unicode=True, sort_keys=False), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "system/renderers/cards/build.py", str(path)],
            capture_output=True,
            text=True,
            env={**os.environ, "NO_RECORD": "1"},
        )
        output = result.stdout + result.stderr
        if result.returncode != 10 or "G1.8 BLOCKED" not in output or "Traceback" in output:
            print(f"SMOKE FAIL：G1.8 未按业务拦截退出 10（{label}）", file=sys.stderr)
            print(output, file=sys.stderr)
            raise SystemExit(1)
print("SMOKE OK：G1.8 四视图闸生效，含只缺斜侧")
PY

# 截图必须成功后才能 PASS；Chrome 非零退出返回输入/运行错误，且旧图不被覆盖。
"$PYTHON" - <<'PY'
import os
import pathlib
import sys
import tempfile

import yaml

root = pathlib.Path.cwd()
sys.path.insert(0, str(root / "system/tools"))
sys.path.insert(0, str(root / "system/renderers/cards"))
import build

spec = yaml.safe_load(
    (root / "04-package/specs/watercolor/07-heqing-dianbei.yaml").read_text(encoding="utf-8")
)

with tempfile.TemporaryDirectory() as temp_dir:
    temp = pathlib.Path(temp_dir)
    good_chrome = temp / "good-chrome"
    good_chrome.write_text(
        "#!/usr/bin/env python3\n"
        "import pathlib, sys\n"
        "for arg in sys.argv[1:]:\n"
        "    if arg.startswith('--screenshot='):\n"
        "        pathlib.Path(arg.split('=', 1)[1]).write_bytes(b'png-smoke')\n"
        "        break\n",
        encoding="utf-8",
    )
    good_chrome.chmod(0o755)

    out_png = temp / "card.png"
    previous = build.CHROME
    try:
        build.CHROME = str(good_chrome)
        build.render(spec, temp / "card.html", out_png)
        if out_png.read_bytes() != b"png-smoke":
            raise SystemExit("SMOKE FAIL：成功截图没有原子写入目标文件")

        bad_chrome = temp / "bad-chrome"
        bad_chrome.write_text("#!/usr/bin/env python3\nraise SystemExit(7)\n", encoding="utf-8")
        bad_chrome.chmod(0o755)
        before = out_png.read_bytes()
        build.CHROME = str(bad_chrome)
        try:
            build.render(spec, temp / "card.html", out_png)
        except RuntimeError as exc:
            if "退出码 7" not in str(exc):
                raise SystemExit(f"SMOKE FAIL：Chrome 错误信息不明确：{exc}")
        else:
            raise SystemExit("SMOKE FAIL：Chrome 非零退出仍被当成成功")
        if out_png.read_bytes() != before:
            raise SystemExit("SMOKE FAIL：截图失败覆盖了旧图")
        if list(temp.glob(".card.*.png")):
            raise SystemExit("SMOKE FAIL：截图失败留下了临时文件")
    finally:
        build.CHROME = previous

print("SMOKE OK：Chrome 非零退出不会生成假 PASS 或覆盖旧图")
PY

echo "SMOKE OK"
