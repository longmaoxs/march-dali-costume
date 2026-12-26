#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""出表与出报告：lexicon-gap.csv / color-check.csv / report.md / report/index.html。

数据源只有两个：
  1. 本目录 recount.py 产出的 recount.csv / by-branch-delta.csv / summary.json（数字唯一来源）
  2. 上一轮 atlas-texts-r20-near-miss/false-missing.csv（5 条假缺的原判据原句）

人眼判读的唯一入口是本文件里的 DECISIONS：每条新晋合格句「语义是否成立」「证据是哪一级」，
改一处重跑即全表同步。这是全库最容易被糊过去的一步，所以它单独成表、单独签约。
"""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "docs/atlas-texts-r20-caption-corpus"
NMISS = ROOT / "docs/atlas-texts-r20-near-miss"

# ============ 人眼判读：本轮 5 条新晋合格句，逐条判语义与证据等级 ============
# semantic_ok = 「布」是不是真的写在这一件衣裳的料上（不是同段别的东西）
# evidence    = 账内摘述 / 编者目视清单 / 原页直证 —— 决定它能不能当原文证据
DECISIONS = {
    "CP0904": dict(
        semantic_ok="no",
        evidence="库内摘述",
        reason="「布」出自「腰膝布叠起」，说的是腰膝处叠着的布，不修饰前面的头巾与上衣；"
               "穿法「叠」也是从「叠起」误借的，不是「怎么穿上」。整条图注开头即「无逐图图注」。",
        action="不计：词表放宽后的误命中，应扣回",
        verdict="口径变化·误命中"),
    "CP1657": dict(
        semantic_ok="yes",
        evidence="库内摘述",
        reason="「蓝布对襟白衣」——布直接修饰对襟白衣，料与件同句相连；"
               "但该句是账内对原书正文的转述（「正文述……」），且是湖南白族，非大理州内。",
        action="登记；不计入可用合格句（证据非原页原文，且州外）",
        verdict="口径变化·语义成立但证据不足"),
    "CP1844": dict(
        semantic_ok="yes",
        evidence="编者目视清单",
        reason="「白布孝帽」——布直接修饰孝帽；句末「（县籍未注）」是编者自加的括注，"
               "可见整句是账内概括，不是原页题注。",
        action="登记；不计入可用合格句（证据非原页原文）",
        verdict="口径变化·语义成立但证据不足"),
    "CP1868": dict(
        semantic_ok="yes",
        evidence="编者目视清单",
        reason="「蓝布腰带」——布直接修饰腰带；同句其余件（白上衣、黑领褂）是并列清单式记录，"
               "无出处句子结构，属账内目视。",
        action="登记；不计入可用合格句（证据非原页原文）",
        verdict="口径变化·语义成立但证据不足"),
    "CP1869": dict(
        semantic_ok="yes",
        evidence="编者目视清单",
        reason="「黑布包头」——布直接修饰包头；与 CP1868 同型，是账内并列清单。",
        action="登记；不计入可用合格句（证据非原页原文）",
        verdict="口径变化·语义成立但证据不足"),
}

# ============ 5 条假缺的原因归类（承接 near-miss 轮，逐条复核） ============
CAUSE = {
    "CP0053": dict(cause_class="抄录截短", lex_fixable="no",
                   word="-", word_type="—",
                   detail="图注只抄了「名称｜材质字段（multiple）｜尺寸」三段，同一页藏品简述整段漏抄；"
                          "料名「粉紅色棉布」原就在原页，词表也认「棉布」，缺的是抄录不是词。",
                   fix="改记录规范：结构化字段必须连带抄同页描述段；词表无需动",
                   ),
    "CP1657": dict(cause_class="词表不收泛称", lex_fixable="yes",
                   word="蓝布", word_type="色+布（布为泛称）",
                   detail="「布」不在材质表，只认棉布/土布/白棉布等复合词，单字「布」与「色+布」均不认。",
                   fix="材质表补泛称「布」（规则 R1）"),
    "CP1844": dict(cause_class="词表不收泛称", lex_fixable="yes",
                   word="白布", word_type="色+布（布为泛称）",
                   detail="同上：白布被判成只有颜色「白」、没有材质。",
                   fix="材质表补泛称「布」（规则 R1）"),
    "CP1868": dict(cause_class="词表不收泛称", lex_fixable="yes",
                   word="蓝布", word_type="色+布（布为泛称）",
                   detail="同上；修词表后会连带命中 part-21 腰带。",
                   fix="材质表补泛称「布」（规则 R1）"),
    "CP1869": dict(cause_class="词表不收泛称", lex_fixable="yes",
                   word="黑布", word_type="色+布（布为泛称）",
                   detail="同上；黑布包头里的「布」同样未被认。",
                   fix="材质表补泛称「布」（规则 R1）"),
}

# ============ 颜色栏：单字色与色名补充的逐项核 ============
# verdict 取值：已在表内 / 本次补入 / 非色用法排除 / 不是颜色
COLOR_SCAN = [
    ("白", "单字色"), ("黑", "单字色"), ("红", "单字色"), ("蓝", "单字色"), ("青", "单字色"),
    ("绿", "单字色"), ("黄", "单字色"), ("紫", "单字色"), ("灰", "单字色"), ("褐", "单字色"),
    ("棕", "单字色"), ("粉", "单字色"), ("银", "单字色"), ("金", "单字色"), ("墨", "单字色"),
    ("橙", "单字色"), ("酱", "单字色"),
    ("靛", "色名（单字）"), ("藏蓝", "复合色名"), ("卡其", "外来色名/料名"),
    ("豆沙", "复合色名"),
    ("苍", "单字色候选"), ("皓", "单字色候选"), ("碧", "单字色候选"),
    ("素", "单字色候选"), ("翠", "单字色候选"), ("朱", "单字色候选"), ("乌", "单字色候选"),
]
COLOR_VERDICT = {
    "已在表内": ("已在表内", "17 个单字色早已在 COLORS 内，单字色并没有漏"),
    "本次补入": ("本次补入", "库内确有该色名，补进表不会改变合格数（逐条已核）"),
    "非色用法排除": ("非色用法排除", "库内出现但是人名／地名／食物／文风词，不是衣色"),
    "不是颜色": ("不是颜色", "语义不是颜色，不入表"),
}


def load():
    rec = list(csv.DictReader((HERE / "recount.csv").open(encoding="utf-8")))
    br = list(csv.DictReader((HERE / "by-branch-delta.csv").open(encoding="utf-8")))
    summ = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))
    return rec, br, summ


def simp(s):
    import sys
    sys.path.insert(0, str(CORPUS))
    from lexicons import TRAD2SIMP
    return "".join(TRAD2SIMP.get(c, c) for c in s)


def write_lexicon_gap(rec, summ):
    by = {r["caption_id"]: r for r in rec}
    fm = list(csv.DictReader((NMISS / "false-missing.csv").open(encoding="utf-8")))
    rows = []
    for r in fm:
        cid = r["caption_id"]
        rc = by[cid]
        d = DECISIONS.get(cid, {})
        c = CAUSE[cid]
        rows.append({
            "caption_id": cid,
            "missing_element": r["missing_element"],
            "cause_class": c["cause_class"],
            "lexicon_fixable": c["lex_fixable"],
            "word_in_text": c["word"],
            "word_type": c["word_type"],
            "gap_detail": c["detail"],
            "fix_path": c["fix"],
            "verbatim": r["evidence_sentence"],
            "locator": r["locator"],
            "before_tier": rc["before_tier"],
            "after_tier": rc["after_tier"],
            "after_mat_terms": rc["after_mat_terms"],
            "evidence_level": d.get("evidence", "原页直证（上一轮补句）"),
            "semantic_ok": d.get("semantic_ok", "yes"),
            "verdict": d.get("verdict", "上一轮已按原页直证补成·不属词表口径"),
            "action": d.get("action", "计入（上一轮补句成果，与本轮词表无关）"),
            "reason": d.get("reason", "原页藏品简述整段漏抄，补句后四要素齐；词表无缺口。"),
        })
    cols = ["caption_id", "missing_element", "cause_class", "lexicon_fixable",
            "word_in_text", "word_type", "gap_detail", "fix_path", "verbatim", "locator",
            "before_tier", "after_tier", "after_mat_terms", "evidence_level",
            "semantic_ok", "verdict", "action", "reason"]
    with (HERE / "lexicon-gap.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return rows


def write_color_check(rec):
    import sys
    sys.path.insert(0, str(CORPUS))
    import lexicons as lx
    from lexicons import NOISE_COMPOUNDS
    noise = sorted(set(NOISE_COMPOUNDS), key=len, reverse=True)
    verdicts = {
        "靛": ("本次补入", "CP1089「靛色腰前片」认不出靛；补入后该句仍不合格，合格数不变"),
        "藏蓝": ("本次补入", "CP1219「藏蓝布衣」；该句 before 只有红+蓝，补入后 tier 不变"),
        "卡其": ("本次补入", "CP1967「卡其遮阳帽」；补入后由不合格进半合格（唯一因补色改档的一条）"),
        "豆沙": ("不是颜色", "CP2066「豆沙夹心」是月饼馅，不是衣色，根名录本来就该排除"),
        "苍": ("非色用法排除", "苍洱、苍山——地名/专栏名，14 处全部非衣色"),
        "皓": ("非色用法排除", "「符皓摄」——摄影记者署名，15 处全部为人名"),
        "碧": ("非色用法排除", "「洱海碧波」「碧浪欢歌」——水色比喻/节目名，非衣色"),
        "素": ("非色用法排除", "「素雅」「素净」「素面」——文风/工艺形容，非色名"),
        "翠": ("非色用法排除", "「王翠松」——人名，4 处全部"),
        "朱": ("非色用法排除", "「朱宝」——供图人署名；「朱红」已在表内，不靠单字「朱」"),
        "乌": ("非色用法排除", "「乌梅」——食物，不是颜色"),
    }
    residue = {
        "青": "16 处里 6 处是「青年」「青石」，非衣色（单字色的固有风险，见 README 短板 3）",
        "灰": "2 处里 1 处是「灰瓦」，非衣色",
        "白": "168 处里 1 处是「白墙」，非衣色",
        "红": "125 处里 1 处是「红岩」镇名，非衣色",
        "金": "29 处里 2 处是「金属」，非衣色",
    }
    rows = []
    for w, kind in COLOR_SCAN:
        in_tab = "yes" if w in lx.COLORS else "no"
        if w in lx.COLORS:
            v, note = COLOR_VERDICT["已在表内"]
        elif w in verdicts:
            v, note = verdicts[w]
        else:
            v, note = "待定", ""
        fam = lx.COLORS.get(w, "")
        occ, caps, ctx = 0, [], []
        for r in rec:
            t = simp(r["caption_text"])
            for nz in noise:            # 同判据：先遮蔽族名/地名/专名再数
                t = t.replace(nz, "□" * len(nz))
            if w not in t:
                continue
            occ += t.count(w)
            caps.append(r["caption_id"])
            i = t.find(w)
            ctx.append(t[max(0, i - 6):i + 7].replace("\n", " "))
        rows.append({
            "word": w, "kind": kind, "in_table_before": in_tab, "family_if_in_table": fam,
            "occurrences": occ, "captions": len(caps),
            "sample_caption_ids": "|".join(caps[:3]),
            "sample_context": (ctx[0] if ctx else ""),
            "verdict": v, "note": note, "residue_false_positive": residue.get(w, ""),
        })
    cols = ["word", "kind", "in_table_before", "family_if_in_table", "occurrences",
            "captions", "sample_caption_ids", "sample_context", "verdict", "note",
            "residue_false_positive"]
    with (HERE / "color-check.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return rows


def main():
    rec, br, summ = load()
    gap = write_lexicon_gap(rec, summ)
    col = write_color_check(rec)
    new_q = [r for r in rec if r["caption_id"] in summ["new_qualified_ids"]]
    print("lexicon-gap rows:", len(gap), "| color-check rows:", len(col))
    print(json.dumps({k: summ[k] for k in ("q4_before", "q4_after", "q4_live_before",
                                          "q4_live_after", "q4_delta")},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
