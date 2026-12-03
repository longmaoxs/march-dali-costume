#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."

if [[ -n "${PY:-}" ]]; then
  PYTHON="$PY"
else
  PYTHON=python3
  if ! "$PYTHON" -c 'import yaml' >/dev/null 2>&1; then
    for candidate in "$PWD/.venv/bin/python" "$PWD/../.venv-atlas/bin/python"; do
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

# 正向控制：合格包必须完整通过，不能把业务拦截和程序崩溃混为一谈。
set +e
"$PYTHON" system/tools/gate.py 01-evidence/packs/P-2026-1201-heqing-dianbei >"$TMP_DIR/gate-pass.log" 2>&1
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
