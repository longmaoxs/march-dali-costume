# -*- coding: utf-8 -*-
"""R21-W2 · 形制五册合并为总表（form-master-v1）

只读上游五册＋形制底册，产出四张总表。不采集、不绘图、不改上游任何文件。
    python3 build_master.py all      # 四张表 + 断言
    python3 build_master.py --check  # 只跑断言
"""
import csv
import os
import sys
from collections import Counter, defaultdict

D = os.path.dirname(os.path.abspath(__file__))
ROOT = "/Users/louis/orca/workspaces/march-dali-costume"
UP = {
    "apron": ROOT + "/jinhua-lane-academic/docs/atlas-part-apron-v1",
    "jacket": ROOT + "/jinhua-lane-overseas/docs/atlas-part-jacket-v1",
    "headwrap": ROOT + "/jinhua-lane-academic/docs/atlas-part-headwrap-v1",
    "trousers": ROOT + "/jinhua-lane-academic/docs/atlas-part-trousers-v1",
    "shoes": ROOT + "/jinhua-lane-academic/docs/atlas-part-footwear-v1",
}
REG = ROOT + "/atlas-form-pilot/docs/atlas-form-register-v1"

PARTS = [("apron", "围腰"), ("jacket", "上衣"), ("headwrap", "头帕"),
         ("trousers", "下装"), ("shoes", "鞋履")]
PART_ZH = dict(PARTS)
UPSTREAM_LABEL = {
    "apron": "围腰册 atlas-part-apron-v1",
    "jacket": "上衣册 atlas-part-jacket-v1",
    "headwrap": "头帕册 atlas-part-headwrap-v1",
    "trousers": "下装册 atlas-part-trousers-v1",
    "shoes": "鞋履册 atlas-part-footwear-v1",
}
# 每册的文件名不同：matrix 的 key -> 该册 evidence / by-branch 文件名
EV_FILE = {"apron": "apron-evidence.csv", "jacket": "jacket-evidence.csv",
           "headwrap": "headwrap-evidence.csv", "trousers": "trousers-evidence.csv",
           "shoes": "footwear-evidence.csv"}
UP_ALIAS = {}
BB_FILE = "by-branch.csv"
VAR_FILE = "variants.csv"


