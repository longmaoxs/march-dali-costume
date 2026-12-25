#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""atlas-texts-r16-text-corpus · build_report.py

可复跑：
    python3 build_report.py            # 校验 + 生成离线报告
    python3 build_report.py --check    # 只校验，不写报告

做什么：
1. 读 docs/atlas-texts-r16-text-corpus/ 下 6 张表，做表间校验（主键唯一、外键可解、
   strict/publishable 必为 0、matrix 引用的段落必须存在）。
2. 逐字回查：把 quote_verbatim 与 evidence/cache/atlas-texts-r16-text-corpus/raw/ 的
   抓取件做「仅忽略空白」的子串比对；缓存不存在时明确标为 skipped，不假装通过。
3. 统计：段落数、净新、证据档分布、覆盖支系、matrix 格数（按年龄段／婚况分类）。
4. 生成单文件离线 HTML 报告（无外链、无网络请求），写进
   evidence/cache/atlas-texts-r16-text-corpus/report/。

注意：本脚本不联网、不推送、不登录。
"""
import argparse, csv, hashlib, html, json, os, re, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "../.."))
CACHE = os.path.join(REPO, "evidence/cache/atlas-texts-r16-text-corpus")
RAW = os.path.join(CACHE, "raw")
REPORT_DIR = os.path.join(CACHE, "report")

TABLES = {
    "passages": ("passages.csv", "passage_id",
                 ["passage_id", "source_id", "work", "author", "edition_basis", "locus", "page",
                  "source_url", "quote_lang", "quote_verbatim", "translation_zh", "branch",
                  "branch_group", "modern_branch", "gender", "age_band", "marriage", "components",
                  "evidence_grade", "net_new", "strict", "publishable", "verbatim_check", "notes"]),
    "components": ("components-text.csv", "component_id",
                   ["component_id", "component", "component_en", "passage_id", "branch", "age_band",
                    "marriage", "quote_excerpt", "note"]),
    "matrix": ("age-marriage-matrix.csv", "cell_id",
               ["cell_id", "branch_group", "branch", "age_band", "marriage", "components",
                "passage_ids", "era", "evidence_grade", "note"]),
    "literature": ("literature.csv", "lit_id",
                   ["lit_id", "family_id", "author", "title", "edition", "date", "locus_used", "url",
                    "quote_status", "struct_note", "value_for_axes"]),
    "sources": ("sources.csv", "source_id",
                ["source_id", "family_id", "source_layer", "publisher", "author", "title",
                 "published_at", "source_url", "locale_scope", "evidence_type", "access",
                 "rights_status", "notes"]),
    "review": ("review.csv", "review_id",
               ["review_id", "passage_id", "source_id", "decision", "checks", "grade_in", "grade_out",
                "net_new", "strict", "publishable", "issue", "action"]),
}

# 段落 -> 抓取件（只收真有本地全文的；其余坦白标 snippet-only）
VERIFY_MAP = {
    "TX16-01": ["zh_yunnanzhilue_nagoya.html"],
    "TX16-02": ["zh_yntzg_30_fengsu.html"],
    "TX16-03": ["gjtsjc_1499_heqing.html"],
    "TX16-04": ["gjtsjc_1499_heqing.html"],
    "TX16-05": ["gjtsjc_1499_heqing.html"],
    "TX16-06": ["zh_xuyntzg_160_bairen.html"],
    "TX16-09": ["zh_bcrmtzx_yuejie.html"],
    "TX16-12": ["fr_garnier_t1_taly.html"],
    "TX16-13": ["fr_garnier_t1_taly.html"],
    "TX16-14": ["fr_garnier_t1_taly.html"],
    "TX16-15": ["fr_garnier_t1_taly.html"],
    "TX16-16": ["fr_bonin1897_bsg.html"],
    "TX16-20": ["ja_ajg_03_179.json"],
    "TX16-21": ["ja_ajg_03_138.json"],
    "TX16-23": ["zh_dali_gov_baifu.html"],
    "TX16-24": ["zh_dali_gov_baifu.html"],
    "TX16-25": ["zh_dali_zhou_gov_baifu.html"],
    "TX16-26": ["zh_qqnews_heqing_dianbei.html"],
    "TX16-28": ["zh_dali_zhou_gov_baifu.html"],
    "TX16-17": ["en_cath_china.txt"],
    "TX16-18": ["en_morrison1895_pg19172.txt"],
    "TX16-19": ["en_anderson1876_pg67758.txt"],
    "TX16-29": ["zh_dali_zhou_gov_baifu.html"],
}

SNIPPET_ONLY = {
    "TX16-07": "docin 页面正文由 JS 注入，curl 取不到正文；仅有检索片段",
    "TX16-08": "同上",
    "TX16-10": "PDF 下载超时，仅有检索片段",
    "TX16-11": "jds.cssn.cn 返回 403，仅有检索片段",
    "TX16-17": "本轮未重取（r15 已全篇校验，无服饰语汇）",
    "TX16-18": "本轮未重取（r15 已全篇校验，无服饰语汇）",
    "TX16-19": "本轮未重取（r15 已全篇校验，无服饰语汇）",
    "TX16-22": "摘句取自本库 r8 已核记录，未重下扫描件",
    "TX16-27": "shturl.cc 域名解析失败（curl 6），仅有检索片段",
}


def load(name):
    fname, pk, cols = TABLES[name]
    path = os.path.join(HERE, fname)
    if not os.path.exists(path):
        raise SystemExit("缺少表：%s" % path)
    with open(path, encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        rows = list(r)
        header = r.fieldnames
    missing = [c for c in cols if c not in (header or [])]
    extra = [c for c in (header or []) if c not in cols]
    return rows, {"file": fname, "pk": pk, "cols": cols, "missing": missing, "extra": extra, "path": path}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def plain_text(path):
    if path.endswith(".json"):
        try:
            d = json.load(open(path, encoding="utf-8", errors="ignore"))
            desc = d.get("extmetadata", {}).get("ImageDescription", {}).get("value", "")
            desc = re.sub(r"<[^>]+>", " ", desc)
            return re.sub(r"\s+", "", html.unescape(desc))
        except Exception:
            return ""
    t = open(path, encoding="utf-8", errors="ignore").read()
    t = re.sub(r"<script.*?</script>", " ", t, flags=re.S)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", "", html.unescape(t))


def norm(s):
    return re.sub(r"\s+", "", s or "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    errors, warnings, notes = [], [], []
    data, meta = {}, {}
    for name in TABLES:
        data[name], meta[name] = load(name)
        m = meta[name]
        if m["missing"]:
            errors.append("%s 缺列：%s" % (m["file"], ",".join(m["missing"])))
        if m["extra"]:
            warnings.append("%s 多列（未登记）：%s" % (m["file"], ",".join(m["extra"])))

    # 主键唯一
    for name in ("passages", "components", "matrix", "literature", "sources", "review"):
        rows, pk = data[name], meta[name]["pk"]
        if name == "components":
            ids = ["%s|%s|%s" % (r["component_id"], r["passage_id"], r["quote_excerpt"][:24]) for r in rows]
            dup = {i for i in ids if ids.count(i) > 1}
        else:
            ids = [r[pk] for r in rows]
            dup = {i for i in ids if ids.count(i) > 1}
        if dup:
            errors.append("%s 主键重复：%s" % (meta[name]["file"], sorted(dup)))

    p = data["passages"]
    pid_set = {r["passage_id"] for r in p}
    src_set = {r["source_id"] for r in data["sources"]}
    lit_set = {r["lit_id"] for r in data["literature"]}

    # strict / publishable
    for r in p:
        if r["strict"] != "0" or r["publishable"] != "0":
            errors.append("%s strict/publishable 非 0" % r["passage_id"])
    for r in data["review"]:
        if r["strict"] != "0" or r["publishable"] != "0":
            errors.append("%s strict/publishable 非 0" % r["review_id"])

    # 外键
    for r in p:
        if r["source_id"] not in src_set:
            errors.append("%s 的 source_id 不在 sources.csv：%s" % (r["passage_id"], r["source_id"]))
        if r["evidence_grade"] not in "ABCD":
            errors.append("%s 证据档非法：%s" % (r["passage_id"], r["evidence_grade"]))
        if r["net_new"] not in ("0", "1"):
            errors.append("%s net_new 非法：%s" % (r["passage_id"], r["net_new"]))
    for r in data["components"]:
        if r["passage_id"] and r["passage_id"] not in pid_set:
            errors.append("%s 引用了不存在的段落 %s" % (r["component_id"], r["passage_id"]))
    for r in data["matrix"]:
        for pid in re.findall(r"TX16-\d\d", r["passage_ids"] or ""):
            if pid not in pid_set:
                errors.append("%s 引用了不存在的段落 %s" % (r["cell_id"], pid))
    for r in data["review"]:
        if r["passage_id"] and r["passage_id"] not in pid_set:
            errors.append("%s 引用了不存在的段落 %s" % (r["review_id"], r["passage_id"]))
        if r["source_id"] and r["source_id"] not in src_set:
            errors.append("%s 引用了不存在的来源 %s" % (r["review_id"], r["source_id"]))

    # 逐字回查
    checks = []
    for r in p:
        pid = r["passage_id"]
        if pid in VERIFY_MAP:
            files = [os.path.join(RAW, f) for f in VERIFY_MAP[pid]]
            if not all(os.path.exists(f) for f in files):
                checks.append((pid, "skipped", "缓存缺失：" + ",".join(os.path.basename(f) for f in files)))
                notes.append("%s 回查 skipped（缓存缺失）" % pid)
                continue
            segs = [x for x in re.split(r"……|\[...\]", r["quote_verbatim"]) if norm(x)]
            texts = [plain_text(f) for f in files]
            ok = all(any(norm(s) in tx for tx in texts) for s in segs)
            checks.append((pid, "pass" if ok else "FAIL", ",".join(os.path.basename(f) for f in files)))
            if not ok:
                errors.append("%s 原文回查失败" % pid)
        else:
            reason = SNIPPET_ONLY.get(pid, "未登记回查件")
            checks.append((pid, "snippet-only", reason))

    # 统计
    net_new = sum(1 for r in p if r["net_new"] == "1")
    dup = len(p) - net_new
    grades = {}
    for r in p:
        grades[r["evidence_grade"]] = grades.get(r["evidence_grade"], 0) + 1

    mb = sorted({(r.get("modern_branch") or "未标") for r in p})
    specific = [b for b in mb if any(k in b for k in ("喜洲", "甸北", "三河", "凤羽", "乔后", "邓川", "太邑"))]
    generic = [b for b in mb if b not in specific and "非白族" not in b and "待定" not in b]
    branches = mb
    branch_groups = sorted({r["branch_group"] for r in p if "排除" not in r["branch_group"]})

    m = data["matrix"]
    ages = {}
    mars = {}
    for r in m:
        ages[r["age_band"]] = ages.get(r["age_band"], 0) + 1
        mars[r["marriage"]] = mars.get(r["marriage"], 0) + 1

    excluded = [r for r in p if "非白族" in (r["branch"] or "")]
    negatives = [r for r in data["review"] if r["decision"] in ("negative-evidence", "blocked", "stopped")]
    strict_cells = [(r["cell_id"], r["branch"], r["age_band"], r["marriage"]) for r in m
                    if r["evidence_grade"] in ("A", "B")]

    status = "FAIL" if errors else "OK"
    print("== atlas-texts-r16-text-corpus 校验：%s" % status)
    print("   passages=%d net_new=%d dup/reuse=%d grades=%s" % (len(p), net_new, dup, grades))
    print("   branches=%d matrix=%d" % (len(branches), len(m)))
    for e in errors:
        print("  [ERR]", e)
    for w in warnings:
        print("  [WARN]", w)

    if args.check:
        return 0 if not errors else 1

    # ---------------------------------------------------------------- 报告
    os.makedirs(REPORT_DIR, exist_ok=True)
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    hashes = [(meta[n]["file"], sha256(meta[n]["path"])) for n in TABLES]

    def esc(s):
        return html.escape(s or "")

    def esc(s):
        return html.escape(s or "")

    def chip(label, val):
        if not val:
            return ""
        return "<span class='chip'><i>%s</i>%s</span>" % (esc(label), esc(val))

    pcard = []
    for r in p:
        pcard.append(
            "<article class='card'>"
            "<h4><b>%s</b> · %s<span class='badge'>%s / 净新 %s</span></h4>"
            "<p class='loc'>%s · %s · %s</p>"
            "<blockquote class='q'>%s</blockquote>"
            "<p class='tr'>%s</p>"
            "<p class='chips'>%s%s%s%s%s</p>"
            "<p class='note'>%s</p>"
            "</article>" % (
                esc(r["passage_id"]), esc(r["modern_branch"]), esc(r["evidence_grade"]), esc(r["net_new"]),
                esc(r["work"]), esc(r["locus"]), esc(r["page"]),
                esc(r["quote_verbatim"]), esc(r["translation_zh"]),
                chip("年龄", r["age_band"]), chip("婚况", r["marriage"]),
                chip("部件", r["components"]), chip("性别", r["gender"]), chip("支系明细", r["branch"]),
                esc(r["notes"])))
    cards_html = "\n".join(pcard)

    mrow = []
    for r in m:
        mrow.append(
            "<article class='mcard'>"
            "<h4><b>%s</b> %s<span class='badge'>%s / %s</span></h4>"
            "<p class='chips'>%s%s%s%s</p>"
            "<p class='note'>%s</p></article>" % (
                esc(r["cell_id"]), esc(r["branch"]), esc(r["age_band"]), esc(r["evidence_grade"]),
                chip("组", r["branch_group"]), chip("婚况", r["marriage"]),
                chip("部件", r["components"]), chip("时代", r["era"]),
                esc(r["note"]) + "（依据 %s）" % esc(r["passage_ids"])))
    matrix_html = "\n".join(mrow)

    crow = []
    for r in data["components"]:
        crow.append(
            "<article class='ccard'><h4><b>%s</b><span class='badge'>%s</span></h4>"
            "<p class='chips'>%s%s%s</p>"
            "<blockquote class='q'>%s</blockquote>"
            "<p class='note'>%s</p></article>" % (
                esc(r["component"]), esc(r["passage_id"] or "—"),
                chip("支系", r["branch"]), chip("年龄", r["age_band"]), chip("婚况", r["marriage"]),
                esc(r["quote_excerpt"]), esc(r["note"])))
    comp_html = "\n".join(crow)

    neg_html = "\n".join(
        "<li><b>%s</b> · %s — %s <span class='mut'>（%s）</span></li>" % (
            esc(r["review_id"]), esc(r["decision"]), esc(r["issue"]), esc(r["action"]))
        for r in negatives) or "<li>无</li>"

    chk_html = "\n".join("<li><code>%s</code> <b class='%s'>%s</b> %s</li>" % (
        esc(a), "ok" if b == "pass" else ("bad" if b == "FAIL" else "mut"), esc(b), esc(c))
        for a, b, c in checks)

    hash_html = "\n".join("<li><code>%s</code><br><code class='h'>%s</code></li>" % (esc(f), h)
                          for f, h in hashes)
    grad_html = "".join("<span class='chip'><i>%s</i>%d 条</span>" % (g, grades[g]) for g in sorted(grades))
    age_html = "".join("<span class='chip'><i>%s</i>%d 格</span>" % (esc(a), n)
                       for a, n in sorted(ages.items(), key=lambda x: -x[1]))
    mar_html = "".join("<span class='chip'><i>%s</i>%d 格</span>" % (esc(a), n)
                       for a, n in sorted(mars.items(), key=lambda x: -x[1]))

    doc = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>atlas-texts-r16-text-corpus · 离线报告</title>
<style>
:root{--ink:#191919;--mut:#6b6b6b;--line:#e2ddd9;--acc:#8b1a1a;--paper:#fffdfc}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);
 font:16px/1.7 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
 padding:28px 22px 80px;max-width:1120px}
h1{font-size:22px;line-height:1.35;margin:0 0 8px;letter-spacing:.3px;word-break:break-word}
.sub{color:var(--mut);font-size:13px;margin:0 0 24px}
h2{font-size:17px;margin:38px 0 12px;padding-bottom:8px;border-bottom:1px solid var(--line)}
h2 small{font-weight:400;color:var(--mut);font-size:12px;margin-left:8px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin:16px 0 8px}
.kpi{border:1px solid var(--line);border-radius:8px;padding:10px 12px;background:#fff}
.kpi b{display:block;font-size:24px;line-height:1.2;font-variant-numeric:tabular-nums}
.kpi span{font-size:12px;color:var(--mut)}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}
.chip{display:inline-block;border:1px solid var(--line);border-radius:999px;
 padding:1px 9px;font-size:12px;background:#fff;line-height:1.6;word-break:break-word}
.chip i{font-style:normal;color:var(--acc);margin-right:4px;font-size:11px}
.card,.mcard,.ccard{border:1px solid var(--line);border-left:3px solid var(--acc);
 border-radius:6px;background:#fff;padding:14px 16px;margin:12px 0}
.mcard{border-left-color:#2f5d50}
.ccard{border-left-color:#7a5a1e}
.card h4,.mcard h4,.ccard h4{margin:0 0 4px;font-size:15px;line-height:1.5;font-weight:600;word-break:break-word}
.badge{float:right;font-size:11px;color:var(--mut);font-weight:400;border:1px solid var(--line);
 border-radius:4px;padding:0 6px;margin-left:8px}
.loc{color:var(--mut);font-size:12px;margin:2px 0 10px;word-break:break-word}
blockquote.q{margin:8px 0;padding:10px 12px;background:#fbf7f5;border-radius:4px;
 font-size:15px;line-height:1.85;word-break:break-word;white-space:pre-wrap}
p.tr{margin:8px 0;color:#3a3a3a;font-size:14.5px}
p.note{margin:8px 0 0;color:var(--mut);font-size:12.5px;line-height:1.65;word-break:break-word}
ul{margin:8px 0 8px 18px;padding:0}
li{margin:5px 0;word-break:break-word}
code{font-size:11.5px;color:#444;background:#f4f1ee;padding:0 4px;border-radius:3px;word-break:break-all}
code.h{color:#666;font-size:10.5px}
.ok{color:#2f5d50}.bad{color:#b3261e}.mut{color:var(--mut)}
.note-box{border:1px solid var(--line);background:#fff;border-radius:8px;padding:12px 14px;margin:14px 0}
.note-box h3{margin:0 0 6px;font-size:13px;color:var(--acc);font-weight:600}
footer{margin-top:44px;color:var(--mut);font-size:12px;border-top:1px solid var(--line);padding-top:12px}
@media (max-width:640px){
 body{padding:18px 14px 60px;font-size:15px}
 h1{font-size:19px}
 .kpis{grid-template-columns:repeat(2,1fr)}
 .card,.mcard,.ccard{padding:12px 12px}
 .badge{float:none;display:inline-block;margin:4px 0 0}
 blockquote.q{font-size:14.5px}
}
</style></head><body>
<h1>atlas-texts-r16-text-corpus · 离线报告</h1>
<p class="sub">白族服饰文字语料库（支系—性别—年龄—婚况—部件）· 生成 {{now}} · 校验 {{status}}</p>

<div class="kpis">
 <div class="kpi"><b>{{pcount}}</b><span>逐字段落</span></div>
 <div class="kpi"><b>{{netnew}}</b><span>净新（前轮已录 {{dup}}）</span></div>
 <div class="kpi"><b>{{nbr}}</b><span>支系／泛称档</span></div>
 <div class="kpi"><b>{{ncell}}</b><span>年龄／婚况矩阵格</span></div>
 <div class="kpi"><b>0</b><span>strict / publishable</span></div>
</div>

<div class="note-box"><h3>证据档</h3><p class="chips">{{grad}}</p>
<h3>年龄格</h3><p class="chips">{{age}}</p>
<h3>婚况格</h3><p class="chips">{{mar}}</p>
<p class="note">其中 A/B 档（可直接引作原文依据）共 {{strictn}} 格；C/D 档一律不进 strict、不进 publishable。</p></div>

<h2>一、段落卡片 <small>逐字原文 · 中文译 · 五轴标注</small></h2>
{{rows}}

<h2>二、年龄—婚况矩阵 <small>只列有原文依据的格</small></h2>
{{matrix}}

<h2>三、按部件归集</h2>
{{comp}}

<h2>四、排除与负数证据</h2>
<p class="note">排除性反证（非白族，仅备查）：{{exnames}}</p>
<ul>{{neg}}</ul>

<h2>五、逐字回查 <small>quote 去空白后是否为本地抓取件正文的子串</small></h2>
<ul>{{chk}}</ul>
<p class="note">snippet-only＝本轮只有检索片段、没有可复现的本地全文，不作「已核」处理。</p>

<h2>六、文件哈希 <small>SHA-256</small></h2>
<ul>{{hash}}</ul>

<footer>单文件离线页面：无外链资源、无字体请求、无脚本。数据源为本仓库 docs/atlas-texts-r16-text-corpus/ 的 6 张 CSV；
抓取件在 evidence/cache/（.gitignore 已排除，不随仓库分发）。未推送、未联系任何机构、未登录、未绕过任何访问控制。</footer>
</body></html>
"""
    doc = doc.replace("{{now}}", str(now)).replace("{{status}}", str(status))
    doc = doc.replace("{{pcount}}", str(len(p))).replace("{{netnew}}", str(net_new))
    doc = doc.replace("{{dup}}", str(dup)).replace("{{nbr}}", str(len(branches)))
    doc = doc.replace("{{ncell}}", str(len(m))).replace("{{strictn}}", str(len(strict_cells)))
    doc = doc.replace("{{grad}}", grad_html).replace("{{age}}", age_html).replace("{{mar}}", mar_html)
    doc = doc.replace("{{rows}}", cards_html).replace("{{matrix}}", matrix_html)
    doc = doc.replace("{{comp}}", comp_html)
    doc = doc.replace("{{exnames}}", "、".join("%s（%s）" % (r["passage_id"], r["branch"]) for r in excluded) or "无")
    doc = doc.replace("{{neg}}", neg_html).replace("{{chk}}", chk_html).replace("{{hash}}", hash_html)

    out = os.path.join(REPORT_DIR, "atlas-texts-r16-text-corpus-report.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(doc)
    print("   report=%s (%d bytes)" % (out, len(doc.encode("utf-8"))))

    qa = {
        "status": status, "errors": errors, "warnings": warnings,
        "passages": len(p), "net_new": net_new, "grades": grades,
        "branches": branches, "matrix_cells": len(m),
        "ages": ages, "marriages": mars,
        "verification": [{"passage": a, "result": b, "evidence": c} for a, b, c in checks],
        "sha256": dict(hashes), "generated_at": now,
    }
    with open(os.path.join(REPORT_DIR, "qa.json"), "w", encoding="utf-8") as f:
        json.dump(qa, f, ensure_ascii=False, indent=1)
    print("   qa=%s" % os.path.join(REPORT_DIR, "qa.json"))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
