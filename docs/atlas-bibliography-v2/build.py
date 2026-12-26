#!/usr/bin/env python3
"""Build bibliography.csv / by-theme.csv / with-plates.csv / to-acquire.csv.

Inputs:
  curated-1..3.tsv  hand-curated entries (A/B, verified metadata)
  works.csv         deduped ledger of every row found in the round literature files
Outputs the four CSVs. Tier-C rows carry status=备查 and are not used for 形制论证.
"""
import csv, os, re, collections

HERE = os.path.dirname(os.path.abspath(__file__))
COLS = ["bib_id", "theme", "genre", "tier", "author", "title", "venue", "year",
        "vol_issue", "pages", "url", "access", "has_dress_text", "dress_basis",
        "has_plates", "plates_basis", "evidence_ids", "verify", "status", "note",
        "provenance"]


def norm(t):
    t = (t or "").strip()
    t = re.sub(r"[\s\u3000]+", "", t)
    t = re.sub(r"[《》“”\"'‘’··…\.。,，、;；:：!！?？\-—_()（）\[\]【】]", "", t)
    return t.lower()


def match_key(t):
    """Aggressive key for cross-file matching: drop bracketed asides,
    leading book marks, punctuation and spacing."""
    t = t or ""
    t = re.sub(r"[（(【\[][^）)】\]]{0,30}[）)】\]]", "", t)
    t = re.sub(r"^[《\s]+|[》\s]+$", "", t)
    return norm(t)


