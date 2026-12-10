#!/usr/bin/env python3
"""按类型生成一条证据记录（yaml），带必填校验。

用法:
  python new_record.py --type photo --id E-P123 --branch <支系代码> \
      --title "..." --source <来源编号> --grade B --license reference-only \
      --field angle=背面 --field wear_state=worn --out records/
"""
import argparse, os, sys, yaml

REQUIRED = {
    "photo": ["title", "source", "grade", "license", "angle", "wear_state"],
    "object": ["title", "source", "grade", "license", "object_type", "holder", "dimensions"],
    "literature": ["title", "source", "grade", "license", "locator", "excerpt"],
    "oral": ["title", "source", "grade", "license", "speaker", "interviewed_at", "place", "consent"],
    "negative": ["claim", "against", "basis", "confidence", "observed_at"],
    "attribution": ["claim", "against", "basis", "confidence"],
}
PREFIX = {"photo": "E-P", "object": "E-M", "literature": "E-L", "oral": "E-O", "negative": "N", "attribution": "N"}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--type", required=True, choices=list(REQUIRED))
    ap.add_argument("--id", required=True)
    ap.add_argument("--branch", default="")
    ap.add_argument("--title", default="")
    ap.add_argument("--source", default="")
    ap.add_argument("--grade", default="")
    ap.add_argument("--license", default="")
    ap.add_argument("--observed-at", default="")
    ap.add_argument("--field", action="append", default=[], help="key=value，可重复")
    ap.add_argument("--out", default="records")
    a = ap.parse_args()

    if not a.id.startswith(PREFIX[a.type]):
        sys.exit(f"id 前缀不符：{a.type} 应以 {PREFIX[a.type]} 开头")

    rec = {"id": a.id, "type": a.type, "branch": a.branch, "title": a.title,
           "source": a.source, "grade": a.grade, "license": a.license,
           "observed_at": a.observed_at}
    for kv in a.field:
        if "=" not in kv:
            sys.exit(f"--field 需要 key=value：{kv}")
        k, v = kv.split("=", 1)
        rec[k] = v

    missing = [k for k in REQUIRED[a.type] if not rec.get(k)]
    if missing:
        sys.exit(f"缺少必填字段：{', '.join(missing)}")

    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"{a.id}.yaml")
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(rec, f, allow_unicode=True, sort_keys=False)
    print(f"wrote {path}")

if __name__ == "__main__":
    main()
