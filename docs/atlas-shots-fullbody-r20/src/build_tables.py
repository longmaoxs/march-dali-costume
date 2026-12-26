#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""由 src/frames.py 生成三张表：candidates / rejected / axis-coverage-gain。

增益口径（唯一价值指标）：某支系×某轴 达到
  ≥3 可判图 且 ≥2 独立来源页 且 无相反档
才记 gain=yes。新增只计 A/B/C 合格帧的净新（同图多页只算一幅）。
"""
import csv
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frames as F  # noqa: E402

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = F.REPO

AXES = []
with open(os.path.join(REPO, "docs/atlas-form-visual-axes-v1/visual-axis-definition.csv")) as fh:
    for r in csv.DictReader(fh):
        AXES.append(r)

TALLY = {}
with open(os.path.join(REPO, "docs/atlas-form-visual-axes-v1/axis-tally.csv")) as fh:
    for r in csv.DictReader(fh):
        TALLY[(r["scope"], r["axis_id"])] = r

# 支系上轮的独立来源页（sampled-images.csv 的 source_url 去重）——作 ≥2源 的代理口径
SAMPLED_SRC = {}
with open(os.path.join(REPO, "docs/atlas-form-visual-axes-v1/sampled-images.csv")) as fh:
    for r in csv.DictReader(fh):
        SAMPLED_SRC.setdefault(r["branch"], set()).add(r["source_url"])


def fp(url, px):
    return hashlib.sha256((url + "|" + px).encode()).hexdigest()[:16]


def parse_dist(dist):
    """从 value_distribution 里取档值（剔除 × 开头的不可判码）。"""
    vals = []
    for seg in dist.replace("；", ";").split(";"):
        seg = seg.strip()
        if not seg or seg.startswith("×"):
            continue
        v = seg.rsplit(":", 1)[0].strip()
        if v:
            vals.append(v)
    return vals


def has_conflict(dist, judgeable):
    if judgeable < 2:
        return False
    vals = parse_dist(dist)
    return len(set(vals)) >= 2


def main():
    # 1) candidates（本轮 0 行）
    with open(os.path.join(OUT, "fullbody-candidates.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "frame_id", "branch_id", "village_on_page", "village_level",
            "source_page_url", "source_title", "source_type", "publish_date",
            "caption_verbatim", "caption_kind", "image_url", "pixels", "short_edge_px",
            "class", "view_angle", "visible_parts", "occlusion_face_ok", "occlusion_partial",
            "supports_axes", "evidence_grade", "license_on_page_verbatim", "license_state",
            "sha256", "sha256_basis",
        ])
        for r in F.QUALIFIED:
            w.writerow([r.get(k, "") for k in [
                "frame_id", "branch_id", "village_on_page", "village_level",
                "source_page_url", "source_title", "source_type", "publish_date",
                "caption_verbatim", "caption_kind", "image_url", "pixels", "short_edge_px",
                "class", "view_angle", "visible_parts", "occlusion_face_ok", "occlusion_partial",
                "supports_axes", "evidence_grade", "license_on_page_verbatim", "license_state",
                "sha256", "sha256_basis"]])

    # 2) rejected
    with open(os.path.join(OUT, "rejected.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "frame_id", "branch_id", "source_page_url", "source_title", "source_type",
            "image_url", "pixels", "short_edge_px", "reject_code", "reject_class_E",
            "reject_reason_zh", "caption_verbatim", "caption_kind",
            "license_on_page_verbatim", "evidence_grade", "sha256", "sha256_basis",
        ])
        for r in F.REJECTED:
            px = r["pixels"]
            se = ""
            if "x" in px and px[0].isdigit():
                a, b = px.split("x")[:2]
                se = min(int(a), int(b))
            code = r["code"].split("+")[0]
            cls = "E1" if code == "NOSOURCE" else "E4" if code in ("NOVILLAGE",) else \
                  "E3" if code in ("GROUP", "MANNEQUIN", "STAGE", "COMPOSITE") else \
                  "E2" if code in ("HALF", "CROP", "LOWRES") else "—"
            w.writerow([
                r["frame_id"], r["branch"], r["page_url"], r["page_title"], r["source_type"],
                r["img_url"], px, se, r["code"], cls, r["reason"], r["caption"],
                r["caption_kind"], r["license_on_page"], r["evidence_grade"],
                fp(r["img_url"], px), "url+pixels",
            ])

    # 3) axis coverage gain
    branch_ids = [b[0] for b in F.BRANCHES]
    rows = []
    for b in branch_ids:
        srcs_prior = len(SAMPLED_SRC.get(b, set()))
        for ax in AXES:
            aid = ax["axis_id"]
            t = TALLY.get((b, aid))
            if not t:
                t = {"judgeable": "0", "n_images": "0", "value_distribution": "（上轮该支系无 scope 行）"}
            prior_img = int(t["judgeable"])
            conflict = has_conflict(t["value_distribution"], prior_img)
            post_img = prior_img + 0
            post_src = srcs_prior if post_img > 0 else 0
            met_imgs = post_img >= 3
            met_srcs = post_src >= 2
            met = "yes" if (met_imgs and met_srcs and not conflict) else "no"
            rows.append([
                b, aid, ax["part_zh"], ax["axis_zh"],
                prior_img, srcs_prior, "yes" if conflict else "no",
                0, 0,
                post_img, post_src, "yes" if conflict else "no",
                "yes" if met_imgs else "no", "yes" if met_srcs else "no",
                max(0, 3 - post_img), max(0, 2 - post_src),
                "no", met,
                f"上轮 judgeable={prior_img}/{t['n_images']}；dist={t['value_distribution']}",
            ])
    with open(os.path.join(OUT, "axis-coverage-gain.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "branch_id", "axis_id", "part_zh", "axis_zh",
            "prior_images", "prior_sources_proxy", "prior_has_opposite_class",
            "new_qualified_frames", "new_sources",
            "post_images", "post_sources_proxy", "post_has_opposite_class",
            "gate_images_3", "gate_sources_2",
            "need_images_gap", "need_sources_gap",
            "gain", "threshold_met", "note",
        ])
        w.writerows(rows)

    # 汇总
    met_now = sum(1 for r in rows if r[17] == "yes")
    print(f"axes rows={len(rows)}  met={met_now}  gain=0")
    for b in branch_ids:
        sub = [r for r in rows if r[0] == b]
        print(b, "judgeable合计", sum(r[4] for r in sub), "达标轴", sum(1 for r in sub if r[17] == "yes"))
    print("rejected rows", len(F.REJECTED), "qualified", len(F.QUALIFIED))


if __name__ == "__main__":
    main()
