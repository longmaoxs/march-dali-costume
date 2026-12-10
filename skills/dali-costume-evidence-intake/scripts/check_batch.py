#!/usr/bin/env python3
"""批次验收：本批是否真的补了服饰类格子，而不是只补“支系归属”。

用法: python check_batch.py --records <批次目录> --min-dress 1
返回码 1 = 不达标。
"""
import argparse, os, sys
import yaml

from check_image_audit import qualified_scope
from check_core_evidence import tags

HERE = os.path.dirname(os.path.abspath(__file__))
VOCAB = yaml.safe_load(open(os.path.join(HERE, "..", "assets", "vocab.yaml"), encoding="utf-8"))
DRESS = set(VOCAB.get("dress_topics", []))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True)
    ap.add_argument("--min-dress", type=int, default=1)
    ap.add_argument("--min-total", type=int, default=1)
    ap.add_argument("--branch", help="可选支系 ID")
    ap.add_argument("--audit", help="逐图审计 CSV。省略时仅计非照片记录")
    a = ap.parse_args()

    if not os.path.isdir(a.records):
        ap.error("证据目录不存在")
    try:
        rows, _, excluded, _ = qualified_scope(a.records, a.branch, a.audit)
    except (OSError, ValueError) as exc:
        ap.error(str(exc))
    dress = [r for r in rows if r.get("type") == "photo" or any(topic in DRESS for topic in tags(r.get("topic")))]
    print(f"total {len(rows)} / dress {len(dress)} / min-dress {a.min_dress} / 未核或未通过审计照片 {len(excluded)}")
    for r in rows:
        tag = "DRESS" if r in dress else "bg"
        print(f"  {tag:5} {r.get('id','?'):8} {r.get('topic','?')} {str(r.get('title',''))[:40]}")
    ok = len(rows) >= a.min_total and len(dress) >= a.min_dress
    print("PASS" if ok else "FAIL: 本批没有补到服饰类格子，只补了背景")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
