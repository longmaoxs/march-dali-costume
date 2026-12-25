#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Emit the nine round tables for r18-dali-south-east.

Everything technical is read back from build/candidates/*.csv (produced by collect.py /
harvest_proxy.py) and from baseline.json; only interpretive fields come from r18_data.py.
Nothing here touches the network or writes outside this directory.
"""
import csv, glob, json, os
from collections import Counter, defaultdict

import r18_data

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")

REC_ID = {cid: f"R18-{i:03d}" for i, cid in enumerate(r18_data.DATA, start=1)}


def load_candidates():
    rows = {}
    for p in sorted(glob.glob(os.path.join(BUILD, "candidates", "*.csv"))):
        for r in csv.DictReader(open(p, encoding="utf-8")):
            rows[r["cand_id"]] = r
    return rows


def load_dedupe():
    return {r["cand_id"]: r for r in csv.DictReader(open(os.path.join(BUILD, "dedupe.csv"), encoding="utf-8"))}


def ham(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count("1")


BASE = json.load(open(os.path.join(HERE, "baseline.json"), encoding="utf-8"))

FAMILY_META = {
    "F02": ("欢庆“接本主”祈愿美好新年（挖色镇海印村）", "https://m.yunnan.cn/system/2025/02/08/033386721.shtml", "云南网（稿源：大理市融媒体中心）", "大理市融媒体中心", "2025-02-08", "2025-02-07", "页面直取"),
    "F03": ("大理市凤仪镇群众欢度火把节", "https://m.yunnan.cn/system/2025/07/23/033555543.shtml", "云南网", "云南网", "2025-07-23", "2025-07-19", "页面直取"),
    "F04": ("大理双廊：接“本主”全村欢腾（2025-02-03）", "https://m.yunnan.cn/system/2025/02/03/033382599.shtml", "云南网", "云南网", "2025-02-03", "2025-02-02", "页面直取"),
    "F05": ("大理双廊：接“本主”全村欢腾（2025-02-02）", "https://m.yunnan.cn/system/2025/02/02/033382336.shtml", "云南网", "云南网", "2025-02-02", "2025-02-01", "页面直取"),
    "F06": ("新春走基层：大理旅游“人气”直线飚升", "https://m.yunnan.cn/system/2023/01/24/032439540.shtml", "云南网", "云南网", "2023-01-24", "2023-01-23", "页面直取"),
    "F07": ("追风逐花 爱在大理（挖色康廊彩绘民居）", "https://m.yunnan.cn/system/2024/04/17/033016234.shtml", "云南网", "云南网", "2024-04-17", "2024-04", "页面直取"),
    "F08": ("挖色镇光邑村接本主（2023-03-01）", "http://news.qq.com/rain/a/20230303A00Q9U00", "腾讯新闻（稿源：大理融媒）", "大理融媒", "2023-03-03", "2023-03-01", "检索层代理副本"),
    "F09": ("热闹非凡的挖色本主节", "https://www.sohu.com/a/223912657_100016772", "搜狐", "搜狐号作者", "2018-02-24", "2018-02", "检索层代理副本"),
    "F10": ("大年初八“接本主”，迎福气喽！", "http://m.toutiao.com/group/7194344845970784779/", "今日头条（稿源：大理融媒）", "大理融媒", "2023-01-30", "2023-01-29", "检索层代理副本"),
    "F11": ("大理双廊接“本主”全村欢腾（人民网图）", "http://m.toutiao.com/group/6656535932042215948/", "今日头条（图源：云南网）", "秦蒙琳、杨颖虹", "2019-02-11", "2019-02-08", "检索层代理副本"),
    "F12": ("双廊古镇年味浓", "https://m.sohu.com/a/988887331_121620820/", "搜狐（稿源：春城晚报）", "秦蒙琳", "2026-02-21", "2026-02-20", "检索层代理副本"),
    "F13": ("金梭岛村欢庆本主节", "https://m.sohu.com/a/995586086_121106869/", "搜狐（稿源：海东宣传）", "海东宣传", "2026-03-12", "2026-02", "检索层代理副本"),
    "F14": ("【欢乐过大年】文笔村：接本主", "https://m.sohu.com/a/854386790_121106869/", "搜狐", "海东宣传", "2025-01-29", "2025-01-29", "检索层代理副本"),
    "F15": ("非遗焕彩迎新春——海东镇各村新春系列活动", "https://m.sohu.com/a/988297594_121106869/", "搜狐", "海东宣传", "2026-02-18", "2026-02-17", "检索层代理副本"),
    "F16": ("大理海东镇的赶集日", "https://www.meipian.cn/52i1dmru", "美篇", "美篇作者（未署名）", "2024-04-04", "2024", "检索层代理副本"),
    "F17": ("上关，挺好闲的", "http://news.qq.com/rain/a/20260928A03VEI00", "腾讯新闻（稿源：大理融媒）", "大理融媒", "2026-09-28", "2026-09", "检索层代理副本"),
    "F18": ("沙坪街子1988年，赶街中的白族女子", "https://k.sina.com.cn/article_1985056033_76518d2100100m10l.html", "新浪网", "新浪转载", "2020-02-11", "1988", "检索层代理副本"),
    "F19": ("大理古村落·大城村｜三峰山下“桃花源”", "http://news.qq.com/rain/a/20230511A06MHY00", "腾讯新闻", "大理融媒", "2023-05-11", "2023", "检索层代理副本"),
    "F20": ("【魅力挖色】挖色本主崇拜", "http://dlzlyj.isenlin.cn/coohome/coserver.aspx?aid=50A3B0420ACE47568CB24535727EF87A", "关注森林网（大理州林草局）", "大理州林草局", "2023-06-24", "2023", "检索层代理副本"),
    "F21": ("凤仪春醮会现场", "https://www.sohu.com/a/224748633_319382", "搜狐", "搜狐号作者", "2018-03-02", "2018-03-02", "检索层代理副本"),
    "F22": ("火映苍洱，照耀大理", "https://www.163.com/dy/article/L3P9HHEB0550AN9P.html", "网易（稿源：大理市融媒体中心）", "李定溢等", "2026-08-08", "2026-08-07", "检索层代理副本"),
    "F23": ("大理凤仪“春醮会”热闹开场 千人巡游共庆元宵", "https://m.yunnan.cn/system/2025/02/13/033391858.shtml", "云南网", "云南网", "2025-02-13", "2025-02-12", "页面直取"),
    "F24": ("大理：“春醮会”里闹元宵", "https://m.yunnan.cn/system/2026/03/04/033898774.shtml", "云南网（稿源：大理融媒）", "杨润婷、钱娜、李定溢、宋秀颖", "2026-03-04", "2026-03-03", "页面直取"),
    "F25": ("大理白族服饰传习所：经济发展和文化保护两不误（上关镇兆邑村）", "https://m.yunnan.cn/system/2021/03/05/031320170.shtml", "云南网", "云南网", "2021-03-05", "2021", "页面直取"),
    "F26": ("开海了！大理市2023年洱海生态调控启动暨开海仪式举行（挖色码头）", "http://www.isenlin.cn/sf_69B69052FF28401182173D346D6BEB33_209_A952252C215.html", "关注森林网", "关注森林", "2023-10-22", "2023-10-21", "检索层代理副本"),
    "F27": ("实施生态调控 洱海水美鱼丰（挖色镇康廊村渔民）", "http://www.isenlin.cn/sf_C65AB25C8B8A4110A3B313CB0979F028_209_A952252C215.html", "关注森林网", "关注森林", "2023-09-24", "2023-09", "检索层代理副本"),
    "F28": ("海东镇迎新春系列活动攻略", "https://m.sohu.com/a/853135039_121106869/", "搜狐", "海东宣传", "2025-01-25", "2025-01", "检索层代理副本"),
    "F29": ("白族绕三灵——穿越千年的民俗盛宴", "https://view.inews.qq.com/a/20250523A028JA00", "腾讯新闻（稿源：大理市融媒体中心）", "大理市融媒体中心", "2025-05-23", "2025-05", "检索层代理副本"),
    "F30": ("《蝴蝶泉边好梳妆——白族服饰精品展》云南省博", "http://m.toutiao.com/group/6836190734354219523/", "今日头条（稿源：云南广播电视台）", "云南广播电视台", "2020-06-09", "2020", "检索层代理副本"),
    "F31": ("咬住烧得火红的犁头，再脚下生风（文笔村）", "http://news.qq.com/rain/a/20250201A05ZOM00", "腾讯新闻", "春城晚报", "2025-02-01", "2025-01-30", "检索层代理副本"),
    "F32": ("刘茂菲：好一朵美丽的“上关花”（上关镇兆邑村）", "http://news.qq.com/rain/a/20251206A06OQR00", "腾讯新闻", "大理融媒", "2025-12-06", "2025", "检索层代理副本"),
}

FAMILY_EXCLUDE = {
    "F04": "候选与 r14/r13 旧账同图（SHA 全等），未计净新",
    "F05": "候选与 r13/r15 旧账同图（SHA 全等或 dHash 距离 0），未计净新",
    "F06": "双廊旅游客流报道，画面为游客与街市，未见可读白族服饰；c05 为大建旁接本主现场乐队，人物着便装",
    "F07": "挖色康廊白族民居彩绘报道，主体为建筑与画师劳作，服饰不可判读",
    "F17": "上关江尾街赶集图与旧账 records-v3 同图（SHA 全等）",
    "F18": "沙坪街子 1988 四幅全部与 r13-dali-ba 旧账同图（SHA 全等）",
    "F22": "大关邑火把节为夜间大场景，人体服饰不可判读；且落点为太和街道（原属下关镇），与本轮「下关街道」不同",
    "F29": "绕三灵两幅与 r14 旧账同图（SHA 全等）",
    "F03x": "",
}


def w(path, header, rows):
    with open(os.path.join(HERE, path), "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(header)
        wr.writerows(rows)
    print(f"{path}: {len(rows)} rows")


def main():
    cand = load_candidates()
    ded = load_dedupe()

    # ---------- evidence.csv ----------
    ev_header = ["record_id", "source_url", "source_family", "locator", "quote", "branch", "locality",
                 "era", "kind", "sha256", "local_path", "person_or_object", "gender", "age",
                 "marital_status", "role", "occasion", "parts", "view", "wear_state", "rights",
                 "status", "limits", "published_at", "pixel_size", "prior_url", "prior_hash",
                 "prior_visual", "detail_review", "family_id", "item_no", "item_title", "caption",
                 "source_media_url", "attribution", "identity_basis", "sha_dhash", "bytes",
                 "source_credit", "decision", "strict_delta", "publishable_delta", "evidence_grade"]
    ev_rows, delta_rows, review_rows = [], [], []
    for cid, d in r18_data.DATA.items():
        c = cand[cid]
        meta = FAMILY_META[c["family_id"]]
        rid = REC_ID[cid]
        pix = f'{c["width"]}x{c["height"]}'
        ev_rows.append([
            rid, meta[1], meta[0], f'{c["family_id"]}#img{c["idx"]}', d["village_basis"], "服饰",
            d["locality"], meta[5], "photo", c["sha256"], c["local_path"], d["people"],
            ("女" if d["people"].startswith("女") else "男" if d["people"].startswith("男") else "未注"),
            "未注", "未注", d["role_objects"], d["occasion"], d["part"], d["view"], d["wear"],
            "媒体公开页引用，未取得再发布授权", "admitted", d["limits"], meta[4], pix, "", "", "",
            f'见 review.csv；grade={d["grade"]}', c["family_id"], c["idx"], meta[0], d["caption"],
            c["media_url"], c["page_url"] if False else meta[2], d["village_basis"], c["sha_dhash"],
            c["bytes"], meta[3], "admit", 0, 0, d["grade"],
        ])

        # nearest baseline distance
        near = min(((ham(c["sha_dhash"], b), b) for b in BASE["dhash"]), default=(64, ""))
        delta_rows.append([
            f"D-{rid}", rid, c["family_id"], c["idx"], d["locality"], d["occasion"], c["sha256"],
            c["sha_dhash"], pix, c["bytes"], "", near[0], "yes", 0, 0,
            "media_public_no_grant", "admitted", d["caption"], d["village_basis"],
            f'{d["town"]}｜{d["village_status"]}',
        ])

        review_rows.append([
            f"V-{rid}", rid, c["family_id"], c["idx"], d["locality"], d["occasion"],
            f'{d["grade"]}：' + {"A": "结构性可判读", "B": "可读但受遮挡/距离限制", "C": "仅群体层面或服饰不可辨"}[d["grade"]],
            d["village_basis"], "未注（原文未著录年龄与婚否）", d["caption"], d["village_basis"],
            "媒体公开页引用，未取得再发布授权", "NO(strict=0)", "NO(publishable=0)",
            d["limits"], "入册", meta[5],
        ])

    w("evidence.csv", ev_header, ev_rows)
    w("image-delta.csv", ["delta_id", "record_id", "family_id", "item_no", "locality", "occasion",
                          "sha256", "sha_dhash", "pixel_size", "bytes", "prior_hash", "prior_distance",
                          "net_new", "strict_delta", "publishable_delta", "rights_class", "status",
                          "caption_verbatim", "village_basis_verbatim", "notes"], delta_rows)
    w("review.csv", ["review_id", "record_id", "family_id", "item_no", "locality", "occasion",
                     "clothing_visibility", "identity_basis", "age_marital_stated", "caption_verbatim",
                     "village_basis_verbatim", "rights_note", "strict_ok", "publishable_ok",
                     "reviewer_note", "verdict", "era"], review_rows)

    # ---------- dedup.csv (all candidates) ----------
    fam_admitted = Counter(c["family_id"] for c in (cand[x] for x in r18_data.DATA))
    rows = []
    for cid, c in cand.items():
        dd = ded.get(cid, {})
        verdict = dd.get("verdict", "")
        admitted = "yes" if cid in r18_data.DATA else "no"
        size_ok = "yes" if min(int(c["width"] or 0), int(c["height"] or 0)) >= 380 else "no"
        if admitted == "yes":
            reason, decision = "", "admit"
        elif verdict == "exact":
            reason, decision = "旧账同图（SHA-256 全等）", "reject_prior"
        elif verdict == "near":
            reason, decision = f'旧账近图（dHash {dd.get("detail","")}）', "reject_prior"
        elif size_ok == "no":
            reason, decision = "尺寸不足（图标/横幅）", "reject_size"
        elif fam_admitted.get(c["family_id"], 0) > 0:
            reason, decision = "同族未取：元素与前幅重复或服饰不可判读", "reject_redundant"
        else:
            reason, decision = FAMILY_EXCLUDE.get(c["family_id"], "全族未取"), "reject_family"
        rows.append([cid, c["family_id"], FAMILY_META.get(c["family_id"], ("",))[0], c["idx"],
                     c["media_url"], c["sha256"], c["sha_dhash"], f'{c["width"]}x{c["height"]}',
                     c["bytes"], "", dd.get("detail", "") if verdict == "near" else "",
                     dd.get("detail", "") if verdict == "near" else "", "hamming<=4",
                     size_ok, "服饰/场合初筛", admitted, reason, decision])
    w("dedup.csv", ["cand_id", "family_id", "family_key", "idx", "media_url", "sha256", "sha_dhash",
                    "pixel_size", "bytes", "exact_old_sha", "near_old_id", "near_distance",
                    "near_rule", "size_ok", "subject_screen", "admitted", "exclude_reason",
                    "decision"], rows)

    # ---------- sources.csv ----------
    src_rows = []
    for fid, meta in FAMILY_META.items():
        n = fam_admitted.get(fid, 0)
        if n:
            note = f"入册 {n} 幅"
        else:
            note = FAMILY_EXCLUDE.get(fid, "未取")
        src_rows.append([fid, meta[0], meta[1], meta[2], "网络图文", meta[3], meta[4], meta[5], meta[6], n, note])
    w("sources.csv", ["family_id", "name", "url", "publisher", "media", "author", "published",
                      "shoot", "capture_method", "admitted_count", "status_note"], src_rows)

    # ---------- coverage.csv ----------
    # 显式映射：locality 字符串 -> 表内落点；场合字符串 -> 列
    LOC_MAP = {
        "海印村": "海印村", "光邑村": "光邑村", "挖色村": "挖色村", "大城村": "大城村",
        "康廊村": "康廊村", "挖色（码头）": "挖色码头", "大建旁村": "大建旁村",
        "金梭岛村": "金梭岛村", "文笔村": "文笔村", "向阳村": "向阳村",
        "海东镇（村籍未注）": "海东镇集市", "兆邑村": "兆邑村",
        "凤仪镇（集镇）": "凤仪镇四条街", "凤仪镇（四条街）": "凤仪镇四条街",
        "挖色（原文未点村）": "挖色镇（村级未注）", "海东（镇级）": "海东镇（标本）",
        "绕三灵（无村籍）": "绕三灵（标本）",
    }
    OCC_MAP = {"接本主": "jiezhu", "本主节": "benzhu", "火把节": "torch", "春醮会": "chunjiao",
               "开海节": "kaihai", "赶街": "market", "渔事": "fishing", "咬犁头": "plough",
               "服饰传习": "costume", "服饰标本": "costume", "迎新春": "other"}
    PRIOR = {"海印村": 2, "光邑村": 4, "挖色村": 29, "大城村": 4, "康廊村": 0, "挖色码头": 0,
             "大建旁村": 20, "双廊村/古镇": 86, "金梭岛村": 0, "文笔村": 0, "向阳村": 0,
             "南村": 0, "海东镇集市": 14, "兆邑村": 22, "沙坪村": 32, "河尾村": 0, "波罗村": 0,
             "凤仪镇四条街": 20, "江西村": 0, "华营村": 0, "大关邑": 0, "下关街道": 30,
             "绕三灵（标本）": 0}
    venues = ["海印村", "光邑村", "挖色村", "大城村", "康廊村", "挖色码头",
              "挖色镇（村级未注）", "大建旁村", "双廊村/古镇",
              "金梭岛村", "文笔村", "向阳村", "南村", "海东镇集市",
              "兆邑村", "沙坪村", "河尾村", "波罗村",
              "凤仪镇四条街", "江西村", "华营村", "大关邑", "下关街道",
              "海东镇（标本）", "绕三灵（标本）"]
    by_loc = defaultdict(Counter)
    for cid, d in r18_data.DATA.items():
        venue = LOC_MAP.get(d["locality"], d["locality"])
        by_loc[venue][OCC_MAP.get(d["occasion"].split("（")[0], "other")] += 1
    cov_rows = []
    for name in venues:
        acc = by_loc.get(name, Counter())
        total = sum(acc.values())
        note = ""
        if total == 0:
            note = "本轮仍为 0"
        if name in ("挖色镇（村级未注）", "海东镇（标本）", "绕三灵（标本）"):
            note = (note + "；" if note else "") + "无村籍，不入村级覆盖"
        cov_rows.append([name, PRIOR.get(name, 0), acc.get("jiezhu", 0), acc.get("benzhu", 0),
                         acc.get("torch", 0), acc.get("chunjiao", 0), acc.get("kaihai", 0),
                         acc.get("market", 0), acc.get("fishing", 0), acc.get("costume", 0),
                         acc.get("plough", 0), acc.get("other", 0), total, note])
    w("coverage.csv", ["venue", "prior_rows", "jiezhu", "benzhu", "torch", "chunjiao", "kaihai",
                       "market", "fishing", "costume_study", "biting_plough", "other",
                       "total_new", "note"], cov_rows)
    print("admitted", len(ev_rows), Counter(d["grade"] for d in r18_data.DATA.values()))


if __name__ == "__main__":
    main()
