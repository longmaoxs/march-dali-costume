# -*- coding: utf-8 -*-
"""生成 r20 白语服饰词表的四张 CSV。

用法：python3 build_lexicon.py
依赖：raw/entries.json（由 raw/baihan-cidian.pdf 解析而来）、raw/pagemap.json
      —— 这两个中间件不入库，复算见 README「复算」一节。
校验：凡 source=D1 的条目，必须能在词典里按 head+释义片段 找到，否则脚本报错退出。
"""
import csv, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")

import records as R

SOURCES = [
    ("D1", "白汉词典（BAIF HANB CIP DIAINT，现行白文第一版 2022）",
     "https://www.dali.gov.cn/dlzrmzf/c101684/1972206830087147520/YSogpM3m.pdf",
     "学术词典（州政府网公开 PDF，299 页）", "州级/学术", "A",
     "母版为赵衍荪、徐琳《白汉词典》（1996）；本版由白汉词典修编组 2022 年修编，声明“仅用于内部学习交流”。"
     "白文用现行拼音白文，* 为省略调标记（原文如此）。词典未逐条标注方言点，中部方言以剑川金华语音为代表。"),
    ("S2", "剑川县志(1978～2005)·第三章 服饰民俗（剑川县地方志编纂委员会编，云南人民出版社 2020）",
     "https://thinker.cnki.net/bookStore/chapter/chapterdetail?bookcode=9787222193222000_141&type=chapter",
     "地方志（CNKI 心可书馆章节快照）", "县级/方志", "A",
     "ISBN 978-7-222-19322-2。平台只给“章节快照”，正文在“称衣裳……”处被截断，未取得全文；"
     "本表只用已见的“剑川白语称衣服为‘衣光’【Yil guanl】”一句。"),
    ("S3", "剑川旅游（新浪博客）《大理剑川白族服饰面面观》",
     "http://blog.sina.com.cn/s/blog_998426d50102wiwh.html",
     "县级文旅账号博文", "县级/媒体", "B",
     "2016-09-01。给出“等尖等”“妣袈”“衣子比袈”三处汉字记音，均未注音值；署名仅为博客账号。"
     "该页已是本项目 E-L054 的来源，本表与之共用，不重复计为独立来源。"),
    ("S4", "美篇《从“身披白羊皮”说起》（个人文章，转录两种白文刊本）",
     "https://www.meipian.cn/3v1xjblv",
     "个人文章（转录《白族文字改革方案（草案）》与《石宝山白族情歌百首》白文）", "个人/转录", "C",
     "2021-10-27。作者自述生于 1939 年、大理人。文章同时抄出《月亮调》两个刊本的白文，"
     "是“同词异写”最直接的材料；但属二手转录，等级取 C，只用其白文与对照，不用其译文的文学判断。"),
    ("S5", "玉溪新闻网《元江白族节日文化初探》（元江白族·因远）",
     "http://yj.yuxinews.com/c/2020-07-21/288008.shtml",
     "市级媒体专题", "市级/媒体", "B", "2020-07-21。仅用于 rejects：其中“拐科雨”“毡帽子”两条无法核为白语词形。"),
    ("S6", "大理州人民政府网／州文旅局《时光里的大理火把节》",
     "https://www.dali.gov.cn/dlzrmzf/c101707/pc/content/1968886854429282304/content_1968886854429282304.html",
     "州级政府门户／文旅专题", "州级", "A", "前轮 TP-01 来源。仅用于 rejects：白语“夫旺舞”属节庆名，不进服饰词表。"),
    ("S7", "宾川县融媒体中心《火舞映古村 文脉润乡愁——萂村白族火把节》（腾讯新闻宾川融媒号）",
     "http://news.qq.com/rain/a/20260518A07RK500",
     "县级融媒", "县级/媒体", "B", "2026-05-18。前轮 TP-33／TP-34 来源。仅用于 rejects：白语“立灰锥”属器物，不进服饰词表。"),
]


def load_dict():
    with open(os.path.join(RAW, "entries.json"), encoding="utf-8") as f:
        ents = json.load(f)
    with open(os.path.join(RAW, "pagemap.json"), encoding="utf-8") as f:
        pmap = {a: b for a, b in json.load(f)}
    return ents, pmap


def norm(s):
    return re.sub(r"\s+", "", s)


