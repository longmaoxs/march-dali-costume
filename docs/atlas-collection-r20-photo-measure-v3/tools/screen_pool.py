# -*- coding: utf-8 -*-
"""候选池机器初筛（R20 v2 扩容轮，只筛不判）

输入（只读）：
  - 全库文件台账 atlas-archive-r8/.../baseline-index.csv（18712 条：workspace/relpath/sha256/w/h）
  - 各轮带 caption 的元数据 json（*/evidence/cache/**/*.json，按文件名回连）
  - v1 已入池 89 张（measurements.csv + unmeasurable.csv 的 record_id 及其 E-P*.yaml 的 file）

输出：
  - _work/pool-all.csv        去重后全部本地图（尺寸、宽高比、caption、关键词命中、是否 v1 已入池）
  - _work/pool-candidates.csv 候选池（排除 v1 池、派生缩略图目录、尺寸门槛以下）

规则严：400px 门槛不放宽（宽高都必须 ≥400）；crops/thumbs/preview/qc 等派生目录一律不入池
（像素已被重采样，像素长度不可回放到原始照片）。
"""
import csv
import glob
import json
import os
import re

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WS = os.path.abspath(os.path.join(D, "..", "..", ".."))
LEDGER = os.path.join(WS, "atlas-archive-r8/evidence/cache/atlas-collection-r13-eyuan/baseline-index.csv")
MIN_SIDE = 400

# 线索词：只用于捞图，不参与定标
KW = {
    "墙": ["墙", "照壁", "壁"],
    "门": ["门", "门框", "门扇", "门洞"],
    "砖": ["砖", "青砖"],
    "尺": ["尺", "厘米", "cm", "量"],
    "平铺": ["平铺", "铺开", "摊开", "展开", "背片", "绣片", "背面"],
    "展签": ["展签", "展牌", "说明牌", "馆卡", "著录", "标签"],
    "模特": ["模特", "假人", "塑像", "蜡像"],
    "人台": ["人台", "人形台", "挂架", "衣架"],
    "街牌": ["街牌", "路牌", "门牌", "店招", "招牌", "横幅", "标语"],
    "牌坊": ["牌坊", "牌楼", "坊门"],
    "门框": ["门框"],
    "全身": ["全身", "直立", "站立", "站姿", "立像", "合影", "群像"],
    "正面": ["正面", "正拍", "正对"],
}

DERIVED = ("crops", "thumbs", "thumb", "preview", "qc", "grids", "montage", "qa_sheets",
           "display", "screenshots", "sheet", "contact", "cutout", "figure", "figures",
           "watercolor", "card", "cover")

CAPTION_KEYS = ("caption", "title", "item_title", "desc", "alt", "caption_orig",
                "caption_zh", "note")
FILE_KEYS = ("local_file", "local_path", "file", "path", "thumb")


def load_meta():
    """basename -> 合并后的元数据（caption/album/branch/source）。"""
    idx = {}
    for f in glob.glob(os.path.join(WS, "*/evidence/cache/**/*.json"), recursive=True):
        if os.path.basename(f) in ("offline-qa.json",):
            continue
        try:
            d = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        if isinstance(d, dict):
            lists = [v for v in d.values() if isinstance(v, list)]
            d = max(lists, key=len) if lists else [d]
        if not isinstance(d, list):
            continue
        for e in d:
            if not isinstance(e, dict):
                continue
            fp = next((e[k] for k in FILE_KEYS if isinstance(e.get(k), str) and e.get(k)), None)
            if not fp:
                continue
            cap = " ".join(str(e.get(k, "")) for k in CAPTION_KEYS if e.get(k)).strip()
            if not cap:
                continue
            bn = os.path.basename(fp)
            rec = idx.setdefault(bn, {"caption": "", "album": "", "branch": "", "source": ""})
            rec["caption"] = (rec["caption"] + " " + cap).strip()[:500]
            for k, tgt in (("branch", "branch"), ("locality", "branch"), ("album", "album"),
                           ("group", "album"), ("source_page", "source"), ("pageurl", "source"),
                           ("source_page_title", "album"), ("author", "source")):
                if e.get(k) and not rec[tgt]:
                    rec[tgt] = str(e[k])[:200]
    return idx