def rd(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- 支系归并
# matrix 的 24 行是「合册支」，五册明细表的 branch 是「分点支」。
# 归并只做一次、逐册不同（上衣册没有云龙山地通层）；口径写进 merge-rule.md §三。
SUB = {
    "yunlong": ["yunlong-shandi", "yunlong-guanping", "yunlong-heibupa", "yunlong-baishi"],
    "diannan": ["heqing-diannan"],
    "zhoucheng": ["dali-zhoucheng"],
    "xizhou": ["dali-xizhou"],
    "fengyu": ["eryuan-fengyu"],
    "dengchuan": ["eryuan-dengchuan"],
    "heqing": ["heqing-dianbei", "heqing-liuhe", "heqing-songgui-beiya"],
    "lanping": ["lanping"],
    "jinhua": ["jianchuan-jinhua"],
    "jianchuan-sanhe": ["jianchuan-sanhe"],
    "jianchuan-shaxi": ["jianchuan-shaxi"],
    "eryuan-laping": ["eryuan-laping"],
    "eryuan-xishan-qiaohou": ["eryuan-xishan-qiaohou"],
    "dali-haidong": ["dali-haidong"],
    "dali-wase": ["dali-wase"],
    "dali-yinqiao": ["dali-yinqiao"],
    "dali-shangguan": ["dali-shangguan"],
    "binchuan": ["binchuan"],
    "xiangyun": ["xiangyun"],
    "midu": ["midu"],
    "weishan": ["weishan"],
    "yangbi": ["yangbi"],
    "lijiang-jiuhe": ["lijiang-jiuhe"],
    "baoshan-ashizhai": ["baoshan-ashizhai"],
}
# 分册差异：上衣册无 yunlong-shandi 行（山地通层不涉上衣）；其余册按 SUB 全取
SUB_OVERRIDE = {("jacket", "yunlong"): ["yunlong-guanping", "yunlong-heibupa", "yunlong-baishi"]}
# 多支同行的行（"a; b"）按行内各支分别计一次（同一条证据在两支都算 1 条）
# 不入矩阵的行（通层／县级／地点行／州外参照／地点切片）——只记数、不落格
NOT_BRANCH = {"dali-yunnan", "heqing-county", "jianchuan-county", "jianchuan",
              "dali-jiangwei-shaping", "dali-taiyi", "taiyi-zheme", "guizhou-ref",
              "appendix-guizhou"}

# 上衣册／鞋履册的变体表用「鹤庆·甸南」这种写法，逐条归一
LABEL2ID = {
    "鹤庆·甸南": "heqing-diannan", "鹤庆甸南": "heqing-diannan",
    "鹤庆·甸北": "heqing-dianbei", "鹤庆甸北": "heqing-dianbei",
    "鹤庆县": "heqing", "鹤庆县金墩乡": "heqing-diannan",
    "鹤庆中老年": "heqing-dianbei",
    "剑川·金华": "jianchuan-jinhua", "剑川县金华镇": "jianchuan-jinhua",
    "剑川金华": "jianchuan-jinhua", "剑川·金华／聚艺轩": "jianchuan-jinhua",
    "剑川·沙溪（待考）": "jianchuan-shaxi", "剑川·沙溪": "jianchuan-shaxi",
    "剑川沙溪": "jianchuan-shaxi", "剑川县沙溪镇": "jianchuan-shaxi",
    "剑川·三河": "jianchuan-sanhe", "剑川三河": "jianchuan-sanhe",
    "剑川·沙溪／三河": "jianchuan-shaxi",
    "洱源·腊坪": "eryuan-laping", "洱源·凤羽": "eryuan-fengyu",
    "洱源·甲坪": "eryuan-laping",
    "洱源·邓川/右所": "eryuan-dengchuan", "洱源·邓川／右所": "eryuan-dengchuan",
    "洱源县右所镇团结村": "eryuan-dengchuan",
    "洱源·西山/乔后": "eryuan-xishan-qiaohou", "洱源·西山／乔后": "eryuan-xishan-qiaohou",
    "洱源县乔后镇": "eryuan-xishan-qiaohou",
    "云龙·关坪": "yunlong-guanping", "云龙·山地": "yunlong-shandi",
    "云龙·黑布帕": "yunlong-heibupa", "云龙山地（通层）": "yunlong-shandi",
    "云龙山地": "yunlong-shandi",
    "宾川": "binchuan", "宾川县萂村": "binchuan", "萂村": "binchuan",
    "大理·上关/双廊": "dali-shangguan", "大理·上关／双廊": "dali-shangguan",
    "大理·周城": "dali-zhoucheng", "大理周城": "dali-zhoucheng",
    "大理市喜洲镇周城（老年档）": "dali-zhoucheng",
    "大理·挖色": "dali-wase", "大理·海东": "dali-haidong", "大理海东": "dali-haidong",
    "大理州（通用层）": "dali-yunnan", "大理州域（L1）": "dali-yunnan",
    "大理州": "dali-yunnan", "大理（陈列）": "dali-yunnan", "大理坝区": "dali-yunnan",
    "保山·阿石寨": "baoshan-ashizhai",
    "丽江·九河": "lijiang-jiuhe", "祥云（禾甸／米甸）": "xiangyun",
    "兰坪（含州外拉玛人对照）": "lanping",
    "贵州大方／水城（省外参照）": "guizhou-ref", "贵州大方": "guizhou-ref",
    "水城": "guizhou-ref",
    "大理上关": "dali-shangguan", "双廊": "dali-shangguan",
    "乔后": "eryuan-xishan-qiaohou", "洱源西山": "eryuan-xishan-qiaohou",
    "洱源凤羽": "eryuan-fengyu", "洱源邓川": "eryuan-dengchuan",
    "右所": "eryuan-dengchuan", "云龙黑布帕": "yunlong-heibupa",
    "保山阿石寨": "baoshan-ashizhai", "大理挖色": "dali-wase",
    "大理江尾沙坪": "dali-jiangwei-shaping", "大理海东": "dali-haidong",
    "水城（省外参照）": "guizhou-ref", "水城": "guizhou-ref",
    "贵州大方": "guizhou-ref", "贵州大方/水城（省外参照）": "guizhou-ref",
    "兰坪": "lanping", "大理州域": "dali-yunnan", "大理州域（L1）": "dali-yunnan",
    "见 photo 记录": None, "馆藏未注": None, "馆藏未注（重庆三峡博物馆）": None,
    "馆藏未注（辅仁大学织品服装学院 CTCCC）": None, "—": None, "（无）": None,
}

SPLIT = ["；", ";", "／", "/", "、", "，"]


ALL_SUB = set()
for _v in SUB.values():
    ALL_SUB |= set(_v)


def norm_branches(s):
    """把变体表里的支系串拆成 branch_id 列表；拆不开的标签原样保留为 '?'+标签。"""
    if not s or s in ("—", "（无）"):
        return []
    s = s.strip()
    # 括号里的注（如「鹤庆县（甸南／甸北未分）」）先摘出来，避免括号内的「／」被当分隔
    out_paren = []
    while "（" in s:
        i = s.index("（")
        j = s.index("）", i) if "）" in s[i:] else len(s)
        out_paren.append(s[i + 1:j])
        s = s[:i] + s[j + 1:] if "）" in s[i:] else s[:i]
    res = []
    for pz in out_paren:
        for part in pz.split("／"):
            part = part.strip()
            if part in ("甸南",):
                res.append("heqing-diannan")
            elif part in ("甸北未分",):
                res.append("heqing-dianbei")
    if res:
        return res
    out = []
    for chunk in _split_multi(s):
        c = chunk.strip()
        if not c:
            continue
        if c in SUB or c in ALL_SUB or c in NOT_BRANCH:          # 已是 id
            out.append(c)
            continue
        if c in LABEL2ID:
            v = LABEL2ID[c]
            if v:
                out.append(v)
            continue
        out.append("?" + c)
    return out


def _split_multi(s):
    """先按「；」「;」切；再对含「／」的整段尝试整体匹配，失败才切「／」。"""
    seg = []
    for a in s.replace("；", ";").split(";"):
        a = a.strip()
        if not a:
            continue
        if a in LABEL2ID or a in SUB or a in ALL_SUB or a in NOT_BRANCH:
            seg.append(a)
            continue
        seg.append(a)
    res = []
    for a in seg:
        if a in LABEL2ID or a in SUB or a in ALL_SUB or a in NOT_BRANCH:
            res.append(a)
            continue
        # 「剑川·金华／剑川·沙溪」这种：按 ／ 切后每段再配上「地域前缀」重试
        parts = [p.strip() for p in a.split("／") if p.strip()]
        base_prefix = None
        if parts and "·" in parts[0]:
            base_prefix = parts[0].split("·")[0] + "·"
        for p in parts:
            if p in LABEL2ID or p in SUB:
                res.append(p)
            elif base_prefix and (base_prefix + p) in LABEL2ID:
                res.append(base_prefix + p)
            elif p in ("大理", "鹤庆", "剑川", "洱源", "云龙"):
                res.append(p)   # 单写地名，不落支系，交给下面丢弃
            else:
                res.append(p)
    return res


# ---------------------------------------------------------------- 读入
def load_matrix():
    rows = rd(REG + "/branch-part-matrix.csv")
    assert len(rows) == 24, len(rows)
    return rows


def load_evidence():
    ev = {}
    for k, fn in EV_FILE.items():
        ev[k] = rd(os.path.join(UP[UP_ALIAS.get(k, k)], fn))
    return ev


def load_variants():
    v = {}
    for k in UP:
        p = os.path.join(UP[UP_ALIAS.get(k, k)], VAR_FILE)
        if os.path.exists(p):
            v[k] = rd(p)
    return v


def ev_id_key(k):
    return {"apron": "ae_id", "jacket": "ev_id", "headwrap": "ew_id",
            "trousers": "te_id", "shoes": "fe_id"}[k]


def ev_source_group(k, row):
    """上衣册没有 source_group 列，用 src（记录号）当来源组代理；
    其余四册用 source_group。这是本表唯一的「代表量」，写进 merge-rule.md。"""
    if k == "jacket":
        return row.get("src", "")
    return row.get("source_group", "")


def part_rows_for(ev, k, branch_id):
    subs = SUB_OVERRIDE.get((k, branch_id), SUB[branch_id])
    out = []
    for r in ev[k]:
        b = r.get("branch", "")
        bs = [x.strip() for x in b.replace("；", ";").replace(";", ";").split(";") if x.strip()]
        if any(x in subs for x in bs):
            out.append(r)
    return out


def row_branch_ids(row):
    b = row.get("branch", "")
    return [x.strip() for x in b.replace("；", ";").split(";") if x.strip()]


def norm_all(ev):
    """把多支行（'a; b'）拆成单支，供计数（同一条证据在两支各记 1 条）。"""
    flat = {}
    for k in ev:
        out = []
        for r in ev[k]:
            ids = row_branch_ids(r)
            if len(ids) <= 1:
                out.append(r)
            else:
                for i in ids:
                    r2 = dict(r)
                    r2["branch"] = i
                    out.append(r2)
        flat[k] = out
    return flat


# ---------------------------------------------------------------- 具名形制
EXCLUDE_VARIANT_PAIR = {      # (册, 支系, 变体)：册内 note 已判「该条在这支指的不是本体」
    ("jacket", "yunlong", "V-03"): "云龙·关坪的「斜襟」是领褂（无袖外层件），不是上衣",
    ("trousers", "yunlong", "V08"): "裙类单列，不并入裤（关坪「黑裙」只有要点摘记）",
    ("trousers", "zhoucheng", "V08"): "周城「大红长袍」是袍不是裙，也不并入裤",
    ("trousers", "dali-yunnan", "V08"): "通层黑百褶裙支系未著录",
}
EXCLUDE_VARIANT = {          # 该册自己已判「不是本部件」的变体，不列进具名形制
    ("jacket", "V-05"): "立领＝坎肩站领（C-02：不入上衣领式轴）",
    ("jacket", "V-09"): "无领指「褂」（外层无袖件），不是上衣",
    ("jacket", "V-10"): "低领只见于邓川领褂，不是上衣",
    ("jacket", "V-23"): "齐腰只见于领褂，不是上衣长度",
    ("jacket", "V-18"): "挽袖是穿法状态，不是袖型",
    ("shoes", "V14"): "裹腿×鞋是成套关系，不是鞋型",
    ("shoes", "V18"): "绣花鞋垫是附件，不是鞋",
}


def variant_names_for(v, k, branch_id):
    """该支系出现在哪些变体里 → 变体名（不合并，原样并列）。"""
    rows = v.get(k, [])
    name_key = {"apron": "variant_name", "headwrap": "variant_name",
                "trousers": "variant_name", "jacket": "variant",
                "shoes": "variant_name"}[k]
    br_key = {"apron": "branches_present", "headwrap": "branches_present",
              "trousers": "branches_present", "jacket": "branches", "shoes": "branches"}[k]
    id_key = {"apron": "variant_id", "headwrap": "variant_id",
              "trousers": "variant_id", "jacket": "var_id", "shoes": "variant_id"}[k]
    hits = []
    subs = SUB[branch_id]
    for r in rows:
        ids = norm_branches(r.get(br_key, ""))
        if any(i in subs for i in ids):
            if (k, r[id_key]) in EXCLUDE_VARIANT:
                continue
            if (k, branch_id, r[id_key]) in EXCLUDE_VARIANT_PAIR:
                continue
            hits.append((r[id_key], r[name_key]))
    return hits


# ---------------------------------------------------------------- 轴型解析
def axis_types_of(axis_text):
    t = []
    if "量目型" in axis_text:
        t.append("量目型")
    if "枚举型" in axis_text:
        t.append("枚举型")
    return t


def measures_of(axis_text, k=None, bid=None):
    """(有无量目, 量法是否写明)"""
    if not axis_text.strip():
        return "无", "不适用"
    has = "有" if "量目：" in axis_text or "量目" in axis_text else "无"
    meth = "写明" if "量法：" in axis_text else ("未注" if has == "有" else "不适用")
    if has == "无":
        meth = "不适用（枚举型轴不问量目）"
    if "SR21" in axis_text:          # 甸南鞋：底厚单位锁在「层」，量法＝层数
        meth = "写明（层数，不折厘米）"
    return has, meth


STATE_ZH = {"可定": "可定", "半可定": "半可定", "只有名无可核形": "只有名", "零证据": "零"}

DN_PART = {  # dn-suit-register 的 10 件 -> 总表归属
    "DN-01": ("headwrap", "头帕", "邻接件·帽（不入帕形）"),
    "DN-02": ("jacket", "上衣", "件·衬衣"),
    "DN-03": ("jacket", "上衣", "件·长衣"),
    "DN-04": ("jacket", "上衣", "件·坎肩"),
    "DN-05": ("trousers", "下装", "件·裤"),
    "DN-06": ("apron", "围腰", "本体"),
    "DN-07": ("apron", "围腰", "附件·把手与腰带"),
    "DN-08": ("apron", "围腰", "邻接件·方巾（装饰）"),
    "DN-09": ("shoes", "鞋履", "本体"),
    "DN-10": ("jacket", "上衣", "不在五部件·首饰"),
}


def dn_cells():
    rows = rd(REG + "/dn-suit-register.csv")
    assert len(rows) == 10, len(rows)
    return rows


# ---------------------------------------------------------------- 表一：部件×支系
def build_parts(matrix, ev, variants):
    out = []
    for r in matrix:
        bid = r["branch_id"]
        for k, zh in PARTS:
            rows = part_rows_for(ev, k, bid)
            groups = [g for g in {ev_source_group(k, x) for x in rows}]
            # 口径 R24-01：无来源行（N/A／—／空）不计来源组，既不充当一个源，也不参与「真双源」。
            groups = sorted({g for g in groups if g not in ("N/A", "—", "")})
            ids = [x.get(ev_id_key(k), "") for x in rows]
            st = r[k + "_state"]
            ax = r[k + "_keep_axis"].strip()
            types = axis_types_of(ax)
            has, meth = measures_of(ax, k, bid)
            if st in ("零证据",):
                forms = "无（0 条）"
            else:
                hits = variants_named(k, variants, bid)
                forms = "；".join(hits) if hits else "（册内未立变体；见 basis 原句）"
            if st == "零证据":
                note0 = f'格内 0 条可用行；同支另有 {len(rows)} 条属通层／邻接件／帽类，不入本格' if rows else '格内 0 条'
                out_groups, out_dual = 0, "否（0 源）"
            else:
                note0 = ""
                out_groups, out_dual = len(groups), None
            # 真双源
            if out_dual:
                dual = out_dual
            elif len(groups) == 0:
                dual = "否（0 源）"
            elif len(groups) == 1:
                dual = "否（单源）"
            else:
                dual = "是（≥2 组独立源）" if not (bid == "diannan" and k in DIAN_NAN_SUIT_PARTS) \
                       else "否（多源但含同源成套）"
            note = note0
            if bid == "diannan" and k in DIAN_NAN_SUIT_PARTS:
                note = "＋同源成套 DN 组 1 组（C-08：十件算 1 组，不作双源）"
            if (bid, k) in CELL_NOTE:
                note = (note + "；" if note else "") + CELL_NOTE[(bid, k)]
            out.append({
                "cell_no": f'{bid}-{k}',
                "branch_id": bid,
                "支系": r["branch_zh"],
                "册别": r["register"],
                "部件": zh,
                "具名形制_不合并": forms,
                "可定级别": STATE_ZH[st],
                "轴型": "＋".join(types) if types else "—",
                "撑轴": re_axis_ids(ax),
                "有无量目": has,
                "量法是否写明": meth,
                "证据条数": len(rows) if st != "零证据" else 0,
                "来源组数": out_groups,
                "同源成套": "1 组（DN）" if (bid == "diannan" and k in DIAN_NAN_SUIT_PARTS) else "—",
                "真双源是否成立": dual,
                "主要来源组": ("、".join(groups[:5]) + ("…" if len(groups) > 5 else "")) if (st != "零证据" and groups)
                              else ("（无来源记录）" if st != "零证据" else "（无可用行）"),
                "主要证据行": "、".join([i for i in ids if i][:4]) + ("…" if len([i for i in ids if i]) > 4 else ""),
                "上溯文件": f'{UPSTREAM_LABEL[k]}（{EV_FILE[k]}／{BB_FILE}／{VAR_FILE}）；底册 branch-part-matrix.csv',
                "备注": note,
            })
    # 甸南成套 10 件单列
    for d in dn_cells():
        k, zh, role = DN_PART[d["dn_id"]]
        out.append({
            "cell_no": "diannan-suit-" + d["dn_id"],
            "branch_id": "diannan(suit)",
            "支系": "甸南（鹤庆·金墩）·成套单列",
            "册别": "同源成套（第七源）",
            "部件": zh,
            "具名形制_不合并": f'{d["component"]}｜{d["form_zh"]}',
            "可定级别": "件级（" + ("够格" if d["qualifies_for_axis"] == "yes" else
                                "部分" if d["qualifies_for_axis"] == "partial" else "不够格") + "）",
            "轴型": re_axis_ids(d["axis_ids"]) or "—",
            "撑轴": re_axis_ids(d["axis_ids"]),
            "有无量目": "有" if d["measures_zh"] and not d["measures_zh"].startswith("无") else "无",
            "量法是否写明": "未注" if "未注" in d["measure_method_declared"] else
                          ("写明" if "平铺直线量" in d["measure_method_declared"] else "部分"),
            "证据条数": 1,
            "来源组数": 1,
            "同源成套": "1 组（DN·10 件同源）",
            "真双源是否成立": "否（同源成套 1 组）",
            "主要来源组": "WS20-DN（鹤庆文史资料第3辑·谢嘉槐·1940s 回忆）",
            "主要证据行": d["quote_row"],
            "上溯文件": "底册 dn-suit-register.csv（→ wenshi-ziliao/dn-suit.csv）",
            "备注": f'{role}；{d["note"][:120]}',
        })
    return out


def variants_named(k, variants, bid):
    """该支系在该部件的变体名（去掉括号内细描，保留名，不合并）。"""
    hits = variant_names_for(variants, k, bid)
    out = []
    for vid, name in hits:
        nm = name.split("（")[0].strip()
        out.append(f"{vid} {nm}")
    return out


def re_axis_ids(t):
    import re as _re
    return "、".join(sorted(set(_re.findall(r"(?:AP|JA|HW|TR|SH)-\d", t))))


DIAN_NAN_SUIT_PARTS = {"apron", "jacket", "trousers", "shoes"}

# 逐格备注（只写册内已判、必须随身携带的口径；不新判）
CELL_NOTE = {
    ("diannan", "apron"): "镶边 14（E-L013）vs 16（DN-06）并列不裁（C-09／C-11）；长与上口宽同为 72 系原文并列给值，不作笔误",
    ("diannan", "jacket"): "坎肩 2cm 站领归坎肩件（C-02），不入上衣领式轴；肩窝 33cm 三解只记 band（C-10）",
    ("diannan", "headwrap"): "零证据＝确认无帕：DN-01 是帽、WS20-06 记『把包头帕改为帽子』；帽不抬帕（C-01 同一逻辑）",
    ("diannan", "trousers"): "10cm／8—10cm 是束口位置量，不是裤脚围；裤长仍 0（gaps 缺口 1）",
    ("diannan", "shoes"): "『三层』是层数不是厚度；鞋长／帮高仍 0",
    ("zhoucheng", "apron"): "全表唯一靠量目型轴单独站住的格：量目＝相对膝位／小腿位，无 cm；若加严到『须有数值』本格首当其冲",
    ("heqing", "headwrap"): "甸北『蓝头巾＋狗牙边＋24 纵子＋365 圈』vs 实拍『立式折扇冠』两说并列；365 圈／24 纵子是象征数，不进量目",
    ("heqing", "apron"): "12 张实拍判整幅矩形；文献『扇形』出自甸南节，不得当甸北结论（C-03）",
    ("binchuan", "headwrap"): "只到型名（勒子／凤凰帽／八角包头），无一句绕／缠／裹／层数；v4.1 由可定降为只有名",
    ("xizhou", "apron"): "『未查』型零证据（库里没搜到），与甸南头帕『确认无』型相反，必须补",
    ("lanping", "headwrap"): "半可定依据＝R22-S01／EW86：男装『头顶包长条黑布帕子』（C 级、缺层数／结位）；EW67 是无原句的台账行，不计来源组；女装仍 0 句",
    ("yunlong", "apron"): "山地『等腰梯形』是通层句，不得下沉到关坪／黑布帕／白石",
    ("yunlong", "shoes"): "三行全空；通层『胶底绣花鞋』属山地，不得下沉",
    ("lijiang-jiuhe", "headwrap"): "12 条彩布叠成头包；条数是计数不是长度",
    ("baoshan-ashizhai", "apron"): "『长可及地』是孤证二手转述，不得推任何大理支系长度（V09）",
    ("jianchuan-shaxi", "headwrap"): "两块鱼形布缝合；『等尖等／鱼尾帽／凤凰帽』三名同物不合并",
    ("xizhou", "jacket"): "上衣册 evidence 内 0 条喜洲行；依据 R20OS-032（另一工作树，前襟50/后襟92/单袖31，单源、零图、零结构句）",
    ("dali-wase", "headwrap"): "EW35 一条、无来源记录（原挂源为空）：「凤点头」发式＋丝网罩＋绣花巾或黑布包头；单条无名无结构句；按口径 R24-01 来源组＝0",
    ("lanping", "shoes"): "FE78 是州外拉玛人对照，只到「白布鞋」；不作兰坪白族鞋本体",
    ("dali-haidong", "headwrap"): "EW31／EW32 两行原挂 S012／S004 经核均不含该句（EW32 属串源），已改记「无来源记录」；来源组＝0，仍只有名（口径 R24-01）",
}


# ---------------------------------------------------------------- 表二：冲突
DEDUP_NOTE = {
    "C-01": "与 C-04 同一对象（周城冠），不重复计：C-04 只处理『12—15』这个无出处口径",
    "C-02": "与 C-10 同一件（甸南坎肩），不重复计：C-02 管归属，C-10 管肩窝 2cm 漂移",
    "C-03": "与 C-09／C-11 同一格（甸南／甸北围腰），不重复计：C-03 管两支系是否同一形制",
    "C-04": "见 C-01 去重说明（已闭合，保留备查）",
    "C-05": "与 C-06 不重复：C-05 是名与结构层不通用，C-06 是摘要词与证据行不一致",
    "C-06": "与 C-07 不重复：C-06 是七处摘要差异，C-07 是口径沿革",
    "C-07": "已结案；留档备查，不再计入待裁条目",
    "C-08": "新增（v5 规则）；与 C-09 不重复：C-08 管来源组计数，C-09 管同一项的数值两说",
    "C-09": "与 C-11 互为参照：C-09 是两说本身，C-11 是同一对数值的 2cm 漂移量登记",
}


def build_conflicts():
    src = rd(REG + "/conflicts.csv")
    out = []
    for r in src:
        out.append({
            "冲突号": r["conflict_id"],
            "主题": r["topic"],
            "涉及部件": r["parts_involved"],
            "跨册": "是" if r["cross_volume"] == "yes" else "否",
            "合并去重关系": DEDUP_NOTE.get(r["conflict_id"], ""),
            "A说": r["side_a_claim"],
            "A值": r["side_a_value"],
            "A出处": r["side_a_source"],
            "B说": r["side_b_claim"],
            "B值": r["side_b_value"],
            "B出处": r["side_b_source"],
            "是否同一物": r["same_object"],
            "当前处置": r["matrix_handling"],
            "待补什么": r["settle_by"],
            "上游状态": r["upstream_status"],
            "可复现路径": r["reproducible"],
        })
    # 新增两条：2cm 转抄漂移（肩窝／围腰镶边）
    out.append({
        "冲突号": "C-10",
        "主题": "甸南坎肩肩窝 33cm 对 35cm——2cm 转抄漂移（上衣·坎肩 JA-4 侧）",
        "涉及部件": "上衣（坎肩件级）",
        "跨册": "是（文史资料一手句 ↔ 州网页转录）",
        "合并去重关系": "与 C-02 同一件不重复计；与 C-09／C-11 同属「2cm 转抄漂移」族，但对象不同（肩窝 vs 镶边），各成一行",
        "A说": "「肩窝特别大，足有 33cm」（1994 文史资料原句，回忆 1940s）",
        "A值": "33 cm",
        "A出处": "atlas-r20-torch/01-evidence/literature/excerpts/E-L013.md 第 15 行；WS20-DN-04（dn-suit-register.csv）；A 级",
        "B说": "州网页转录写作「足有 35 厘米」",
        "B值": "35 cm",
        "B出处": "atlas-form-pilot/docs/atlas-texts-r20-contemporary-parts/README.md §『两处数值冲突』（S07）；C 级转录",
        "是否同一物": "同一句的两次转录（一手 33 对二手 35），量目本身未注（肩宽／肩窝围／两肩点距三解）",
        "当前处置": "登记并裁到一手值（与索引层 `atlas-index-v7-merge/errata-v7.md` E2 同向）：一手 33cm 进 band（只记档位，不当肩宽、不当围度），35cm 只作转录记录；**不据此抬 JA-4**（JA-4 是量目型轴，口径不明即不抬）",
        "待补什么": "一件带尺平铺坎肩＋一句量法说明（量的是肩宽、肩窝围还是两肩点距）；或 S07 转录所据原页",
        "上游状态": "上游两说并列已久；索引层 E2 已裁 33，本册不改上游文件、不取中值 34",
        "可复现路径": "grep '足有 33' → E-L013 第 15 行；grep '35 厘米' → texts-r20-contemporary-parts/README §两处数值冲突；dn-suit-register.csv DN-04 行",
    })
    out.append({
        "冲突号": "C-11",
        "主题": "甸南围腰单侧镶边 14cm 对 16cm 的 2cm 漂移量登记（C-09 量差行，不另裁）",
        "涉及部件": "围腰（AP-2 宽长关系）",
        "跨册": "是（县政府稿 ↔ 文史资料一手句）",
        "合并去重关系": "**不重复计冲突**：与 C-09 是同一对数值（14／16），本行只登记漂移量与几何闭合核对，处置完全沿用 C-09（登记不裁、以一手为准）",
        "A说": "「左右两侧各镶宽 14cm 直条绿色丝绸边」",
        "A值": "单侧 14 cm（两稿互差 2cm）",
        "A出处": "E-L013 鹤庆县政府页（围腰册 AE02/AE03）；S02 州政府页同值；A 级",
        "B说": "「左右两侧直镶各宽 16cm 绿色缎料边」",
        "B值": "单侧 16 cm",
        "B出处": "WS20-DN-06（政协《鹤庆文史资料》第3辑·谢嘉槐，书页 175／PDF 180）；A 级一手",
        "是否同一物": "同支系（甸南）围腰的同一项（单侧直镶边宽）；是否同件原文未注",
        "当前处置": "裁到一手值：以一手 16cm 为引用主值，14cm 只留转抄记录（索引层 `errata-v7.md` E2 已 superseded）；**漂移量 2cm 恰是『含不含缝份／折边』的常见差量，但两稿都没写量法，故不据此解释、不折中**；分口比只用长 72／上口 72／下口 96 三项，与镶边无关，故镶边两说不动可定级别",
        "待补什么": "一件带尺平铺围腰，或两稿作者的测量说明（量的是净镶边宽还是含缝份）",
        "上游状态": "两稿并存已由索引层 E2 裁到一手值，本册照一手引用、不改上游文件",
        "可复现路径": "grep '镶' apron-v1/heqing-conflict.md；dn-suit-register.csv DN-06 行；两稿原文见 same-name-diff-thing.md 第 15／19 行",
    })
    return out


# ---------------------------------------------------------------- 表三：计数
TARGET = {
    "全表": (25, 30, 17, 48),          # v4.3：上关／双廊头帕 只有名 → 半可定（R23-SG-01）
    "九支合册": (16, 11, 8, 10),
    "扩支（单行支系）": (9, 19, 9, 38),
}
TARGET_QUOTED_BY_TASK = {          # 任务书给的切面数（与表上实算不同，见 differences）
    "九支合册": (15, 10, 10, 10),
    "扩支（单行支系）": (10, 18, 9, 38),
}
PART_TARGET_可定 = {"围腰": 3, "上衣": 5, "头帕": 7, "下装": 6, "鞋履": 4}
HEADWRAP_TARGET = (7, 5, 5, 7)


def build_metrics(matrix):
    out = []
    parts = build_parts(matrix, EV, VAR)
    cells = [c for c in parts if c["册别"] != "同源成套（第七源）"]
    assert len(cells) == 120, len(cells)

    def cnt(rows):
        return [sum(1 for c in rows if c["可定级别"] == k) for k in ("可定", "半可定", "只有名", "零")]

    def row(seg, obj, part, vals, target=None, note=""):
        a, b, c_, d = vals
        tg = "／".join(map(str, target)) if target else "—"
        ok = "—"
        if target:
            ok = "对上" if tuple(vals) == tuple(target) else "差异"
        total = sum(v for v in vals if isinstance(v, int))
        out.append({"统计段": seg, "对象": obj, "部件": part,
                    "可定": a, "半可定": b, "只有名": c_, "零证据": d, "合计": total,
                    "底册数": tg, "是否对上": ok, "差异与原因": note})

    # 1 全表／册别
    for reg in ("九支合册", "扩支（单行支系）"):
        rows = [c for c in cells if c["册别"] == reg]
        exp = TARGET[reg]
        q = TARGET_QUOTED_BY_TASK.get(reg)
        note = ""
        if reg == "九支合册":
            note = ("实算 16／11／8／10：周城围腰 v3 靠 SP20-06 升可定（+1）；"
                    "兰坪头帕 v4.2 靠 R22-S01（男装『头顶包长条黑布帕子』，C 级转载）升半可定（−1 只有名／+1 半可定）；"
                    "上关／双廊头帕 v4.3 在扩支，九支不变；"
                    "任务书与底册 README §七D 行文写作 15／10／10／10，是 v3 前旧数，本表不改数凑平")
        else:
            note = ("实算 9／19／9／38：宾川头帕 v4.1 由可定降『只有名』（−1 可定、+1 只有名）；"
                    "上关／双廊头帕 v4.3 由只有名升半可定（−1 只有名、+1 半可定；R23-SG-01，C 级单源，V02『一块…包』，仅 HW-1 单轴）；"
                    "任务书与底册 README §一 表写作 10／18／9／38，是降格前旧数")
        row("册别", reg, "全部五部件", cnt(rows), exp, note)
    row("册别", "全表（24 支 × 5 部件）", "全部五部件", cnt(cells), TARGET["全表"],
        "与底册 v4.3 四档 25／30／17／48 逐项对上（v4.3 仅上关／双廊头帕一格升级；v4.2 兰坪头帕已含）")
    # 2 按部件
    for k, zh in PARTS:
        rows = [c for c in cells if c["部件"] == zh]
        tg = PART_TARGET_可定[zh]
        vals = cnt(rows)
        row("部件", "全 24 支", zh, vals, None,
            f"可定 {vals[0]} 与底册『按部件看可定数（头帕7／下装6／上衣5／围腰3／鞋履4）』{'对上' if vals[0] == tg else '不一致'}")
    # 3 支系 × 部件（逐支行）
    for r in matrix:
        rows = [c for c in cells if c["branch_id"] == r["branch_id"]]
        row("支系", f'{r["branch_zh"]}（{r["branch_id"]}）', "五部件合计", cnt(rows), None,
            "｜".join(f'{c["部件"]}={c["可定级别"]}' for c in rows))
    # 4 轴 × 落值支数
    axes = rd(REG + "/part-axis-register.csv")
    assert len(axes) == 14
    for a in axes:
        outst = sum(1 for c in cells if a["axis_id"] in c["撑轴"] and c["可定级别"] == "可定")
        row("轴", f'{a["axis_id"]} {a["axis_zh"]}（{a["axis_type"]}）', a["part_zh"],
            [outst, int(a["n_branch_with_value"]), "—", "—"],
            None, "可定＝『可定格里由该轴撑住的行数』；半可定列位放『底册九支有值支数』（只搬不复算）；两列不可相加读")
    # 5 头帕专项
    rows = [c for c in cells if c["部件"] == "头帕"]
    row("专项", "头帕列（24 行）", "头帕", cnt(rows), HEADWRAP_TARGET, "")
    # 6 与任务书字面对账
    row("对账", "任务书字面：九支 15／10／10／10", "全部五部件", (15, 10, 10, 10), TARGET["九支合册"],
        "字面数与表上实算不符：15 是 v3 前旧数，表上 16（周城围腰 +1）；只有名 10 与表上 9 同理。**不改数凑平**")
    row("对账", "历史任务书字面：扩支 10／18／9／38", "全部五部件", (10, 18, 9, 38), TARGET["扩支（单行支系）"],
        "字面数与表上实算不符：10 是宾川头帕降格前旧数，且 v4.3 上关／双廊头帕升半可定后扩支为 9／19／9／38。**不改数凑平**")
    row("对账", "底册 v4.3：25／30／17／48", "全部五部件", TARGET["全表"], TARGET["全表"],
        "四档总数对上（v4.3：上关／双廊头帕 只有名→半可定，半可定 29→30、只有名 18→17）")
    return out


# ---------------------------------------------------------------- 表四：缺口
GAP_HINT = {
    ("zhoucheng", "apron"): ("AP-2 只有一个相对档（膝上／过膝／过小腿），分口比与宽长关系全空", "补一句带 cm 的长／宽并写明量法", "量目型轴加严则本格首当其冲"),
    ("binchuan", "headwrap"): ("只有勒子／凤凰帽／八角包头三个型名，无一句绕／缠／裹／层数", "补一句缠法（绕几圈／折几层）", "v4.1 已降格，补一句即可回半可定"),
    ("xizhou", "apron"): ("整支 0 条（未查型零证据）", "补任意一条村级围腰原句", "『未查』不是『确认无』，必须补"),
    ("diannan", "headwrap"): ("确认无帕：帽有整顶结构与量目，但不是帕", "先确认『新娘是否另备帕』一句", "零证据中唯一『不用补』型，除非确认有帕"),
    ("lanping", "headwrap"): ("男装缠法句已有（EW86：头顶包长条黑布帕子），缺层数／圈数／结位，且女装 0 句", "补一句女装缠法（层数或结位）", "男装句只抵 HW-1 单轴，且 C 级转载、原刊未核"),
    ("yunlong", "apron"): ("关坪只有朵数／题材规矩，无外廓句；通层『等腰梯形』不得下沉", "补关坪一条外廓句", "补后关坪格可动，石资格仍零"),
    ("heqing", "shoes"): ("只有童鞋／鞋垫／腿绑等邻接词，鞋本体 0 句", "补一句鹤庆鞋本体结构（头形或底结构）", "枚举型轴，成本最低"),
    ("dengchuan", "trousers"): ("0 条；E-L010 邓川只到领褂", "补一句裤型", ""),
    ("fengyu", "apron"): ("只有『素面围腰』型名，无外廓／宽长", "补一句外廓或长宽", ""),
    ("jinhua", "apron"): ("只有『大围腰／浅蓝边／格纹围裙（转述）』，无分项尺寸", "补一句分项尺寸或外廓", ""),
    ("jianchuan-shaxi", "shoes"): ("只到『鞋裤／饰物全身』线索", "补鞋本体一句", ""),
}


def build_gaps(matrix):
    parts = build_parts(matrix, EV, VAR)
    cells = {(c["branch_id"], c["部件"]): c for c in parts if c["册别"] != "同源成套（第七源）"}
    RANK = {"只有名": 1, "半可定": 2, "零": 3}
    out = []
    for r in matrix:
        cands = [cells[(r["branch_id"], zh)] for _, zh in PARTS]
        def score(c):
            lvl = c["可定级别"]
            nev = c["证据条数"] if isinstance(c["证据条数"], int) else 0
            return (RANK.get(lvl, 9), -nev, -c["来源组数"])
        best = sorted(cands, key=score)[0]
        lvl = best["可定级别"]
        n = best["来源组数"]
        hint = GAP_HINT.get((r["branch_id"], best["部件"]))
        PART_WHAT = {
            "围腰": "补一句外廓或分口尺寸（上窄下宽／整幅矩形／长宽任一项）",
            "上衣": "补一句襟／领／袖／长任一项的结构档位词（右衽／方领／袖套／前短后长）",
            "头帕": "补一句缠法（绕／缠／裹／折／层数）",
            "下装": "补一句裤型（宽腰大裆／直筒／阔腿／束口）",
            "鞋履": "补一句鞋头形或鞋底结构（尖／圆口／船形；布底／千层底／平底）",
        }
        PART_MEAS = {
            "围腰": "补长／上口／下口／单侧镶边任一 cm，并写明是平铺直线量还是含褶量",
            "上衣": "补衣长／通袖／摆宽任一 cm，并写明量法",
            "头帕": "补缠后高或缠后径 cm，并写明量法（布幅长度不算缠后尺寸）",
            "下装": "补裤长或腰围 cm，并写明量法（束口位置不是围度）",
            "鞋履": "补鞋长或帮高 cm，并写明量法（层数不折厘米、鞋高不是帮高）",
        }
        if lvl == "只有名":
            what = PART_WHAT[best["部件"]]
            to = "半可定→可定（若该轴是枚举型）"
            cost = "低：一句话"
        elif lvl == "半可定":
            what = PART_MEAS[best["部件"]]
            to = "可定"
            cost = "中：一句尺寸＋一句量法"
        elif lvl == "零":
            what = "补任一可引原句（整格空白）"
            to = "半可定→可定（视句子层级）"
            cost = "高：需整条证据"
        else:
            what = "已可定，缺的是量目型轴的 cm 与量法"
            to = "仍是可定（不加级，只加量目）"
            cost = "中"
        out.append({
            "支系": r["branch_zh"],
            "册别": r["register"],
            "最缺哪件": f'{best["部件"]}（现判 {lvl}，来源组 {n}）',
            "补一件能到": to,
            "缺什么（具体）": (hint[0] if hint else what),
            "补什么最快": (hint[1] if hint else what),
            "成本": cost,
            "备注": (hint[2] if hint else ""),
            "_rank": (RANK.get(lvl, 9), -(best["证据条数"] if isinstance(best["证据条数"], int) else 0), -n),
        })
    out.sort(key=lambda x: x["_rank"])
    for i, o in enumerate(out, 1):
        o["排名"] = i
        del o["_rank"]
    cols = ["排名", "支系", "册别", "最缺哪件", "补一件能到", "缺什么（具体）", "补什么最快", "成本", "备注"]
    return [{c: o[c] for c in cols} for o in out]


# ---------------------------------------------------------------- 写盘
def write_csv(name, rows, cols=None):
    if not rows:
        raise SystemExit("no rows: " + name)
    cols = cols or list(rows[0].keys())
    p = os.path.join(D, name)
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        # 与鞋履册 v1 一致：输出 LF 行尾，免后续 diff churn
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"  wrote {name}  {len(rows)} 行 × {len(cols)} 列")


