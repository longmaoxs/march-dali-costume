#!/bin/sh
# 可选：复采来源页面截图到 build/atlas-branch-history-p0-shots/，再转压缩 JPEG 供 build.py 内嵌。
# 依赖：ego-browser、sips（macOS）。原图只写入 Git 忽略的 build/，不进入交付目录。
set -eu
HERE="$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)"
ROOT="${HERE}/../.."
SHOT_DIR="${ROOT}/build/atlas-branch-history-p0-shots"
mkdir -p "$SHOT_DIR/jpg"
RUNNER="${ROOT}/build/capture_bhp0_shots.js"
python3 - "$HERE" "$SHOT_DIR" "$RUNNER" <<'PY'
import json, sys
base, shot_dir, out = sys.argv[1:4]
with open(base + "/scripts/capture_shots.js", encoding="utf-8") as fh:
    js = fh.read()
js = js.replace('__OUT_DIR__', json.dumps(shot_dir))
open(out, "w", encoding="utf-8").write(js)
PY
ego-browser nodejs < "$RUNNER"
# PDF 页渲染（可选）：需先将 sinoss PDF 下载到 build/ 下的 zhoucheng.pdf / wase.pdf
if command -v swift >/dev/null 2>&1 && [ -f "${ROOT}/build/zhoucheng.pdf" ] && [ -f "${ROOT}/build/wase.pdf" ]; then
  sed "s#/tmp/zhoucheng.pdf#${ROOT}/build/zhoucheng.pdf#; s#/tmp/wase.pdf#${ROOT}/build/wase.pdf#; s#__OUT_DIR__#${SHOT_DIR}#g" \
    "$HERE/scripts/render_pdf_shots.swift" > "${ROOT}/build/render_pdf_shots.swift"
  swift "${ROOT}/build/render_pdf_shots.swift"
fi
if command -v sips >/dev/null 2>&1; then
  for f in "$SHOT_DIR"/*.png; do
    [ -e "$f" ] || continue
    b="$(basename "$f" .png)"
    sips -Z 800 -s format jpeg -s formatOptions 55 "$f" --out "$SHOT_DIR/jpg/$b.jpg" >/dev/null 2>&1
  done
fi
echo "shots ready in $SHOT_DIR/jpg (gitignored)"
