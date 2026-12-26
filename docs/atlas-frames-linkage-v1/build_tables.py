#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""① 帧号挂接：清点全库照片帧 → 同件归并 → 跨仓对齐 → 逐格 ① 判定。

输入（全部只读，不改上游一个字）：
  atlas-form-pilot/01-evidence/photos/E-P*.yaml   主库照片登记（89 张）
  atlas-form-pilot/docs/atlas-zhoucheng-wedding/figures.tsv   周城婚礼逐帧角度／主体
  atlas-form-pilot/docs/atlas-zhoucheng-wedding/image-delta.csv  同批帧的像素与落盘
  atlas-form-pilot/docs/atlas-diannan-zhoucheng/image-delta.csv  甸南／周城器物帧（含 CTCCC 正背对）
  atlas-collection-r7/docs/atlas-sameperson-angles/candidates.csv  同人组帧（G01–G11）
  atlas-r20-faces/docs/atlas-collection-r20-multi-face/faces.csv   跨仓"面"账（F-DN/F-YL/F-FY/F-HQ）
  atlas-overseas-r8/docs/atlas-overseas-r8/evidence.csv            海外仓 92 帧

输出：
  frame-inventory.csv      一行 = 一帧
  same-object-groups.csv   同件组（硬依据）与 unknown 组（写为什么判不了）
  one-frame-checklist.csv  51 格 ① pass／band／blank（直接喂 B 案重算）

