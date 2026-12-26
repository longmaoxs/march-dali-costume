# -*- coding: utf-8 -*-
"""v3 出表：读 _work/obs.jsonl（判读记录）→ measurements-v3.csv / references-v3.csv /
_unmeasurable 转 unmeasurable-v3.csv / landmarks-v3.yaml / proofs/<pid>.jpg。

口径与 v1 完全一致（docs/atlas-collection-r20-photo-measure/method.md）：
同图内换算 s=(cm_lo+cm_hi)/2/L_ref；u=sqrt(u_ref²+u_land²+u_proj²+u_lens²+u_depth²)；
u_land=3px/min(L_ref,L_t)；区间半宽≥5%；<20 取 0.5、20–50 取 1、>50 取 2；
可信度 高≤0.08 / 中≤0.15 / 低>0.15；strict=publishable=0。
"""
import csv
import json
import math
import os

import yaml
from PIL import Image, ImageDraw

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.path.join(D, "..", "..", ".."))
PROOF = os.path.join(D, "proofs")
MIN_HALF = 0.05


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


def main():
    obs = [json.loads(l) for l in open(os.path.join(D, "_work", "obs.jsonl"), encoding="utf-8") if l.strip()]
    unm = [json.loads(l) for l in open(os.path.join(D, "_work", "unmeas.jsonl"), encoding="utf-8") if l.strip()]
    os.makedirs(PROOF, exist_ok=True)

    mrows, rrows, lms = [], [], {"meta": {"version": "v3", "method": "../atlas-collection-r20-photo-measure/method.md",
                                         "note": "只做扩容，判据与方法未改；proof 图见 proofs/。",
                                         "strict": 0, "publishable": 0}, "photos": {}}
    for rec in obs:
        pid = rec["pid"]
        ref = rec["ref"]
        rp, tp_all = ref["pts"], rec["measures"]
        src = os.path.join(ROOT, rec["file"])
        im = Image.open(src).convert("RGB")
        ann = []
        L_ref = dist(rp[0:2], rp[2:4])
        cm_lo, cm_hi = ref["cm"]
        s = ((cm_lo + cm_hi) / 2.0) / L_ref
        ann.append(("ref", rp, f"{ref['rid']} {L_ref:.0f}px"))
        lms["photos"][pid] = {"branch": rec["branch"], "file": rec["file"], "grade": rec["grade"],
                              "angle": rec["angle"], "distance": rec["distance"],
                              "occlusion": rec["occlusion"], "title": rec.get("title", ""),
                              "refs": {ref["rid"]: {"rid": ref["rid"], "kind": ref["kind"], "obj": ref["obj"],
                                                    "pts": rp, "cm": [cm_lo, cm_hi], "u_ref": ref["u_ref"],
                                                    "grade": rec["grade"], "basis": ref["basis"]}},
                              "measures": []}
        for m in tp_all:
            tp = m["tgt_px"]
            L_t = dist(tp[0:2], tp[2:4])
            v = L_t * s
            u = math.sqrt(ref["u_ref"] ** 2 + (3.0 / min(L_ref, L_t)) ** 2 + m["u_proj"] ** 2
                          + m["u_lens"] ** 2 + m["u_depth"] ** 2)
            half = max(u * v, MIN_HALF * v)
            st = step_for(v)
            lo, hi = round_to(v - half, st), round_to(v + half, st)
            conf = grade_of(u)
            mrows.append({"mid": m["mid"], "record_id": pid, "branch": rec["branch"], "part": m["part"],
                          "ref_kind": ref["kind"], "ref_id": ref["rid"],
                          "ref_cm_lo": f"{cm_lo:g}", "ref_cm_hi": f"{cm_hi:g}", "ref_px": f"{L_ref:.0f}",
                          "scale_cm_px": f"{s:.4f}", "tgt_px": f"{L_t:.0f}",
                          "lo": f"{max(lo, 0):g}", "hi": f"{hi:g}", "err_pct": f"{u*100:.1f}", "conf": conf,
                          "pose": m["pose"], "strict": 0, "publishable": 0, "evidence_grade": rec["grade"],
                          "note": m.get("note", "")})
            ann.append(("tgt", tp, f"{m['part']} {lo:g}-{hi:g}cm"))
            lms["photos"][pid]["measures"].append({"mid": m["mid"], "part": m["part"], "ref": ref["rid"],
                                                   "tgt_px": tp, "u_proj": m["u_proj"], "u_lens": m["u_lens"],
                                                   "u_depth": m["u_depth"], "pose": m["pose"],
                                                   "note": m.get("note", "")})
        base = im.copy()
        base.thumbnail((1100, 1100))
        sc = base.width / im.width
        dr = ImageDraw.Draw(base, "RGBA")
        for kind, pts, label in ann:
            x0, y0, x1, y1 = [v * sc for v in pts]
            if kind == "ref":
                dr.line([(x0, y0), (x1, y1)], fill=(0, 210, 60, 255), width=3)
                dr.text((x0 + 4, y0 - 16), label, fill=(0, 120, 20, 255))
            else:
                dr.line([(x0, y0), (x1, y1)], fill=(0, 220, 235, 255), width=3)
                for px, py in ((x0, y0), (x1, y1)):
                    dr.ellipse([px - 4, py - 4, px + 4, py + 4], outline=(235, 0, 0, 255), width=2)
                dr.text((min(x0, x1) + 4, min(y0, y1) + 4), label, fill=(0, 90, 120, 255))
        base.save(os.path.join(PROOF, f"{pid}.jpg"), quality=90)
        rrows.append({"ref_id": ref["rid"], "record_id": pid, "branch": rec["branch"], "kind": ref["kind"],
                      "object": ref["obj"], "cm_lo": f"{cm_lo:g}", "cm_hi": f"{cm_hi:g}",
                      "u_ref": f"{ref['u_ref']:.2f}", "basis": ref["basis"], "ref_grade": rec["grade"],
                      "n_targets": len(tp_all)})

    cols = ["mid", "record_id", "branch", "part", "ref_kind", "ref_id", "ref_cm_lo", "ref_cm_hi", "ref_px",
            "scale_cm_px", "tgt_px", "lo", "hi", "err_pct", "conf", "pose", "strict", "publishable",
            "evidence_grade", "note"]
    with open(os.path.join(D, "measurements-v3.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in sorted(mrows, key=lambda x: x["mid"]):
            w.writerow(r)

    rcols = ["ref_id", "record_id", "branch", "kind", "object", "cm_lo", "cm_hi", "u_ref", "basis",
             "ref_grade", "n_targets"]
    with open(os.path.join(D, "references-v3.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=rcols)
        w.writeheader()
        for r in sorted(rrows, key=lambda x: x["ref_id"]):
            w.writerow(r)

    ucols = ["record_id", "branch", "file", "title", "reason", "note"]
    with open(os.path.join(D, "unmeasurable-v3.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=ucols)
        w.writeheader()
        for r in unm:
            w.writerow({"record_id": r["pid"], "branch": r["branch"], "file": r["file"],
                        "title": r.get("title", ""), "reason": r["reason"], "note": r.get("note", "")})

    with open(os.path.join(D, "landmarks-v3.yaml"), "w", encoding="utf-8") as fh:
        yaml.safe_dump(lms, fh, allow_unicode=True, sort_keys=False)

    print(f"measures {len(mrows)} refs {len(rrows)} photos {len({r['record_id'] for r in mrows})} "
          f"unmeas {len(unm)}")
    for r in mrows:
        print(f"  {r['mid']} {r['record_id']} {r['part']}: {r['lo']}–{r['hi']} cm ({r['err_pct']}% {r['conf']}) "
              f"ref={r['ref_id']} {r['ref_kind']}")


if __name__ == "__main__":
    main()
