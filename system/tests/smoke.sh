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

# 历史渊源与故事：史实、归因、地方传统和假设不得混写，故事不得解锁形制。
ORIGIN_ROOT="$TMP_DIR/strict-origins"
"$PYTHON" - "$ORIGIN_ROOT" <<'PY'
import pathlib
import sys

import yaml

root = pathlib.Path(sys.argv[1])
for path in (
    root / "02-form/branches",
    root / "02-form/sources",
    root / "02-form/origins",
    root / "02-form/stories",
    root / "01-evidence/literature/excerpts",
):
    path.mkdir(parents=True, exist_ok=True)


def write(path, data):
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")


write(root / "02-form/branches/heqing-diannan.yaml", {
    "id": "heqing-diannan", "level": "L3", "names": ["鹤庆·甸南"],
    "place": "鹤庆县金墩乡", "status": "verified",
})
write(root / "02-form/sources/S900.yaml", {
    "id": "S900", "kind": "gov", "title": "test", "grade": "B",
    "url": "https://example.invalid/test", "evidence": ["E-L900"],
})
write(root / "01-evidence/literature/excerpts/E-L900.md", "# test\n")
write(root / "01-evidence/literature/E-L900.yaml", {
    "id": "E-L900", "type": "literature", "grade": "B", "source": "S900",
    "locator": "claim section", "excerpt": "excerpts/E-L900.md",
})
write(root / "02-form/origins/heqing-diannan.yaml", {
    "id": "origins-heqing-diannan", "branch": "heqing-diannan",
    "scope": "whole_outfit", "status": "partial",
    "claims": [
        {
            "id": "O-BAD-01", "claim": "地方传说", "claim_type": "local_tradition",
            "period": "清代", "actor_ids": ["A-BAD"], "transmission_mechanism": "court_gift",
            "evidence_ids": ["E-L900"], "story_ids": [], "confidence": "low",
            "supports_form": True, "limits": "", "open_questions": [],
        },
        {
            "id": "O-BAD-02", "claim": "缺可证范围", "claim_type": "documented",
            "period": "清代", "actor_ids": [], "transmission_mechanism": "court_gift",
            "evidence_ids": ["E-L900"], "confidence": "high", "supports_form": False,
            "limits": "仅限测试", "open_questions": [],
        },
        {
            "id": "O-BAD-03", "claim": "缺归因对象", "claim_type": "attributed",
            "period": "清代", "actor_ids": [], "transmission_mechanism": "court_gift",
            "evidence_ids": ["E-L900"], "confidence": "medium", "supports_form": False,
            "limits": "仅限测试", "open_questions": [],
        },
    ],
    "actors": [
        {
            "id": "A-BAD", "name": "", "actor_type": "invalid", "status": "invalid",
            "evidence_ids": ["E-L900"], "limits": "人物未核",
        },
    ],
    "transmission_paths": [
        {
            "id": "T-BAD", "from": "", "to": "", "mechanism": "",
            "certainty": "invalid", "evidence_ids": ["E-L900"], "limits": "路径未核",
        },
    ],
    "sources": ["S900"], "evidence_ids": ["E-L900"], "open_questions": ["待查"],
})
write(root / "02-form/stories/heqing-diannan.yaml", {
    "id": "story-bad", "branch": "heqing-diannan", "title": "测试故事",
    "story_type": "origin_legend", "status": "partial",
    "variants": [
        {
            "label": "测试", "narrative": "测试", "narrator": "未详",
            "recorded_by": "测试", "evidence_ids": ["E-L900"], "limits": "不是史实",
        },
    ],
    "origin_claim_ids": [], "evidence_ids": ["E-L900"],
    "historical_use": "invalid", "supports_form": True,
    "limits": "不得补形制", "open_questions": ["讲述者待查"],
})
PY
set +e
ATLAS_ROOT="$ORIGIN_ROOT" "$PYTHON" system/tools/validate.py >"$TMP_DIR/validate-origins.log" 2>&1
code=$?
set -e
if [[ $code -ne 2 ]]; then
  echo "SMOKE FAIL：渊源/故事错误应退出 2，实际 $code" >&2
  cat "$TMP_DIR/validate-origins.log" >&2
  exit 1
