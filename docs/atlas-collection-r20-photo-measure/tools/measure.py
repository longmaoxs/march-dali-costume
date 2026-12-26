# -*- coding: utf-8 -*-
"""由 landmarks.json 计算测量区间，输出 measurements.csv / references.csv，
并生成 proofs/<record_id>-<mid>.jpg 叠图（参照线绿、目标线青）。

规矩见 method.md：同一张照片内部换算，只给区间，误差按独立项平方和合成。
"""
import csv
import json
import math
import os

from PIL import Image, ImageDraw

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.path.join(D, "..", ".."))
PROOF = os.path.join(D, "proofs")

MIN_HALF = 0.05  # 区间半宽不得小于 5%


def dist(p, q):
    return math.hypot(q[0] - p[0], q[1] - p[1])


def round_to(v, step):
    return round(v / step) * step


def step_for(v):
    return 0.5 if v < 20 else (1.0 if v <= 50 else 2.0)


def grade_of(u):
    if u <= 0.08:
        return "高"
    if u <= 0.15:
        return "中"
    return "低"


def fmt(v):
    return f"{v:.1f}"


def main():
    import yaml
    with open(os.path.join(D, "landmarks.yaml"), encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    os.makedirs(PROOF, exist_ok=True)
    mrows, rrows = [], []

    for pid, rec in data["photos"].items():
        measures = rec.get("measures") or []
        if not measures:
            continue
        src = os.path.join(ROOT, rec["file"])
        im = Image.open(src).convert("RGB")
        base = im.copy()
        dr = ImageDraw.Draw(base, "RGBA")
        drawn_refs = set()

        for m in measures:
            ref = rec["refs"][m["ref"]]
            rp = ref["pts"]
            tp = m["tgt_px"]
            L_ref = dist(rp[0:2], rp[2:4])
            L_t = dist(tp[0:2], tp[2:4])
            cm_lo, cm_hi = ref["cm"]
            s = ((cm_lo + cm_hi) / 2.0) / L_ref
            v = L_t * s
            u_ref = ref["u_ref"]
            u_land = 3.0 / min(L_ref, L_t)
            u = math.sqrt(u_ref ** 2 + u_land ** 2 + m["u_proj"] ** 2
                          + m["u_lens"] ** 2 + m["u_depth"] ** 2)
            half = max(u * v, MIN_HALF * v)
            st = step_for(v)
            lo, hi = round_to(v - half, st), round_to(v + half, st)
            conf = grade_of(u)

            mrows.append({
                "mid": m["mid"], "record_id": pid, "branch": rec["branch"],
                "part": m["part"], "ref_kind": ref["kind"], "ref_id": ref["rid"],
                "ref_cm_lo": f"{cm_lo:g}", "ref_cm_hi": f"{cm_hi:g}",
                "ref_px": f"{L_ref:.0f}", "scale_cm_px": f"{s:.4f}",
                "tgt_px": f"{L_t:.0f}",
                "lo": f"{-(-lo//st)*st:g}", "hi": f"{hi:g}",
                "err_pct": f"{u*100:.1f}", "conf": conf,
                "pose": m["pose"], "strict": 0, "publishable": 0,
                "evidence_grade": rec["grade"],
                "note": m.get("note", ""),
            })

            # 画线
            if ref["rid"] not in drawn_refs:
                dr.line([tuple(rp[0:2]), tuple(rp[2:4])], fill=(0, 210, 60, 255), width=3)
                dr.text((rp[0] + 3, rp[1] - 14), f"{ref['rid']} {L_ref:.0f}px", fill=(0, 120, 20, 255))
                drawn_refs.add(ref["rid"])
            dr.line([tuple(tp[0:2]), tuple(tp[2:4])], fill=(0, 220, 235, 255), width=3)
            for p in (tp[0:2], tp[2:4]):
                dr.ellipse([p[0] - 2, p[1] - 2, p[0] + 2, p[1] + 2], fill=(255, 40, 40, 255))
            dr.text((min(tp[0], tp[2]) + 3, min(tp[1], tp[3]) + 3),
                    f"{m['part']} {lo:g}-{hi:g}cm", fill=(0, 90, 120, 255))

        base.thumbnail((1100, 1100))
        base.save(os.path.join(PROOF, f"{pid}.jpg"), quality=90)

        for rname, ref in rec["refs"].items():
            n = sum(1 for m in measures if m["ref"] == rname)
            rrows.append({
                "ref_id": ref["rid"], "record_id": pid, "branch": rec["branch"],
                "kind": ref["kind"], "object": ref["obj"],
                "cm_lo": f"{ref['cm'][0]:g}", "cm_hi": f"{ref['cm'][1]:g}",
                "u_ref": f"{ref['u_ref']:.2f}", "basis": ref["basis"],
                "ref_grade": ref.get("grade", ""), "n_targets": n,
            })

    cols = ["mid", "record_id", "branch", "part", "ref_kind", "ref_id", "ref_cm_lo",
            "ref_cm_hi", "ref_px", "scale_cm_px", "tgt_px", "lo", "hi", "err_pct",
            "conf", "pose", "strict", "publishable", "evidence_grade", "note"]
    with open(os.path.join(D, "measurements.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in sorted(mrows, key=lambda x: x["mid"]):
            w.writerow(r)

    rcols = ["ref_id", "record_id", "branch", "kind", "object", "cm_lo", "cm_hi",
             "u_ref", "basis", "ref_grade", "n_targets"]
    with open(os.path.join(D, "references.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=rcols)
        w.writeheader()
        for r in sorted(rrows, key=lambda x: x["ref_id"]):
            w.writerow(r)

    print(f"measures {len(mrows)}  refs {len(rrows)}  photos {len({r['record_id'] for r in mrows})}")
    for r in mrows:
        print(f"  {r['mid']} {r['record_id']} {r['part']}: {r['lo']}–{r['hi']} cm "
              f"({r['err_pct']}% {r['conf']}) ref={r['ref_id']} {r['ref_kind']}")


if __name__ == "__main__":
    main()