纪律：不新采、不下载、不改上游 yaml；strict/publishable 一律 0，只记 evidence_grade；净新 0。
"""
import csv
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(ROOT)  # march-dali-costume/

import yaml  # noqa: E402

# ---------------------------------------------------------------- 角度口径
# 严格面：正 0±10／侧 90±10／背 180±10。斜侧（30–60°）记 near，不入严格面。
STRICT = {"正": "正 0±10", "侧": "侧 90±10", "背": "背 180±10"}

FRONT_WORDS = ("正面", "正向", "full-body front", "front", "studio", "seated full-body",
               "museum display front", "portrait half-body front", "standing full-body front")
BACK_WORDS = ("背面", "背向", "后向", "back")
SIDE_WORDS = ("严格侧面", "侧面", "侧向", "profile", "side detail", "half-body profile")
NEAR_WORDS = ("斜侧", "正斜", "斜向", "斜前", "斜俯", "斜上", "侧后", "背斜", "three-quarter",
              "three-quarter", "3/4")
FLAT_WORDS = ("平铺", "平放", "flat object", "俯拍", "俯视", "顶面", "high-angle")
GROUP_WORDS = ("群像", "合影", "列队", "群舞", "群体", "group", "figures", "procession",
               "street", "scene", "crowd", "family", "couple", "two figures", "three figures",
               "队", "同框")
DETAIL_WORDS = ("特写", "局部", "近景细节", "detail", "close-up", "裁切", "标签", "文字")


def classify(raw, person_count=None, flat=None):
    """返回 (angle_class, strict_face, near_face, notes_list)。"""
    s = (raw or "").strip()
    low = s.lower()
    notes = []
    if not s:
        return "未注", "无", "无", ["无角度标注"]
    # 群体照：角度照记，但一人一物不可归面
    is_group = any(w.lower() in low for w in GROUP_WORDS)
    if any(w in s for w in ("拼图", "拼版", "拼贴", "文字", "标签", "四格", "组合")):
        return "拼版", "无", "无", ["拼版／文字页：一帧内含多格，按同框计，不作单帧单一角度"]
    if any(w in s for w in FLAT_WORDS):
        flat = True
    # 先判斜（含"正斜"）——斜不能冒充严格面
    if any(w.lower() in low for w in NEAR_WORDS):
        return "斜", "无", "斜", ["斜侧不入严格面"]
    if any(w.lower() in low for w in SIDE_WORDS):
        return "侧", "侧", "无", ([] if not is_group else ["群体照，侧向不作单件侧面"])
    if any(w.lower() in low for w in BACK_WORDS):
        return "背", "背", "无", ([] if not is_group else ["群体照，背向不作单件背面"])
    if any(w.lower() in low for w in FRONT_WORDS):
        return "正", "正", "无", ([] if not is_group else ["群体照，正向不作单件正面"])
    if any(w.lower() in low for w in DETAIL_WORDS):
        return "特写", "无", "无", ["特写／局部，无整面"]
    return "未注", "无", "无", ["角度词不在口径表内"]


def short_side(w, h):
    try:
        w, h = int(w), int(h)
    except (TypeError, ValueError):
        return None
    return min(w, h)


def px_gate(ss):
    if ss is None:
        return "unknown"
    return "ok" if ss >= 400 else "fail"


def sentence(t):
    return " ".join((t or "").split())


# ---------------------------------------------------------------- 1. 主库照片册
def load_ep_cards():
    cards = []
    for f in sorted(glob.glob(os.path.join(ROOT, "01-evidence/photos/E-P*.yaml"))):
        d = yaml.safe_load(open(f))
        d["_yaml"] = os.path.relpath(f, ROOT)
        cards.append(d)
    return cards


OBJECT_WORDS = ("人台", "扎染布", "扎染九种", "纹样", "布（", "布晾", "布、")
GROUP_WORDS_CN = ("群像", "群体", "列队", "群舞", "五人", "四人", "多人", "两人", "两组",
                  "多角度并置", "排面", "群")


def subject_type(d):
    """人物／器物／群体。群体=画面里可数到 ≥2 名同装个体且无单一目标；
    「新娘与新郎合影」按新娘单目标记人物。"""
    title = d.get("title", "")
    if d.get("wear_state") in ("flat", "离体", "陈列"):
        return "器物"
    if any(k in title for k in OBJECT_WORDS):
        return "器物"
    if "新娘与新郎" in title or "新娘与新郎合影" in title:
        return "人物"
    if any(k in title for k in GROUP_WORDS_CN):
        return "群体"
    return "人物"


# 24 张本地图未在 yaml 写 local_path，按文件名＋题名＋像素三方对齐后补记（只读，不改 yaml）
LOCAL_LINK = {
    "dali-yunnan/w01-ghost-full-front.jpg": "E-P021",
    "dali-yunnan/w02-ghost-full-front.jpg": "E-P022",
    "dali-yunnan/w03-mannequin-full-front.jpg": "E-P023",
    "dali-yunnan/w04-mannequin-full-front.jpg": "E-P024",
    "dali-yunnan/w05-1963-side.jpg": "E-P025",
    "dali-yunnan/w06-group-full-front.jpg": "E-P026",
    "dali-yunnan/w07-textile-flat.jpg": "E-P027",
    "dali-yunnan/w08-textile-flat.jpg": "E-P028",
    "dali-yunnan/w09-elder-close-a.jpg": "E-P029",
    "dali-yunnan/w10-elder-half-b.jpg": "E-P030",
    "dali-yunnan/w11-elder-head-close-b.jpg": "E-P031",
    "heqing-dianbei/p01-back-worn.jpg": "E-P009",
    "heqing-dianbei/p02-object-side.jpg": "E-P010",
    "heqing-dianbei/p03-back-worn2.jpg": "E-P011",
    "heqing-dianbei/p04-front-seated.jpg": "E-P017",
    "heqing-dianbei/p05-front-street.jpg": "E-P013",
    "heqing-dianbei/p05-head-detail.jpg": "E-P019",
    "heqing-dianbei/p06-front-full.jpg": "E-P012",
    "heqing-dianbei/p06-head-detail.jpg": "E-P020",
    "heqing-dianbei/p07-group5.jpg": "E-P015",
    "heqing-dianbei/p08-front-night.jpg": "E-P014",
    "heqing-dianbei/p09-front-squat.jpg": "E-P018",
    "heqing-dianbei/p10-bride-couple.jpg": "E-P016",
    "heqing-dianbei/p15-sitting-weaving.jpg": "E-P044",
}

# ---------------------------------------------------------------- 组／卡片挂账（人工，逐条可回原表）
CARD_FRAMES = {
    "b-yunlong-head": ["E-P006", "E-P007", "E-P049", "E-P050", "E-P051", "E-P052", "E-P053", "E-P075"],
    "b-diannan-head-cap": ["F-DN-01", "F-DN-02", "F-DN-03", "F-DN-04", "F-DN-05",
                           "E-P001", "E-P002", "E-P003"],
    "b-zhoucheng-head-crown": ["Z23-18", "Z23-19", "Z23-20", "Z23-22", "Z23-23", "Z23-25",
                               "Z23-26", "Z23-27", "Z23-30", "Z23-31",
                               "E-P004", "E-P005", "E-P060"],
    "b-zhoucheng-head-scarf": ["E-P045", "E-P046", "E-P047", "zhou-03"],
    "b-zhoucheng-top": ["Z23-25", "Z23-26", "Z23-30", "Z23-31",
                        "006125-01", "006125-02", "001124-01", "001124-02",
                        "001126-01", "001126-02"],
    "b-zhoucheng-trouser": ["Z23-12", "Z23-26", "Z23-30"],
    "b-zhoucheng-shoe": ["Z23-12", "Z23-26", "Z23-30"],
    "b-heqing-head-fan": ["E-P009", "E-P010", "E-P019"],
    "b-heqing-head-scarf": ["E-P009", "E-P010", "E-P011", "E-P019", "E-P067"],
    "b-heqing-apron": ["E-P038", "E-P039", "E-P040", "E-P041", "E-P042", "E-P043"],
    "b-fengyu-head": ["E-P032", "E-P033", "E-P034", "E-P035", "E-P036", "E-P037"],
    "b-dengchuan-head": ["E-P083", "E-P084", "E-P085", "E-P086"],
    "b-lanping-head": ["gyshang-001"],
    "b-jinhua-head": ["E-P066", "G01-R1", "G01-R2"],
}

# ---------------------------------------------------------------- 构建
def main():
    rows, card_ref = [], {}

    # A. 主库照片册（89 张）
    cards = load_ep_cards()
    by_id = {c["id"]: c for c in cards}
    local_extra = {}
    for rel, cid in LOCAL_LINK.items():
        local_extra.setdefault(cid, rel)

    for c in cards:
        cid = c["id"]
        rel = c.get("local_path")
        unbound = False
        if not rel and cid in local_extra:
            rel = "01-evidence/photos/" + local_extra[cid]
            unbound = True
        path = os.path.join(ROOT, rel) if rel else ""
        exists = bool(path and os.path.exists(path))
        w, h = c.get("width_px"), c.get("height_px")
        if exists and not (w and h):
            try:
                from PIL import Image
                w, h = Image.open(path).size
            except Exception:
                pass
        ss = short_side(w, h)
        stype = subject_type(c)
        angle, strict, near, notes = classify(c.get("angle_raw") or c.get("angle"), c.get("person_count"))
        if stype == "群体" and strict != "无":
            strict = "无"
            notes.append("群体照：角度记在帧上，但不作单件%s面" % angle)
        if stype == "器物" and strict == "侧":
            notes.append("平放器物的侧面只判厚度，不冒充穿戴侧面")
        occl = c.get("occlusion") or ""
        if occl and occl not in ("无", "none"):
            notes.append("遮挡：%s" % occl)
        rows.append({
            "frame_id": cid,
            "source_repo": "atlas-form-pilot",
            "source_table": c["_yaml"],
            "record_id": cid,
            "frame_alias": "",
            "branch_id": c.get("branch", ""),
            "branch_cn": c.get("branch_cn", "") if c.get("branch_cn") else "",
            "file_path": rel or "",
            "file_on_disk": "yes" if exists else "no",
            "width_px": w or "",
            "height_px": h or "",
            "short_side_px": ss if ss else "",
            "px_gate": px_gate(ss),
            "angle_label": c.get("angle_raw") or c.get("angle", ""),
            "angle_class": angle,
            "strict_face": strict,
            "near_face": near,
            "angle_deg_est": "",
            "flat_object": "yes" if c.get("wear_state") in ("flat", "离体") else "no",
            "subject_type": stype,
            "subject_ref": c.get("title", ""),
            "person_count": c.get("person_count", ""),
            "wear_state": c.get("wear_state", ""),
            "occlusion": occl,
            "object_group": "",
            "same_object_status": "unknown",
            "registered_as": "photo-yaml(E-P)",
            "referenced_by_cards": "",
            "license_class": c.get("license_class", ""),
            "evidence_grade": c.get("evidence_grade", "") or c.get("grade", ""),
            "notes": "；".join(n for n in notes if n) + ("；yaml 未写 local_path，图在库内，按文件名＋题名＋像素对读后补记（未改 yaml）" if unbound else ""),
        })

    # B. 周城婚礼 lane（figures.tsv 角度；image-delta 像素）
    wz_dir = os.path.join(ROOT, "docs/atlas-zhoucheng-wedding")
    delta = {r["id"]: r for r in csv.DictReader(open(os.path.join(wz_dir, "image-delta.csv")))}
    with open(os.path.join(wz_dir, "figures.tsv"), encoding="utf-8") as f:
        figs = list(csv.DictReader(f, delimiter="\t"))
    for r in figs:
        d = delta.get(r["id"], {})
        w, h = d.get("width"), d.get("height")
        ss = short_side(w, h)
        stype = "人物"  # 双人同框仍是单一目标（新娘），不作群体
        if "拼版" in r["angle"] or "文字" in r["angle"]:
            stype = "器物"
        angle, strict, near, notes = classify(r["angle"])
        if "双人" in r["angle"] and strict != "无":
            notes.append("双人同框：角度以新娘／新郎各自计，单件归面需指明主体")
        notes.append("可见：%s" % sentence(r["visible"]))
        notes.append("限：%s" % sentence(r["limits"]))
        rows.append({
            "frame_id": r["id"],
            "source_repo": "atlas-form-pilot",
            "source_table": "docs/atlas-zhoucheng-wedding/figures.tsv",
            "record_id": r["id"],
            "frame_alias": "",
            "branch_id": ("heqing" if r["id"] == "N26-03" else
                          ("" if r["id"] == "N26-02" else
                           ("zhoucheng" if r["id"].startswith(("Z23", "Z17", "C26")) else ""))),
            "branch_cn": ("鹤庆（新华村旁支）" if r["id"] == "N26-03" else
                          ("语境" if r["id"] == "N26-02" else
                           ("周城" if r["id"].startswith(("Z23", "Z17", "C26")) else ""))),
            "file_path": ("build/atlas-zhoucheng-wedding/" + d["file"]) if d.get("file") else "",
            "file_on_disk": "yes" if d.get("file") and os.path.exists(
                os.path.join(ROOT, "build/atlas-zhoucheng-wedding", d["file"])) else "no",
            "width_px": w or "",
            "height_px": h or "",
            "short_side_px": ss or "",
            "px_gate": px_gate(ss),
            "angle_label": r["angle"],
            "angle_class": angle,
            "strict_face": strict,
            "near_face": near,
            "angle_deg_est": "",
            "flat_object": "no",
            "subject_type": stype,
            "subject_ref": r["subject"],
            "person_count": len(r["subject"].split("|")),
            "wear_state": "",
            "occlusion": "",
            "object_group": "",
            "same_object_status": "unknown",
            "registered_as": "lane-doc(figures.tsv+image-delta)",
            "referenced_by_cards": "",
            "license_class": "",
            "evidence_grade": "",
            "notes": "；".join(n for n in notes if n),
        })

    # C. 甸南／周城 lane（含 CTCCC 正背对）
    dn_dir = os.path.join(ROOT, "docs/atlas-diannan-zhoucheng")
    scope_cn = {"甸南": "diannan", "周城": "zhoucheng", "旁支·洱源": "eryuan",
                "旁支·剑川三河": "jianchuan", "旁支·鹤庆县域": "heqing",
                "旁支·大理州域": "dali-yunnan", "旁支·白族": "unattributed"}
    for r in csv.DictReader(open(os.path.join(dn_dir, "image-delta.csv"))):
        w, h = r.get("width"), r.get("height")
        ss = short_side(w, h)
        angle, strict, near, notes = classify(r["view"])
        flat = "平铺" in r["view"] or "俯" in r["view"]
        if flat and strict == "侧":
            notes.append("平放／俯视，侧面只判厚度")
        subj = r["subject"]
        stype = "器物" if any(k in subj for k in ("离体", "平铺", "布片", "样", "标签", "帽群", "绣鞋群",
                                                 "人台", "陈列", "展样", "器物")) else "人物"
        if "群像" in subj or "多人" in subj or "集会" in subj or "乐队" in subj or "舞" in subj:
            stype = "群体"
        if stype == "群体" and strict != "无":
            strict = "无"
            notes.append("群体／场景帧不作单件面")
        notes.append("可见：%s" % sentence(r.get("visible", "")))
        notes.append("限：%s" % sentence(r.get("limits", "")))
        rows.append({
            "frame_id": r["id"],
            "source_repo": "atlas-form-pilot",
            "source_table": "docs/atlas-diannan-zhoucheng/image-delta.csv",
            "record_id": r["id"],
            "frame_alias": {"old-115": "E-P059"}.get(r["id"], ""),
            "branch_id": scope_cn.get(r["scope"], ""),
            "branch_cn": r["scope"],
            "file_path": r.get("path", ""),
            "file_on_disk": "yes" if r.get("path") and os.path.exists(os.path.join(ROOT, r["path"])) else "no",
            "width_px": w or "",
            "height_px": h or "",
            "short_side_px": ss or "",
            "px_gate": px_gate(ss),
            "angle_label": r["view"],
            "angle_class": angle,
            "strict_face": strict,
            "near_face": near,
            "angle_deg_est": "",
            "flat_object": "yes" if flat else "no",
            "subject_type": stype,
            "subject_ref": subj,
            "person_count": "",
            "wear_state": "flat" if flat else "",
            "occlusion": "",
            "object_group": "",
            "same_object_status": "unknown",
            "registered_as": "lane-doc(image-delta)",
            "referenced_by_cards": "",
            "license_class": "",
            "evidence_grade": "",
            "notes": "；".join(n for n in notes if n) + "；来源 %s" % r["source"],
        })

    # D. atlas-collection-r7 同人组帧
    r7 = os.path.join(PARENT, "atlas-collection-r7/docs/atlas-sameperson-angles/candidates.csv")
    alias = {"G10-R1": "Z23-25", "G10-R2": "Z23-26", "G10-R3": "Z23-30", "G10-R4": "Z23-31",
             "G11-R1": "C26-01", "G11-R2": "C26-12", "G11-R3": "C26-23",
             "G11-R4": "C26-28", "G11-R5": "C26-42"}
    for r in csv.DictReader(open(r7)):
        w, h = r["width"], r["height"]
        ss = short_side(w, h)
        angle, strict, near, notes = classify(r["view"])
        notes.append("组判：%s" % sentence(r.get("locator_caption", ""))[:80])
        if r["candidate_id"] in alias:
            notes.append("别名 %s：登记 sha256 %s… 与主库帧同值；r7 缓存件为另一次取图（画面灰度相关 0.99999）" % (
                alias[r["candidate_id"]], r["sha256"][:12]))
        rows.append({
            "frame_id": r["candidate_id"],
            "source_repo": "atlas-collection-r7",
            "source_table": "docs/atlas-sameperson-angles/candidates.csv",
            "record_id": r.get("record_id") or "",
            "frame_alias": alias.get(r["candidate_id"], ""),
            "branch_id": scope_cn.get(r["branch"], r["branch"]) if r["branch"] in scope_cn else r["branch"],
            "branch_cn": r["branch"],
            "file_path": "atlas-collection-r7/evidence/cache/atlas-sameperson-angles/" + r.get("asset", ""),
            "file_on_disk": "yes" if r.get("asset") and os.path.exists(
                os.path.join(PARENT, "atlas-collection-r7/evidence/cache/atlas-sameperson-angles", r["asset"])) else "no",
            "width_px": w,
            "height_px": h,
            "short_side_px": ss,
            "px_gate": px_gate(ss),
            "angle_label": r["view"],
            "angle_class": angle,
            "strict_face": strict,
            "near_face": near,
            "angle_deg_est": "",
            "flat_object": "no",
            "subject_type": "群体" if "双人" in r["view"] or "组" in r["view"] else "人物",
            "subject_ref": r.get("subject", ""),
            "person_count": "",
            "wear_state": "",
            "occlusion": "",
            "object_group": "",
            "same_object_status": "unknown",
            "registered_as": "cross-repo(candidates)",
            "referenced_by_cards": "",
            "license_class": "",
            "evidence_grade": "",
            "notes": "；".join(n for n in notes if n),
        })

    # E. atlas-r20-faces 面账
    faces = os.path.join(PARENT, "atlas-r20-faces/docs/atlas-collection-r20-multi-face/faces.csv")
    for r in csv.DictReader(open(faces)):
        deg = r.get("angle_deg", "")
        angle, strict, near, notes = classify(r["angle_label"])
        ss = ""
        if deg and r.get("tolerance_ok") == "yes":
            notes.append("角度 %s°（±10 容差内）" % deg)
        notes.append("同件：%s" % sentence(r.get("identity_basis", "")))
        if "未同框" in r.get("identity_strength", ""):
            notes.append("强度：%s" % r["identity_strength"])
        rows.append({
            "frame_id": r["face_id"],
            "source_repo": "atlas-r20-faces",
            "source_table": "docs/atlas-collection-r20-multi-face/faces.csv",
            "record_id": "",
            "frame_alias": "",
            "branch_id": r.get("branch_id", ""),
            "branch_cn": "",
            "file_path": "docs/atlas-collection-r20-multi-face/_work/pages/（面账未逐帧记文件名）",
            "file_on_disk": "unknown",
            "width_px": "",
            "height_px": "",
            "short_side_px": ss,
            "px_gate": "unknown",
            "angle_label": r["angle_label"],
            "angle_class": angle,
            "strict_face": strict,
            "near_face": near,
            "angle_deg_est": deg,
            "flat_object": "no",
            "subject_type": "人物",
            "subject_ref": r.get("part_name", ""),
            "person_count": "",
            "wear_state": r.get("wear_state", ""),
            "occlusion": "",
            "object_group": "",
            "same_object_status": "unknown",
            "registered_as": "cross-repo(faces)",
            "referenced_by_cards": "",
            "license_class": "",
            "evidence_grade": r.get("evidence_grade", ""),
            "notes": "；".join(n for n in notes if n),
        })

    # F. 海外仓
    ov = os.path.join(PARENT, "atlas-overseas-r8/docs/atlas-overseas-r8/evidence.csv")
    for r in csv.DictReader(open(ov)):
        ps = r.get("pixel_size", "")
        w, h = (ps.split("×") + ["", ""])[:2] if "×" in ps else ("", "")
        ss = short_side(w, h)
        angle, strict, near, notes = classify(r["view"])
        if "?" in r["view"]:
            strict, near = "无", "无"
            notes.append("视图标注带问号，按未注处理")
        if r.get("wear_state") == "flat":
            notes.append("平放器物")
        if not r.get("branch"):
            notes.append("原表未给支系归属（ethnicity 未证）")
        rows.append({
            "frame_id": r["record_id"],
            "source_repo": "atlas-overseas-r8",
            "source_table": "docs/atlas-overseas-r8/evidence.csv",
            "record_id": r["record_id"],
            "frame_alias": "",
            "branch_id": r.get("branch", ""),
            "branch_cn": "",
            "file_path": r.get("local_path", ""),
            "file_on_disk": "yes" if r.get("local_path") else "unknown",
            "width_px": w,
            "height_px": h,
            "short_side_px": ss or "",
            "px_gate": px_gate(ss),
            "angle_label": r["view"],
            "angle_class": angle,
            "strict_face": strict,
            "near_face": near,
            "angle_deg_est": "",
            "flat_object": "yes" if r.get("wear_state") == "flat" else "no",
            "subject_type": "器物" if r.get("wear_state") == "flat" else
                           ("群体" if any(k in r["view"] for k in ("group", "figures", "street", "scene",
                                                                  "procession", "couple", "family", "two figures",
                                                                  "three figures")) else "人物"),
            "subject_ref": r.get("person_or_object", ""),
            "person_count": "",
            "wear_state": r.get("wear_state", ""),
            "occlusion": "",
            "object_group": "",
            "same_object_status": "unknown",
            "registered_as": "cross-repo(overseas)",
            "referenced_by_cards": "",
            "license_class": r.get("license_class", ""),
            "evidence_grade": "",
            "notes": "；".join(n for n in notes if n) + "；%s" % r.get("institution", ""),
        })

    # 兰坪唯一一帧：只登在 docs/atlas-form-round11/evidence.csv（观远《尚》60 组）
    r11 = os.path.join(ROOT, "docs/atlas-form-round11/evidence.csv")
    lan = None
    for r in csv.DictReader(open(r11)):
        if r["photo_file"] == "gyshang-001.jpg":
            lan = r
            break
    if lan:
        w, h = lan["width"], lan["height"]
        ss = short_side(w, h)
        angle, strict, near, notes = classify(lan["orient"])
        notes.append("该册只登记取景（%s）与可辨度，不含角度带；本条角度取自 orient 字段" % lan["frame"])
        rows.append({
            "frame_id": "gyshang-001", "source_repo": "atlas-form-pilot",
            "source_table": "docs/atlas-form-round11/evidence.csv",
            "record_id": lan["record_id"], "frame_alias": "",
            "branch_id": "lanping", "branch_cn": "兰坪",
            "file_path": "（round11 图池，未落到 01-evidence/photos）", "file_on_disk": "unknown",
            "width_px": w, "height_px": h, "short_side_px": ss, "px_gate": px_gate(ss),
            "angle_label": lan["orient"], "angle_class": angle, "strict_face": strict,
            "near_face": near, "angle_deg_est": "", "flat_object": "no",
            "subject_type": "人物", "subject_ref": lan["item_title"],
            "person_count": "", "wear_state": "", "occlusion": "",
            "object_group": "", "same_object_status": "unknown",
            "registered_as": "lane-doc(round11 evidence)", "referenced_by_cards": "",
            "license_class": "", "evidence_grade": "",
            "notes": "；".join(n for n in notes if n) + "；" + sentence(lan["observation"])[:120],
        })

    # ------------------------------------------------------------ 400px／遮挡门槛（原样单列，不放宽）
    for r in rows:
        occ = r.get("occlusion") or ""
        try:
            occv = float(str(occ).strip() or 0)
        except ValueError:
            occv = 0.0
        r["occlusion_ratio"] = occv if occ else ""
        if r["px_gate"] == "fail":
            r["measure_gate"] = "no-px(<400)"
        elif r["px_gate"] == "unknown":
            r["measure_gate"] = "unknown-px"
        elif occv >= 0.4:
            r["measure_gate"] = "occluded(>=0.4)"
        else:
            r["measure_gate"] = "ok"

    # ------------------------------------------------------------ 面是否可用于 ①
    for r in rows:
        if r["strict_face"] == "无":
            r.setdefault("face_usable", "no-face")
            continue
        if r["subject_type"] == "群体":
            r["face_usable"] = "no-group"
        elif r["flat_object"] == "yes" and r["strict_face"] == "侧":
            r["face_usable"] = "no-flat-side"
        elif r["angle_class"] == "特写":
            r["face_usable"] = "no-detail"
        else:
            r["face_usable"] = "yes"

    # ------------------------------------------------------------ 同件组（人工，硬依据）' 
    groups = [
        dict(object_id="OBJ-CTC-006125", object_name="周城 中年女盛装上衣（CTCCC 006125）",
             branch_id="zhoucheng", branch_cn="周城", part_slot="top",
             frames=["006125-01", "006125-02"],
             basis_type="器物号", strength="硬",
             basis_quote="locator「0061250000 图廊 AFL／ABL」＋两帧底边均印馆方器物号 6125 与色卡",
             verdict="same_object",
             caveat="平铺正／背，同一器物号；非穿戴照，布面褶皱为平放态",
             used_by_cells="b-zhoucheng-top（旁证：非新娘红绣衣变体）"),
        dict(object_id="OBJ-CTC-001124", object_name="周城 老妇盛装背心（CTCCC 001124）",
             branch_id="zhoucheng", branch_cn="周城", part_slot="top",
             frames=["001124-01", "001124-02"],
             basis_type="器物号", strength="硬",
             basis_quote="locator「0011240000 图廊 AFL／ABL」＋底边印 1124 与色卡",
             verdict="same_object",
             caveat="平铺正／背；老妇变体，非新娘",
             used_by_cells="b-zhoucheng-top（旁证：非新娘红绣衣变体）"),
        dict(object_id="OBJ-CTC-001126", object_name="周城 老妇盛装长衫（CTCCC 001126）",
             branch_id="zhoucheng", branch_cn="周城", part_slot="top",
             frames=["001126-01", "001126-02"],
             basis_type="器物号", strength="硬",
             basis_quote="locator「0011260000 图廊 AFL／ABL」＋底边印 1126 与色卡",
             verdict="same_object",
             caveat="平铺正／背；老妇变体，非新娘",
             used_by_cells="b-zhoucheng-top（旁证：非新娘红绣衣变体）"),
        dict(object_id="OBJ-Z23B-CROWN", object_name="周城 新娘冠（Z23 婚礼，新娘 Z23-B）",
             branch_id="zhoucheng", branch_cn="周城", part_slot="head",
             frames=["Z23-18", "Z23-19", "Z23-20", "Z23-22", "Z23-23", "Z23-25", "Z23-26",
                     "Z23-27", "Z23-30", "Z23-31"],
             basis_type="图注原句（同组对读）", strength="中",
             basis_quote="README AF-201：「Z23-25、26、30、31 的前斜、背向、正向和近照可通过同组报道、人物面貌、"
                         "连续同行动作、服装细节与场景对读为同一对新人」；figures.tsv 主人翁同为 Z23-B",
             verdict="same_object",
             caveat="同件只到「同一新人同一场婚礼」级，未达 ① 要求的缝线／破损／编号／同框尺任一；"
                     "Z23-26 档内自注「仅见外轮廓」，面为全身级，冠细部不可测",
             used_by_cells="b-zhoucheng-head-crown"),
        dict(object_id="OBJ-Z23B-TOP", object_name="周城 新娘红绣长衣（Z23-B）",
             branch_id="zhoucheng", branch_cn="周城", part_slot="top",
             frames=["Z23-25", "Z23-26", "Z23-30", "Z23-31"],
             basis_type="图注原句（同组对读）", strength="中",
             basis_quote="同上 Z23 组；figures.tsv 可见栏记「新娘红绣前片／红衣连续后片、缘饰、裤口」",
             verdict="same_object",
             caveat="同件同上，只到同人同场级；正面为双人全身，衣片细部不足 400px 可测级",
             used_by_cells="b-zhoucheng-top"),
        dict(object_id="OBJ-Z23B-TROUSER", object_name="周城 新娘红绣裤（Z23-B）",
             branch_id="zhoucheng", branch_cn="周城", part_slot="trouser",
             frames=["Z23-12", "Z23-26", "Z23-30"],
             basis_type="图注原句（同组对读）", strength="中",
             basis_quote="Z23-12 脚部斜侧（绿边绣裤口）／Z23-26 红衣连续后片＋裤口＋后跟／Z23-30 红绣衣裤及鞋",
             verdict="same_object",
             caveat="无 90° 严格侧；裤只在全身级可见",
             used_by_cells="b-zhoucheng-trouser"),
        dict(object_id="OBJ-Z23B-SHOE", object_name="周城 红绣鞋（Z23-B）",
             branch_id="zhoucheng", branch_cn="周城", part_slot="shoe",
             frames=["Z23-12", "Z23-26", "Z23-30"],
             basis_type="图注原句（同组对读）", strength="中",
             basis_quote="Z23-12「白色足背层、两只红色绣鞋、鞋前团饰」／Z23-26「后跟」／Z23-30「鞋」",
             verdict="same_object",
             caveat="Z23-12 为脚部斜侧（非 90° 侧），鞋面为俯斜；鞋底与固定法档内自注未见",
             used_by_cells="b-zhoucheng-shoe"),
        dict(object_id="OBJ-C26B-CROWN", object_name="周城（苍洱组）新娘冠（C26-B）",
             branch_id="zhoucheng", branch_cn="周城（苍洱婚韵）", part_slot="head",
             frames=["C26-01", "C26-12", "C26-23", "C26-25", "C26-28", "C26-38", "C26-42"],
             basis_type="图注原句（同组对读）", strength="中",
             basis_quote="同稿 S（澎湃 34453385）具名新人杨启相／杨全敏；figures.tsv 主体同为 C26-B",
             verdict="same_object",
             caveat="只有正向与正斜，无背向；微信原文入口失败，包头后束不可核（README 苍洱婚韵）",
             used_by_cells="b-zhoucheng-head-crown（旁证：另一对新人）"),
        dict(matrix_inline="正+背（同一拼版内左右两格）",
             object_id="OBJ-G09-083A", object_name="展陈拼版 083 上组（正／背同套）",
             branch_id="unattributed", branch_cn="未定（周城展陈·张孝雷《大理的白族服饰》）", part_slot="整套",
             frames=["G09-R1"], basis_type="同框同件", strength="硬（拼版配对）",
             basis_quote="同一拼版上排左右两格为同一套的正／背；下排另为一套",
             verdict="same_object",
             caveat="拼版由展方配对，非同一次快门；支系未定，不能落进 9 支任何一格",
             used_by_cells="（不落格：支系未定）"),
        dict(matrix_inline="正+背（同一拼版内左右两格）",
             object_id="OBJ-G09-083B", object_name="展陈拼版 083 下组（正／背同套）",
             branch_id="unattributed", branch_cn="未定（周城展陈）", part_slot="整套",
             frames=["G09-R1"], basis_type="同框同件", strength="硬（拼版配对）",
             basis_quote="同上拼版下排",
             verdict="same_object", caveat="同上；支系未定",
             used_by_cells="（不落格）"),
        dict(matrix_inline="正+背（同一拼版内左右两格）",
             object_id="OBJ-G09-084A", object_name="展陈拼版 084 上组（正／背同套）",
             branch_id="unattributed", branch_cn="未定（周城展陈）", part_slot="整套",
             frames=["G09-R2"], basis_type="同框同件", strength="硬（拼版配对）",
             basis_quote="拼版 084 上排左右为同一套正／背",
             verdict="same_object", caveat="同上；支系未定",
             used_by_cells="（不落格）"),
        dict(matrix_inline="正+背（同一拼版内左右两格）",
             object_id="OBJ-G09-084B", object_name="展陈拼版 084 下组（正／背同套）",
             branch_id="unattributed", branch_cn="未定（周城展陈）", part_slot="整套",
             frames=["G09-R2"], basis_type="同框同件", strength="硬（拼版配对）",
             basis_quote="拼版 084 下排左右为同一套正／背",
             verdict="same_object", caveat="同上；支系未定",
             used_by_cells="（不落格）"),
        dict(object_id="OBJ-DN-HATA", object_name="甸南 盘盘帽（faces 账 F-DN 组）",
             branch_id="diannan", branch_cn="甸南", part_slot="head",
             frames=["F-DN-01", "F-DN-02", "F-DN-03", "F-DN-04", "F-DN-05"],
             basis_type="图注＋场地＋序列三合判", strength="中",
             basis_quote="faces.csv F-DN-02 自记「强（衣着＋场地＋序列三合判；未同框）」",
             verdict="same_object",
             caveat="未同框、无器物号；b 案对同组另有「7 项核判 0 项支持」的反向结论，冲突见 unmatched.md",
             used_by_cells="b-diannan-head-cap"),
        dict(object_id="OBJ-UNK-HQ-SCARF", object_name="鹤庆 甸北扇面包头／头帕",
             branch_id="heqing", branch_cn="鹤庆", part_slot="head",
             frames=["E-P009", "E-P010", "E-P011", "E-P019", "E-P067"],
             basis_type="无", strength="unknown",
             basis_quote="E-P009 与 E-P011 自注「另一拍摄对象」；E-P010 为卸下实物（平放）",
             verdict="unknown",
             caveat="判不了：三件可能各自不同（两名佩戴者＋一件离体实物）；E-P067 为黑巾群像；"
                     "E-P009／E-P010 同背景可提示同物，但属「看起来像」，不作同件依据",
             used_by_cells="b-heqing-head-fan；b-heqing-head-scarf"),
        dict(object_id="OBJ-UNK-YL-HEAD", object_name="云龙 头帕（含关坪）",
             branch_id="yunlong", branch_cn="云龙", part_slot="head",
             frames=["E-P006", "E-P007", "E-P049", "E-P050", "E-P051", "E-P052", "E-P053", "E-P075"],
             basis_type="无", strength="unknown",
             basis_quote="E-P053／E-P075 属 yunlong-shandi 另一支；E-P049–052 为关坪 55° 斜前低头组",
             verdict="unknown",
             caveat="判不了：跨 yunlong／yunlong-shandi 两个支系；背面帧 E-P075 是四人背面群体照，不作单件背",
             used_by_cells="b-yunlong-head"),
        dict(object_id="OBJ-UNK-ZC-SCARF", object_name="周城 扎染包头／风花雪月头帕",
             branch_id="zhoucheng", branch_cn="周城", part_slot="head",
             frames=["E-P045", "E-P046", "E-P047", "zhou-03"],
             basis_type="无", strength="unknown",
             basis_quote="E-P045 群像／E-P046 列队／E-P047 两组背面特写／zhou-03 本主节群像",
             verdict="unknown",
             caveat="判不了：四帧全为群体；E-P047 是两人背面，正面帧一张没有，无同件对象可归",
             used_by_cells="b-zhoucheng-head-scarf"),
        dict(object_id="OBJ-UNK-FY-HEAD", object_name="凤羽 头帕／凤凰帽",
             branch_id="fengyu", branch_cn="凤羽", part_slot="head",
             frames=["E-P032", "E-P033", "E-P034", "E-P035", "E-P036", "E-P037"],
             basis_type="无", strength="unknown",
             basis_quote="同一位三婶多帧同角度（b 案 c1_basis 原句）",
             verdict="unknown",
             caveat="判不了：多为同人同角度重复，无侧、无背；是否同件无法由角度差证明",
             used_by_cells="b-fengyu-head"),
        dict(object_id="OBJ-UNK-DC-HEAD", object_name="邓川右所 头帕",
             branch_id="dengchuan-yousuo", branch_cn="邓川", part_slot="head",
             frames=["E-P083", "E-P084", "E-P085", "E-P086"],
             basis_type="无", strength="unknown",
             basis_quote="4 张均单场次正面",
             verdict="unknown", caveat="判不了：全正面，无第二面",
             used_by_cells="b-dengchuan-head"),
        dict(object_id="OBJ-UNK-LP-HEAD", object_name="兰坪 头帕",
             branch_id="lanping", branch_cn="兰坪", part_slot="head",
             frames=["gyshang-001"], basis_type="无", strength="unknown",
             basis_quote="仅 1 幅背柴侧身（b 案原句）",
             verdict="unknown", caveat="判不了：单帧，无第二面",
             used_by_cells="b-lanping-head"),
        dict(object_id="OBJ-UNK-JH-HEAD", object_name="金华 老年黑头帕",
             branch_id="jinhua", branch_cn="金华", part_slot="head",
             frames=["E-P066"], basis_type="无", strength="unknown",
             basis_quote="1 张正面＋45° 侧背（非 90°）",
             verdict="unknown", caveat="判不了：45° 不入 90° 带；同件未证",
             used_by_cells="b-jinhua-head"),
    ]

    # r7 同人组（G01–G08）补组：同一人物同一套衣，非器物号级同件
    known = {g["object_id"] for g in groups}
    cand_groups = {}
    for r in csv.DictReader(open(r7)):
        gid = r["group_id"]
        if gid in ("G09", "G10", "G11"):
            continue
        cand_groups.setdefault(gid, []).append(r["candidate_id"])
    for gid, fids in sorted(cand_groups.items()):
        if len(fids) < 2:
            continue
        oid = "OBJ-%s-%s" % ({"G01": "JH", "G02": "JH", "G04": "JH", "G05": "JH",
                              "G06": "EY", "G07": "FY", "G08": "DN"}[gid], gid)
        branch = next(r["branch"] for r in csv.DictReader(open(r7)) if r["group_id"] == gid)
        groups.append(dict(
            object_id=oid, object_name="r7 同人组 %s（%s）" % (gid, branch),
            branch_id=branch,
            branch_cn={"jianchuan-jinhua": "金华", "dali-eyuan-100": "洱源",
                       "eryuan-fengyu": "凤羽", "heqing-diannan": "甸南"}.get(branch, branch),
            part_slot="整套",
            frames=fids, basis_type="同人组（r7 组判）", strength="中",
            basis_quote="r7 candidates 组 %s 共 %d 帧，组内按同一人物／同一套衣归组；未见器物号" % (gid, len(fids)),
            verdict="same_object",
            caveat="同人组不等于器物级同件：无器物号、无同框尺；判 ① 时只能给 band，不给 pass",
            used_by_cells="（只作旁证，不落 51 格）"))

    # 同件组回写帧表
    frame_of_group = {}
    for g in groups:
        for fid in g["frames"]:
            frame_of_group.setdefault(fid, []).append(g["object_id"])
    for row in rows:
        gids = frame_of_group.get(row["frame_id"], [])
        row["object_group"] = ";".join(gids)
        row["same_object_status"] = "same_object" if any(
            next(g for g in groups if g["object_id"] == gid)["verdict"] == "same_object" for gid in gids) else (
            "unknown" if gids else "unknown")

    # 卡片引用回写
    missing_frames = []
    for cell, fids in CARD_FRAMES.items():
        for fid in fids:
            hit = [r for r in rows if r["frame_id"] == fid]
            if not hit:
                missing_frames.append((cell, fid))
                continue
            for r in hit:
                cur = r["referenced_by_cards"]
                r["referenced_by_cards"] = (cur + ";" if cur else "") + cell
    if missing_frames:
        print("WARN 卡片引用了不存在的帧：", missing_frames)

    # ------------------------------------------------------------ 同件组表
    group_rows = []
    for g in groups:
        frames = [r for r in rows if r["frame_id"] in g["frames"]]
        usable = [r for r in frames if r.get("face_usable") == "yes"]
        strict = {r["strict_face"] for r in usable}
        has_f = "正" in strict
        has_s = "侧" in strict
        has_b = "背" in strict
        inline = g.get("matrix_inline", "")
        if inline:
            has_f, has_b = True, True
        cover = inline or ("+".join(x for x, ok in (("正", has_f), ("侧", has_s), ("背", has_b)) if ok)
                          or "无严格面")
        n_strict = 2 if inline else sum(1 for r in usable if r["strict_face"] != "无")
        all_px = all(r["px_gate"] != "fail" for r in frames if r["px_gate"] != "unknown")
        srcs = {r["source_repo"] for r in frames}
        group_rows.append({
            "object_id": g["object_id"],
            "object_name": g["object_name"],
            "branch_id": g["branch_id"],
            "branch_cn": g["branch_cn"],
            "part_slot": g["part_slot"],
            "frame_count": len(frames),
            "frame_ids": ";".join(g["frames"]),
            "has_front": "yes" if has_f else "no",
            "has_side": "yes" if has_s else "no",
            "has_back": "yes" if has_b else "no",
            "angle_coverage": cover,
            "strict_face_count": n_strict,
            "px_gate_all_ok": "yes" if all_px else "no",
            "cross_source": "yes" if len(srcs) > 1 else "no",
            "source_repos": ";".join(sorted(srcs)),
            "basis_type": g["basis_type"],
            "basis_quote": g["basis_quote"],
            "strength": g["strength"],
            "verdict": g["verdict"],
            "caveat": g["caveat"],
            "used_by_cells": g["used_by_cells"],
        })

    # ------------------------------------------------------------ ① 逐格清单
    checklist = build_checklist(rows, groups)

    write(os.path.join(HERE, "frame-inventory.csv"), rows, list(rows[0].keys()))
    write(os.path.join(HERE, "same-object-groups.csv"), group_rows, list(group_rows[0].keys()))
    write(os.path.join(HERE, "one-frame-checklist.csv"), checklist, list(checklist[0].keys()))
    summary(rows, group_rows, checklist)
    return 0


# ---------------------------------------------------------------- ① 逐格
def build_checklist(rows, groups):
    """51 格 ① 判定。pass=≥2 严格面＋四类同件硬标记；band=≥2 严格面但同件只到人/场/源级；
    blank=只有一面或 0 面，或"面"只在群体／他件上。"""
    gp = {g["object_id"]: g for g in groups}

    def faces_of(fids):
        f = [r for r in rows if r["frame_id"] in fids]
        return {
            "front": [r["frame_id"] for r in f if r["strict_face"] == "正" and r.get("face_usable") == "yes"],
            "side": [r["frame_id"] for r in f if r["strict_face"] == "侧" and r.get("face_usable") == "yes"],
            "back": [r["frame_id"] for r in f if r["strict_face"] == "背" and r.get("face_usable") == "yes"],
            "near": [r["frame_id"] for r in f if r["near_face"] == "斜"],
            "unusable": [r["frame_id"] for r in f if r["strict_face"] != "无" and r.get("face_usable") != "yes"],
        }

    def row(cell, c1_before, group_ids, verdict, note, missing="", where="",
            corroborating="", alt_reading=""):
        fids = CARD_FRAMES.get(cell, [])
        fc = faces_of(fids)
        present = "+".join(x for x, k in (("正", "front"), ("侧", "side"), ("背", "back")) if fc[k]) or "无严格面"
        n_multi = sum(1 for gid in group_ids if len(gp[gid]["frames"]) > 1)
        basis = "；".join("%s(%s)" % (gp[gid]["basis_type"], gp[gid]["strength"]) for gid in group_ids) or "无同件组"
        return {
            "cell_id": cell,
            "object_group": ";".join(group_ids),
            "c1_before": c1_before,
            "c1_after": verdict,
            "change": ("不变" if verdict == c1_before else "%s→%s" % (c1_before, verdict)),
            "same_object_multiframe": "yes(%d)" % n_multi if n_multi else "no",
            "faces_present": present,
            "strict_face_count": len(fc["front"]) + len(fc["side"]) + len(fc["back"]),
            "frames_not_counted": ";".join(fc["unusable"]),
            "missing_face": missing,
            "missing_face_where": where,
            "basis": basis,
            "corroborating_groups": corroborating,
            "alt_reading": alt_reading,
            "note": note,
        }

    out = []
    # —— 云龙
    out.append(row("b-yunlong-head", "blank", ["OBJ-UNK-YL-HEAD"], "blank",
                   "正 E-P006／E-P007（另有 E-P049–052 为关坪 55° 斜前低头组）；背只有 yunlong-shandi 的四人群体照 E-P075，不当单件背；无 90° 侧。三类严格面不齐。",
                   "侧、背", "背仅存群体帧（E-P075，yunlong-shandi）；侧全库无"))
    for c, n in (("b-yunlong-top", "仅正面；无侧、无背"), ("b-yunlong-apron", "无围腰本体帧"),
                 ("b-yunlong-trouser", "无裤帧"), ("b-yunlong-shoe", "无足部帧")):
        out.append(row(c, "blank", [], "blank", n + "；帧号挂接后仍无同件两面。", "全部", "无"))
    # —— 甸南
    out.append(row("b-diannan-head-cap", "band", ["OBJ-DN-HATA"], "band",
                   "正＋侧都在册（F-DN-01 正 8°／F-DN-02 侧 88°），但同件只到「衣着＋场地＋序列三合判、未同框」，不是器物号／图注原句／同框尺；另一组 E-P001–003 为不同人物，b 案另判「非同件」。",
                   "无（正侧齐）", "背向：faces.csv uncertain F-DN-06–10 未取帧",
                   corroborating="E-P001–E-P003（春城晚报同组，另一批人物；b 案判「非同件」）"))
    for c, n in (("b-diannan-head-roundcap", "无证据格"), ("b-diannan-head-scarf", "v1 无任何证据格"),
                 ("b-diannan-head-tiger", "无证据格"), ("b-diannan-top", "4 张实拍全在头饰"),
                 ("b-diannan-apron", "无一张围腰帧"), ("b-diannan-trouser", "无裤帧"),
                 ("b-diannan-shoe", "23 幅婚礼未见足部特写")):
        out.append(row(c, "blank", [], "blank", n + "；帧号挂接后仍无同件两面。", "全部", "无"))
    # —— 周城
    out.append(row("b-zhoucheng-head-crown", "pass", ["OBJ-Z23B-CROWN"], "band",
                   "背向帧挂上了：Z23-26（双人背向，641×962，档内自注「仅见外轮廓」）。正面是 Z23-30（双人正向全身，641×962），不是原判所据的 Z23-25／SP-G10-R1——那一帧是正斜，不入 0±10 带。侧面另有 Z23-27（侧向近景，冠侧珠串可见，手遮冠基与脸颊）。三个严格面在册，但同件只到「同一新人同一场婚礼（Z23 组同组对读）」，未达 ① 的缝线／破损／编号／同框尺任一；且正面／背面均为全身级、冠细部不足 400px 可测，侧面被手遮。",
                   "无（正＋侧＋背齐）", "面齐；细部级缺口见 note",
                   corroborating="OBJ-C26B-CROWN（苍洱另一对新人，只有正＋斜，不作①）",
                   alt_reading="若用户认定「同一新人同一场婚礼」算同件可核 → pass（1 格）"))
    out.append(row("b-zhoucheng-head-scarf", "blank", ["OBJ-UNK-ZC-SCARF"], "blank",
                   "E-P045 斜侧群像、E-P046 斜侧列队、E-P047 背面特写（两组）、zhou-03 斜侧群像：全为群体帧，一张正向都没有；E-P047 的背是两个人的背，不能当单件背面。",
                   "正、侧", "全库无周城头帕正向单帧"))
    out.append(row("b-zhoucheng-top", "blank", ["OBJ-Z23B-TOP"], "band",
                   "新娘红绣衣：正 Z23-30＋背 Z23-26（同人同场级，全身级）。另有三个器物号级正＋背对（CTCCC 006125 中年女盛装上衣、001124 老妇背心、001126 老妇长衫，底边均印器物号），是硬同件，但都不是本格所指的新娘红绣衣变体。若口径允许「同支系同部件他变体」充当 ① 证据，本格可升 pass；不许则维持 band。",
                   "侧：全库无新娘红绣衣 90° 侧",
                   corroborating="OBJ-CTC-006125／001124／001126（器物号级正＋背，硬同件，但为中年／老妇装，非新娘变体）",
                   alt_reading="若按「同支系同部件他变体也算」→ pass（1 格）"))
    out.append(row("b-zhoucheng-apron", "blank", [], "blank",
                   "无围腰本体帧（旧判）；本轮清点未见围腰正／侧／背任何一帧，museum-02/03 人台婚礼衣为正面全景。",
                   "全部", "无"))
    out.append(row("b-zhoucheng-trouser", "blank", ["OBJ-Z23B-TROUSER"], "band",
                   "旧判「无帧」不确：Z23-30（正面全身，红绣裤）＋Z23-26（背向，裤口＋后跟）双面在册，但为全身级、无严格侧，同件同人同场级。",
                   "侧", "全身级；裤细部 <400px"))
    out.append(row("b-zhoucheng-shoe", "blank", ["OBJ-Z23B-SHOE"], "band",
                   "旧判「无帧」不确：Z23-12（脚部斜侧，两只红绣鞋）＋Z23-30（正面鞋）＋Z23-26（后跟）三向在册；但 Z23-12 是脚部斜侧（非 90°），鞋底与固定法档内自注未见，同件同人同场级。",
                   "严格侧、鞋底", "Z23-12 档内注「鞋底与固定法未见」"))
    # —— 喜洲
    for c in ("b-xizhou-head", "b-xizhou-top", "b-xizhou-apron", "b-xizhou-trouser", "b-xizhou-shoe"):
        out.append(row(c, "blank", [], "blank", "零张支系专属实拍；帧号挂接后仍为零帧。", "全部", "无"))
    # —— 凤羽
    out.append(row("b-fengyu-head", "blank", ["OBJ-UNK-FY-HEAD"], "blank",
                   "E-P032–E-P037 六帧里五帧同一位三婶同角度；无 90° 侧、无 180° 背。faces.csv F-FY-01／02 亦只到「正面 5°／正面近景 3°」。",
                   "侧、背", "无"))
    for c, n in (("b-fengyu-top", "仅正面"), ("b-fengyu-apron", "仅正面"), ("b-fengyu-trouser", "无帧"),
                 ("b-fengyu-shoe", "无帧")):
        out.append(row(c, "blank", [], "blank", n + "；无同件第二面。", "侧、背", "无"))
    # —— 邓川
    for c, n in (("b-dengchuan-head", "4 张均单场次，无第二面"), ("b-dengchuan-top", "无"),
                 ("b-dengchuan-apron", "无"), ("b-dengchuan-trouser", "无"), ("b-dengchuan-shoe", "无")):
        out.append(row(c, "blank", ["OBJ-UNK-DC-HEAD"] if c == "b-dengchuan-head" else [], "blank",
                   n + "；无同件两面。", "侧、背", "无"))
    # —— 鹤庆
    out.append(row("b-heqing-head-fan", "band", ["OBJ-UNK-HQ-SCARF"], "band",
                   "与头帕格共用 E-P009／E-P010／E-P019：正（E-P019 近景）、背（E-P009 佩戴）。E-P010 虽是「严格侧面」，但为卸下实物的平放侧视，只判厚度，不入可用的 90° 穿戴侧面。E-P009 与 E-P011 自注「另一拍摄对象」，同件未证（E-P009 与 E-P010 同背景只能提示同物，属『看起来像』）。",
                   "穿戴侧（只有平放厚度）", "E-P010 为平放侧面，no-flat-side"))
    out.append(row("b-heqing-head-roundcap", "blank", [], "blank",
                   "E-P067 是黑巾群像，文称「出嫁后换黑长头帕」，非圆帽本体；无圆帽专属帧。", "全部", "无"))
    out.append(row("b-heqing-head-scarf", "band", ["OBJ-UNK-HQ-SCARF"], "band",
                   "同上组：正面近景在、背面（两名对象）在，严格侧只有平放厚度；同件未证；四类硬据任一皆无。", "穿戴侧", "E-P010 为平放侧面"))
    out.append(row("b-heqing-top", "blank", [], "blank", "全身帧多为正面；无同件侧／背。", "侧、背", "无"))
    out.append(row("b-heqing-apron", "blank", [], "blank",
                   "E-P038–E-P043 全为正面平铺／人台正面，无侧、无背；平铺正面不能冒充穿戴正面，更不能凑两面。", "侧、背", "无"))
    for c, n in (("b-heqing-trouser", "无裤帧"), ("b-heqing-shoe", "无足部帧")):
        out.append(row(c, "blank", [], "blank", n + "；无同件两面。", "全部", "无"))
    # —— 兰坪
    for c in ("b-lanping-head", "b-lanping-top", "b-lanping-apron", "b-lanping-trouser", "b-lanping-shoe"):
        out.append(row(c, "blank", ["OBJ-UNK-LP-HEAD"] if c == "b-lanping-head" else [], "blank",
                   "仅 1 幅背柴侧身（侧面），无第二面；帧号挂接后仍单帧。", "正、背", "无"))
    # —— 金华
    out.append(row("b-jinhua-head", "blank", ["OBJ-UNK-JH-HEAD"], "blank",
                   "E-P066 正面一帧；另一组 G01（同一人十帧，含 45° 俯身侧背）只有斜侧，不入 90° 带；正＋侧两类严格面不齐。", "侧、背",
                   corroborating="OBJ-JH-G01（同一人十帧：正＋斜侧＋3/4，无 90° 侧）"))
    for c, n in (("b-jinhua-top", "仅斜侧坐姿"), ("b-jinhua-apron", "仅正面"), ("b-jinhua-trouser", "无"),
                 ("b-jinhua-shoe", "无")):
        out.append(row(c, "blank", [], "blank", n + "；无同件两面。", "侧、背", "无"))

    # 校验：51 格、c1_after 合法、无重复
    assert len(out) == 51, len(out)
    assert len({r["cell_id"] for r in out}) == 51
    for r in out:
        assert r["c1_after"] in ("pass", "band", "blank")
    return out


def write(path, rows, fields):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})
    print("写入 %s（%d 行）" % (os.path.relpath(path, ROOT), len(rows)))


def summary(rows, groups, checklist):
    from collections import Counter
    print("帧总数（去别名前）：", len(rows))
    print("按来源仓：", dict(Counter(r["source_repo"] for r in rows)))
    print("按角度类：", dict(Counter(r["angle_class"] for r in rows)))
    print("严格面：", dict(Counter(r["strict_face"] for r in rows)))
    print("px_gate：", dict(Counter(r["px_gate"] for r in rows)))
    print("同件组：", len(groups), "其中同件", sum(1 for g in groups if g["verdict"] == "same_object"))
    print("① ：", dict(Counter(c["c1_after"] for c in checklist)))


if __name__ == "__main__":
    sys.exit(main())
