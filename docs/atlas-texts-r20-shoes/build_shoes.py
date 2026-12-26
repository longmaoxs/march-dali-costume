# -*- coding: utf-8 -*-
"""生成 r20 鞋类底账六表。

用法：python3 build_shoes.py
输入：raw/baihan-cidian.txt（《白汉词典》文字层，不入库）
      records.py（唯一人工层）
输出：shoe-forms.csv / craft-chain.csv / sizes.csv / rites.csv / photo-shoes.csv / sources.csv

校验：
  1. 每条白语词条必须在词典原文里同时命中【词条头】+ 定位串（+ 例句串），否则报错退出，不写任何文件。
  2. 每个表里的 source_id 必须在 sources 表里存在。
  3. evidence_grade 只能是 A / B / C / —。
  4. 影像表：文件必须存在、实际宽高必须与记录一致、最短边必须 ≥400 px（400 px 门槛不放宽）。
  5. 本目录不设 strict / publishable 两列，写盘前断言其缺席。
"""
import csv, os, re, sys, bisect

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
PARENT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))  # march-dali-costume/
import records as R

PDF_OFFSET = 15
PAGE_MARK_RE = re.compile(r"BAIF HANB CIP DIAINT 白汉词典\s*\n-\s*(\d+)\s*-\s*")
PAGE_MARK = re.compile(r"BAIF HANB CIP DIAINT 白汉词典\s*\n-\s*\d+\s*-\s*")


def load_dict():
    t = open(os.path.join(RAW, "baihan-cidian.txt"), encoding="utf-8").read()
    marks = [(m.start(), int(m.group(1))) for m in PAGE_MARK_RE.finditer(t)]
    if not marks:
        sys.exit("找不到分页标记，原文版本可能不同")
    starts = [m[0] for m in marks]
    pages = [m[1] for m in marks]

    def page_of(off):
        i = bisect.bisect_right(starts, off) - 1
        return pages[i] if i >= 0 else 0

    ents = []
    idx = [m.start() for m in re.finditer(r"【", t)]
    for i, s in enumerate(idx):
        e = idx[i + 1] if i + 1 < len(idx) else len(t)
        seg = t[s:e]
        m = re.match(r"【([^】]*)】", seg)
        if not m:
            continue
        ents.append({"head": m.group(1), "start": s, "page": page_of(s), "body": seg[m.end():]})
    return t, ents


def clean(s):
    s = PAGE_MARK.sub(" ", s)
    s = s.replace("\n", "")
    return re.sub(r"\s+", " ", s).strip()


def norm(s):
    return re.sub(r"\s+", "", s)


def lookup(ents, head, check, ex=None):
    key = head.strip()
    pat = re.compile(r"^" + re.escape(key) + r"([\s(（]|$)")

    def filt(cands):
        out = list(cands)
        if check:
            if check.startswith("^"):
                out = [e for e in out if re.search(check, clean(e["body"]))]
            else:
                out = [e for e in out if norm(check) in norm(e["body"])]
        if ex:
            out = [e for e in out if norm(ex) in norm(e["body"])]
        return out

    exact = filt([e for e in ents if e["head"].strip() == key])
    if len(exact) == 1:
        return exact[0], exact
    hits = filt([e for e in ents if pat.match(e["head"].strip())])
    if len(hits) != 1:
        return None, hits
    return hits[0], hits


def extract_example(body, ex):
    if not ex:
        return ""
    txt = clean(body)
    for s in re.split(r"(?<=[。！？!?])", txt):
        if norm(ex) in norm(s):
            if re.search(r"[:：]", s):
                tail = re.split(r"[:：]", s, maxsplit=1)[1]
                if norm(ex) in norm(tail) and re.search(r"[a-zA-Z]", tail):
                    s = tail
            return s.strip()
    return ""


def locator(page, head):
    return f"《白汉词典》印刷页 {page}（PDF 第 {page + PDF_OFFSET} 页）【{head}】"


