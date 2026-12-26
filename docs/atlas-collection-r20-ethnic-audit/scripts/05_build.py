#!/usr/bin/env python3
"""Stage 5: build ethnic-audit.csv and questionable.csv.

Joins: museum record (batch.json) + authored judgement (judgements.py) +
image manifest + net-new hash check against every tracked image already in the
repository.
"""
import csv
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(ROOT))
sys.path.insert(0, HERE)
from judgements import ROWS  # noqa: E402

CACHE = os.path.join(ROOT, "cache")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def repo_image_hashes(exclude_dir):
    """sha256 of every image already tracked by git outside this round's dir."""
    try:
        out = subprocess.run(["git", "-C", REPO, "ls-files"], capture_output=True,
                             text=True, check=True).stdout.split("\n")
    except Exception:
        return set()
    hashes = set()
    for rel in out:
        if not rel or exclude_dir in rel:
            continue
        if os.path.splitext(rel)[1].lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            continue
        p = os.path.join(REPO, rel)
        if os.path.exists(p) and os.path.getsize(p) < 40 * 1024 * 1024:
            hashes.add(sha256(p))
    return hashes


def main():
    batch = {r["inv"]: r for r in json.load(open(os.path.join(CACHE, "batch.json")))}
    audit = json.load(open(os.path.join(CACHE, "audit-set.json")))
    imgs = {r["inv"]: r for r in json.load(open(os.path.join(CACHE, "image-manifest.json")))}
    cards = json.load(open(os.path.join(CACHE, "cards.json")))

    prior = repo_image_hashes(os.path.basename(ROOT))
    seen, rows = set(), []
    for i, rec in enumerate(audit, 1):
        inv = rec["inv"]
        j = ROWS[inv]
        F = rec["fields"]
        im = imgs[inv]["chosen"]
        has_label = bool(j["label_card"] or j["place_card"])
        has_img = bool(im)
        grade = "A" if (has_label and has_img) else ("B" if (has_label or has_img) else "C")
        net_new, img_hash = "no", ""
        if im:
            path = os.path.join(ROOT, "images", im["file"])
            img_hash = sha256(path) if os.path.exists(path) else ""
            if img_hash and img_hash not in prior and img_hash not in seen:
                seen.add(img_hash)
                net_new = "yes"
        ethnic_modern = (F.get("ethnic") or [None])[0] or ""
        ethnic_old = (F.get("ethnic_old") or [None])[0] or ""
        if ethnic_modern or ethnic_old:
            ethnic_sv = " / ".join(x for x in (ethnic_modern, ethnic_old) if x)
        else:
            ethnic_sv = "未注"
        place = " | ".join(filter(None, [
            ";".join(F.get("region_used", [])), ";".join(F.get("region", [])),
            ";".join(F.get("country", [])),
        ])) or "未注"
        rows.append({
            "audit_id": f"EA{i:02d}",
            "institution_code": "SMVK-EM",
            "collection_no": inv,
            "masidn": rec["masidn"],
            "object_name_zh": ZH.get(inv, ""),
            "object_term_sv": ";".join(rec["headline_sv"]),
            "dress_class": rec["dress_reason"],
            "ethnic_museum_sv": ethnic_sv,
            "ethnic_museum_field": "Etnisk grupp / ursprung (text)" if ethnic_modern else
                                   ("Etnisk grupp / tidigare benämning" if ethnic_old else ""),
            "ethnic_card_original_sv": j["label_card"] or "未注",
            "place_card_original": j["place_card"] or "未注",
            "place_museum_sv": place,
            "place_year_original": "1933（批次总注：Yunnan och Indochina）",
            "form_note": j["form"],
            "c1_caption": j["c1"],
            "c2_space": j["c2"],
            "c3_form_vs_bai": j["c3"],
            "verdict": j["verdict"],
            "verdict_basis": j["basis"],
            "evidence_grade": grade,
            "image_file": im["file"] if im else "",
            "image_w": im["width"] if im else "",
            "image_h": im["height"] if im else "",
            "image_license": im["license"] if im else "",
            "image_url": im["url"] if im else "",
            "card_id": cards.get(inv, {}).get("card_id") or "",
            "net_new": net_new,
            "note": j["note"],
        })

    cols = list(rows[0].keys())
    with open(os.path.join(ROOT, "ethnic-audit.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    # questionable.csv -- museum/legacy label says one thing, form points to Bai
    FLAG = {
        "1935.50.3718": ("彝族标（Lo-lo）", "上窄下宽兜式围腰+白线盘绣卷草缘+领口金属挂钩，与白族围腰同法",
                         "卡注 Hsi-o Lo-lo，且自注“汉人也戴”；无地点"),
        "1935.50.3719": ("彝族标（Lo-lo）", "黑地围腰+缘饰缎带层叠，近白族围腰做法",
                         "卡注 Hsi-o Lo-lo；无地点；无 ≥400px 影像"),
        "1935.50.3723": ("彝族标（Lo-lo）", "立领+金属领扣+缘饰绣带，正是白族立领做法",
                         "卡注 Hsi-o Lo-lo；且为可卸独立领片，非白族连裁式"),
        "1935.50.3753": ("傣标（Tai Kaw）", "深蓝上窄下宽围腰+下缘横向绣带，外形同白族扇形围腰",
                         "卡注 Tai Kaw；双面异工、缎条贴缝，白族围腰无此工"),
        "1935.50.3734": ("村名（Da-ming-an）", "窄带箍额+正面密排银泡钉，与大理海东白族额带同法",
                         "村名指向元江大明庵，非白族村；无尖齿部件"),
    }
    with open(os.path.join(ROOT, "questionable.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["audit_id", "collection_no", "object_name_zh", "museum_label",
                    "form_points_to_bai", "counter_evidence", "verdict", "need_to_settle"])
        for r in rows:
            if r["collection_no"] in FLAG:
                lab, pro, con = FLAG[r["collection_no"]]
                w.writerow([r["audit_id"], r["collection_no"], r["object_name_zh"], lab,
                            pro, con, r["verdict"],
                            "村籍原文或采集人日记中的村名/族名；单品形制不足以定案"])

    from collections import Counter
    print("rows", len(rows))
    print(Counter(r["verdict"] for r in rows))
    print(Counter(r["evidence_grade"] for r in rows))
    print("net_new images", sum(1 for r in rows if r["net_new"] == "yes"))
    print("with image", sum(1 for r in rows if r["image_file"]))


ZH = {
    "1935.50.3714": "童鞋", "1935.50.3715": "童鞋", "1935.50.3717": "腰带",
    "1935.50.3718": "围腰", "1935.50.3719": "围腰", "1935.50.3720": "发饰流苏",
    "1935.50.3721": "少女帽", "1935.50.3722": "帽", "1935.50.3723": "女装立领",
    "1935.50.3724": "女裤", "1935.50.3725": "女上衣", "1935.50.3726": "内衣",
    "1935.50.3729": "女鞋", "1935.50.3730": "腰带", "1935.50.3731": "耳坠",
    "1935.50.3732": "外套", "1935.50.3733": "坎肩", "1935.50.3734": "额带",
    "1935.50.3735": "女裤", "1935.50.3736": "女裙", "1935.50.3739": "挎包",
    "1935.50.3740": "女裙", "1935.50.3742": "头帕", "1935.50.3743": "头帕",
    "1935.50.3744": "头帕", "1935.50.3745": "头帕", "1935.50.3746": "腰带",
    "1935.50.3748": "头帕", "1935.50.3749": "发带", "1935.50.3750": "男上衣",
    "1935.50.3751": "坎肩", "1935.50.3752": "短上衣", "1935.50.3753": "围腰",
    "1935.50.3754": "护耳", "1935.50.3755": "发网", "1935.50.3756": "裙",
    "1935.50.3757": "头帕", "1935.50.3758": "短上衣", "1935.50.3759": "围腰",
    "1935.50.3760": "无袖上衣", "1935.50.3761": "耳坠", "1935.50.3762": "绑腿",
    "1935.50.3763": "女裤", "1935.50.3764": "女上衣", "1935.50.3771": "女裙",
    "1935.50.3795": "染齿颜料盒", "1935.50.3796": "染齿颜料盒",
    "1935.50.3798": "裙", "1935.50.3799": "裙", "1935.50.3800": "裙",
    "1935.50.3801": "腰带", "1935.50.3802": "腰带", "1935.50.3803": "腰带",
    "1935.50.3804": "腰带", "1935.50.3829": "头饰", "1935.50.3831": "头巾",
    "1935.50.3832": "上衣", "1935.50.3833": "胸兜", "1935.50.3834": "裤",
    "1935.50.3835": "腰带", "1935.50.3836": "腰带", "1935.50.3838": "长衫",
    "1935.50.3839": "坎肩", "1935.50.3840": "耳饰", "1935.50.3841": "木屐",
    "1935.50.3842": "草凉鞋", "1935.50.3843": "银镯", "1935.50.3844": "银镯",
    "1935.50.3845": "铜镯", "1935.50.3846": "银链胸饰", "1935.50.3847": "银镯",
}

if __name__ == "__main__":
    main()
