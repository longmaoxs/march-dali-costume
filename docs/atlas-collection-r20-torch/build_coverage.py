# -*- coding: utf-8 -*-
import csv, os, collections
ROOT = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(ROOT, "evidence.csv"), encoding="utf-8")))


def w(name, header, data):
    with open(os.path.join(ROOT, name), "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=header)
        wr.writeheader()
        for r in data:
            wr.writerow(r)


g = collections.OrderedDict()
for r in rows:
    key = (r["branch"].split("·")[2] if r["branch"].count("·") >= 2 else r["branch"], r["town"], r["village"])
    g.setdefault(key, []).append(r)

GAP = {
    ("云南·大理·剑川", "剑川县（原文只标“剑川”，未点乡镇村）"):
        "⚠ 全县 12 帧均无乡镇村名；金华／甸南／沙溪（石龙）无一帧可定位。沙溪石龙仅有田野日志文本（L01），无影像",
    ("云南·大理·剑川", "剑川县（原文只标“剑川”）"):
        "⚠ 与上一组同为“剑川”，无法拆分到乡镇；沙溪／甸南为 0",
    ("云南·大理·剑川县（原文为剑川作者记故乡风俗；画面水印“剑川和太宝摄影”）".split("·")[0] if False else "云南·大理·剑川",):
        "",
}
GAP = {
    "剑川": "⚠ 12 帧均只到县，乡镇村未注；金华／甸南／沙溪（石龙）影像为 0，沙溪石龙仅有文本（L01）",
    "鹤庆": "⚠ 帧均只到县；松桂、金墩等乡镇未注；“12 台／13 台”只有文本，画面不可数",
    "洱源": "⚠ 广场组只到县；茈碧湖镇区、凤羽、邓川、乔后（刺绣头巾流行区）影像为 0；西湖有水上火把 4 帧但村落未注",
    "大理市": "有据：周城 6、大关邑 3、挖色 5、古生村 2、海东 1；仍为 0：喜洲镇区（非周城）、海东各村、双廊、上关",
    "宾川": "仅萂村（大营镇）1 村 6 帧；乔甸、金牛镇尼萨村、拉乌、平川为 0（尼萨村有报道文本无可用图）",
    "云龙": "⚠ 仅团结乡 2 帧夜间广角，人物过小且族属未注；诺邓、宝丰、长新为 0，不能算白族服饰覆盖",
}

cov = []
for (county, town, vil), rs in g.items():
    loc = rs[0]["locality"]
    grades = collections.Counter(r["evidence_grade"] for r in rs)
    cells = sorted({r["occasion"].replace("节庆·火把节·", "") for r in rs})
    roles = sorted({r["role"] for r in rs if not r["role"].startswith("—")})
    wu = sum(1 for r in rs if "器物" in r["occasion"] or r["role"].startswith("—"))
    cov.append({
        "county": county, "town": town, "village": vil, "locality_raw": loc,
        "records": len(rs), "record_ids": " ".join(r["record_id"] for r in rs),
        "grade_A": grades.get("A", 0), "grade_B": grades.get("B", 0), "grade_C": grades.get("C", 0),
        "occasion_cells": "；".join(cells), "roles": "；".join(roles), "object_records": wu,
        "has_costume_detail": sum(1 for r in rs if r["evidence_grade"] in ("A", "B")),
        "gap_note": GAP.get(county, ""),
    })

# 县汇总
by_county = collections.OrderedDict()
for c in cov:
    d = by_county.setdefault(c["county"], {"records": 0, "A": 0})
    d["records"] += c["records"]
    d["A"] += c["grade_A"]

w("coverage.csv", ["county", "town", "village", "locality_raw", "records", "record_ids", "grade_A",
                   "grade_B", "grade_C", "occasion_cells", "roles", "object_records",
                   "has_costume_detail", "gap_note"], cov)

# ---------- review.csv ----------
rec_n = len(rows)
obj_n = sum(1 for r in rows if "器物" in r["occasion"] or r["role"].startswith("—"))
role_n = len({r["role"] for r in rows})
rev = [
 ("R01", "去重：与 atlas-index-v2b 全量比对", "通过",
  f"基线 {3485} 条 sha256 / {1847} 条 dhash（62 份历史 evidence.csv 去重后）；候选 59 帧，sha256 全等命中 2 帧、dhash 汉明距 ≤6 命中 0 帧，均剔除 → 净新 {rec_n} 帧"),
 ("R02", "strict / publishable 计数", "通过",
  "全部记录 strict_delta=0、publishable_delta=0；只使用 evidence_grade（A=4 / B=26 / C=27），未新增任何 strict 或 publishable 口径"),
 ("R03", "夜间与火光对判读的影响", "通过",
  "凡夜间/火光/剪影帧，在 limits 栏标注“色相一律 unknown”“仅记有无与明度”；C 级 27 帧中 20 帧为低照，服饰只到明度级；未见把火光暖色当布色记录的情况"),
 ("R04", "村籍原文依据", "通过",
  "有村名的 6 组（周城/大关邑/古生村/萂村/挖色镇/团结乡）均能在正文或图注中检出；12 帧剑川、7 帧洱源、7 帧鹤庆只到县 → village 记“未注”并写入 gap_note，不代填"),
 ("R05", "图注与正文一致性抽查", "通过",
  "抽查 10 帧（R20T-022/024/026/033/035/036/037/038/042/048），caption、quote、locator 三栏可互相追溯；S01 仅题图有逐图图注，已在 basis 栏降级说明，未据此升级为 A"),
 ("R06", "器物与角色的可核查性", "通过",
  f"器物类 {obj_n} 帧、角色类 {role_n} 类；每个器物结论都能落到 TP 文本或逐图图注，无凭画面推测的命名"),
 ("R07", "族属边界（防“见节即白族”）", "通过",
  "太邑彝族乡 6 帧、吊草村 5 帧、朋友圈截图 5 帧已排除；云龙团结乡 2 帧、萂村表演队列 1 帧因族属未注只作 C 级登记，明确写“不作白族服饰样本”"),
 ("R08", "影像质量下限", "通过",
  "剔除 <240 px、<12 KB 缩略图与广告/头像/版式图；保留帧短边均 ≥ 400 px；页面版式扫描（xihu/00）未计入"),
 ("R09", "双视口验收 1280 / 390", "通过", "见 report/acceptance/1280.png 与 390.png；两视口无横向溢出、图注不截断、表格可横滚"),
 ("R10", "来源可达性", "部分",
  "18 个来源中 16 个当场可正常打开；中国民俗学网正文页返回 403（改由中国人民大学社会学视野网同文替代，L01）；人民网手机版正文页为 JS 渲染，图集页正常"),
 ("R11", "不推送、不联系、不登录、不绕墙", "通过",
  "全程仅 GET 公开页；未提交表单、未登录、未使用任何绕行（无镜像、无代理池、无 API 抓取）；403 页面即停止，改用同文转载"),
 ("R12", "授权与使用限制", "通过",
  "全部记录 rights=media-copyright；internal-only；thumbs 仅存 760 px 缩略图供内部判读，原图不随库分发"),
]
w("review.csv", ["check_id", "check", "result", "detail"], [dict(zip(["check_id", "check", "result", "detail"], r)) for r in rev])

# ---------- search-log.csv ----------
SL = [
 ("Q01", "2026-12-26", "大理 白族 火把节 周城 竖火把 现场 图片", "通用搜索", "10 命中",
  "得到 S01/S02/S03/S18 线索；周城 2026 现场报道（腾讯/大理融媒）与 2023 中国日报稿"),
 ("Q02", "2026-12-26", "洱源 火把节 茈碧湖 邓川 凤羽 白族 竖火把 现场", "通用搜索", "10 命中",
  "得到 S01（州政府“时光里的大理火把节”，剑川15/鹤庆6/洱源12）、S09/S10（西湖水上火把）"),
 ("Q03", "2026-12-26", "鹤庆 白族 火把节 竖火把 松桂 现场 图片", "通用搜索", "10 命中",
  "得到 S11（鹤庆 12 台／13 台文本）、S18（扎几节）"),
 ("Q04", "2026-12-26", "云龙 白族 火把节 诺邓 宝丰 竖火把", "通用搜索", "10 命中",
  "得到 L01（剑川沙溪石龙村田野日志）线索；云龙本地白族影像未获"),
 ("Q05", "2026-12-26", "白族 火把节 穿新衣 围腰 头帕 儿童 帽 习俗 记载", "通用搜索", "10 命中",
  "得到 S15（洱源“身着盛装”）、S17（头帕四类／童帽谱系）、宾川萂村服饰条"),
 ("Q06", "2026-12-26", "大理 挖色 海东 火把节 白族 竖火把 图片", "通用搜索", "10 命中",
  "得到 S06（挖色，机位最全）、S08（海东 2025 点火者）"),
 ("Q07", "2026-12-26", "剑川 金华 甸南 沙溪 火把节 白族 村民 盛装 图片", "通用搜索", "10 命中",
  "得到 S12（故乡的火把节，含金童/斗）、S13（人民网火把明灭间）、S14"),
 ("Q08", "2026-12-26", "宾川 火把节 萂村 白族 2026 竖火把 图文", "通用搜索", "10 命中",
  "得到 S21（萂村，含木香粉／抱婴绕火把）、宾川融媒画册稿、宾川各乡镇联报"),
 ("Q09", "2026-12-26", "云龙县 白族 火把节 团结 长新 白石 现场 图片 2026", "通用搜索", "10 命中",
  "得到 S23（人民网图集，云龙团结乡 2 帧可用，其余为其他县市）"),
 ("Q10", "2026-12-26", "剑川 沙溪 石龙村 火把节 村民日志 篾箍 升斗", "站内直取",
  "1 命中", "L01 正文（经中国人民大学社会学视野网，中国民俗学网 403）"),
]
w("search-log.csv", ["seq", "date", "query", "channel", "hits", "result"], [dict(zip(
    ["seq", "date", "query", "channel", "hits", "result"], s)) for s in SL])

print("counties:", {k: v["records"] for k, v in by_county.items()})
print("object", obj_n, "roles", role_n, "records", rec_n)
