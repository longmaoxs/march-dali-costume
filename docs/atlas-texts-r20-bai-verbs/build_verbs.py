# -*- coding: utf-8 -*-
"""生成 r20 白语服饰动词五表。

用法：python3 build_verbs.py
输入：raw/baihan-cidian.txt（《白汉词典》2022 修编本 PDF 的文字层，不入库）
      records.py（唯一人工层：词条头 + 定位串）
输出：verbs.csv / chain.csv / vs-craft-chain.csv / bai-only.csv / rejects.csv / sources.csv

校验：每条都必须在词典原文里命中【词条头】+ 定位串 + 例句串，否则脚本报错退出。
页码由原文分页标记「BAIF HANB CIP DIAINT 白汉词典 / - N -」直接读出，
印刷页 N 与 PDF 页的偏移为 +15（已用前轮 L002 印刷页 276／PDF 291 与 L090 印刷页 27／PDF 42 两点校准）。
"""
import csv, os, re, sys, bisect
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
import records as R

PDF_OFFSET = 15


# ------------------------------------------------------------------ 词典
def load_dict():
    t = open(os.path.join(RAW, "baihan-cidian.txt"), encoding="utf-8").read()
    marks = [(m.start(), int(m.group(1)))
             for m in re.finditer(r"BAIF HANB CIP DIAINT 白汉词典\n- (\d+) -", t)]
    starts = [m[0] for m in marks]
    pages = [m[1] for m in marks]

    def page_of(off):
        i = bisect.bisect_right(starts, off) - 1
        return pages[i] if i >= 0 else 0

    # 词条切分
    ents = []
    idx = [m.start() for m in re.finditer(r"【", t)]
    for i, s in enumerate(idx):
        e = idx[i + 1] if i + 1 < len(idx) else len(t)
        seg = t[s:e]
        m = re.match(r"【([^】]*)】", seg)
        if not m:
            continue
        ents.append({"head": m.group(1), "start": s, "page": page_of(s),
                     "body": seg[m.end():]})
    return t, ents


PAGE_MARK = re.compile(r"BAIF HANB CIP DIAINT 白汉词典\s*\n-\s*\d+\s*-\s*")


def clean(s):
    s = PAGE_MARK.sub(" ", s)
    s = s.replace("\n", "")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def norm(s):
    return re.sub(r"\s+", "", s)


def lookup(ents, head, check, ex):
    """先找词条头完全相同的；找不到再按前缀找（应付 sonl (s‘-）这类带方言记号的头部）。"""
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
    segs = re.split(r"(?<=[。！？!?])", txt)
    for s in segs:
        if norm(ex) in norm(s):
            # 去掉词典在例句前的释义标签（如「捆扎: G- zil at geil. 捆成一捆。」）
            if re.search(r"[:：]", s):
                tail = re.split(r"[:：]", s, maxsplit=1)[1]
                if norm(ex) in norm(tail) and re.search(r"[a-zA-Z]", tail):
                    s = tail
            return s.strip()
    return ""


# ------------------------------------------------------------------ 词组用法
def verb_rows(ents):
    rows, errors = [], []
    for (vid, han, phase, bai, head, check, ex, vtype, grade, note) in R.VERBS:
        e, hits = lookup(ents, head, check, ex)
        if e is None:
            errors.append(f"{vid} 【{head}】check={check!r} ex={ex!r} → 命中 {len(hits)} 条")
            continue
        page = e["page"]
        loc = f"《白汉词典》印刷页 {page}（PDF 第 {page + PDF_OFFSET} 页）【{e['head']}】"
        rows.append([vid, han, phase, bai, "拉丁转写", clean(e["body"]),
                     extract_example(e["body"], ex), "D1", loc, R.REGION, vtype, grade, note])
    return rows, errors


def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    if not os.path.exists(os.path.join(RAW, "baihan-cidian.txt")):
        sys.exit("缺 raw/baihan-cidian.txt（见 README「复算」一节）")
    t, ents = load_dict()

    # ---- verbs.csv
    vrows, errors = verb_rows(ents)
    if errors:
        print("校验失败：")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    write("verbs.csv",
          ["verb_id", "汉语动词", "工序相位", "白语词形", "记音方式", "释义（原文）", "例句（原文）",
           "出处", "出处定位", "方言点", "构成方式", "evidence_grade", "备注"],
          vrows)
    print(f"verbs.csv：{len(vrows)} 条，全部通过词典原文校验")

    # ---- chain.csv
    crows = []
    for (cid, section, order, step, bai, vref, basis_type, basis) in R.CHAIN:
        crows.append([cid, section, order, step, bai, vref, basis_type, basis])
    write("chain.csv",
          ["chain_id", "段", "序位", "工序", "白语首选词形", "verbs_ref", "依据类型", "依据原文"],
          crows)

    # ---- vs-craft-chain.csv
    krows = []
    for (theme, tname, no, step, tier, bai, vref, note) in R.CRAFT_MAP:
        krows.append([f"{theme}-{no}", theme, tname, no, step, tier, bai or "—", vref or "—", note])
    write("vs-craft-chain.csv",
          ["step_id", "theme", "theme_name", "step_no", "汉文工艺环节", "白语对应档位",
           "白语词（动词／名词）", "verbs_ref", "判定说明"],
          krows)

    # ---- bai-only.csv
    brows = [[b[0], b[1], b[2], b[3], b[4], b[5], b[6]] for b in R.BAI_ONLY]
    write("bai-only.csv",
          ["id", "环节", "白语词", "词类", "verbs_ref／定位", "为何算「仅白语可证」", "对形制或工艺判断的意义"],
          brows)

    # ---- rejects.csv
    write("rejects.csv", ["reject_id", "条目", "来源", "原文", "拒收理由"], [list(r) for r in R.REJECTS])

    # ---- sources.csv
    write("sources.csv", ["source_id", "名称", "url", "类型", "层级", "evidence_grade", "说明"],
          [list(s) for s in R.SOURCES])

    # ---- 统计
    tier = Counter(k[4] for k in R.CRAFT_MAP)
    phases = Counter(v[2] for v in R.VERBS)
    print("相位分布：", dict(phases))
    print("等级：", dict(Counter(v[8] for v in R.VERBS)))
    print("chain 行：", len(crows), "｜可定序：",
          sum(1 for c in R.CHAIN if isinstance(c[2], int)))
    print("34 环节档位：", dict(tier), "合计", sum(tier.values()))
    print("bai-only：", len(brows), "｜rejects：", len(R.REJECTS), "｜sources：", len(R.SOURCES))


if __name__ == "__main__":
    main()