EV = VAR = None


def main(mode="all"):
    global EV, VAR
    matrix = load_matrix()
    EV = norm_all(load_evidence())
    VAR = load_variants()

    parts = build_parts(matrix, EV, VAR)
    conflicts = build_conflicts()
    metrics = build_metrics(matrix)
    gaps = build_gaps(matrix)

    # ---- 断言
    cells = [c for c in parts if c["册别"] != "同源成套（第七源）"]
    assert len(parts) == 130, len(parts)
    assert len(cells) == 120, len(cells)
    from collections import Counter
    c4 = Counter(c["可定级别"] for c in cells)
    assert (c4["可定"], c4["半可定"], c4["只有名"], c4["零"]) == (25, 30, 17, 48), dict(c4)
    nine = Counter(c["可定级别"] for c in cells if c["册别"] == "九支合册")
    assert (nine["可定"], nine["半可定"], nine["只有名"], nine["零"]) == (16, 11, 8, 10), dict(nine)
    ext = Counter(c["可定级别"] for c in cells if c["册别"] != "九支合册")
    assert (ext["可定"], ext["半可定"], ext["只有名"], ext["零"]) == (9, 19, 9, 38), dict(ext)
    hw = Counter(c["可定级别"] for c in cells if c["部件"] == "头帕")
    assert (hw["可定"], hw["半可定"], hw["只有名"], hw["零"]) == (7, 5, 5, 7), dict(hw)
    row_ss = [c for c in cells if c["cell_no"] == "dali-shangguan-headwrap"][0]
    assert row_ss["可定级别"] == "半可定", row_ss
    assert row_ss["证据条数"] == 3 and row_ss["来源组数"] == 3, row_ss
    assert row_ss["主要证据行"] == "EW33、EW34、EW85", row_ss["主要证据行"]
    assert row_ss["主要来源组"] == "S022、S035、S037", row_ss["主要来源组"]
    assert row_ss["撑轴"] == "" and row_ss["轴型"] == "—", (row_ss["撑轴"], row_ss["轴型"])
    for pz, n in PART_TARGET_可定.items():
        got = sum(1 for c in cells if c["部件"] == pz and c["可定级别"] == "可定")
        assert got == n, (pz, got, n)
    assert len(conflicts) == 11, len(conflicts)
    assert len({c["冲突号"] for c in conflicts}) == 11
    assert len(gaps) == 24
    # 同名不合并：具名形制里不得出现单字色／泛称「布」当形制
    for c in cells:
        for bad in ("；布", "布；", "；黑；", "；青；"):
            assert bad not in c["具名形制_不合并"], (c["cell_no"], bad)
    # 甸南成套：四格标同源成套、不对双源
    for c in cells:
        if c["branch_id"] == "diannan" and c["部件"] in ("围腰", "上衣", "下装", "鞋履"):
            assert c["同源成套"] == "1 组（DN）", c["cell_no"]
            assert c["真双源是否成立"].startswith("否"), c["cell_no"]
    _lp = [c for c in parts if c["cell_no"] == "lanping-headwrap"][0]
    assert _lp["可定级别"] == "半可定" and _lp["主要来源组"] == "R22-S01", _lp
    assert set(_lp["主要证据行"].split("、")) == {"EW67", "EW86"}, _lp["主要证据行"]
    assert _lp["来源组数"] == 1 and _lp["真双源是否成立"] == "否（单源）", _lp
    _hd = [c for c in parts if c["cell_no"] == "dali-haidong-headwrap"][0]
    assert _hd["可定级别"] == "只有名" and _hd["来源组数"] == 0, _hd
    assert _hd["真双源是否成立"] == "否（0 源）", _hd
    _ws = [c for c in parts if c["cell_no"] == "dali-wase-headwrap"][0]
    assert _ws["来源组数"] == 0 and _ws["真双源是否成立"] == "否（0 源）", _ws
    print("  assertions: 24 条通过（120 格／25·30·17·48／九支 16·11·8·10／扩支 9·19·9·38／头帕 7·5·5·7／dali-shangguan-headwrap=半可定 EW33/34/85 S022/S035/S037／冲突 11／缺口 24）")

    if mode == "--check":
        return
    write_csv("master-parts.csv", parts)
    write_csv("master-conflicts.csv", conflicts)
    write_csv("master-metrics.csv", metrics)
    write_csv("master-gaps.csv", gaps)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