def find_page(ents, pmap, head, gloss_check):
    """返回 (pdf页, 印刷页码) ；找不到返回 None"""
    hits = [(i, g) for i, (h, g) in enumerate(ents) if h == head]
    if not hits:
        return None
    if gloss_check:
        key = norm(gloss_check)
        hits = [(i, g) for i, g in hits if key in norm(g)]
    if not hits:
        return None
    # 用 entries 顺序反推页码：entries 已按页面顺序切出，找最近的前一条所在页
    idx = hits[0][0]
    # 词典正文每页约 70 条，直接从原文顺序定位：用首词在全文的出现次序号近似不安全，
    # 这里采用直接扫描：按页文本逐页查找该词条字符串。
    return idx


def main():
    ents, pmap = load_dict()

    # 逐页文本，用于精确定位
    import pypdf
    reader = pypdf.PdfReader(os.path.join(RAW, "baihan-cidian.pdf"))
    page_text = []
    for i, p in enumerate(reader.pages):
        page_text.append(norm(p.extract_text() or ""))

    errors = []
    rows_out = []
    for row in R.ROWS:
        (eid, han, part, bai, notation, gloss, src, loc, region, grade, note) = row[:11]
        head = row[11] if len(row) > 11 else None
        check = row[12] if len(row) > 12 else None

        if src == "D1":
            if not head:
                errors.append(f"{eid}: D1 行缺 head")
                continue
            hk = norm(f"【{head}】")
            ck = norm(check) if check else ""
            pdf_page = next((i + 1 for i, t in enumerate(page_text)
                             if hk in t and (not ck or ck in t)), None)
            if pdf_page is None:
                errors.append(f"{eid}: 词典里找不到 【{head}】…{check}")
                continue
            printed = pmap.get(pdf_page, "")
            loc = f"《白汉词典》印刷页 {printed}（PDF 第 {pdf_page} 页）【{head}】"
        rows_out.append([eid, han, part, bai, notation, gloss, src, loc, region, grade, note])

    if errors:
        print("校验失败：")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    print(f"lexicon 词条 {len(rows_out)} 条，全部通过词典原文校验")

    with open(os.path.join(HERE, "lexicon.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["entry_id", "汉语名", "部位", "白语词（原文写法）", "记音方式", "释义（原文）",
                    "出处", "出处定位（页/网址）", "地区", "evidence_grade", "备注"])
        w.writerows(rows_out)

    with open(os.path.join(HERE, "variant-spellings.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["group_id", "汉语名", "写法", "记音方式", "出处", "出处定位", "地区", "判定", "依据与说明", "组结论"])
        for gid, han, items, concl in R.VARIANTS:
            for it in items:
                w.writerow([gid, han] + list(it) + [concl])

    # by-part
    parts = {}
    for r in rows_out:
        parts.setdefault(r[2], []).append(r)
    with open(os.path.join(HERE, "by-part.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["部位", "是否查到白语词", "词条数", "白语词（列举例）", "结论说明"])
        for part, flag, note in R.PARTS_ORDER:
            got = parts.get(part, [])
            words = "；".join(dict.fromkeys(r[3] for r in got)) or "未见白语词记录"
            w.writerow([part, flag, len(got), words, note])
    # 自检：rows 里若有部位没进 PARTS_ORDER，报错
    missing = set(parts) - {p for p, _, _ in R.PARTS_ORDER}
    if missing:
        print("有部位未进 by-part 口径：", missing)
        sys.exit(1)

    with open(os.path.join(HERE, "rejects.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["reject_id", "条目", "来源", "原文", "拒收理由"])
        for r in R.REJECTS:
            w.writerow(list(r))

    with open(os.path.join(HERE, "sources.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["source_id", "名称", "url", "类型", "层级", "evidence_grade", "说明"])
        for s in SOURCES:
            w.writerow(list(s))

    # 统计
    from collections import Counter
    print("按部位：", dict(Counter(r[2] for r in rows_out)))
    print("按等级：", dict(Counter(r[9] for r in rows_out)))
    print("按记音方式：", dict(Counter(r[4] for r in rows_out)))
    print("异写组：", len(R.VARIANTS), "写法条目：", sum(len(v[2]) for v in R.VARIANTS))
    print("rejects：", len(R.REJECTS))


if __name__ == "__main__":
    main()