fi
for needle in \
  'supports_form 必须为 false' \
  'local_tradition 主张必须关联 story_ids' \
  'documented 主张必须填写 documented_scope' \
  'attributed 主张必须填写 attributed_to' \
  'actor_type 非法' \
  'certainty 非法' \
  'historical_use 非法'; do
  if ! grep -Fq "$needle" "$TMP_DIR/validate-origins.log"; then
    echo "SMOKE FAIL：渊源校验漏掉「${needle}」" >&2
    cat "$TMP_DIR/validate-origins.log" >&2
    exit 1
  fi
done
if grep -Fq 'Traceback' "$TMP_DIR/validate-origins.log"; then
  echo "SMOKE FAIL：渊源校验出现 traceback" >&2
  cat "$TMP_DIR/validate-origins.log" >&2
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

# 正向控制：可靠跨人物合成和单张局部可见都应有明确可通过的准入路径。
# 不再把含平放器物照的甸北整包含并成 single_set 后强置 drawable=true。
"$PYTHON" - <<'PY'
import copy
import pathlib
import sys

import yaml

root = pathlib.Path.cwd()
sys.path.insert(0, str(root / "system/tools"))
sys.path.insert(0, str(root / "system/renderers/cards"))
import build
import gate_checks


def load_pack(relative):
    return yaml.safe_load((root / relative).read_text(encoding="utf-8"))


def expect_failures(document, needle, label):
    try:
        failures = gate_checks.check_g1_5(document)
    except gate_checks.GateInputError as exc:
        raise SystemExit(f"SMOKE FAIL：{label} 被当成输入错误：{exc}") from exc
    if not any(needle in failure for failure in failures):
        raise SystemExit(f"SMOKE FAIL：{label} 未产生「{needle}」：{failures}")


composite = load_pack("01-evidence/packs/heqing-diannan-bride/pack.yaml")
failures = gate_checks.check_g1_5(composite)
if failures:
    raise SystemExit(f"SMOKE FAIL：甸南可靠合成没有通过 G1.5：{failures}")

partial = load_pack("01-evidence/packs/P-2026-1201-dali-zhoucheng/pack.yaml")
failures = gate_checks.check_g1_5(partial)
if failures:
    raise SystemExit(f"SMOKE FAIL：周城局部可见没有通过 G1.5：{failures}")

bad = copy.deepcopy(composite)
bad["evidence_set"].pop("anchors")
expect_failures(bad, "anchors 必须是非空列表", "缺锚点")

bad = copy.deepcopy(composite)
bad.pop("evidence_set")
expect_failures(bad, "必须提供 evidence_set mapping", "缺 evidence_set")

bad = copy.deepcopy(composite)
bad["evidence_mode"] = "unknown-mode"
try:
    gate_checks.check_g1_5(bad)
except gate_checks.GateInputError as exc:
    if "evidence_mode" not in str(exc):
        raise SystemExit(f"SMOKE FAIL：未知 evidence_mode 报错不明确：{exc}") from exc
else:
    raise SystemExit("SMOKE FAIL：未知 evidence_mode 没有被拒绝")

bad = copy.deepcopy(composite)
bad["photos"].append("E-P009")
bad["evidence_set"]["supported_views"] = ["front"]
bad["evidence_set"]["angles"] = {"front": ["E-P009"]}
bad["evidence_set"]["anchors"] = [
    {"photo": "E-P009", "parts": ["head"], "reason": "错误地支系照片"}
]
expect_failures(bad, "支系=", "跨支系照片")

bad = copy.deepcopy(composite)
bad["photos"].append("E-P059")
bad["evidence_set"]["supported_views"] = ["front"]
bad["evidence_set"]["angles"] = {"front": ["E-P059"]}
bad["evidence_set"]["anchors"] = [
    {"photo": "E-P059", "parts": ["head"], "reason": "错误地跨越年龄与场合"}
]
expect_failures(bad, "年龄档=", "跨年龄照片")