def load_v1():
    v1 = set()
    for fn in ("measurements.csv", "unmeasurable.csv"):
        p = os.path.join(D, "..", "atlas-collection-r20-photo-measure", fn)
        if os.path.exists(p):
            for r in csv.DictReader(open(p, encoding="utf-8")):
                v1.add(r["record_id"])
    files = set()
    for y in glob.glob(os.path.join(WS, "atlas-r20-measure/01-evidence/photos/E-P*.yaml")):
        rid = os.path.basename(y)[:-5]
        txt = open(y, encoding="utf-8").read()
        m = re.search(r"^\s*local:\s*(\S+)", txt, re.M) or re.search(r"^\s*file:\s*(\S+)", txt, re.M)
        if m:
            files.add(os.path.normpath(m.group(1)))
    # v1 池的全部本地图（含没有 local: 字段的 4 张）
    for p in glob.glob(os.path.join(WS, "atlas-r20-measure/01-evidence/photos/*/*.jpg")):
        files.add(os.path.relpath(p, os.path.join(WS, "atlas-r20-measure")))
    return v1, files


def main():
    meta = load_meta()
    v1_ids, v1_files = load_v1()
    v1_names = {os.path.basename(p) for p in v1_files}
    print(f"meta basenames {len(meta)}   v1 ids {len(v1_ids)}  v1 files {len(v1_files)}")

    rows = list(csv.DictReader(open(LEDGER, encoding="utf-8", errors="replace")))
    seen, allrows = {}, []
    for r in rows:
        rp = r["relpath"]
        ap = os.path.join(WS, rp)
        if not os.path.exists(ap):
            continue
        try:
            w, h = int(r["width"]), int(r["height"])
        except Exception:
            continue
        sha = r["sha256"]
        if sha in seen:
            seen[sha]["dup_paths"].append(rp)
            continue
        bn = os.path.basename(rp)
        m = meta.get(bn, {})
        text = f"{bn} {m.get('caption','')} {m.get('album','')}"
        hits = [k for k, ws_ in KW.items() if any(x in text for x in ws_)]
        parts = rp.split("/")
        derived = any(seg.lower() in DERIVED for seg in parts[:-1])
        rec = {
            "relpath": rp, "abs": ap, "sha256": sha, "w": w, "h": h,
            "ar": round(h / w, 3) if w else 0, "min_side": min(w, h),
            "in_v1": "yes" if (rp in v1_files or bn in v1_names) else "",
            "derived": "yes" if derived else "",
            "branch": m.get("branch", ""), "album": m.get("album", ""),
            "caption": m.get("caption", ""), "source": m.get("source", ""),
            "kw_hits": ";".join(hits), "dup_paths": [],
        }
        seen[sha] = rec
        allrows.append(rec)

    cands = []
    for r in allrows:
        if r["in_v1"] or r["derived"] or r["min_side"] < MIN_SIDE:
            continue
        portrait = 1.0 <= r["ar"] <= 2.2
        if r["kw_hits"] or portrait:
            r2 = dict(r)
            r2["why"] = "+".join([x for x in (r["kw_hits"] and "kw", portrait and "portrait") if x])
            cands.append(r2)

    os.makedirs(os.path.join(D, "_work"), exist_ok=True)
    cols = ["relpath", "abs", "sha256", "w", "h", "ar", "min_side", "in_v1", "derived",
            "branch", "album", "caption", "kw_hits", "source", "dup_paths", "why"]
    for name, data in (("pool-all.csv", allrows), ("pool-candidates.csv", cands)):
        with open(os.path.join(D, "_work", name), "w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=cols)
            wr.writeheader()
            for r in data:
                wr.writerow({c: r.get(c, "") for c in cols})

    print(f"ledger rows        {len(rows)}")
    print(f"local & unique     {len(allrows)}")
    print(f"v1 pool            {sum(1 for r in allrows if r['in_v1'])}")
    print(f"derived dirs       {sum(1 for r in allrows if r['derived'])}")
    print(f">= {MIN_SIDE}px         {sum(1 for r in allrows if r['min_side'] >= MIN_SIDE)}")
    print(f"candidates         {len(cands)}")
    print(f"  with kw hit      {sum(1 for r in cands if r['kw_hits'])}")
    from collections import Counter
    print("  kw:", Counter(k for r in cands for k in r["kw_hits"].split(";") if k).most_common())
    print("  with caption     ", sum(1 for r in cands if r["caption"]))


if __name__ == "__main__":
    main()
