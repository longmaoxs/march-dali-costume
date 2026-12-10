#!/usr/bin/env python3
"""校验证据记录：必填字段、评级、许可、id 前缀与重复。

用法: python check_records.py <证据目录> [--csv report.csv]
"""
import argparse, csv, os, sys, yaml

REQUIRED = {
    "photo": ["title", "source", "grade", "license", "angle", "wear_state"],
    "object": ["title", "source", "grade", "license", "object_type", "holder"],
    "literature": ["title", "source", "grade", "license", "locator", "excerpt"],
    "oral": ["title", "source", "grade", "license", "speaker", "interviewed_at", "place", "consent"],
    "negative": ["claim", "against", "basis", "confidence", "observed_at"],
    "attribution": ["claim", "against", "basis", "confidence"],
}
PREFIX = {"photo": "E-P", "object": "E-M", "literature": "E-L", "oral": "E-O", "negative": "N", "attribution": "N"}
GRADES = {"A", "B", "C"}
LICENSES = {"public", "reference-only", "internal-only", "unknown"}

def license_class(v):
    if not v:
        return ""
    v = str(v)
    if v in LICENSES:
        return v
    low = v.lower()
    if low.startswith("cc ") or low.startswith("cc-by") or "public domain" in low or low.startswith("gfdl"):
        return "public"
    return "unrecognized"


def record_problems(rec):
    kind = rec.get("type")
    if kind not in REQUIRED:
        return [f"unknown type {kind}"]
    problems = [f"missing:{key}" for key in REQUIRED[kind] if not rec.get(key)]
    if not str(rec.get("id", "")).startswith(PREFIX[kind]):
        problems.append("id-prefix")
    if rec.get("grade") and rec["grade"] not in GRADES:
        problems.append("bad-grade")
    license_status = license_class(rec.get("license"))
    if license_status == "unrecognized":
        problems.append("license-unrecognized")
    if license_status == "unknown" and rec.get("publishable"):
        problems.append("unknown-license-but-publishable")
    return problems

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--csv", default="records-check.csv")
    a = ap.parse_args()

    rows, seen = [], set()
    for root, dirs, names in os.walk(a.folder):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("_dups", "_bad")]
        for n in names:
            if not n.endswith((".yaml", ".yml")):
                continue
            p = os.path.join(root, n)
            try:
                rec = yaml.safe_load(open(p, encoding="utf-8"))
            except Exception as e:
                rows.append([p, "yaml-parse-error", str(e)]); continue
            if not isinstance(rec, dict) or "type" not in rec:
                continue
            t = rec.get("type")
            problems, warns = record_problems(rec), []
            rid = rec.get("id")
            if rid in seen:
                problems.append("duplicate-id")
            seen.add(rid)
            if not rec.get("recorded_by"):
                warns.append("missing-recorded_by")
            if t == "photo" and not rec.get("portrait_rights"):
                warns.append("missing-portrait_rights")
            if t == "object" and not rec.get("dimensions"):
                warns.append("missing-dimensions")
            if problems or warns:
                rows.append([p, ";".join(problems), ";".join(warns)])

    with open(a.csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["file", "problems", "warnings"]); w.writerows(rows)
    nprob = sum(1 for r in rows if r[1])
    print(f"{len(seen)} records checked, {nprob} with problems, {len(rows) - nprob} warnings -> {a.csv}")
    for r in rows[:10]:
        print(" ", r[0], r[1])

if __name__ == "__main__":
    main()
