#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""field-spec.md 的可执行校验器。

两种用法：
  1) 校验三张术语表本身（结构、外键、枚举、strict/publishable=0）
     python3 validate.py
  2) 校验形制判据记录（field-spec §2/§3）
     python3 validate.py --record fixtures/FG-heqing-diannan-part-04-001.json

退出码 0 = 全通过；1 = 有失败项（逐条打印）。
"""
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

QUOTE_STATUS = {"原文逐字", "要点转写", "照片观测（非文献）", "库内词表（无原文）"}
ALIAS_TYPES = {"别名", "地方称", "类名（官方词条）", "类名（学术文献）", "白语名", "白语名（未婚）",
               "白语名（已婚）", "专名", "器物名", "馆藏名", "馆方类名", "形制描述名", "尺寸名",
               "材质名", "件数档名", "场合名", "功能名", "本项目采用称", "待证名", "同名（待判）",
               "别名（待判）", "地方称（品类）", "部件名（鞋跟）", "类名", "地方称/馆藏名",
               "通称", "形制名", "功能名", "库内用语", "佩件", "馆类名"}

MEASURE_ALLOWED = {
    "头组": {"通长", "通宽", "帽檐径", "帽口径", "褶数", "其他"},
    "上装": {"通长", "通宽", "袖长", "袖口宽", "摆宽", "其他"},
    "腰腹": {"围腰高", "围腰宽", "腰带长", "腰带宽", "通长", "通宽", "其他"},
    "下装": {"通长", "摆宽", "其他"},
    "足部": {"鞋长", "鞋头宽", "鞋跟高", "其他"},
    "配饰": {"通长", "通宽", "其他"},
}

OCCASIONS = {"daily", "festival", "wedding", "mourning", "labor", "stage"}
IDENTITIES = {"child", "girl", "young", "married", "elder", "unspecified"}
LAYERS = {"inner", "middle", "outer", "na"}
SCALE_TYPES = {"ruler_in_frame", "institution_record", "known_object", "none"}
PART_SCOPES = {"逐部件", "成套", "仅提及"}
RECORD_ID_RE = re.compile(r"^FG-[a-z0-9-]+-part-\d{2}-\d{3}$")


def load(name):
    with (HERE / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def check_tables():
    errs, notes = [], []
    parts = load("parts.csv")
    aliases = load("aliases.csv")
    conflicts = load("conflicts.csv")

    pids = [p["part_id"] for p in parts]
    if len(pids) != len(set(pids)):
        errs.append("T01 part_id 有重复")
    pmap = {p["part_id"]: p for p in parts}

    # 表头与列数
    for name, cols in (("parts.csv", 17), ("aliases.csv", 10), ("conflicts.csv", 10)):
        with (HERE / name).open(encoding="utf-8") as f:
            first = f.readline().rstrip("\n").split(",")
        if len(first) != cols:
            errs.append(f"T02 {name} 表头列数 {len(first)} != {cols}")

    # strict / publishable
    for p in parts:
        if p["strict"] != "0" or p["publishable"] != "0":
            errs.append(f"T03 {p['part_id']} strict/publishable 非 0")
        if p["part_class"] not in {"部件", "形制分档", "材质支派"}:
            errs.append(f"T04 {p['part_id']} part_class 非法：{p['part_class']}")
        if p["parent_part"] and p["parent_part"] not in pids:
            errs.append(f"T05 {p['part_id']} parent_part 悬空")
        for pid in filter(None, p["conflict_ids"].split(";")):
            if pid not in {c["conflict_id"] for c in conflicts}:
                errs.append(f"T06 {p['part_id']} 引用不存在的冲突 {pid}")

    # aliases
    aids = [a["alias_id"] for a in aliases]
    if len(aids) != len(set(aids)):
        errs.append("T07 alias_id 有重复")
    for a in aliases:
        if a["part_id"] not in pmap:
            errs.append(f"T08 {a['alias_id']} part_id 悬空")
        if a["quote_status"] not in QUOTE_STATUS:
            errs.append(f"T09 {a['alias_id']} quote_status 非法：{a['quote_status']}")
        if a["alias_type"] not in ALIAS_TYPES:
            errs.append(f"T10 {a['alias_id']} alias_type 非法：{a['alias_type']}")
        for col in ("source_ref", "source_locator", "quote"):
            if not a[col].strip():
                errs.append(f"T11 {a['alias_id']} 缺 {col}")
        # 无原文的别名必须指向库内文件（不能伪装成 E- 文献号）且写明备注
        if a["quote_status"] == "库内词表（无原文）":
            if a["source_ref"].startswith("E-"):
                errs.append(f"T12 {a['alias_id']} 标为无原文却引用 E- 文献号")
            if not a["notes"].strip():
                errs.append(f"T12 {a['alias_id']} 标为无原文但 notes 为空")

    # conflicts
    cids = [c["conflict_id"] for c in conflicts]
    if len(cids) != len(set(cids)):
        errs.append("T13 conflict_id 有重复")
    for c in conflicts:
        for pid in c["part_ids"].split(";"):
            if pid not in pmap:
                errs.append(f"T14 {c['conflict_id']} part_ids 悬空：{pid}")
        for col in ("decision_adopted", "reason", "evidence_refs"):
            if not c[col].strip():
                errs.append(f"T15 {c['conflict_id']} 缺 {col}")
        if c["status"] not in {"已裁定", "待判", "待判（鼓钉帽）", "待判（散腿裤）",
                               "待判（分头鞋是否同型）", "不得合并"}:
            errs.append(f"T16 {c['conflict_id']} status 未登记：{c['status']}")

    # 统计口径：同名不同部件必须已在冲突表登记
    notes.append(f"parts={len(parts)} aliases={len(aliases)} conflicts={len(conflicts)}")
    quoted = sum(1 for a in aliases if a["quote_status"] == "原文逐字")
    notes.append(f"原文逐字 {quoted} / 要点转写 {sum(1 for a in aliases if a['quote_status']=='要点转写')}"
                 f" / 照片观测 {sum(1 for a in aliases if a['quote_status']=='照片观测（非文献）')}"
                 f" / 库内词表 {sum(1 for a in aliases if a['quote_status']=='库内词表（无原文）')}")
    return errs, notes


def check_record(path, parts, aliases, conflicts, branches):
    errs = []
    r = json.loads(Path(path).read_text(encoding="utf-8"))
    pmap = {p["part_id"]: p for p in parts}
    amap = {a["alias_id"]: a for a in aliases}

    # 身份段
    if not RECORD_ID_RE.match(r.get("record_id", "")):
        errs.append("RV-01 record_id 不合规")
    pid = r.get("part_id")
    if pid not in pmap:
        return errs + [f"RV-02 part_id 不存在：{pid}"], {}
    if r.get("standard_name") != pmap[pid]["standard_name"]:
        errs.append("RV-03 standard_name 与 parts.csv 不一致")
    names = {a["alias_text"] for a in aliases if a["part_id"] == pid} | {pmap[pid]["standard_name"]}
    if r.get("alias_used_in_source") not in names:
        errs.append(f"RV-04 alias_used_in_source 无法回到别名表：{r.get('alias_used_in_source')}")
    aid = r.get("alias_id")
    if aid is not None and (aid not in amap or amap[aid]["part_id"] != pid):
        errs.append("RV-04 alias_id 与 part_id 不匹配")
    if r.get("branch_id") not in branches:
        errs.append(f"RV-05 branch_id 不在 data/branches.csv：{r.get('branch_id')}")
    if r.get("occasion") not in OCCASIONS:
        errs.append("RV-16 occasion 非法")
    if r.get("identity") not in IDENTITIES:
        errs.append("RV-14 identity 非法")
    if r.get("garment_layer") not in LAYERS:
        errs.append("RV-17 garment_layer 非法")
    if not r.get("source_ids"):
        errs.append("RV-18 source_ids 为空")
    my_conflicts = {c["conflict_id"] for c in conflicts if pid in c["part_ids"].split(";")}
    if my_conflicts and not (set(r.get("conflict_ids") or []) & my_conflicts):
        errs.append(f"RV-12 该部件存在冲突 {sorted(my_conflicts)}，记录未挂 conflict_ids")
    if r.get("strict") == 1 or r.get("publishable") == 1:
        errs.append("RV-15 strict/publishable 必须为 0")

    # 判据一
    f = r.get("faces", {})
    keys = set()
    present = []
    for k in ("front", "side", "back"):
        fc = f.get(k) or {}
        ang = fc.get("angle_deg")
        ok = bool(fc.get("present"))
        if ok and ang is not None:
            center = {"front": 0, "side": 90, "back": 180}[k]
            if abs(float(ang) - center) > 10:
                ok = False  # 超容差即视为不成立
        if ok:
            present.append(k)
            if not fc.get("source_id"):
                errs.append(f"faces.{k} 缺 source_id")
            if fc.get("garment_key"):
                keys.add(fc["garment_key"])
    for nf in f.get("near_face") or []:
        if nf.get("counts_as_face"):
            errs.append("RV-10 near_face 不得计入面数")
    gate1 = len(present) >= 2 and len(keys) == 1 and bool(keys)
    if len(keys) > 1:
        errs.append("RV-09 多个面 garment_key 不一致（不同人不同件不得合并）")

    # 判据二
    m = r.get("measure", {})
    if m.get("scale_type") not in SCALE_TYPES:
        errs.append("RV-19 scale_type 非法")
    if m.get("pixel_to_cm"):
        errs.append("RV-06 pixel_to_cm 必须为 false")
    pts = m.get("measure_points") or []
    allowed = MEASURE_ALLOWED.get(pmap[pid]["group"], {"其他"})
    bad = [p for p in pts if p not in allowed]
    if bad:
        errs.append(f"RV-11 测点不属于本部件允许集：{bad}（允许 {sorted(allowed)}）")
    vals = m.get("values")
    if vals is not None and len(vals) != len(pts):
        errs.append("RV-20 values 与 measure_points 不等长")
    gate2 = (m.get("scale_type") in (SCALE_TYPES - {"none"}) and m.get("scale_value") is not None
             and len(pts) >= 1 and isinstance(vals, list) and len(vals) == len(pts)
             and all(v is not None for v in vals) and not m.get("pixel_to_cm"))

    # 判据三
    t = r.get("text", {})
    gate3 = (t.get("part_scope") == "逐部件" and bool(t.get("contemporaneous"))
             and bool(str(t.get("quote", "")).strip())
             and (t.get("mentions_alias_id") in amap or t.get("mentions_alias_id") is None))
    if not str(t.get("quote", "")).strip():
        errs.append("RV-07 text.quote 为空")
    if (t.get("overlap_years") or 0) <= 0 and t.get("contemporaneous"):
        errs.append("RV-08 overlap_years<=0 却标 contemporaneous")
        gate3 = False

    # 状态派生
    if r.get("conflict_ids"):
        status = "conflict"
    elif gate1 and gate2 and gate3:
        status = "confirmed"
    elif gate1:
        status = "suspected"
    elif gate3:
        status = "text_only"
    else:
        status = "missing"
    if r.get("occasion") == "stage" and status == "confirmed":
        errs.append("RV-13 stage 场合不得 confirmed")
        status = "suspected"
    return errs, dict(gate1=gate1, gate2=gate2, gate3=gate3, status=status,
                      faces=sorted(present))


def main():
    errs, notes = check_tables()
    for n in notes:
        print("·", n)

    recs = [a for a in sys.argv[1:] if a.endswith(".json")]
    if recs:
        parts, aliases, conflicts = load("parts.csv"), load("aliases.csv"), load("conflicts.csv")
        with (ROOT / "data" / "branches.csv").open(encoding="utf-8") as f:
            branches = {row["branch"] for row in csv.DictReader(f)}
        for p in recs:
            e, d = check_record(p, parts, aliases, conflicts, branches)
            print(f"· {Path(p).name}: gate1={d.get('gate1')} gate2={d.get('gate2')} "
                  f"gate3={d.get('gate3')} status={d.get('status')} faces={d.get('faces')}")
            errs += [f"{Path(p).name}: {x}" for x in e]

    if errs:
        for e in errs:
            print("FAIL", e)
        print(f"failed={len(errs)}")
        sys.exit(1)
    print("OK")


if __name__ == "__main__":
    main()