def load_curated():
    rows = []
    for i in (1, 2, 3):
        p = os.path.join(HERE, f"curated-{i}.tsv")
        with open(p, encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                r = {k: (v or "").strip() for k, v in r.items() if k}
                r["has_dress_text"] = r.pop("dress", "unknown")
                r["has_plates"] = r.pop("plates", "unknown")
                r["status"] = "入账" if r.get("tier") in ("A", "B") else "备查"
                r["provenance"] = "curated"
                rows.append(r)
    return rows


def guess_theme(title, venue):
    s = title + " " + venue
    if re.search(r"扎染|刺绣|绣|银饰|银|布扎|织|染|纹样|图案", s):
        return "T3 工艺（扎染／织绣／银饰）"
    if re.search(r"本主|绕三灵|婚礼|婚|丧葬|丧|成年|朝山|栽秧|火把|三月街|节|祭|庙会|仪式|太子会|密息", s):
        return "T4 仪式与人生礼仪"
    if re.search(r"志|方志|通志", s):
        return "T7 地方志与调查"
    if re.search(r"服饰|服装|衣|装|帽|裙|围腰|头饰|鞋|帕|披|坎肩|领褂", s):
        return "T2 服饰专论"
    return "T1 通论与族别史"


def guess_genre(title, venue):
    s = venue
    if re.search(r"教程|学院|学报|期刊|杂志|研究|论丛", s):
        return "期刊论文"
    if re.search(r"报$|日报|晚报|时报|画报", s):
        return "新闻报道"
    if re.search(r"政府|人民政府|文旅局|文化和旅游", s):
        return "网络专题（官方）"
    if re.search(r"博物馆|博物院", s):
        return "博物馆著录"
    if re.search(r"书|出版", s):
        return "专著"
    return "网络报道"


def main():
    curated = load_curated()
    cset = {norm(r["title"]): r for r in curated}
    mset = {match_key(r["title"]): r for r in curated}

    works = list(csv.DictReader(open(os.path.join(HERE, "works.csv"), encoding="utf-8")))
    auto = []
    for w in works:
        t = w["title"].strip()
        if not t:
            continue
        n = norm(t)
        m = match_key(t)
        hit = cset.get(n) or mset.get(m)
        if not hit:
            for ct in list(cset) + list(mset):   # containment match, long titles only
                if len(ct) >= 8 and (ct in n or n in ct):
                    hit = cset.get(ct) or mset.get(ct)
                    break
        if hit:
            continue
        venue = w["venue"].split(";")[0].strip()
        year = w["year"].split(";")[0].strip()
        auto.append({
            "theme": guess_theme(t, venue),
            "genre": guess_genre(t, venue),
            "tier": "C",
            "author": w["author"].split(";")[0].strip(),
            "title": t,
            "venue": venue,
            "year": year,
            "vol_issue": "—",
            "pages": "—",
            "url": w["url"].split(";")[0].strip(),
            "access": "公开网页" if w["url"] else "未见链接",
            "has_dress_text": "unknown",
            "dress_basis": "未逐篇核读，仅据题录",
            "has_plates": "unknown",
            "plates_basis": "未逐篇核读，仅据题录",
            "evidence_ids": w["prov_ids"][:120],
            "verify": "未核（仅题录）",
            "status": "备查",
            "note": "",
            "provenance": "round-literature:" + str(w["n_rows"]),
        })

    # dedupe within the auto tier on the aggressive key, preferring rows with a url
    seen = {}
    for r in sorted(auto, key=lambda x: (not x["url"], -len(x["evidence_ids"]))):
        k = match_key(r["title"]) or r["title"]
        if k in seen:
            seen[k]["evidence_ids"] = (seen[k]["evidence_ids"] + ";" + r["evidence_ids"]).strip(";")
            continue
        seen[k] = r
    auto = list(seen.values())

    allrows = curated + auto
    for r in allrows:
        if r.get("verify"):
            continue
        if r["pages"] not in ("—", "") and "unknown" not in r["pages"]:
            r["verify"] = "已核：卷期页"
        elif r["pages"].startswith("p.") and r["has_plates"] == "yes":
            r["verify"] = "已核：页级图版"
        elif "馆藏" in r["access"]:
            r["verify"] = "仅书目著录"
        elif r["access"] in ("—", "") or "未见" in r["access"]:
            r["verify"] = "未见原文"
        elif r["has_plates"] == "yes":
            r["verify"] = "已核：页级图版"
        else:
            r["verify"] = "链接可达，未逐字核"
    order = ["T1 通论与族别史", "T2 服饰专论", "T3 工艺（扎染／织绣／银饰）",
             "T4 仪式与人生礼仪", "T5 图册与图录", "T6 外文旧记",
             "T7 地方志与调查", "T8 非遗名录与保护文件"]
    tw = {"A": 0, "B": 1, "C": 2}

    def key(r):
        y = re.search(r"(1[5-9]\d\d|20\d\d)", r["year"])
        return (order.index(r["theme"]) if r["theme"] in order else 9,
                tw.get(r["tier"], 3), y.group(1) if y else "9999", r["title"])

    allrows.sort(key=key)
    for i, r in enumerate(allrows, 1):
        r["bib_id"] = f"BIB-{i:04d}"

    def dump(name, rows):
        with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=COLS, extrasaction="ignore",
                               lineterminator="\n")
            w.writeheader()
            for r in rows:
                w.writerow({c: r.get(c, "") for c in COLS})
        print(f"{name}: {len(rows)}")

    dump("bibliography.csv", allrows)
    dump("by-theme.csv", [r for r in allrows if r["status"] == "入账"])
    dump("with-plates.csv", [r for r in allrows if r["has_plates"] == "yes"])

    c = collections.Counter((r["theme"], r["tier"]) for r in allrows)
    print("\ntheme/tier counts")
    for k in sorted(c, key=lambda x: (order.index(x[0]) if x[0] in order else 9, x[1])):
        print(f"  {k[0]} {k[1]}: {c[k]}")
    print("\n入账:", sum(1 for r in allrows if r["status"] == "入账"),
          "备查:", sum(1 for r in allrows if r["status"] == "备查"),
          "dress=yes:", sum(1 for r in allrows if r["has_dress_text"] == "yes"),
          "plates=yes:", sum(1 for r in allrows if r["has_plates"] == "yes"))


if __name__ == "__main__":
    main()
