#!/bin/sh
# 可选：复采 p1 来源截图/影印页到 build/atlas-branch-history-p1-shots/，再转压缩 JPEG 供 build.py 内嵌。
# 依赖：ego-browser、python3（Pillow 可选，用于压缩）；curl。原图只写入 Git 忽略的 build/。
set -eu
HERE="$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)"
ROOT="${HERE}/../.."
SHOT_DIR="${ROOT}/build/atlas-branch-history-p1-shots"
mkdir -p "$SHOT_DIR/jpg"
RUNNER="${ROOT}/build/capture_bhp1_shots.js"
python3 - "$HERE" "$SHOT_DIR" "$RUNNER" <<'PY'
import json, sys
base, shot_dir, out = sys.argv[1:4]
with open(base + "/scripts/capture_shots.js", encoding="utf-8") as fh:
    js = fh.read()
js = js.replace('__OUT_DIR__', json.dumps(shot_dir))
open(out, "w", encoding="utf-8").write(js)
PY
ego-browser nodejs < "$RUNNER" || true
# 压缩所有 PNG 到 jpg（长边 900、JPEG q60）；若缺 Pillow，退回 sips（macOS）。
python3 - "$SHOT_DIR" <<'PY'
import glob, os, sys
src=sys.argv[1]; dst=os.path.join(src,'jpg')
try:
    from PIL import Image
except Exception:
    Image=None
if Image:
    for f in sorted(glob.glob(src+'/*.png')):
        name=os.path.splitext(os.path.basename(f))[0]
        im=Image.open(f).convert('RGB'); im.thumbnail((900,900))
        im.save(os.path.join(dst,name+'.jpg'),'JPEG',quality=60,optimize=True)
PY
if command -v sips >/dev/null 2>&1; then
  for f in "$SHOT_DIR"/*.png; do
    [ -e "$f" ] || continue
    b="$(basename "$f" .png)"
    [ -e "$SHOT_DIR/jpg/$b.jpg" ] || sips -Z 900 -s format jpeg -s formatOptions 60 "$f" --out "$SHOT_DIR/jpg/$b.jpg" >/dev/null 2>&1
  done
fi
# 提示：康熙《鹤庆府志》原刻3叶（CADAL02037804/06）与桂林博物馆展板原图需从 Wikimedia Commons/桂林博物馆在线展厅下载后压成：
#   shot_heqing_p002.jpg / shot_heqing_p003.jpg / shot_heqing_seq.jpg / shot_guilin_yunlong.jpg / shot_guilin_shangguan.jpg
# 另：BIFT 404/根页、大理文旅、中国文物网、中国妇女儿童博物馆页由 curl 抓取 HTML 后本地渲染截图（见 gaps-update.md）。
echo "shots ready in $SHOT_DIR/jpg (gitignored; direct scans/panels need manual download as noted)"