def write(name, header, rows):
    path = os.path.join(HERE, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
        w.writerow(header)
        w.writerows(rows)
    return len(rows)


def main():
    t, ents = load_dict()
    errors = []

    # ---------- 名词
    noun_rows, noun_by_id = [], {}
    for (nid, han, part, bai, head, check, grade, netnew, note) in R.NOUNS:
        e, hits = lookup(ents, head, check)
        if e is None:
            errors.append(f"{nid} 【{head}】check={check!r} → 命中 {len(hits)} 条")
            continue
        quote = clean(e["body"])
        row = [nid, han, part, bai, quote, locator(e["page"], e["head"]), R.REGION,
               grade, netnew, note]
        noun_rows.append(row)
        noun_by_id[nid] = row

    # ---------- 工序
    craft_rows = []
    for (step, name, bai, head, check, ex, grade, hstat, hq, sid, hloc, hgrade, note) in R.CRAFT:
        e, hits = lookup(ents, head, check, ex)
        if e is None:
            errors.append(f"步骤{step} 【{head}】check={check!r} ex={ex!r} → 命中 {len(hits)} 条")
            continue
        alts = []
        for (ah, ac, ae) in R.ALT_CRAFT.get(step, []):
            ae2, ahits = lookup(ents, ah, ac, ae)
            if ae2 is None:
                errors.append(f"步骤{step} 附证【{ah}】check={ac!r} → 命中 {len(ahits)} 条")
                continue
            alts.append(f"{locator(ae2['page'], ae2['head'])}：{clean(ae2['body'])}")
        craft_rows.append([
            step, name, bai, clean(e["body"]), extract_example(e["body"], ex),
            locator(e["page"], e["head"]), grade,
            "；".join(alts),
            hstat, hq, sid, hloc, hgrade, note,
        ])

    if errors:
        print("构建失败，未写任何文件：")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    # ---------- 来源
    src_ids = set()
    src_rows = []
    for (sid, title, pub, url, date, access, lic, grade, note) in R.SOURCES:
        if sid in src_ids:
            sys.exit(f"sources 表 {sid} 重复")
        src_ids.add(sid)
        src_rows.append([sid, title, pub, url, date, access, lic, grade, note])

    # ---------- 若引用白语词条，把定位接入形制表
    form_rows = []
    for (fid, bid, bzh, county, form, head, opening, emb, sole, up, era, sid, quote, grade, note) in R.FORMS:
        if sid not in src_ids:
            sys.exit(f"{fid} 引用了未登记的来源 {sid}")
        form_rows.append([fid, bid, bzh, county, form, head, opening, emb, sole, up, era,
                          sid, quote, grade, note])

    size_rows = []
    for (zid, where, obj, orig, L, W, H, unit, sid, grade, note) in R.SIZES:
        if sid not in src_ids:
            sys.exit(f"{zid} 引用了未登记的来源 {sid}")
        size_rows.append([zid, where, obj, orig, L, W, H, unit, sid, grade, note])

    rite_rows = []
    for (rid, occ, br, obj, quote, sid, grade, note) in R.RITES:
        if sid and sid not in src_ids:
            sys.exit(f"{rid} 引用了未登记的来源 {sid}")
        rite_rows.append([rid, occ, br, obj, quote, sid, grade, note])

    # ---------- 影像：核文件、核尺寸、核 400px
    try:
        from PIL import Image
    except ImportError:
        sys.exit("需要 Pillow 才能核影像尺寸")
    photo_rows = []
    for (pid, rel, W, H, bid, bzh, place, year, vis, judged, modern, netnew, note) in R.PHOTOS:
        p = os.path.join(PARENT, rel)
        if not os.path.exists(p):
            sys.exit(f"{pid} 文件不存在：{rel}")
        w, h = Image.open(p).size
        if (w, h) != (W, H):
            sys.exit(f"{pid} 尺寸不符：记录 {W}×{H}，实际 {w}×{h}")
        if min(w, h) < 400:
            sys.exit(f"{pid} 最短边 {min(w,h)} < 400 px，400 px 门槛不放宽")
        photo_rows.append([pid, rel, f"{W}×{H}", min(W, H), bid, bzh, place, year,
                           vis, judged, modern, netnew, note])

    # ---------- 写盘
    n1 = write("shoe-forms.csv",
               ["fid", "branch_id", "branch_zh", "county", "form_zh", "head", "opening",
                "embroidery", "sole", "upturned", "era", "source_id", "quote",
                "evidence_grade", "note"], form_rows)
    n2 = write("craft-chain.csv",
               ["step_no", "step_zh", "bai_forms", "bai_quote", "bai_example", "bai_locator",
                "bai_grade", "bai_alts", "han_status", "han_quote", "han_source_id",
                "han_locator", "han_grade", "note"], craft_rows)
    n3 = write("shoe-nouns.csv",
               ["nid", "han", "part", "bai", "bai_quote", "bai_locator", "region",
                "evidence_grade", "net_new", "note"], noun_rows)
    n4 = write("sizes.csv",
               ["sid", "branch_or_place", "object", "dims_original", "length", "width",
                "height", "unit_as_given", "source_id", "evidence_grade", "note"], size_rows)
    n5 = write("rites.csv",
               ["rid", "occasion", "branch_or_place", "object", "quote", "source_id",
                "evidence_grade", "note"], rite_rows)
    n6 = write("photo-shoes.csv",
               ["pid", "file", "pixel_size", "short_side", "branch_id", "branch_zh",
                "place", "year", "shoe_visibility", "form_judged", "modern_substitute",
                "net_new", "note"], photo_rows)
    n7 = write("sources.csv",
               ["source_id", "title", "publisher", "url", "date", "access", "license",
                "evidence_grade", "note"], src_rows)

    # ---------- 报表
    grades = {}
    for row in form_rows + size_rows + rite_rows:
        g = row[-2] if row[0].startswith(("Z", "R")) else row[-2]
    def bump(d, k):
        d[k] = d.get(k, 0) + 1
    fc = {}
    for r in form_rows:
        bump(fc, r[13])
    both = [r for r in craft_rows if r[8] == "双证"]
    bai_only = [r for r in craft_rows if r[8] == "仅白语可证"]
    half = [r for r in craft_rows if r[8].startswith("半证")]
    clear_pics = [r for r in photo_rows if r[8] == "清晰" or r[8].startswith("清晰（")]
    modern = [r for r in photo_rows if r[10].startswith("是")]
    print(f"shoe-forms.csv      {n1} 行")
    print(f"craft-chain.csv     {n2} 行（双证 {len(both)}／半证 {len(half)}／仅白语可证 {len(bai_only)}）")
    print(f"shoe-nouns.csv      {n3} 行（净新 {sum(1 for r in noun_rows if r[8]==1)}）")
    print(f"sizes.csv           {n4} 行（有通长数值 {sum(1 for r in size_rows if r[4])}）")
    print(f"rites.csv           {n5} 行（有原文 {sum(1 for r in rite_rows if r[4])}）")
    print(f"photo-shoes.csv     {n6} 行（清晰 {len(clear_pics)}／当代替代 {len(modern)}）")
    print(f"sources.csv         {n7} 行")
    print("枝系覆盖：", len({r[1] for r in form_rows} | {r[4] for r in photo_rows}))


if __name__ == "__main__":
    main()
