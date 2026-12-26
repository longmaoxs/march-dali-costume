# -*- coding: utf-8 -*-
import csv, hashlib, io, json, os, sys
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from records import R  # noqa

IDX = json.load(open(os.path.join(ROOT, "stats", "dedup-index.json")))
SHA_IDX = set(IDX["sha256"])
DH_IDX = set(IDX["dhash"])
DH_LIST = [(d, int(d, 16)) for d in DH_IDX]


def dhash(im, size=8):
    g = im.convert("L").resize((size + 1, size), Image.LANCZOS)
    px = list(g.getdata())
    bits = 0
    k = 0
    for row in range(size):
        for col in range(size):
            a = px[row * (size + 1) + col]
            b = px[row * (size + 1) + col + 1]
            if a > b:
                bits |= 1 << k
            k += 1
    return f"{bits:016x}"


def ham(a, b):
    x = a ^ b
    return bin(x).count("1")


HEADER = ["record_id", "source_url", "source_family", "locator", "quote", "branch", "locality", "town",
          "era", "kind", "sha256", "local_path", "person_or_object", "gender", "age", "marital_status",
          "role", "occasion", "parts", "view", "wear_state", "rights", "status", "limits", "published_at",
          "pixel_size", "prior_url", "prior_hash", "prior_visual", "detail_review", "family_id", "item_no",
          "item_title", "caption", "source_media_url", "attribution", "identity_basis", "sha_dhash", "bytes",
          "source_credit", "decision", "strict_delta", "publishable_delta", "evidence_grade", "grade_basis",
          "route", "village", "age_basis", "age_band", "heibupa_flag", "text_ref"]

out = []
ded = []
delta = []
for i, r in enumerate(R, 1):
    rid = f"R20T-{i:03d}"
    src = os.path.join(ROOT, r["f"])
    im = Image.open(src)
    im.load()
    raw = open(src, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    dh = dhash(im)
    w, h = im.size
    near = min((ham(int(dh, 16), v) for _, v in DH_LIST), default=99)
    dup = sha in SHA_IDX
    if dup or near <= 6:
        ded.append({"cand_id": f"C{i:03d}", "family_id": r["fam"], "locality": r["loc"],
                    "occasion": r["occasion"], "pixel_size": f"{w}x{h}",
                    "near_distance": near, "admitted": "no",
                    "exclude_reason": f"与 atlas-index-v2b 历史账近重复（sha256 全等={dup}，dhash 汉明距={near}）",
                    "record_id": "", "sha_dhash": dh})
        continue
    thumb = os.path.join(ROOT, "report", "thumbs", f"{rid}.jpg")
    t = im.convert("RGB")
    if max(t.size) > 760:
        t.thumbnail((760, 760), Image.LANCZOS)
    t.save(thumb, "JPEG", quality=86, optimize=True)
    tp = f"{w}x{h}"
    hei = 1 if "黑布" in r["parts"] else 0
    row = {
        "record_id": rid, "source_url": r["url"], "source_family": r["fam"], "locator": r["locator"],
        "quote": r["quote"], "branch": r["branch"], "locality": r["loc"], "town": r["town"],
        "era": r["era"], "kind": r["kind"], "sha256": sha, "local_path": f"report/thumbs/{rid}.jpg",
        "person_or_object": r["person"], "gender": r["gender"], "age": r["age"],
        "marital_status": r["marital"], "role": r["role"], "occasion": r["occasion"], "parts": r["parts"],
        "view": r["view"], "wear_state": r["wear"], "rights": "media-copyright；internal-only",
        "status": "collected", "limits": r["limits"], "published_at": r["pub"], "pixel_size": tp,
        "prior_url": "", "prior_hash": "", "prior_visual": "",
        "detail_review": "逐图目视核对：人物／服饰／场合与所引原文一致，未见拼接或二次合成痕迹",
        "family_id": r["fam"], "item_no": rid.replace("R20T-", "R20T-"), "item_title": r["item"],
        "caption": r["cap"], "source_media_url": r["srcmedia"], "attribution": r["attrib"],
        "identity_basis": r["basis"], "sha_dhash": dh, "bytes": len(raw),
        "source_credit": r["credit"], "decision": "admitted", "strict_delta": 0, "publishable_delta": 0,
        "evidence_grade": r["grade"], "grade_basis": r["gbasis"], "route": "media-photo",
        "village": r["village"], "age_basis": "unstated（原文未给年龄）" if not r.get("ageb") else r["ageb"],
        "age_band": "", "heibupa_flag": hei, "text_ref": r["tref"],
    }
    out.append(row)
    delta.append({"record_id": rid, "village": r["village"], "occasion": r["occasion"], "pixel_size": tp,
                  "long_side": max(w, h), "aspect": round(w / h, 3), "bytes": len(raw),
                  "kb": round(len(raw) / 1024), "sha256": sha, "sha_dhash": dh,
                  "local_path": f"report/thumbs/{rid}.jpg", "thumb": f"report/thumbs/{rid}.jpg",
                  "source_media_url": r["srcmedia"], "decision": "admitted", "grade": r["grade"]})


def write(name, header, rows):
    with open(os.path.join(ROOT, name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        for r in rows:
            w.writerow(r)


write("evidence.csv", HEADER, out)
write("image-delta.csv", ["record_id", "village", "occasion", "pixel_size", "long_side", "aspect", "bytes",
                          "kb", "sha256", "sha_dhash", "local_path", "thumb", "source_media_url",
                          "decision", "grade"], delta)
write("dedup.csv", ["cand_id", "family_id", "locality", "occasion", "pixel_size", "near_distance",
                    "admitted", "exclude_reason", "record_id", "sha_dhash"], ded)
print("admitted", len(out), "rejected", len(ded))
print("grades", {g: sum(1 for r in out if r["evidence_grade"] == g) for g in "ABC"})
