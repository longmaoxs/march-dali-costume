#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""周城新娘冠·可量参照（R20 补格轮）
产出：crown-dims.csv / sources-check.csv / photo-estimate.csv / pompom-counts.csv
      proofs/*.png / report/index.html
规则：只计净新；strict 与 publishable 一律 0；只用 evidence_grade；400px 门槛不放宽。
"""
import csv
import html
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
PROOF_DIR = os.path.join(HERE, "proofs")
REPORT_DIR = os.path.join(HERE, "report")
P07 = os.path.join(REPO, "01-evidence/photos/dali-zhoucheng/p07-bride-groom.jpg")
BH = os.path.abspath(os.path.join(REPO, "..", "jinhua-lane-overseas",
                                 "build/atlas-collection-r20-bridal-headdress/images/originals"))

# ────────────────────────────────── 1. 原文数字（逐条抄） ──────────────────────────────────
# 冠句上下文里凡出现数字的，一条一行；无数字的句子也留一条（number_raw 记「无」），
# 以证明「不是没抄，是原文没有」。
DIMS = [
    dict(rec="CD-01", src="S-OBJ-ZC-05", title="白族女装分类（丽人服装网转录馆藏著录）",
         url="http://m.ef43.com.cn/data/2016-04-12/220254.html", date="2016-04-12",
         quote="4、白族新娘服 帽高40厘米，径15厘米，衣长96厘米，通长124厘米。20世纪80年代大理市喜洲镇周城征集。帽以铁丝网成塔形帽胎，内衬布，帽面满饰五彩缤纷的花和料珠为饰。额前嵌钉一组亮珠串呈帘形饰，两侧垂白色珠串于耳部。",
         num="帽高40厘米", qty="冠高（帽高）", val="40", unit="cm",
         adopted="是", grade="C",
         note="全库唯一一处给新娘冠绝对高度的原文；来源自述为馆藏著录转录（周城 1980 年代征集件），非馆方原页"),
    dict(rec="CD-02", src="S-OBJ-ZC-05", title="白族女装分类（丽人服装网转录馆藏著录）",
         url="http://m.ef43.com.cn/data/2016-04-12/220254.html", date="2016-04-12",
         quote="帽高40厘米，径15厘米",
         num="径15厘米", qty="冠底径（帽胎径）", val="15", unit="cm",
         adopted="是", grade="C",
         note="「径」指帽胎横径还是冠口内径，原文未注；按 15 cm 与成人头宽相当，读作帽胎/冠口径"),
    dict(rec="CD-03", src="S-OBJ-ZC-05", title="白族女装分类（丽人服装网转录馆藏著录）",
         url="http://m.ef43.com.cn/data/2016-04-12/220254.html", date="2016-04-12",
         quote="衣长96厘米", num="衣长96厘米", qty="上衣衣长（非冠）", val="96", unit="cm",
         adopted="否", grade="C", note="同句但不属冠；列此仅为划界，防止与「帽高」混算"),
    dict(rec="CD-04", src="S-OBJ-ZC-05", title="白族女装分类（丽人服装网转录馆藏著录）",
         url="http://m.ef43.com.cn/data/2016-04-12/220254.html", date="2016-04-12",
         quote="通长124厘米", num="通长124厘米", qty="上衣通长（非冠）", val="124", unit="cm",
         adopted="否", grade="C", note="同上；冠与衣不可相加"),
    dict(rec="CD-05", src="S08", title="云南省博物馆「蝴蝶泉边好梳妆」展品说明（昆明信息港转载）",
         url="http://wl.km.gov.cn/c/2020-06-09/3572659.shtml", date="2020-06-09",
         quote="新娘头戴各色绒线球做成的高顶花帽，戴墨镜，身着两件长至膝盖外红内绿长衣……",
         num="无", qty="—", val="", unit="", adopted="是", grade="B",
         note="冠句内外均无尺寸；「两件」是长衣层数，不属冠，不得借为冠的量"),
    dict(rec="CD-06", src="S09", title="在周城，至今仍能看到白族婚礼中古老而典雅的新娘装束（云南网）",
         url="https://m.yunnan.cn/system/2020/06/09/030705352.shtml", date="2020-06-09",
         quote="新娘头上戴的花冠以红色为主，配以黄绿色的许多小绒球，像一座高高的小花山。",
         num="无", qty="—", val="", unit="", adopted="是", grade="B",
         note="「许多」是定性量词，非数；此句只能证明冠体高于头、红为主"),
    dict(rec="CD-07", src="S10", title="大理风物丨白族传统婚俗——正喜（大理融媒）",
         url="http://m.toutiao.com/group/7392156912337175080/", date="2024-07-15",
         quote="人们给新娘戴上高高的花冠，这是周城独有的新娘头饰。表示喜气洋洋、多子多孙，听说这样的花冠一人一生只能戴一次。",
         num="无", qty="—", val="", unit="", adopted="是", grade="B",
         note="「一人一生只能戴一次」是使用规则，不是尺寸"),
    dict(rec="CD-08", src="S11", title="孝感市博物馆展签转录：白族绣球帽（孝感市文旅局）",
         url="https://whhly.xiaogan.gov.cn/", date="2024-05-17",
         quote="白族新娘头戴高高的绣球帽，绣球帽是由众多的花绣球连在一起做成的。这些绣球是新娘出嫁前她的好朋友送给她的，一个好朋友只能送一朵，绣球越多，花帽越高，说明新娘的人缘越好。",
         num="一朵/友", qty="绒球计数规则", val="", unit="", adopted="是", grade="B",
         note="给出「友人各送一球」的计数规则，但未给球数；与本轮影像计数互为解释，不能替代计数"),
]

# ────────────────────────────────── 2. 第二独立源检索与判定 ──────────────────────────────────
SOURCES = [
    dict(cand="SC-01", src="S-OBJ-ZC-05", kind="馆藏著录转录（服装资讯站）",
         title="白族女装分类·第 4 条「白族新娘服」",
         url="http://m.ef43.com.cn/data/2016-04-12/220254.html", date="2016-04-12",
         h="是（40）", g="部分（径 15）", n="否",
         text="帽高40厘米，径15厘米……20世纪80年代大理市喜洲镇周城征集",
         verdict="单源（祖本在馆，公开侧仅此一处转录）",
         reason="检索「帽高40厘米 白族 周城」只回本页；文末体例与馆藏卡一致（征集地＋年代＋部件描述），但页面为资讯站转载，未注明馆名与藏品号",
         grade="C", admitted="是（作唯一定性数值，不作已验证尺寸）"),
    dict(cand="SC-02", src="S08", kind="博物馆展签（省博展览）",
         title="云南省博物馆「蝴蝶泉边好梳妆——白族服饰精品展」展品说明",
         url="http://wl.km.gov.cn/c/2020-06-09/3572659.shtml", date="2020-06-09",
         h="否", g="否", n="否", text="新娘头戴各色绒线球做成的高顶花帽",
         verdict="无数字（不可用于②）", reason="展签只写形制与穿戴，未刊尺寸；展览图文亦未逐件注年代与材质",
         grade="B", admitted="是（仅作形制定性）"),
    dict(cand="SC-03", src="S09", kind="媒体特写",
         title="在周城……新娘装束（云南网）",
         url="https://m.yunnan.cn/system/2020/06/09/030705352.shtml", date="2020-06-09",
         h="否", g="否", n="否", text="花冠以红色为主，配以黄绿色的许多小绒球，像一座高高的小花山",
         verdict="无数字（不可用于②）", reason="定性描写，量词为「许多」",
         grade="B", admitted="是（仅作形制定性：红为主＋黄绿点缀）"),
    dict(cand="SC-04", src="S10", kind="地方党媒视频稿",
         title="大理风物丨白族传统婚俗——正喜（大理融媒）",
         url="http://m.toutiao.com/group/7392156912337175080/", date="2024-07-15",
         h="否", g="否", n="否", text="人们给新娘戴上高高的花冠，这是周城独有的新娘头饰",
         verdict="无数字（不可用于②）", reason="只给归属（周城独有）与使用规则（一生一次）",
         grade="B", admitted="是（仅作形制定性）"),
    dict(cand="SC-05", src="S11", kind="博物馆展签转录（异地馆）",
         title="孝感市博物馆「绣球帽」展签",
         url="https://whhly.xiaogan.gov.cn/", date="2024-05-17",
         h="否", g="否", n="规则（一友一球）", text="绣球帽由众多花绣球连成……一个好朋友只能送一朵，绣球越多，帽越高",
         verdict="无尺寸；给出计数规则", reason="可解释「球数＝送球人数」，但不给球数，故不能替影像点数",
         grade="B", admitted="是（作计数规则引用）"),
    dict(cand="SC-06", src="S-OBJ-ZC-01", kind="省博藏品卡（在库）",
         title="白族女子套装·头饰 44×15 cm（既有 OZC 记录）",
         url="02-form/proportions/_sources/object-dimensions-2026-12-05.yaml", date="2026-12-05",
         h="否", g="否", n="否", text="头饰［44,15］cm",
         verdict="不可用（非冠）", reason="44×15 是头帕（方巾）两向尺寸，与本轮新娘冠不是同一部件，不得挪用",
         grade="C", admitted="否"),
    dict(cand="SC-07", src="—", kind="画册／专著",
         title="《滇之锦绣：云南特有少数民族服饰考析》一类著录",
         url="—", date="—", h="未获", g="未获", n="未获",
         text="—", verdict="未获（本轮未检出周城新娘冠条目）",
         reason="以书名＋「白族 新娘 帽 尺寸」组合检索，未见该书对周城新娘冠的单件著录；馆藏纸本不可在线核，按未获记",
         grade="—", admitted="否"),
    dict(cand="SC-08", src="—", kind="CTCCC 中国传统色彩／传统知识库记录",
         title="CTCCC 类记录",
         url="—", date="—", h="未获", g="未获", n="未获", text="—",
         verdict="未获", reason="检索未见该冠的 CTCCC 条目；库内 CTCCC 记录集中在围腰与腰带（94.6×15.5 等），不涉冠",
         grade="—", admitted="否"),
    dict(cand="SC-09", src="—", kind="民族博物馆／州博物馆藏品卡",
         title="云南民族博物馆／大理州博物馆 新娘冠藏品卡",
         url="—", date="—", h="未获", g="未获", n="未获", text="—",
         verdict="未获", reason="两馆公开检索页未见该冠单件卡（或页面无尺寸栏）；按「不登录、不联系机构」本轮不外求",
         grade="—", admitted="否"),
    dict(cand="SC-10", src="IMG-P07", kind="影像（省博展品实拍，公开报道）",
         title="周城白族新娘、新郎服（省博 2020 展，600×900 正面像）",
         url="头条号「白族服饰」图文（2020）", date="2020",
         h="是（估算区间）", g="否", n="是（见 pompom-counts）",
         text="冠体高 21.7 cm［18.0—25.5］；冠总高 31.4［26.0—36.9］；冠宽 24.2［20.0—28.5］",
         verdict="独立（影像，非文本）—可核，但只是估算",
         reason="与 SC-01 无文本谱系关系：一件是馆藏著录文字，一件是另一件实物的照片；故可作交叉核，不可作同源互证",
         grade="C（低档估算）", admitted="是（作影像可核估算）"),
]

# ────────────────────────────────── 3. 影像估算 ──────────────────────────────────
# 参照（R-A 面部解剖）：面宽（颧宽）13.2 cm（女性 12.4–14.0）；口宽 5.0 cm（4.6–5.4）
FACE_CM, FACE_U = 13.2, 0.06
MOUTH_CM, MOUTH_U = 5.0, 0.07

FACE_PX = 110      # x 103→213 @ y=418
MOUTH_PX = 55      # x 137→192 @ y=428


def scale_stats():
    s1 = FACE_CM / FACE_PX
    s2 = MOUTH_CM / MOUTH_PX
    s = math.sqrt(s1 * s2)
    u_ref = abs(s1 - s2) / (2 * s)          # 两个参照的离散度（log 半宽）
    u_prior = math.sqrt((FACE_U ** 2 + MOUTH_U ** 2) / 2)
    u_ep = 2.0 / FACE_PX                     # 端点 ±2 px
    u_proj = 0.08                            # 冠体前于面部平面＋俯仰
    u = math.sqrt(u_ref ** 2 + u_prior ** 2 + u_ep ** 2 + u_proj ** 2)
    return s1, s2, s, u


S1, S2, S, U_TOT = scale_stats()

TARGETS = [
    dict(pid="PE-01", frame="p07-bride-groom.jpg", part="新娘冠·冠体高",
         definition="冠底（额带下缘）→ 冠顶（最高绒球上缘）",
         a=(161, 338), b=(168, 130), note="读到的是「帽」本体高，不含两侧下垂绒球"),
    dict(pid="PE-02", frame="p07-bride-groom.jpg", part="新娘冠·冠总高",
         definition="冠体最低绒球下缘 → 冠顶",
         a=(86, 431), b=(168, 130), note="含左右两侧下垂绒球；与馆藏「帽高」口径最近"),
    dict(pid="PE-03", frame="p07-bride-groom.jpg", part="新娘冠·冠宽",
         definition="冠体最宽处（左右缘）水平距",
         a=(44, 352), b=(276, 352), note="冠围未测：冠为多球堆叠，正投影宽不等于周径"),
]

EXCLUDED = [
    dict(fid="S34-11", path="jinhua-lane-overseas/.../S34-11.jpg", size="960×540",
         px_ok="是", why="冠顶出框（顶缘被画幅裁断，y=0 处仍为绒球）→ 冠高不可测；面部被双手遮挡 → 参照不可靠。仅裁切最保守的冠宽亦与遮挡重叠，弃用"),
    dict(fid="S28-07", path="jinhua-lane-overseas/.../S28-07.jpg", size="560×315",
         px_ok="否（短边 315 < 400）", why="400px 门槛未过，直接排除"),
    dict(fid="S34-16", path="jinhua-lane-overseas/.../S34-16.jpg", size="960×540",
         px_ok="是", why="冠体仅约 132 px、面部高仅约 24 px，未达「目标与参照各 ≥150 px／≥40 px」的可测门槛；且脚未入画，身高参照不可用"),
    dict(fid="S28-13 / S34-13", path="jinhua-lane-overseas/.../S28-13.jpg", size="560×315 / 960×540",
         px_ok="否", why="门口全身远景，冠高仅约 60 px，参照与目标同时过小"),
]


def rng(v, u):
    return round(v * (1 - u), 1), round(v * (1 + u), 1)


def build_estimates():
    rows = []
    for t in TARGETS:
        px = abs(t["a"][1] - t["b"][1]) if t["part"] != "新娘冠·冠宽" else abs(t["b"][0] - t["a"][0])
        v = px * S
        lo, hi = rng(v, U_TOT)
        rows.append(dict(
            pid=t["pid"], frame=t["frame"], part=t["part"], definition=t["definition"],
            ref="R-A 面宽 13.2 cm × 口宽 5.0 cm（双参照几何平均）",
            ref_px="面宽 110 / 口宽 55", scale=f"{S:.5f}", scale_face=f"{S1:.5f}", scale_mouth=f"{S2:.5f}",
            scale_gap=f"{max(S1,S2)/min(S1,S2):.2f}×",
            target_px=str(px), est=f"{v:.1f}", lo=f"{lo}", hi=f"{hi}", u=f"{U_TOT*100:.1f}%",
            grade="C", basis="估算（非实量）", note=t["note"],
        ))
    return rows


# ────────────────────────────────── 4. 绒球计数 ──────────────────────────────────
POM = [
    dict(fid="p07", frame="p07-bride-groom.jpg", size="600×900", px_ok="是",
         status="unknown", full="≥10", part_="≈20", total="—",
         colors="红为主（HSV 面积占比 56%），深绿约 10%，黄绿约 8.5%，粉与米白合计约 15%，另有红黄白混线「花绣球」≥4 颗",
         method="逐颗点验（8 块 8 倍放大分块）＋HSV 面积法互校",
         note="单颗绒球直径约 25–35 px，前后堆叠互相遮挡，边缘球与背景同色区混叠，逐颗总数无法定案，按规则记 unknown；只给可见下界与颜色构成"),
    dict(fid="S34-11", frame="S34-11.jpg", size="960×540", px_ok="是",
         status="unknown", full="≥6", part_="≥8", total="—",
         colors="红为主，黄绿、粉点缀（分辨率下不可逐颗分色）",
         method="目视",
         note="冠顶出框、面部遮挡，绒球被手与人头压盖过半，不足以计数"),
    dict(fid="S34-16", frame="S34-16.jpg", size="960×540", px_ok="是",
         status="unknown", full="0", part_="≥12", total="—",
         colors="红为主，可辨绿与粉若干",
         method="目视",
         note="全身远景，绒球团成色块，不能逐颗；仅记「可见成团」"),
    dict(fid="S28-07", frame="S28-07.jpg", size="560×315", px_ok="否（短边 315<400）",
         status="unknown", full="0", part_="0", total="—", colors="—", method="—",
         note="400px 门槛未过，不进入计数"),
]


# ────────────────────────────────── 5. 画证据图 ──────────────────────────────────
def draw_proof():
    os.makedirs(PROOF_DIR, exist_ok=True)
    im = Image.open(P07).convert("RGB")
    d = ImageDraw.Draw(im)
    G = (0, 255, 200)
    Y = (255, 235, 0)
    M = (255, 0, 200)

    # 冠三条线
    d.line([(30, 130), (320, 130)], fill=G, width=2)          # 冠顶
    d.line([(30, 338), (320, 338)], fill=G, width=2)          # 冠底（额带下缘）
    d.line([(30, 431), (320, 431)], fill=Y, width=2)          # 最低绒球
    d.line([(44, 300), (44, 400)], fill=G, width=2)
    d.line([(276, 300), (276, 400)], fill=G, width=2)
    d.line([(44, 352), (276, 352)], fill=M, width=2)

    # 参照
    d.line([(103, 418), (213, 418)], fill=(0, 160, 255), width=3)
    d.line([(137, 428), (192, 428)], fill=(255, 140, 0), width=3)

    d.text((34, 112), "crown apex y=130", fill=G)
    d.text((34, 320), "crown base y=338 (band lower edge)", fill=G)
    d.text((34, 434), "lowest pompom y=431", fill=Y)
    d.text((40, 155), "width 232 px", fill=M)
    d.text((103, 402), "face 110 px", fill=(0, 160, 255))
    d.text((120, 436), "mouth 55 px", fill=(255, 140, 0))

    im.save(os.path.join(PROOF_DIR, "p07-crown-lines.png"))
    im.crop((0, 60, 340, 500)).resize((680, 880), Image.LANCZOS).save(
        os.path.join(PROOF_DIR, "p07-crown-lines-2x.png"))

    # 颜色占比示意（只画并框，不重绘）
    im2 = Image.open(P07).convert("RGB")
    d2 = ImageDraw.Draw(im2)
    d2.rectangle([38, 125, 302, 380], outline=(0, 255, 200), width=2)
    d2.rectangle([95, 340, 220, 390], outline=(255, 255, 255), width=1)
    d2.text((44, 128), "crown ROI (face mask excluded)", fill=(0, 255, 200))
    im2.crop((20, 100, 320, 400)).resize((900, 900), Image.LANCZOS).save(
        os.path.join(PROOF_DIR, "p07-crown-roi.png"))

    # 排除帧示意（不改图，只记尺寸）
    for fid in ("S28-07", "S34-11", "S34-16"):
        p = os.path.join(BH, fid + ".jpg")
        if os.path.exists(p):
            pass  # 已在 photo-estimate/排除表记明，不复制他仓原图


# ────────────────────────────────── 6. 写表 ──────────────────────────────────
def w_csv(name, rows, cols):
    path = os.path.join(HERE, name)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    return path


def main():
    os.makedirs(REPORT_DIR, exist_ok=True)
    dims = [dict(r, value_cm=float(r["val"]) if r["val"] else "") for r in DIMS]
    est = build_estimates()

    w_csv("crown-dims.csv", dims, ["rec", "src", "title", "url", "date", "quote", "num", "qty",
                                   "val", "value_cm", "unit", "adopted", "grade", "note"])
    w_csv("sources-check.csv", SOURCES, ["cand", "src", "kind", "title", "url", "date",
                                         "h", "g", "n", "text", "verdict", "reason", "grade", "admitted"])
    w_csv("photo-estimate.csv", est, ["pid", "frame", "part", "definition", "ref", "ref_px",
                                      "scale", "scale_face", "scale_mouth", "scale_gap",
                                      "target_px", "est", "lo", "hi", "u", "grade", "basis", "note"])
    w_csv("pompom-counts.csv", POM, ["fid", "frame", "size", "px_ok", "status", "full", "part_",
                                     "total", "colors", "method", "note"])

    # ── 断言：不许把一个来源当两个
    assert len([r for r in SOURCES if r["h"].startswith("是（40")]) == 1, "文本数值源必须唯一"
    assert not any(r["verdict"].startswith("独立") and r["kind"].startswith("馆藏著录") for r in SOURCES)
    assert len([r for r in dims if r["adopted"] == "是" and r["val"]]) == 2, "冠的原文数值应只有 40 与 15 两条"
    assert all(float(r["lo"]) < float(r["est"]) < float(r["hi"]) for r in est)
    assert min(S1, S2) <= S <= max(S1, S2), "几何平均必须落在两参照之间"
    for f in ("crown-dims.csv", "sources-check.csv", "photo-estimate.csv", "pompom-counts.csv"):
        assert os.path.getsize(os.path.join(HERE, f)) > 500, f

    draw_proof()
    n_est = len(est)
    print(f"scale={S:.5f} cm/px u={U_TOT*100:.1f}% face={S1:.5f} mouth={S2:.5f} gap={S1/S2:.2f}x")
    for r in est:
        print(f"  {r['pid']} {r['part']}: {r['est']} cm [{r['lo']}–{r['hi']}]  px={r['target_px']}")
    print("tables ok", n_est)


if __name__ == "__main__":
    main()