bad = copy.deepcopy(partial)
bad["evidence_set"]["supported_views"] = ["back"]
bad["evidence_set"]["angles"] = {"back": ["E-P004"]}
bad["evidence_set"]["anchors"] = [
    {"photo": "E-P004", "parts": ["head"], "reason": "错误地把正面当背面"}
]
expect_failures(bad, "登记角度", "局部合成冒用未见视角")

bad = copy.deepcopy(composite)
bad["evidence_set"]["supported_views"] = ["front"]
bad["evidence_set"]["angles"] = {"front": ["E-P002"]}
bad["evidence_set"]["anchors"] = [
    {"photo": "E-P002", "parts": ["head"], "reason": "仅一张照片不能做可靠合成"}
]
expect_failures(bad, "至少需要 2 张独立照片", "合成少于两张")

bad = copy.deepcopy(composite)
bad["branch"] = "heqing-dianbei"
bad["outfit"] = "outfit-heqing-dianbei-bride"
bad["evidence_set"].update({
    "branch": "heqing-dianbei",
    "ensemble_id": "outfit-heqing-dianbei-bride",
    "variant": "bride",
    "age_group": "young",
    "occasion": "daily",
    "supported_views": ["side"],
    "angles": {"side": ["E-P010"]},
    "anchors": [{
        "photo": "E-P010", "wear_state": "flat", "parts": ["head"],
        "reason": "器物平放侧视不能冒充穿戴侧面",
    }],
})
bad["photos"] = ["E-P010"]
expect_failures(bad, "wear_state=flat", "平放器物冒充穿戴侧面")

try:
    build.check_head_views({"evidence_mode": "partial_visible"})
except build.GateBlocked as exc:
    if not any("只能做局部研究图" in failure for failure in exc.fails):
        raise SystemExit(f"SMOKE FAIL：局部可见未被 G1.8 拦住：{exc.fails}")
else:
    raise SystemExit("SMOKE FAIL：局部可见被允许进入完整卡片")

try:
    build.check_head_views({
        "evidence_mode": "composite_verified",
        "evidence_set": {"supported_views": ["front", "side"]},
    })
except build.GateBlocked as exc:
    if not any("back/three_quarter" in failure for failure in exc.fails):
        raise SystemExit(f"SMOKE FAIL：合成缺视角未被 G1.8 拦住：{exc.fails}")
else:
    raise SystemExit("SMOKE FAIL：合成缺视角仍进入完整四视图")

print("SMOKE OK：三层实拍准入、锚点、兼容性和四视图边界均被验证")
PY

# 反向控制：业务 BLOCKED 必须是退出码 10，且有明确规则结果。
BLOCKED_PACK_ROOT="$TMP_DIR/blocked"
mkdir -p "$BLOCKED_PACK_ROOT"
cp -R 01-evidence/packs/heqing-diannan-bride "$BLOCKED_PACK_ROOT/"
"$PYTHON" - "$BLOCKED_PACK_ROOT/heqing-diannan-bride/pack.yaml" <<'PY'
import pathlib
import sys

import yaml

path = pathlib.Path(sys.argv[1])
pack = yaml.safe_load(path.read_text(encoding="utf-8"))
pack["evidence_set"]["supported_views"] = ["front"]
pack["evidence_set"]["angles"] = {"front": ["E-P002"]}
pack["evidence_set"]["anchors"] = [
    {"photo": "E-P002", "parts": ["head"], "reason": "单张正面不能做完整合成"}
]
pack["verdict"]["drawable"] = True
path.write_text(yaml.safe_dump(pack, allow_unicode=True, sort_keys=False), encoding="utf-8")
PY
set +e
"$PYTHON" system/tools/gate.py "$BLOCKED_PACK_ROOT/heqing-diannan-bride" >"$TMP_DIR/gate-blocked.log" 2>&1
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

