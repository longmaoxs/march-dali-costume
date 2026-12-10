#!/usr/bin/env python3
"""候选图入册：下载/拷贝 → 命名 → 写 manifest.yaml。

用法:
  python intake.py --jsonl candidates.jsonl --branch <支系代码> --out <证据库>/photo-candidates/<支系>
  python intake.py --jsonl candidates.jsonl --branch <支系代码> --out DIR --accept accept.txt
accept.txt 每行一个序号（对应 jsonl 行号，从 1 开始）或 image_url 片段；不给 --accept 则全部入册。
"""
import argparse, hashlib, json, os, shutil, sys, time, urllib.request

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/126 Safari/537.36"

def download(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r, open(dest, "wb") as f:
        shutil.copyfileobj(r, f)

def is_image(path):
    with open(path, "rb") as f:
        head = f.read(12)
    return (head.startswith(b"\xff\xd8\xff") or head.startswith(b"\x89PNG")
            or head[:4] == b"RIFF" and head[8:12] == b"WEBP" or head.startswith(b"GIF8"))

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jsonl", required=True)
    ap.add_argument("--branch", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--accept")
    ap.add_argument("--claimed-area", default="")
    ap.add_argument("--delay", type=float, default=1.0, help="每次下载间隔秒数，避免被封")
    a = ap.parse_args()

    rows = [json.loads(l) for l in open(a.jsonl, encoding="utf-8") if l.strip()]
    keep = None
    if a.accept:
        keep = {l.strip() for l in open(a.accept, encoding="utf-8") if l.strip()}

    os.makedirs(a.out, exist_ok=True)
    entries = []
    for i, r in enumerate(rows, 1):
        if keep and not (str(i) in keep or any(k in r.get("image_url", "") for k in keep)):
            continue
        url = r.get("image_url", "")
        if not url:
            continue
        tmp = os.path.join(a.out, f".tmp-{i}")
        try:
            download(url, tmp)
            if a.delay:
                time.sleep(a.delay)
        except Exception as e:
            print(f"[skip] {i} {url[:60]} {e}", file=sys.stderr); continue
        if not is_image(tmp):
            print(f"[skip] {i} not an image: {url[:60]}", file=sys.stderr)
            os.remove(tmp); continue
        digest = sha256(tmp)
        ext = os.path.splitext(url.split("?")[0])[1].lower()
        if ext not in (".jpg", ".jpeg", ".png", ".webp"):
            ext = ".jpg"
        name = f"{a.branch}-c-{digest[:8]}{ext}"
        dest = os.path.join(a.out, name)
        os.replace(tmp, dest)
        entries.append({
            "id": f"C-{a.branch.upper()}-{digest[:8]}",
            "file": name, "sha256": digest,
            "image_url": url, "page_url": r.get("page_url", ""),
            "title": r.get("title", ""), "query": r.get("query", ""),
            "branch": a.branch, "claimed_area": a.claimed_area,
            "status": "candidate_only", "licence_status": "unknown",
            "publishable": False,
        })

    manifest = os.path.join(a.out, "manifest.yaml")
    with open(manifest, "w", encoding="utf-8") as f:
        f.write(f"# 自动生成：{len(entries)} 条候选\nbranch: {a.branch}\nstatus: candidate_only\n"
                "attribution_policy: Never count as E-P evidence or satisfy a drawing/publishing gate.\n"
                "candidates:\n")
        for e in entries:
            f.write(f"- id: {e['id']}\n  file: {e['file']}\n  sha256: {e['sha256']}\n"
                    f"  image_url: {e['image_url']}\n  page_url: {e['page_url']}\n"
                    f"  title: {json.dumps(e['title'], ensure_ascii=False)}\n"
                    f"  query: {json.dumps(e['query'], ensure_ascii=False)}\n"
                    f"  status: candidate_only\n  licence_status: unknown\n  publishable: false\n")
    print(f"{len(entries)} intake -> {a.out}; manifest: {manifest}")

if __name__ == "__main__":
    main()
