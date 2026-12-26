#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build evidence.csv / image-delta.csv / dedup.csv / review.csv + image assets."""
import csv, os, json, hashlib
from PIL import Image

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW = os.path.join(BASE, "raw")
FULL = os.path.join(BASE, "report", "full")
THUMB = os.path.join(BASE, "report", "thumbs")
for d in (FULL, THUMB):
    os.makedirs(d, exist_ok=True)

BASELINE = os.path.abspath(os.path.join(BASE, "..", "atlas-collection-r20-eryuan-gaps",
                                       "stats", "atlas-index-v2b-baseline.json"))
base = json.load(open(BASELINE))
BASE_SH = set(base["sha256"])
BASE_DH = base["dhash"]


def dhash(p, size=8):
    im = Image.open(p).convert("L").resize((size + 1, size), Image.LANCZOS)
    px = list(im.getdata()); w = size + 1; bits = 0
    for r in range(size):
        for c in range(size):
            bits = (bits << 1) | (1 if px[r * w + c] > px[r * w + c + 1] else 0)
    return format(bits, "016x")


def ham(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count("1")


REC = [
    dict(record_id="R21-001", raw="c01_qingdong.jpg",
         source_url="http://m.toutiao.com/group/7646989166219215410/",
         source_family="S01",
         locator="“大理市”段首条：庆洞村“白族绕三灵”（2026年6月8日／庆洞村本主庙）条目下所附图片",
         quote="庆洞村“白族绕三灵”／活动时间：2026年6月8日／活动地点：庆洞村本主庙／活动内容：洞经古乐、白族调情歌对唱、白族歌舞表演等。",
         branch="dali-xizhou", locality="云南·大理·大理市·喜洲镇·庆洞村", town="喜洲镇",
         era="2026", kind="photo",
         person_or_object="花柳树老人（男，执柳枝）1 人＋盛装妇女 5 人；本主庙山门与院墙",
         gender="未注", age="未注", marital_status="未注",
         role="绕三灵队伍：花柳树老人（持柳枝引队）＋盛装妇女",
         occasion="绕三灵",
         parts="头帕（白布包头，缀银饰花冠／彩色绒球）、领褂（黑地彩绣、白线滚边）、上衣（红色斜襟）、围腰（彩绣垂穗）、白裤、柳枝（饰彩球彩带）、马尾拂尘",
         view="正面；半身为主", wear_state="worn", rights="media-copyright；internal-only",
         status="collected",
         limits="无图注：村籍依“活动通知条目（标题＋活动地点）与其下所附图片同条”推定，非图注；性别、年龄原文未给；男性是否为“花柳树老人”角色依柳枝与装束推定",
         published_at="2026-06-03", pixel_size="640x427",
         detail_review="左侧男性：黑帽饰羽、白对襟衫、黑地彩绣领褂、红腰带，右手执饰彩带柳枝；五名妇女：白布包头缀银饰花冠，红斜襟上衣配黑／白领褂，彩绣垂穗围腰，白裤；一人持白色马尾拂尘。装束与“花柳树老人＋盛装妇女”的绕三灵列队构成一致。",
         family_id="S01", item_no="1", item_title="大理6月活动大集合→",
         caption="（无图注）庆洞村“白族绕三灵”条目配图",
         attribution="大理融媒（来源：苍洱文旅）", identity_basis="activity_notice_block",
         source_credit="大理融媒 / 苍洱文旅",
         decision="admitted", evidence_grade="B",
         grade_basis="头帕、银饰花冠、领褂、围腰垂穗、白裤、柳枝均可辨；场合由活动通知条目锁定（非图注）",
         route="search", village="庆洞村", age_basis="unstated（原文未给年龄）", age_band="未注",
         heibupa_flag="0", text_ref="TP-16",
         review=dict(head="白布包头＋银饰花冠＋彩绒球可辨", upper="红斜襟上衣＋黑地彩绣领褂可辨",
                     detail="围腰垂穗、柳枝彩带、马尾拂尘可辨",
                     verdict="admit-B",
                     note="本帧是本轮唯一“场合硬＋部件可辨”的帧；男性角色的柳枝是全套形制的关键锚点")),
    dict(record_id="R21-002", raw="c02_heyi.jpg",
         source_url="http://m.toutiao.com/group/7646989166219215410/",
         source_family="S01",
         locator="“大理市”段次条：河矣城“白族绕三灵”（2026年6月9日／河矣城村洱河祠古戏台旁）条目下所附图片",
         quote="河矣城“白族绕三灵”／活动时间：2026年6月9日／活动地点：河矣城村洱河祠古戏台旁／活动内容：白族霸王鞭、白族调对唱、大本曲、白族歌舞表演等。",
         branch="dali-xizhou", locality="云南·大理·大理市·喜洲镇·金河村·河矣城自然村", town="喜洲镇",
         era="2026", kind="photo",
         person_or_object="戏台前人群（多为背影）；横幅“民俗活动白族‘绕三灵’盛会——仙都河矣城”",
         gender="未注", age="未注", marital_status="未注",
         role="绕三灵参与者（观众与队伍混在）", occasion="绕三灵",
         parts="横幅文字（场合锚）；前景左下可见蓝白包头布、红头绳、深色领褂边角",
         view="背面为主；全身", wear_state="worn", rights="media-copyright；internal-only",
         status="collected",
         limits="无图注：场合与村名由画面横幅“仙都河矣城”＋活动通知条目共同锁定；人物多为背影，服饰仅局部可辨，不足以判形制",
         published_at="2026-06-03", pixel_size="640x427",
         detail_review="画面主体是戏台与人群背影，横幅明确写“民俗活动白族‘绕三灵’盛会——仙都河矣城”，是全套材料里唯一“地名直接出现在画面内”的一帧；但服饰信息量低，只可作场合与配色旁证。",
         family_id="S01", item_no="2", item_title="大理6月活动大集合→",
         caption="（无图注）河矣城“白族绕三灵”条目配图，画面含横幅“仙都河矣城”",
         attribution="大理融媒（来源：苍洱文旅）", identity_basis="in_image_banner",
         source_credit="大理融媒 / 苍洱文旅",
         decision="admitted", evidence_grade="C",
         grade_basis="横幅文字直接锁定场合与村名（少见的“画面内证据”）；但人群多为背影，服饰部件仅局部可辨，全身形制不可判",
         route="search", village="河矣城自然村", age_basis="unstated（原文未给年龄）", age_band="未注",
         heibupa_flag="0", text_ref="TP-16",
         review=dict(head="仅左下两三人可见蓝白包头布与红头绳", upper="深色领褂边角可辨",
                     detail="不可辨", verdict="admit-C",
                     note="价值在“画面内自带村名”，不在服饰；编目时须标注“服饰不可判”，禁止用它推形制")),
    dict(record_id="R21-003", raw="c03_torch2026.jpg",
         source_url="https://news.sina.cn/znl/2026-08-08/detail-inimrkxi4021748.d.html",
         source_family="S03",
         locator="组图首帧（无人机照片）",
         quote="8月7日，云南省大理州洱源县，举办了别具特色的水上火把节（无人机照片）。",
         branch="eryuan", locality="云南·大理·洱源县（县境，图注未注乡镇村）", town="未注",
         era="2026", kind="photo",
         person_or_object="湖面火把船队与岸线人群（远景）",
         gender="未注", age="未注", marital_status="未注", role="火把节参与者（远景）",
         occasion="火把节",
         parts="火把、火盆、船、岸线灯带；服饰不可辨",
         view="航拍大远景", wear_state="worn", rights="media-copyright；internal-only",
         status="collected",
         limits="图注只到“洱源县”；据县 2025／2026 日程，水上火把节会场在西湖景区，但图注未写，不得回填乡镇村；服饰不可辨",
         published_at="2026-08-08", pixel_size="700x467",
         detail_review="夜间湖面，数条船载火把排成一线，岸边有观众与灯带。场面可作“洱源火把节确有水上形制”的旁证，但零服饰信息，也不能定村。",
         family_id="S03", item_no="1", item_title="火舞狂欢不夜天 云南多地欢庆火把节",
         caption="8月7日，云南省大理州洱源县，举办了别具特色的水上火把节（无人机照片）",
         attribution="新华网（新浪转载）", identity_basis="caption_county_only",
         source_credit="新华网 / 新浪转载",
         decision="admitted", evidence_grade="C",
         grade_basis="场合与配色旁证（火把、船队、夜景暖色）；无任何服饰可辨，只作“图源存在但到县为止”的证据",
         route="search", village="未注", age_basis="unstated（原文未给年龄）", age_band="未注",
         heibupa_flag="0", text_ref="TP-22",
         review=dict(head="不可辨", upper="不可辨", detail="不可辨", verdict="admit-C",
                     note="编目用途仅限“县境火把节场合”；严禁作服饰形制依据")),
    dict(record_id="R21-004", raw="c04_torch2025.jpg",
         source_url="https://finance.sina.cn/2025-07-22/detail-infhicsy4150734.d.html",
         source_family="S04",
         locator="组图首帧（无人机照片，马雯 摄）",
         quote="7月19日，云南省大理州洱源县，群众期待火把节盛会启幕（无人机照片，马雯 摄）。",
         branch="eryuan", locality="云南·大理·洱源县（县境，图注未注乡镇村）", town="未注",
         era="2025", kind="photo",
         person_or_object="广场竖立的大火把（升斗、彩旗、梨果串）与围观人群、舞龙队",
         gender="未注", age="未注", marital_status="未注",
         role="点火长者／舞龙队／围观群众（远景，角色依场面推定）", occasion="火把节",
         parts="大火把＋升斗＋三角彩旗＋梨果串＋红毯；舞龙队彩衣（色块可辨，纹样不可辨）",
         view="航拍俯视", wear_state="worn", rights="media-copyright；internal-only",
         status="collected",
         limits="图注只到“洱源县”；实际会场据县日程为县城海之源广场，但图注未写，不得回填；人物过小，服饰部件不可辨",
         published_at="2025-07-22", pixel_size="700x467",
         detail_review="大火把立于广场中央，缠三角彩旗、悬挂梨果串，顶端升斗；四周人群围圈，红毯通道，右侧舞龙队彩衣色块可见。器物（火把—升斗—彩旗—梨果串）齐全，是本轮唯一能看清“火把节器物组合”的帧。",
         family_id="S04", item_no="1", item_title="超燃!感受云南大理火把节精彩瞬间!",
         caption="7月19日，云南省大理州洱源县，群众期待火把节盛会启幕（无人机照片，马雯 摄）",
         attribution="新华网 / 马雯 摄（新浪转载）", identity_basis="caption_county_only",
         source_credit="新华网 / 马雯 摄",
         decision="admitted", evidence_grade="C",
         grade_basis="器物（升斗＋彩旗＋梨果串）与角色（点火、舞龙）可辨；人物过小，服饰部件不可辨",
         route="search", village="未注", age_basis="unstated（原文未给年龄）", age_band="未注",
         heibupa_flag="0", text_ref="TP-11",
         review=dict(head="不可辨", upper="舞龙队彩衣仅色块", detail="火把器物可辨，服饰不可辨",
                     verdict="admit-C",
                     note="器物帧：能用来说明“火把节器物组合”，不能用来定村或判服饰形制")),
]

EVID_HDR = ["record_id", "source_url", "source_family", "locator", "quote", "branch", "locality",
            "town", "era", "kind", "sha256", "local_path", "person_or_object", "gender", "age",
            "marital_status", "role", "occasion", "parts", "view", "wear_state", "rights",
            "status", "limits", "published_at", "pixel_size", "prior_url", "prior_hash",
            "prior_visual", "detail_review", "family_id", "item_no", "item_title", "caption",
            "source_media_url", "attribution", "identity_basis", "sha_dhash", "bytes",
            "source_credit", "decision", "strict_delta", "publishable_delta", "evidence_grade",
            "grade_basis", "route", "village", "age_basis", "age_band", "heibupa_flag", "text_ref"]

ev, delta, ded, rev = [], [], [], []
for r in REC:
    src = os.path.join(RAW, r["raw"])
    sh = hashlib.sha256(open(src, "rb").read()).hexdigest()
    dh = dhash(src)
    b = os.path.getsize(src)
    im = Image.open(src)
    w, h = im.size
    near = min(ham(dh, x) for x in BASE_DH)
    dup = (sh in BASE_SH) or near <= 6
    local = "report/full/%s.jpg" % r["record_id"]
    Image.open(src).convert("RGB").save(os.path.join(BASE, local), quality=92)
    t = Image.open(src).convert("RGB")
    t.thumbnail((420, 420), Image.LANCZOS)
    t.save(os.path.join(THUMB, "%s.jpg" % r["record_id"]), quality=88)

    row = dict(r)
    row.update(sha256=sh, sha_dhash=dh, bytes=b, local_path=local,
               source_media_url=("https://p3-sign.toutiaoimg.com/tos-cn-i-6w9my0ksvp/%s~tplv-tt-large.jpeg"
                                 % os.path.basename(r["raw"]) if r["source_family"] == "S01" else
                                 r["source_url"]),
               prior_url="", prior_hash="", prior_visual="",
               strict_delta=0, publishable_delta=0,
               pixel_size="%dx%d" % (w, h))
    ev.append(row)

    delta.append(dict(record_id=r["record_id"], locality=r["locality"], occasion=r["occasion"],
                      pixel_size="%dx%d" % (w, h), bytes=b, kb=round(b / 1024.0, 1),
                      sha256=sh, sha_dhash=dh, local_path=local,
                      thumb="report/thumbs/%s.jpg" % r["record_id"],
                      source_media_url=row["source_media_url"], decision=r["decision"],
                      evidence_grade=r["evidence_grade"]))
    ded.append(dict(cand_id=r["record_id"], family_id=r["family_id"], locality=r["locality"],
                    occasion=r["occasion"], pixel_size="%dx%d" % (w, h), near_distance=near,
                    admitted="yes" if not dup else "no", exclude_reason="" if not dup else "duplicate",
                    record_id=r["record_id"], sha_dhash=dh))
    rv = dict(record_id=r["record_id"], village=r["village"], occasion=r["occasion"],
              evidence_grade=r["evidence_grade"])
    rv.update(r["review"])
    rv.setdefault("view", r["view"])
    rv.setdefault("wear_state", r["wear_state"])
    rv["limits"] = r["limits"]
    rev.append(rv)


def w(name, hdr, rows):
    with open(os.path.join(BASE, name), "w", encoding="utf-8", newline="") as f:
        cw = csv.DictWriter(f, fieldnames=hdr, extrasaction="ignore")
        cw.writeheader()
        for x in rows:
            cw.writerow(x)
    print("wrote", name, len(rows), "rows")


w("evidence.csv", EVID_HDR, ev)
w("image-delta.csv", ["record_id", "locality", "occasion", "pixel_size", "bytes", "kb", "sha256",
                      "sha_dhash", "local_path", "thumb", "source_media_url", "decision",
                      "evidence_grade"], delta)
w("dedup.csv", ["cand_id", "family_id", "locality", "occasion", "pixel_size", "near_distance",
                "admitted", "exclude_reason", "record_id", "sha_dhash"], ded)
w("review.csv", ["record_id", "village", "occasion", "evidence_grade", "head", "upper", "view",
                 "wear_state", "detail", "limits", "verdict", "note"], rev)
