#!/usr/bin/env python3
"""Consolidate gov_search TSVs: dedupe by URL, score costume relevance."""
import csv
import glob
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_COL = ("决算", "预算", "提案", "建议", "答复", "通告", "公报", "法规",
            "政府采购", "招商", "规划", "年报", "报告")
COSTUME_WORDS = ("布扎", "刺绣", "服饰", "服装", "领褂", "围腰", "包头", "绣花",
                 "盛装", "非遗", "传承", "绣", "民族手工艺", "歌舞", "演出",
                 "文艺", "节庆", "节日", "太子", "火把", "端午", "春节", "元宵",
                 "六一", "儿童", "亲子", "三八", "巾帼", "工坊", "培训", "展演",
                 "文博", "博物馆", "写真", "打歌", "民歌")
JINHUA_WORDS = ("金华", "新仁", "梅园", "永丰", "三河", "西门", "北门", "东门",
                "南门", "古城", "金龙", "龙营", "龙凤", "文榜", "桑岭", "乐寿",
                "邑平", "金星", "金和", "双河", "庆华", "清坪", "向前", "文华",
                "向湖")

rows = {}
for f in glob.glob(str(ROOT / "logs" / "govsearch-*.tsv")):
    with open(f, encoding="utf-8") as fh:
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 6:
                continue
            kw, date, title, url, col, image = parts[:6]
            if any(s in col for s in SKIP_COL):
                continue
            if url not in rows:
                rows[url] = {"date": date, "title": title, "col": col,
                             "kws": set(), "image": image}
            rows[url]["kws"].add(kw)

scored = []
for url, r in rows.items():
    t = r["title"]
    costume = any(w in t for w in COSTUME_WORDS)
    jinhua = any(w in t for w in JINHUA_WORDS)
    if not costume:
        continue
    score = (3 if jinhua else 0) + (2 if r["image"] else 0) + len(r["kws"])
    scored.append((score, jinhua, r["date"], t, r["col"], url, r["image"],
                   ",".join(sorted(r["kws"]))))

scored.sort(key=lambda x: (-x[0], x[2]), reverse=False)
scored.sort(key=lambda x: -x[0])
out = ROOT / "logs" / "gov-candidates-ranked.tsv"
with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh, delimiter="\t")
    w.writerow(["score", "jinhua", "date", "title", "column", "url", "has_image", "keywords"])
    for s in scored:
        w.writerow([s[0], "Y" if s[1] else "", s[2], s[3], s[4], s[5],
                    "Y" if s[6] else "", s[7]])
print(f"unique costume-relevant urls: {len(scored)}; jinhua-titled: "
      f"{sum(1 for s in scored if s[1])}")
for s in scored[:35]:
    print(f"{s[0]:>2} {'J' if s[1] else ' '} {s[2][:10]} {s[3][:46]} | {s[4][:18]}")