# 渲染器与 gate.py 共享 G1.5；可靠合成包的对象写法与字符串写法都必须通过。
"$PYTHON" - <<'PY'
import copy
import pathlib
import sys

import yaml

root = pathlib.Path.cwd()
sys.path.insert(0, str(root / "system/tools"))
sys.path.insert(0, str(root / "system/renderers/cards"))
import build

spec = yaml.safe_load(
    (root / "01-evidence/packs/heqing-diannan-bride/pack.yaml").read_text(encoding="utf-8")
)
build.check_photos(spec)
photo_ids = [
    entry if isinstance(entry, str) else entry["id"]
    for entry in spec["photos"]
]
spec["photos"] = [{"id": photo_id} for photo_id in photo_ids]
build.check_photos(spec)
spec["photos"] = ["E-P001", "E-P001", "E-P002", "E-P003"]
try:
    build.check_photos(spec)
except build.GateBlocked as exc:
    if not any("重复引用" in failure for failure in exc.fails):
        raise SystemExit(f"SMOKE FAIL：重复实拍没有被识别：{exc.fails}")
else:
    raise SystemExit("SMOKE FAIL：重复实拍被当成多张证据")
old = yaml.safe_load(
    (root / "04-package/specs/watercolor/07-heqing-dianbei.yaml").read_text(encoding="utf-8")
)
try:
    build.check_photos(old)
except build.GateBlocked as exc:
    if not any("不是穿戴态（flat）" in failure for failure in exc.fails):
        raise SystemExit(f"SMOKE FAIL：旧甸北卡片未因平放器物被拦住：{exc.fails}")
else:
    raise SystemExit("SMOKE FAIL：旧甸北卡片把平放器物当成了穿戴证据")
print("SMOKE OK：共享 G1.5 兼容两种写法，拒绝重复实拍与旧卡片假绿")
PY

# G1.7 成图闸反向断言：摘掉 figure_check 必须拒绝出卡。
"$PYTHON" - <<'PY'
import pathlib
import sys
import yaml

root = pathlib.Path.cwd()
base = yaml.safe_load(
    (root / "04-package/specs/watercolor/07-heqing-dianbei.yaml").read_text(encoding="utf-8")
)
sys.path.insert(0, str(root / "system/tools"))
sys.path.insert(0, str(root / "system/renderers/cards"))
import build

spec = dict(base)
spec.pop("figure_check", None)
try:
    build.check_figure(spec)
except build.GateBlocked as exc:
    if exc.rule_id != "G1.7":
        raise SystemExit(f"SMOKE FAIL：摘掉 figure_check 触发了错误规则：{exc.rule_id}")
else:
    raise SystemExit("SMOKE FAIL：G1.7 允许没有自检记录的人像出卡")
print("SMOKE OK：G1.7 成图闸生效")
PY

# G1.8 四视图闸反向断言：摘掉 head_views 或只摘斜侧，都必须拒绝出卡。
"$PYTHON" - <<'PY'
import copy
import pathlib
import sys
import yaml

root = pathlib.Path.cwd()
sys.path.insert(0, str(root / "system/tools"))
sys.path.insert(0, str(root / "system/renderers/cards"))
import build

base = yaml.safe_load(
    (root / "04-package/specs/watercolor/07-heqing-dianbei.yaml").read_text(encoding="utf-8")
)
cases = {
    "缺全部": lambda spec: spec.pop("head_views", None),
    "只缺斜侧": lambda spec: spec["head_views"].pop("three_quarter", None),
}
for label, mutate in cases.items():
    spec = copy.deepcopy(base)
    mutate(spec)
    try:
        build.check_head_views(spec)
    except build.GateBlocked as exc:
        if exc.rule_id != "G1.8":
            raise SystemExit(f"SMOKE FAIL：{label} 触发了错误规则：{exc.rule_id}")
    else:
        raise SystemExit(f"SMOKE FAIL：G1.8 允许缺视图出卡（{label}）")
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
