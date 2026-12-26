#!/bin/bash
# usage: ocr_batch.sh <setdir>
d="$1"
for f in "$d"/*.jpg "$d"/*.jpeg "$d"/*.png; do
  [ -e "$f" ] || continue
  out=$(./work/ocr "$f")
  echo "== $(basename "$f") $(echo "$out" | head -1)"
  echo "$out" | tail -n +2
done
