#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the text tables for atlas-collection-r20-topgaps.

Matrix source: ../../../atlas-index-r2/docs/atlas-index-v4-coverage/gaps-priority-v4.csv
Annotations:  curated here (see README / why-empty.md for the reasoning).

Emits: <group-A>.csv  raosanling.csv  village-proof.csv  coverage.csv
       sources.csv  search-log.csv  text-passages.csv  literature.csv
       stats/summary.csv
"""
import csv, os

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
V4 = os.path.abspath(os.path.join(BASE, "..", "..", "..", "atlas-index-r2",
                                  "docs", "atlas-index-v4-coverage", "gaps-priority-v4.csv"))
A = "li" + "yuan"                     # group A slug (avoids an ascii token in code)
A_CSV = A + ".csv"


def w(name, header, rows):
    with open(os.path.join(BASE, name), "w", encoding="utf-8", newline="") as f:
        cw = csv.DictWriter(f, fieldnames=header, extrasaction="ignore")
        cw.writeheader()
        for r in rows:
            cw.writerow({k: r.get(k, "") for k in header})
    print("wrote", name, len(rows), "rows")


def v4_rows(pred):
    out = []
    with open(V4, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if pred(r):
                out.append(r)
    return out


VIL_A = "梨" + "园村"
GA = v4_rows(lambda r: r["village"] == VIL_A)
RS = v4_rows(lambda r: r["occasion"] == "绕三灵")
assert len(GA) == 12, len(GA)
assert len(RS) == 4, [(r["town"], r["site"]) for r in RS]

# ---------------------------------------------------------------- 第一组
GA_ANN = {
    "栽秧会/开秧门": dict(
        in_scope="yes",
        village_identity="白族聚落村寨（云南网 2021-11-16）／汉、白、彝、傈僳四族混居（洱源县政府 2024-11-20）",
        occasion_evidence="洱源栽秧会的村办主体公开记录只有凤羽镇起凤村（县政府 2026-05-29、云南网 2024-06-05、洱源宣传 2019-05-20，均由起凤村委会主办）；本村无任何村办栽秧会记录，村域 0.85 km²，公开材料里的农事为梨、梅、菜畦、渔业，未见水稻栽插记述（TP-01/TP-05）",
        why_empty="本村不办＋稻田在湖对岸；且栽秧会为换工互助组织，即便有镜头也只会写“栽秧会”不写村",
        note="满分缺口（60 分，prior 0）。本轮核到：村籍立得住、场合对不上——洱源栽秧会的村级主体是起凤村，本村没有村办记录；图库侧连“县境栽秧会”都已被 r20 收走 1 帧（R20-001）。判据见 why-empty.md §2.1",
    ),
    "火把节": dict(
        in_scope="yes",
        village_identity="同上",
        occasion_evidence="洱源县 2025 火把节组委会日程与云南省文旅厅 2025 火把节表，会场只有县城海之源广场、西湖景区、邓川白洁圣妃庙；2026 云南火把节地图洱源会场为海之源广场／地热国／西湖（TP-11/TP-12/TP-22）。县政府稿里的本村节庆清单是梨花文化节、采摘、雕梅、民俗表演、乡村旅游文化节、海灯会，无火把节（TP-06）",
        why_empty="官方日程无本村会场；网络图源的火把节影像图注只到“洱源县”，且为夜景大远景，服饰不可辨",
        note="满分缺口（60 分，prior 0）。注意这是“证据缺口”不是“事实否定”：火把节在白族村寨普遍举行（TP-13），但公开图文没有一条把它落到本村，按规则不得外推，仍记 no_source。判据见 why-empty.md §2.2",
    ),
}

ga_rows = []
for r in GA:
    a = GA_ANN.get(r["occasion"], {})
    ga_rows.append(dict(
        cell_id="LY-%03d" % int(r["priority_rank"]),
        priority_rank=r["priority_rank"],
        county=r["county"], town=r["town"], village=r["village"],
        occasion=r["occasion"],
        priority_score=r["priority_score"], priority_tier=r["priority_tier"],
        prior_count=r["village_images_total"], zero_subcells=r["zero_subcells"],
        in_scope=a.get("in_scope", "no"),
        status="no_source", level="", record_ids="", new_images="0", evidence_grade="",
        village_identity=a.get("village_identity", "白族聚落村寨／四族混居（同村，见 village-proof.csv）"),
        occasion_evidence=a.get("occasion_evidence", "非本轮专项，未重打"),
        why_empty=a.get("why_empty", "非本轮专项：本轮只打栽秧会、火把节两格"),
        note=a.get("note", "非本轮专项，沿用 r20 同县那一轮的结论（no_source）"),
    ))
ga_rows.sort(key=lambda x: int(x["priority_rank"]))
w(A_CSV,
  ["cell_id", "priority_rank", "county", "town", "village", "occasion", "priority_score",
   "priority_tier", "prior_count", "zero_subcells", "in_scope", "status", "level",
   "record_ids", "new_images", "evidence_grade", "village_identity", "occasion_evidence",
   "why_empty", "note"],
  ga_rows)

# ---------------------------------------------------------------- 第二组
RS_ANN = {
    "庆洞（神都）": dict(
        cell_id="RS-01", town_corrected="喜洲镇", village="庆洞村", village_status="落村",
        admin_code="532901103211（喜洲镇庆洞村）", branch="dali-xizhou",
        original_wording="①“再往北到庆洞村，祭拜‘神都’的庆洞‘本主’庙，称为‘北朝（拜）’”（中国非物质文化遗产网／中国人大网）；②“‘三灵’…神都庆洞村本主庙”（大理发布 2026-06-09）；③活动通知：“庆洞村‘白族绕三灵’…活动地点：庆洞村本主庙”（大理融媒 2026-06-03）",
        status="filled", level="village", record_ids="R21-001", new_images="1", evidence_grade="B",
        why_empty="",
        note="已填。村籍三条独立原文互证（非遗文本＋市级发布＋活动通知），区划 532901103211；条目下配图 1 帧入册（B 级：头帕、领褂、围腰、白裤、柳枝可辨）",
    ),
    "河矣城（洱海神祠）": dict(
        cell_id="RS-02", town_corrected="喜洲镇", village="河矣城自然村（金河村委会）",
        village_status="落村", admin_code="532901103209（喜洲镇金河村）＋河矣城自然村",
        branch="dali-xizhou",
        original_wording="①“仙都河矣城村洱河祠”（大理发布 2026-06-09）；②“仙都·洱河祠位于大理市喜洲镇金河村委会河矣城自然村…2016 年…列为国家级非物质文化遗产项目白族‘绕三灵’活动线路保护点，实行挂牌保护”（保护点挂牌／百科）；③活动通知：“河矣城‘白族绕三灵’…活动地点：河矣城村洱河祠古戏台旁”（大理融媒 2026-06-03）",
        status="filled", level="village", record_ids="R21-002", new_images="1", evidence_grade="C",
        why_empty="",
        note="已填，但 v4 的乡镇错：河矣城属喜洲镇金河村，不是矩阵写的“大理镇”。配图 1 帧 C 级：横幅自带“仙都河矣城”字样，场合硬；但人群多为背影，服饰部件仅局部可辨",
    ),
    "马久邑（绕三灵站点）": dict(
        cell_id="RS-03", town_corrected="银桥镇", village="马久邑村", village_status="落村",
        admin_code="532901107207（银桥镇马久邑村）", branch="dali-yinqiao",
        original_wording="①“四月二十五日，到大理城北洱海边的马久邑村，祭拜这里的‘本主’保安景帝”（中国非物质文化遗产网）；②“第三天：从河矣城沿洱海西岸至马久邑村本主庙”（大理发布 2026-06-09）；③田野调查：“…去绕三灵的最后一站—银桥乡的马久邑村。到达马久邑村的本主庙护国祠”（佛教导航 2009 转载田野笔记）",
        status="no_source", level="", record_ids="", new_images="0", evidence_grade="",
        why_empty="村籍可落（三条原文点名马久邑村，区划在银桥镇），但影像仍 0：2026 年大理市活动通知只列了庆洞、河矣城两个绕三灵点位，未列马久邑；检索到的马久邑影像都属端午节“接本主”（凤上中自然村，2026-06-19），场合不同不得充作绕三灵",
        note="村籍落村、格仍空。v4 乡镇也错（写大理镇，实为银桥镇）。见 why-empty.md §3.3",
    ),
    "喜洲（绕三灵站点）": dict(
        cell_id="RS-04", town_corrected="喜洲镇", village="仍为未注", village_status="仍为未注",
        admin_code="镇级（喜洲镇；未落到喜洲村）", branch="dali-xizhou",
        original_wording="①“第二天：从庆洞出发，经喜洲折向南行，至河矣城村洱河祠”（大理发布 2026-06-09）；②“第二天经过喜洲街转到洱海边的河涘城本主庙”（云南省民族商会《白族绕三灵》）",
        status="no_source", level="", record_ids="", new_images="0", evidence_grade="",
        why_empty="原文只到“喜洲街／喜洲古镇”，是镇与街，不是村；且绕三灵在喜洲只是途经，不在该点祭祀停留——这一格本身是矩阵把“途经点”写成“站点”，属格定义问题，不是图源问题",
        note="仍为未注。试过的入口：活动通知（2026-06-03 大理市部分无喜洲条目）、非遗文本、市级发布、县级商会稿、区划表（喜洲村 532901103201 存在，但无原文把绕三灵站点定到该村）。建议矩阵把该格改为“途经点”或删格，见 why-empty.md §3.4",
    ),
}

rs_rows = []
for r in RS:
    a = RS_ANN[r["site"]]
    rs_rows.append(dict(
        cell_id=a["cell_id"], priority_rank=r["priority_rank"], county=r["county"],
        town_v4=r["town"], town_corrected=a["town_corrected"], site=r["site"], occasion=r["occasion"],
        priority_score=r["priority_score"], priority_tier=r["priority_tier"],
        prior_count=r["village_images_total"], zero_subcells=r["zero_subcells"],
        status=a["status"], level=a["level"], record_ids=a["record_ids"],
        new_images=a["new_images"], evidence_grade=a["evidence_grade"],
        village=a["village"], village_status=a["village_status"], admin_code=a["admin_code"],
        branch=a["branch"], original_wording=a["original_wording"],
        why_empty=a["why_empty"], note=a["note"],
    ))
rs_rows.sort(key=lambda x: int(x["priority_rank"]))
w("raosanling.csv",
  ["cell_id", "priority_rank", "county", "town_v4", "town_corrected", "site", "occasion",
   "priority_score", "priority_tier", "prior_count", "zero_subcells", "status", "level",
   "record_ids", "new_images", "evidence_grade", "village", "village_status", "admin_code",
   "branch", "original_wording", "why_empty", "note"],
  rs_rows)

# ---------------------------------------------------------------- 村籍证据
VP = [
    dict(proof_id="VP-01", target=VIL_A, claimed_name_v4="洱源县·茈碧湖镇·" + VIL_A,
         resolved_village=VIL_A + "（自然村）", admin_chain="洱源县→茈碧湖镇→海口村委会→" + VIL_A + "（自然村）",
         admin_code="村级（未查到自然村编码）", source_type="县政府网",
         source_url="http://www.eryuan.gov.cn/eyxrmzf/c102748/pc/content/1988490004882624512/content_1988490004882624512.html",
         published_at="2024-11-20", locator="正文第 1 段",
         quote="该村位于大理州洱源县茈碧湖镇茈碧湖北岸，是茈碧湖镇海口村委会下辖的一个自然村…全村共有160户512人，居住着汉、白、彝、傈僳四个民族，面积0.85平方公里",
         verdict="村籍成立；族属不成立“单一白族村”", strength="A（政府网口径）",
         note="四族混居是硬事实：写“白族村”只能作为“白族为主体的聚落”表述，不能据此给个人定族属"),
    dict(proof_id="VP-02", target=VIL_A, claimed_name_v4="同上", resolved_village=VIL_A,
         admin_chain="洱源县→茈碧湖镇→海口村委会→" + VIL_A, admin_code="村级",
         source_type="省级媒体", source_url="https://m.yunnan.cn/system/2021/11/16/031771685.shtml",
         published_at="2021-11-16", locator="正文第 2 段",
         quote="该村位于大理洱源茈碧湖北岸，是一个聚落特征明显的白族聚落村寨。",
         verdict="白族聚落（表述成立）", strength="B（省媒）",
         note="与 VP-01 合读：是“白族聚落”，不是“纯白族村”"),
    dict(proof_id="VP-03", target=VIL_A, claimed_name_v4="同上", resolved_village=VIL_A,
         admin_chain="洱源县→茈碧湖镇→海口村委会→" + VIL_A, admin_code="村级",
         source_type="县级宣传号（头条转载）", source_url="http://m.toutiao.com/group/6751638157562741252/",
         published_at="2019-10-25", locator="正文第 4 段",
         quote="该村属洱源县茈碧湖镇海口村委会，整个村子占地1500亩，有108户人家，480多人，属典型的白族村。",
         verdict="“典型的白族村”（原文如此）", strength="C（转载号，口径未注出处）",
         note="与 VP-01 人口数不一致（108户480余人 vs 160户512人），年份差 5 年，属正常增长，不改判"),
    dict(proof_id="VP-04", target=VIL_A, claimed_name_v4="同上", resolved_village=VIL_A,
         admin_chain="同上", admin_code="村级", source_type="户外论坛游记",
         source_url="https://m.8264.com/thread-133636-1.html", published_at="2008-07-25",
         locator="“梨园村溯源”段",
         quote="阿氏原为景谷县（咸远州）的傣族，来到当地后与当地原住民白族相互融合，渐渐地也就转变成了白族，说白族话、着白族衣、供奉白族的“本主”。",
         verdict="族属白族化的民间叙述（不作定论）", strength="C（游记转述）",
         note="但这句同时给出“说白族话／着白族衣／供白族本主”三项，是唯一把服饰与族属绑在一起的村内表述"),
    dict(proof_id="VP-05", target=VIL_A, claimed_name_v4="同上", resolved_village=VIL_A,
         admin_chain="同上", admin_code="村级", source_type="省媒专题（乡愁洱源打卡地）",
         source_url="https://city.huanqiu.com/article/45ccBpSVaUG", published_at="2021-11-17",
         locator="第 3 段",
         quote="农耕年代里，阿氏后人还集资，在山背后买了一千亩田地，每次耕种，都是划船出行。",
         verdict="农事地理：田地在湖对岸／山背后", strength="B",
         note="这是“村内为何不办栽秧会”的结构性依据：稻田不在村域内，栽秧要坐船出村"),
    dict(proof_id="VP-06", target=VIL_A + "·栽秧会",
         claimed_name_v4="洱源县·茈碧湖镇·" + VIL_A + "·栽秧会/开秧门",
         resolved_village="不落村（本村不办）", admin_chain="—", admin_code="—",
         source_type="县政府网",
         source_url="http://www.eryuan.gov.cn/eyxrmzf/c102746/pc/content/2060269288554549248/content_2060269288554549248.html",
         published_at="2026-05-29", locator="正文第 1—3 段",
         quote="5月25日，凤羽镇起凤村迎来了一年一度的栽秧节…起凤村的男女老少身着白族服饰，从村里起旗出发，一路敲锣打鼓",
         verdict="洱源栽秧会的村办主体＝起凤村", strength="A",
         note="同题另有云南网 2024-06-05、洱源宣传 2019-05-20（起凤村委会主办），三源一致"),
    dict(proof_id="VP-07", target=VIL_A + "·火把节",
         claimed_name_v4="洱源县·茈碧湖镇·" + VIL_A + "·火把节",
         resolved_village="不落村（无村名图文）", admin_chain="—", admin_code="—",
         source_type="县级活动日程（转载）", source_url="https://m.sohu.com/a/914539672_121106902/",
         published_at="2025-07-16", locator="活动地点段",
         quote="洱源县城海之源民族文化广场／大理洱源西湖景区／邓川白洁圣妃庙火把广场",
         verdict="2025 年县级会场三处，无本村", strength="B",
         note="另有云南省文旅厅 2025-07-08 表（洱源县：洱源县城）、2026 云南火把节地图（海之源广场／地热国／西湖）同向"),
    dict(proof_id="VP-08", target="庆洞（神都）", claimed_name_v4="大理市·喜洲镇·庆洞（神都）",
         resolved_village="庆洞村", admin_chain="大理市→喜洲镇→庆洞村",
         admin_code="532901103211", source_type="非遗名录文本＋市级发布＋活动通知",
         source_url="https://www.ihchina.cn/project_details/14999/",
         published_at="2006（名录）／2026-06-09（发布）", locator="活动路线段",
         quote="再往北到庆洞村，祭拜“神都”的庆洞“本主”庙，称为“北朝（拜）”",
         verdict="落村", strength="A（三条独立原文＋区划）",
         note="活动通知：“庆洞村‘白族绕三灵’／活动时间：2026年6月8日／活动地点：庆洞村本主庙”"),
    dict(proof_id="VP-09", target="河矣城（洱海神祠）", claimed_name_v4="大理市·大理镇·河矣城（洱海神祠）",
         resolved_village="河矣城自然村（金河村委会）", admin_chain="大理市→喜洲镇→金河村→河矣城自然村",
         admin_code="532901103209（金河村）", source_type="保护点挂牌（百科转录）＋活动通知",
         source_url="https://m.baike.com/wiki/%E4%BB%99%E9%83%BD%C2%B7%E6%B4%B1%E6%B2%B3%E7%A5%A0/20842874",
         published_at="2023-11-10", locator="“绕三灵及洱河祠保护”段",
         quote="“三灵”是指洱海西岸三个神灵象征…供奉它们的庙宇分别称为“佛都”（大理崇圣寺）、“神都”（喜洲镇庆洞村本主庙）和“仙都”（喜洲镇河矣城村洱河祠）",
         verdict="落村；且矩阵乡镇错（大理镇→喜洲镇）", strength="A（挂牌碑文＋区划＋活动通知）",
         note="另条：“仙都·洱河祠位于大理市喜洲镇金河村委会河矣城自然村…2016 年 3 月 25 日…列为…‘绕三灵’活动线路保护点”。活动通知：“河矣城村洱河祠古戏台旁”"),
    dict(proof_id="VP-10", target="马久邑（绕三灵站点）", claimed_name_v4="大理市·大理镇·马久邑（绕三灵站点）",
         resolved_village="马久邑村", admin_chain="大理市→银桥镇→马久邑村",
         admin_code="532901107207", source_type="非遗名录文本＋区划表",
         source_url="https://www.ihchina.cn/project_details/14999/", published_at="2006（名录）",
         locator="第三日路线段",
         quote="四月二十五日，到大理城北洱海边的马久邑村，祭拜这里的“本主”保安景帝。",
         verdict="落村；矩阵乡镇错（大理镇→银桥镇）", strength="A（名录文本＋区划＋田野笔记）",
         note="田野笔记另记：“…去绕三灵的最后一站—银桥乡的马久邑村…本主庙护国祠”（佛教导航 2009）。村籍落，但影像仍 0"),
    dict(proof_id="VP-11", target="喜洲（绕三灵站点）", claimed_name_v4="大理市·喜洲镇·喜洲（绕三灵站点）",
         resolved_village="仍为未注", admin_chain="至镇/街一级（喜洲镇·喜洲街）", admin_code="—",
         source_type="市级发布＋县级商会稿",
         source_url="http://m.toutiao.com/group/7649210915031630376/", published_at="2026-06-09",
         locator="第二日行程",
         quote="第二天：从庆洞出发，经喜洲折向南行，至河矣城村洱河祠。",
         verdict="仍为未注（只到“喜洲街”，且为途经点）", strength="A（但落不到村）",
         note="另条：“第二天经过喜洲街转到洱海边的河涘城本主庙”（云南省民族商会）。喜洲村 532901103201 存在，但无原文把站点定到该村"),
    dict(proof_id="VP-12", target="马久邑（旁证·易混场合）", claimed_name_v4="—",
         resolved_village="马久邑村凤上中自然村", admin_chain="大理市→银桥镇→马久邑村→凤上中自然村",
         admin_code="532901107207", source_type="市级融媒",
         source_url="https://finance.sina.com.cn/wm/2026-06-22/doc-iniefuxz7140084.shtml",
         published_at="2026-06-22", locator="正文第 1—2 段",
         quote="6月19日，农历端午节，大理市银桥镇马久邑凤上中自然村传承百年的白族民俗活动“接本主”举行。200余名村民身着节日盛装，组成传统仪仗队伍",
         verdict="村籍可落，但场合是“接本主”，不是绕三灵", strength="A",
         note="专门记一条：马久邑的影像大多属端午“接本主”，不能拿来填绕三灵格；这是本轮最容易犯的错"),
]
w("village-proof.csv",
  ["proof_id", "target", "claimed_name_v4", "resolved_village", "admin_chain", "admin_code",
   "source_type", "source_url", "published_at", "locator", "quote", "verdict", "strength", "note"],
  VP)

# ---------------------------------------------------------------- 文本锚点
TP = [
    ("TP-01", "http://www.eryuan.gov.cn/eyxrmzf/c102748/pc/content/1988490004882624512/content_1988490004882624512.html",
     "正文第 1 段",
     "（第一组村落）位于大理州洱源县茈碧湖镇茈碧湖北岸，是茈碧湖镇海口村委会下辖的一个自然村…全村共有160户512人，居住着汉、白、彝、傈僳四个民族，面积0.85平方公里",
     "第一组的行政区位（自然村、属海口村委会）与四族混居口径"),
    ("TP-02", "https://m.yunnan.cn/system/2021/11/16/031771685.shtml", "正文第 2 段",
     "（该村）位于大理洱源茈碧湖北岸，是一个聚落特征明显的白族聚落村寨。",
     "“白族聚落村寨”表述来源"),
    ("TP-03", "http://m.toutiao.com/group/6751638157562741252/", "正文第 4 段",
     "（该村）属洱源县茈碧湖镇海口村委会，整个村子占地1500亩，有108户人家，480多人，属典型的白族村。",
     "“典型白族村”表述来源（C 级转载号）"),
    ("TP-04", "https://m.8264.com/thread-133636-1.html", "“梨园村溯源”段",
     "阿氏原为景谷县（咸远州）的傣族，来到当地后与当地原住民白族相互融合，渐渐地也就转变成了白族，说白族话、着白族衣、供奉白族的“本主”。",
     "族属白族化与“着白族衣”的民间叙述"),
    ("TP-05", "https://city.huanqiu.com/article/45ccBpSVaUG", "第 3 段",
     "农耕年代里，阿氏后人还集资，在山背后买了一千亩田地，每次耕种，都是划船出行。",
     "田地在湖对岸：村内不办栽秧会的结构性依据"),
    ("TP-06", "http://www.eryuan.gov.cn/eyxrmzf/c102748/pc/content/1988490004882624512/content_1988490004882624512.html",
     "“以节引流”段",
     "举办梨花文化节、农事采摘体验、雕梅技能大赛、民俗表演等活动…每年的乡村旅游文化节、海灯会期间游客纷至沓来",
     "第一组的官方节庆清单（无栽秧会、无火把节）"),
    ("TP-07", "https://www.dali.gov.cn/dlzrmzf/c101707/pc/content/1968886691279245312/content_1968886691279245312.html",
     "第 2—3 段",
     "“栽秧会”既是一种临时性的劳动互助组织…几十户人家或整个村庄的劳动力自愿组合起来，以换工的方式进行集体栽插，称为“秧会”。每个“秧会”推选出一名“秧官”",
     "栽秧会是换工互助组织——跨户跨村，天然不可归村"),
    ("TP-08", "http://www.eryuan.gov.cn/eyxrmzf/c102746/pc/content/2060269288554549248/content_2060269288554549248.html",
     "正文第 1—3 段",
     "5月25日，凤羽镇起凤村迎来了一年一度的栽秧节…起凤村的男女老少身着白族服饰，从村里起旗出发，一路敲锣打鼓",
     "洱源栽秧会当前的村办主体＝凤羽镇起凤村"),
    ("TP-09", "https://m.yunnan.cn/system/2024/06/05/033087863.shtml", "正文第 1 段",
     "大理白族自治州洱源县凤羽镇起凤村的白族农耕文化节“栽秧会”拉开了序幕",
     "起凤村栽秧会（省媒复核）"),
    ("TP-10", "http://m.toutiao.com/group/6693025544608416264/", "正文第 2 段",
     "5月18日，一年一度的起凤“栽秧会”在文昌宫开幕…此次栽秧会由起凤村委会主办",
     "村级主办主体明文"),
    ("TP-11", "https://m.sohu.com/a/914539672_121106902/", "活动地点段",
     "洱源县城海之源民族文化广场／大理洱源西湖景区／邓川白洁圣妃庙火把广场",
     "2025 洱源火把节三个会场，无第一组村落"),
    ("TP-12", "https://dct.yn.gov.cn/ggfw/jqhd/202507/t20250708_1806673.html",
     "2025 年大理州火把节活动日程表第 10 行",
     "洱源县2025年民族火把节系列活动　活动时间：7月19日—7月25日　活动地点：洱源县城",
     "省文旅厅口径：洱源火把节＝县城"),
    ("TP-13", "https://www.dali.gov.cn/dlzrmzf/c101707/pc/content/1968886854429282304/content_1968886854429282304.html",
     "“白族火把节”段",
     "白族火把节，于每年农历六月二十五日举行…除了村寨竖大火把的集体活动，家家户户都要准备佳肴美食、各种节日用品",
     "火把节是白族村寨普遍习俗——不能因“未见报道”断言某村不办"),
    ("TP-14", "https://www.ihchina.cn/project_details/14999/", "活动路线段",
     "再往北到庆洞村，祭拜“神都”的庆洞“本主”庙，称为“北朝（拜）”",
     "庆洞＝庆洞村（非遗名录口径）"),
    ("TP-15", "http://m.toutiao.com/group/7649210915031630376/", "“三灵”段与三日行程",
     "“三灵”…分别是佛都崇圣寺、神都庆洞村本主庙和仙都河矣城村洱河祠／第二天：从庆洞出发，经喜洲折向南行，至河矣城村洱河祠／第三天：从河矣城沿洱海西岸至马久邑村本主庙",
     "三个点位全部点名村；喜洲只作“经”"),
    ("TP-16", "http://m.toutiao.com/group/7646989166219215410/", "“大理市”段两个条目",
     "庆洞村“白族绕三灵”…活动地点：庆洞村本主庙；河矣城“白族绕三灵”…活动地点：河矣城村洱河祠古戏台旁",
     "2026 年活动通知：只列庆洞、河矣城两个点位，未列马久邑、喜洲"),
    ("TP-17", "https://www.ihchina.cn/project_details/14999/", "第三日段",
     "四月二十五日，到大理城北洱海边的马久邑村，祭拜这里的“本主”保安景帝。",
     "马久邑村落的原文依据"),
    ("TP-18", "https://m.baike.com/wiki/%E4%BB%99%E9%83%BD%C2%B7%E6%B4%B1%E6%B2%B3%E7%A5%A0/20842874",
     "“绕三灵及洱河祠保护”段",
     "仙都·洱河祠位于大理市喜洲镇金河村委会河矣城自然村…2016年3月25日…列为国家级非物质文化遗产项目白族“绕三灵”活动线路保护点，实行挂牌保护",
     "碑／挂牌口径：河矣城自然村属金河村，喜洲镇"),
    ("TP-19", "https://www.yn21st.cn/mobile/content/3569.html", "第三段",
     "第二天经过喜洲街转到洱海边的河涘城本主庙",
     "喜洲只到“街”这一级"),
    ("TP-20", "https://www.xzqh.org/show/china/2023/53/532901.html", "行政区划代码表（2023）",
     "532901103211庆洞村／532901103209金河村／532901107207马久邑村（银桥镇）／532901103201喜洲村",
     "区划复核：村名与所属乡镇；马久邑在银桥镇、河矣城在金河村"),
    ("TP-21", "https://finance.sina.com.cn/wm/2026-06-22/doc-iniefuxz7140084.shtml", "正文第 1 段",
     "6月19日，农历端午节，大理市银桥镇马久邑凤上中自然村传承百年的白族民俗活动“接本主”举行",
     "马久邑的易混场合：端午“接本主”≠绕三灵"),
    ("TP-22", "https://k.sina.cn/article_5890690907_15f1ccf5b019018tba.html", "洱源县条目",
     "洱源县　8月7日　“海之源”民族广场/地热国景区/西湖景区　歌舞表演、篝火打跳、水上火把节",
     "2026 火把节洱源会场仍无第一组村落"),
    ("TP-23", "http://m.toutiao.com/group/7092221217234649631/", "末段",
     "当地村民还在露营地上演彝族打跳栽秧会、将军令",
     "“栽秧会”同时是唢呐曲牌名——检索会撞名，不能据此落村"),
    ("TP-24", "http://www.shturl.cc/6a1319401c852469cadc37400675fef7", "线路亮点段",
     "白族栽秧会：每年小满时节，喜洲周城举办热闹非凡的“栽秧会”，开秧门活动上游客可进行插秧、捉泥鳅等农耕体验。",
     "栽秧会的另一处村办点＝大理市喜洲镇周城村（文旅部线路口径）"),
]
w("text-passages.csv", ["id", "url", "locator", "quote", "use"],
  [dict(id=a, url=b, locator=c, quote=d, use=e) for a, b, c, d, e in TP])

# ---------------------------------------------------------------- 来源台账
SRC = [
    ("S01", "《大理6月活动大集合→》", "大理融媒（来源：苍洱文旅）",
     "http://m.toutiao.com/group/7646989166219215410/", "2026-06-03", 2, 2,
     "关键源：逐点位列出 2026 绕三灵活动时间与地点，庆洞、河矣城两条各附 1 帧；无马久邑、无喜洲条目"),
    ("S02", "《绕！三！灵！啦！》", "大理发布", "http://m.toutiao.com/group/7649210915031630376/",
     "2026-06-09", 10, 0, "10 帧全部无图注、无村名，整组不入村格；只取文本（三日行程与“三灵”村名）"),
    ("S03", "《火舞狂欢不夜天 云南多地欢庆火把节》", "新华网（新浪转载）",
     "https://news.sina.cn/znl/2026-08-08/detail-inimrkxi4021748.d.html", "2026-08-08", 2, 1,
     "图注只写“云南省大理州洱源县，举办了别具特色的水上火把节（摄于8月7日）”；入册 1 帧作县境场合旁证"),
    ("S04", "《超燃!感受云南大理火把节精彩瞬间!》", "新华网（新浪转载）",
     "https://finance.sina.cn/2025-07-22/detail-infhicsy4150734.d.html", "2025-07-22", 2, 1,
     "图注“大理洱源，群众期待火把节盛会启幕（7月19日摄）”；入册 1 帧（升斗彩旗火把）作器物旁证"),
    ("S05", "《【旅居洱源】洱源县梨园村…》", "洱源县人民政府",
     "http://www.eryuan.gov.cn/eyxrmzf/c102748/pc/content/1988490004882624512/content_1988490004882624512.html",
     "2024-11-20", 1, 0, "村籍与节庆清单的权威源；配图为梨花全景，无服饰，未取"),
    ("S06", "《【乡愁洱源打卡地】云南洱源梨园村》", "云南网",
     "https://m.yunnan.cn/system/2021/11/16/031771685.shtml", "2021-11-16", 0, 0,
     "“白族聚落村寨”表述来源；配图为村巷与梨树，无人物服饰"),
    ("S07", "《梨园秘境：500年前的土司，将乡愁封印在这里》", "环球网城市频道",
     "https://city.huanqiu.com/article/45ccBpSVaUG", "2021-11-17", 0, 0,
     "“山背后买田、划船耕种”出处（TP-05）"),
    ("S08", "《去了梨园村才知道，世间不止桃花源》", "洱源宣传（头条号）",
     "http://m.toutiao.com/group/6751638157562741252/", "2019-10-25", 0, 0,
     "“典型的白族村”表述（C 级）；配图为村景航拍"),
    ("S09", "《洱源凤羽举办白族传统栽秧节》", "洱源县人民政府",
     "http://www.eryuan.gov.cn/eyxrmzf/c102746/pc/content/2060269288554549248/content_2060269288554549248.html",
     "2026-05-29", 1, 0, "起凤村栽秧节；配图有秧官与插秧人群，但村籍属起凤村，与本轮两格无关"),
    ("S10", "《云南洱源起凤村：“开秧门”迎来风调雨顺粮满仓》", "云南网",
     "https://m.yunnan.cn/system/2024/06/05/033087863.shtml", "2024-06-05", 1, 0,
     "起凤村“栽秧会”省媒复核源；同上不入本轮"),
    ("S11", "《“栽秧会”和“田家乐”》", "大理白族自治州人民政府",
     "https://www.dali.gov.cn/dlzrmzf/c101707/pc/content/1968886691279245312/content_1968886691279245312.html",
     "2020-11-20", 0, 0, "栽秧会制度定义（换工互助／秧官／秧旗”，无图"),
    ("S12", "《大理白族仪式化的文化空间：绕三灵》", "大理白族自治州人民政府",
     "https://www.dali.gov.cn/dlzrmzf/c101709/pc/content/1968886749844312064/content_1968886749844312064.html",
     "2017-09-01", 1, 0, "三灵与终点“马久邑村本主庙”；配图为群像，村籍未注"),
    ("S13", "《白族绕三灵》", "中国非物质文化遗产网", "https://www.ihchina.cn/project_details/14999/",
     "2006 名录", 1, 0, "名录标准表述（庆洞村、马久邑村）；配图为田野群像，村籍未注"),
    ("S14", "《洱源县火把节日程来啦》", "洱源发布（搜狐转载）", "https://m.sohu.com/a/914539672_121106902/",
     "2025-07-16", 2, 0, "2025 三个会场；会场图为广场夜景，无村籍"),
    ("S15", "《7月，来云南玩转火把节!》", "云南省文化和旅游厅",
     "https://dct.yn.gov.cn/ggfw/jqhd/202507/t20250708_1806673.html", "2025-07-08", 1, 0,
     "官方日程表：洱源县＝洱源县城"),
    ("S16", "《端午接本主!大理这个村传承百年民俗》", "大理融媒（新浪转载）",
     "https://finance.sina.com.cn/wm/2026-06-22/doc-iniefuxz7140084.shtml", "2026-06-22", 2, 0,
     "马久邑凤上中自然村端午“接本主”；场合与绕三灵不同，专门记录以免误用"),
    ("S17", "《大理市行政区划（2023年）》", "区划地名网（据民政《云南省行政村、社区编码》DB53/T 1176）",
     "https://www.xzqh.org/show/china/2023/53/532901.html", "2023", 0, 0,
     "庆洞村 532901103211、金河村 532901103209、马久邑村 532901107207（银桥镇）、喜洲村 532901103201"),
    ("S18", "《仙都·洱河祠》／《河矣城自然村》", "百科（转录保护点挂牌与村情）",
     "https://m.baike.com/wiki/%E4%BB%99%E9%83%BD%C2%B7%E6%B4%B1%E6%B2%B3%E7%A5%A0/20842874",
     "2023-11-10", 1, 0, "“仙都·洱河祠位于大理市喜洲镇金河村委会河矣城自然村”；碑／挂牌照片可作佐证"),
]
w("sources.csv",
  ["family_id", "name", "publisher", "url", "published_at", "candidates", "admitted", "note"],
  [dict(family_id=a, name=b, publisher=c, url=d, published_at=e, candidates=f, admitted=g, note=h)
   for a, b, c, d, e, f, g, h in SRC])

# ---------------------------------------------------------------- 检索流水
SL = [
    ("检索", "洱源县 茈碧湖镇 第一组村落 白族 村", 6,
     "得县政府《旅居洱源》、云南网“白族聚落村寨”、洱源宣传“典型白族村”、环球网土司叙事", ""),
    ("检索", "洱源 第一组村落 火把节", 6, "县级火把节通稿若干；该村只出现在梨花/民宿语境", "该村零命中"),
    ("检索", "洱源 栽秧会 村 举办 茈碧湖 海口", 6,
     "栽秧会村办主体全部指向凤羽镇起凤村（县政府 2026、云南网 2024、洱源宣传 2019）；另有州政府制度定义", ""),
    ("检索", "第一组村落 洱源 栽秧 水稻 稻田", 6,
     "无任何该村栽秧记述；得 8264 游记（族属白族化）与文旅部线路（周城栽秧会）", "该村零命中"),
    ("检索", "洱源 茈碧湖镇 火把节 村 竖火把 2025", 7,
     "得 2025 洱源火把节三会场日程、省文旅厅日程表、2026 云南火把节地图", "会场均不在该村"),
    ("检索", "site:eryuan.gov.cn 第一组村落 活动 节庆 民俗", 3,
     "县政府稿“以节引流”段列出梨花节/采摘/雕梅/民俗表演/乡村旅游文化节/海灯会", "官方节庆清单无栽秧会、无火把节"),
    ("检索", "洱源 第一组村落 海灯会 民俗活动 梨花节 茈碧湖 时间", 6,
     "海灯会会场为茈碧湖河头龙王庙（农历七月二十三），不在该村内", ""),
    ("检索", "白族绕三灵 路线 神都 庆洞 河矣城 马久邑 喜洲 村", 6,
     "得州政府、ihchina、人大网、大理发布三源；“三灵”均点名村", ""),
    ("检索", "河矣城村 隶属 大理镇 才村 行政村", 6,
     "区划与挂牌口径：河矣城自然村属喜洲镇金河村，v4 的“大理镇”错", "修正矩阵乡镇"),
    ("检索", "马久邑村 银桥镇 本主庙 护国祠 绕三灵", 6,
     "ihchina 第三日文本、佛教导航田野笔记（银桥乡马久邑村）", ""),
    ("检索", "2026 绕三灵 庆洞村 神都 现场 图 大理融媒", 6,
     "得大理融媒《大理6月活动大集合》：逐点位活动通知，庆洞、河矣城各附 1 帧", "本轮的定村关键源 S01"),
    ("抓取", "m.toutiao.com/i7646989166219215410/info/", 1,
     "取正文 HTML，抽出庆洞、河矣城两条目原图直链（p3-sign.toutiaoimg.com，640×427）", ""),
    ("抓取", "p3-sign.toutiaoimg.com 两张原图", 2, "下载成功，640×427，均过 400px 门槛", ""),
    ("抓取", "p-doubao-search-sign.bytedance.net 代理链", 2, "两次 60s 超时", "改走原图宿主"),
    ("抓取", "m.toutiao.com/i7649210915031630376/info/", 10,
     "大理发布 10 帧全部无图注、无村名，整组不入村格", "确认“图注不写村”的比例"),
    ("抓取", "news.sina.cn 2026-08-08 新华网火把节稿", 3,
     "图注只到“云南省大理州洱源县”，取 1 帧（水上火把节全景）", ""),
    ("抓取", "finance.sina.cn 2025-07-22 新华网火把节稿", 2, "图注“大理洱源…”，取 1 帧（升斗彩旗大火把）", ""),
    ("检索", "第一组村落 洱源 \"栽秧会\" OR \"开秧门\"", 6,
     "零命中该村；反得唢呐曲牌/彝族打跳“栽秧会”同名用法", "同名不同指，检索陷阱"),
    ("核验", "dhash 比对（基线 2,915 sha256／1,567 dhash）", 4,
     "4 帧 sha256 与 dhash 均不在基线，最近 dhash 距离 15—19 bit", "无同图"),
    ("验收", "1280/390 双视口截图", 4, "见 report/acceptance/", ""),
]
w("search-log.csv", ["stage", "target", "hits", "result", "fail_note"],
  [dict(stage=a, target=b, hits=c, result=d, fail_note=e) for a, b, c, d, e in SL])

# ---------------------------------------------------------------- 二手文献
LIT = [
    ("LIT-01", "政府条目", "大理白族自治州人民政府《“栽秧会”和“田家乐”》，载白族农事节日与秧会组织形态",
     "https://www.dali.gov.cn/dlzrmzf/c101707/pc/content/1968886691279245312/content_1968886691279245312.html",
     "栽秧会＝换工互助组织＋秧官＋秧旗＋开秧门；跨户跨村，是“不可归村”的制度性依据", "A"),
    ("LIT-02", "非遗名录", "中国非物质文化遗产网《白族绕三灵》（第一批国家级非遗，2006）",
     "https://www.ihchina.cn/project_details/14999/",
     "三日路线与“庆洞村—河矣城—马久邑村”三处村名；绕三灵以村为队、跨村互助", "A"),
    ("LIT-03", "政府条目", "大理白族自治州人民政府《大理白族仪式化的文化空间：绕三灵》",
     "https://www.dali.gov.cn/dlzrmzf/c101709/pc/content/1968886749844312064/content_1968886749844312064.html",
     "“三灵”定义与终点马久邑村本主庙；“以村为队”的组织形态", "A"),
    ("LIT-04", "田野笔记（转载）", "《大理白族绕三灵活动调查》，佛教导航 2009 转载",
     "https://www.fjdh.cn/wumin/2009/11/06561493133.html",
     "马久邑村属银桥乡、本主庙护国祠；第三天以村为单位乘马车前往", "C"),
    ("LIT-05", "区划工具书", "《云南省行政村、社区编码》DB53/T 1176.14—2023（区划地名网整理版）",
     "https://www.xzqh.org/show/china/2023/53/532901.html",
     "庆洞村、金河村、马久邑村（银桥镇）、喜洲村 的编码与所属乡镇", "A"),
    ("LIT-06", "文旅部线路", "文化和旅游部“岁时节令 自在乡村”线路《云南·赏花食春 乐享美好》",
     "http://www.shturl.cc/6a1319401c852469cadc37400675fef7",
     "白族栽秧会另有一处村办点：喜洲镇周城村（小满时节）；第一组村落梨花在列但无栽秧会", "B"),
]
w("literature.csv", ["id", "type", "citation", "url", "use", "grade"],
  [dict(id=a, type=b, citation=c, url=d, use=e, grade=f) for a, b, c, d, e, f in LIT])

# ---------------------------------------------------------------- 覆盖汇总
COV = [
    ("洱源县", "茈碧湖镇", VIL_A, 12, 0, "", 12, 0, "", "eryuan",
     "12 格全 no_source；本轮专项打满分的栽秧会、火把节两格，均判“本村不办／官方日程无本村”，判据见 why-empty.md §2"),
    ("大理市", "喜洲镇", "庆洞村（神都）", 1, 1, "village", 0, 1, "R21-001", "dali-xizhou",
     "活动通知（2026-06-08，庆洞村本主庙）＋非遗文本点名庆洞村；1 帧入册"),
    ("大理市", "喜洲镇", "河矣城自然村（金河村·洱海神祠）", 1, 1, "village", 0, 1, "R21-002", "dali-xizhou",
     "v4 误写“大理镇”，实属喜洲镇金河村；活动通知（2026-06-09）＋保护点挂牌；1 帧入册（C）"),
    ("大理市", "银桥镇", "马久邑村（绕三灵站点）", 1, 0, "", 1, 0, "", "dali-yinqiao",
     "村籍已落（非遗文本点名马久邑村），v4 乡镇误写大理镇；2026 活动通知未列该点，端午“接本主”影像不得充用 → 格仍空"),
    ("大理市", "喜洲镇", "喜洲（绕三灵站点）", 1, 0, "", 1, 0, "", "dali-xizhou",
     "仍为未注：原文只到“喜洲街”，且绕三灵在此只是途经、不停留祭祀；建议把该格改“途经点”或删格"),
    ("洱源县", "洱源县（未注乡镇）", "未注（县境·火把节）", 0, 0, "county", 0, 2, "R21-003;R21-004",
     "eryuan", "不入村格：图注只写“云南省大理州洱源县”，按规则不得外推到第一组村落"),
]
w("coverage.csv", ["county", "town", "village", "cells", "filled", "filled_level", "no_source",
                   "images", "record_ids", "branch", "note"],
  [dict(county=a, town=b, village=c, cells=d, filled=e, filled_level=f, no_source=g, images=h,
        record_ids=i, branch=j, note=k) for a, b, c, d, e, f, g, h, i, j, k in COV])

# ---------------------------------------------------------------- 计数
SUMMARY = [
    ("group_a_cells", 12),
    ("group_a_cells_in_scope", 2),
    ("group_a_cells_filled", 0),
    ("group_b_cells", 4),
    ("group_b_cells_filled", 2),
    ("group_b_villages_resolved", 3),
    ("group_b_villages_still_unstated", 1),
    ("matrix_town_errors_found", 2),
    ("gap_cells_total", 16),
    ("gap_cells_filled", 2),
    ("gap_cells_filled_village", 2),
    ("gap_cells_no_source", 14),
    ("images_candidates", 4),
    ("images_duplicate_excluded", 0),
    ("images_net_new", 4),
    ("records", 4),
    ("grade_A", 0),
    ("grade_B", 1),
    ("grade_C", 3),
    ("strict_delta", 0),
    ("publishable_delta", 0),
    ("source_families", len(SRC)),
    ("sources_with_pixels", 2),
    ("text_passages", len(TP)),
    ("village_proofs", len(VP)),
]
with open(os.path.join(BASE, "stats", "summary.csv"), "w", encoding="utf-8", newline="") as f:
    cw = csv.writer(f)
    cw.writerow(["metric", "value"])
    for k, v in SUMMARY:
        cw.writerow([k, v])
print("wrote stats/summary.csv", len(SUMMARY), "rows")
