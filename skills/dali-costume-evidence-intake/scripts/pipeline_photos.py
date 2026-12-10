#!/usr/bin/env python3
"""照片批处理流水线：去重 → 缩略图墙 → 入册 → manifest。

用法:
  python pipeline_photos.py --in ./downloaded --branch <支系代码> --code <两位码> \
      --out <证据库>/01-evidence/photo-candidates/<支系> --query "<支系> 头饰 背面"

步骤固定，顺序不可换；重复图移到 _dups/，入册后写 manifest.yaml。
"""
import argparse, hashlib, json, os, shutil, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dedupe import sha256, dhash, ham            # noqa: E402
from make_contact_sheet import build_sheet      # noqa: E402

EXTS = {".jpg", ".jpeg", ".png", ".webp"}

def is_image(path):
    with open(path, "rb") as f:
        head = f.read(12)
    return (head.startswith(b"\xff\xd8\xff") or head.startswith(b"\x89PNG")
            or head[:4] == b"RIFF" and head[8:12] == b"WEBP" or head.startswith(b"GIF8"))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--branch", required=True, help="支系代码，如 <两位码> 对应的全称")
    ap.add_argument("--code", required=True, help="文件名前缀，如 db")
    ap.add_argument("--out", required=True)
    ap.add_argument("--query", default="")
    ap.add_argument("--sheet", default="")
    ap.add_argument("--threshold", type=int, default=6)
    ap.add_argument("--batch", default="", help="批次号，默认时间戳")
    a = ap.parse_args()

    files, bad = [], []
    for n in os.listdir(a.src):
        if os.path.splitext(n)[1].lower() not in EXTS:
            continue
        p = os.path.join(a.src, n)
        (files if is_image(p) else bad).append(p)
    files.sort()
    if bad:
        bdir = os.path.join(a.src, "_bad"); os.makedirs(bdir, exist_ok=True)
        for p in bad:
            shutil.move(p, os.path.join(bdir, os.path.basename(p)))
        print(f"[warn] quarantined {len(bad)} non-image files -> _bad/", file=sys.stderr)
    if not files:
        sys.exit("no images in --in")

    # 1) dedupe
    kept, hashes, dups = [], [], []
    for p in files:
        s = sha256(p)
        d = dhash(p)
        dup_of = None
        if any(s == ks for _, ks, _ in kept):
            dup_of = next(k for k, ks, _ in kept if ks == s)
        else:
            for q, od in hashes:
                if ham(d, od) <= a.threshold:
                    dup_of = q; break
        if dup_of:
            dups.append((p, dup_of)); continue
        kept.append((p, s, d)); hashes.append((p, d))
    if dups:
        ddir = os.path.join(a.src, "_dups"); os.makedirs(ddir, exist_ok=True)
        for p, _ in dups:
            shutil.move(p, os.path.join(ddir, os.path.basename(p)))

    # 2) contact sheet
    sheet = a.sheet or os.path.join(os.path.dirname(os.path.abspath(__file__)), "review.jpg")
    build_sheet(a.src, sheet, cols=5)

    # 3) intake
    os.makedirs(a.out, exist_ok=True)
    entries = []
    for i, (p, s, _) in enumerate(kept, 1):
        ext = os.path.splitext(p)[1].lower()
        name = f"{a.code}-c-{s[:8]}{ext}"
        dest = os.path.join(a.out, name)
        shutil.copy2(p, dest)
        entries.append({"id": f"C-{a.code.upper()}-{s[:8]}", "file": name, "sha256": s,
                        "source_path": p, "query": a.query})

    # 4) manifest
    batch = a.batch or time.strftime("%Y%m%d-%H%M%S")
    manifest = os.path.join(a.out, f"manifest-{batch}.yaml")
    with open(manifest, "w", encoding="utf-8") as f:
        f.write(f"# 自动生成：{len(entries)} 条候选（去重后）\nbatch: {batch}\nbranch: {a.branch}\n"
                "status: candidate_only\npublishable: false\nlicence_status: unknown\n"
                "attribution_policy: Never count as E-P evidence or satisfy a drawing/publishing gate.\n"
                "candidates:\n")
        for e in entries:
            f.write(f"- id: {e['id']}\n  file: {e['file']}\n  sha256: {e['sha256']}\n"
                    f"  source_path: {e['source_path']}\n"
                    f"  query: {json.dumps(e['query'], ensure_ascii=False)}\n"
                    "  status: candidate_only\n  licence_status: unknown\n  publishable: false\n")

    print(f"in={len(files)} kept={len(kept)} dups={len(dups)}")
    print(f"sheet: {sheet}")
    print(f"manifest: {manifest}")

if __name__ == "__main__":
    main()
