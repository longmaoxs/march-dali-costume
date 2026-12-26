#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把三张 CSV ＋ 结论写成单文件离线报告（无图片、无外链、无脚本）。

输出：report/report.html、report/stats.json
"""
import csv
import html
import json
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "report")


def rows(name):
    with open(os.path.join(HERE, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


LABELS = {
    "frame_id": "帧号", "source_repo": "仓", "source_table": "登记表", "branch_cn": "支系",
    "angle_label": "角度原词", "angle_class": "角度类", "strict_face": "严格面",
    "face_usable": "面可用", "short_side_px": "短边px", "px_gate": "400px",
    "measure_gate": "可测门槛", "subject_type": "对象", "file_on_disk": "文件在库",
    "notes": "备注", "object_id": "同件键", "object_name": "对象", "frame_count": "帧数",
    "angle_coverage": "角度覆盖", "strict_face_count": "严格面数", "basis_type": "依据类型",
    "strength": "强度", "verdict": "同件结论", "cross_source": "跨源",
    "cell_id": "格", "c1_before": "① 原", "c1_after": "① 新", "change": "变化",
    "faces_present": "现有严格面", "missing_face": "缺哪面",
    "missing_face_where": "那一面在哪／为什么没有", "note": "判据",
}


def table(caption, fields, rs):
    head = "".join("<th>%s</th>" % html.escape(LABELS.get(f, f)) for f in fields)
    body = []
    for r in rs:
        cells = []
        for f in fields:
            v = r.get(f, "")
            mark = ""
            if f in ("c1_after", "c1_before"):
                mark = {"pass": " class=ok", "band": " class=warn"}.get(v, " class=no")
            if f == "verdict":
                mark = " class=ok" if v == "same_object" else " class=no"
            if f == "face_usable":
                mark = " class=ok" if v == "yes" else " class=no"
            if f == "measure_gate":
                mark = " class=ok" if v == "ok" else " class=no"
            cells.append('<td%s data-label="%s">%s</td>' % (
                mark, html.escape(LABELS.get(f, f)), html.escape(str(v)).replace("\n", "<br>")))
        body.append("<tr>%s</tr>" % "".join(cells))
    return ('<table><caption>%s</caption><thead><tr>%s</tr></thead><tbody>%s</tbody></table>'
            % (caption, head, "".join(body)))


def inline(caption, pairs):
    return ('<table><caption>%s</caption><thead><tr><th>项</th><th>值</th></tr></thead><tbody>%s</tbody></table>'
            % (caption, "".join(
                '<tr><td data-label="项">%s</td><td data-label="值"><b>%s</b></td></tr>'
                % (html.escape(k), html.escape(v)) for k, v in pairs)))


def main():
    inv = rows("frame-inventory.csv")
    grp = rows("same-object-groups.csv")
    chk = rows("one-frame-checklist.csv")

    alias = [r for r in inv if r["frame_alias"]]
    uniq = len(inv) - len(alias)
    same = [g for g in grp if g["verdict"] == "same_object"]
    unknown = [g for g in grp if g["verdict"] == "unknown"]
    fsb = [g for g in grp if g["has_front"] == "yes" and g["has_side"] == "yes" and g["has_back"] == "yes"]
    fb = [g for g in grp if g["has_front"] == "yes" and g["has_back"] == "yes"]
    fs = [g for g in grp if g["has_front"] == "yes" and g["has_side"] == "yes"]
    c1 = Counter(r["c1_after"] for r in chk)
    changed = [r for r in chk if r["change"] != "不变"]
    stays = [r for r in inv if r["measure_gate"] != "ok"]
    px_fail = [r for r in inv if r["px_gate"] == "fail"]
    px_unk = [r for r in inv if r["px_gate"] == "unknown"]
    usable = Counter(r["face_usable"] for r in inv)
    src = Counter(r["source_table"] for r in inv)
    repo = Counter(r["source_repo"] for r in inv)

    stats = {
        "frames_rows": len(inv), "frames_unique": uniq, "aliases": len(alias),
        "alias_pairs": [{"frame": r["frame_id"], "alias": r["frame_alias"], "repo": r["source_repo"]} for r in alias],
        "by_repo": dict(repo),
        "by_table": {"主库照片 yaml(E-P)": 89,
                     "周城婚礼 lane figures.tsv": src.get("docs/atlas-zhoucheng-wedding/figures.tsv", 0),
                     "甸南-周城 lane image-delta": src.get("docs/atlas-diannan-zhoucheng/image-delta.csv", 0),
                     "r7 同人组 candidates": src.get("docs/atlas-sameperson-angles/candidates.csv", 0),
                     "r20-faces 面账": src.get("docs/atlas-collection-r20-multi-face/faces.csv", 0),
                     "海外仓 evidence": src.get("docs/atlas-overseas-r8/evidence.csv", 0),
                     "round11（兰坪单帧）": 1},
        "face_usable": dict(usable),
        "px_fail": len(px_fail), "px_unknown": len(px_unk),
        "groups": len(grp), "same_object": len(same), "unknown_groups": len(unknown),
        "front_side_back": [g["object_id"] for g in fsb],
        "front_back": len(fb), "front_side": [g["object_id"] for g in fs],
        "checklist": dict(c1), "checklist_changes": [{"cell": r["cell_id"], "change": r["change"]} for r in changed],
        "crown_back_frame": "Z23-26",
        "crown_frames": ["Z23-30", "Z23-26", "Z23-27"],
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "stats.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
        f.write("\n")

    body = []
    body.append("<h1>① 帧号挂接：316 帧清点、27 组归并、51 格重判</h1>")
    body.append('<p class="lead">2026-12-26 · 只补 ① 这一环。不新采、不下载、不改上游 yaml；'
                'strict／publishable 一律 0，只用 evidence_grade；净新 0。</p>')

    body.append("<h2>0 · 五句话</h2>")
    body.append("<ol>"
                "<li><b>326 行／316 独立的帧。</b>主库照片 yaml 实为 <b>89</b> 帧（上游说的「91 张」把两个 <code>_index.yaml</code> 也数进去了）；"
                "加上 6 个 lane／跨仓登记表，去 10 个跨仓别名后共 <b>316</b> 独立帧。</li>"
                "<li><b>同件组 27 组，其中硬同件 20 组</b>；<b>正＋侧＋背三面齐全只有 1 组</b>（周城新娘冠 Z23 组）。"
                "另有 11 组有正＋背，其中 3 组是器物号级（CTCCC 6125／1124／1126）、4 组是同框拼版（G09）。</li>"
                "<li><b>周城冠的背向帧挂上了：Z23-26</b>（双人背向，641×962，文件在 <code>build/atlas-zhoucheng-wedding/images/Z23-26</code>，"
                "登记在 <code>docs/atlas-zhoucheng-wedding/figures.tsv</code>）。但它不在 <code>atlas-r20-faces</code> 仓——"
                "上游「背面帧在另一仓」这句记错了仓；另一份同画面在 <code>atlas-collection-r7</code>（G10-R2，登记 sha256 与主库同值）。</li>"
                "<li><b>挂上之后 ① 反而从 pass 降为 band。</b>原判所据「正面」是 Z23-25（正斜，不入 0±10 带）；"
                "真正 0° 正面是 Z23-30，侧面是 Z23-27。三面齐，但同件只到「同一新人同一场婚礼」，"
                "够不上 ① 要求的缝线／破损／编号／同框尺；且正／背两面都是全身级、冠细部不足 400 px。</li>"
                "<li><b>① 现在 pass 0 格、band 7 格、blank 44 格。</b>另有 3 格由 blank 升 band（周城上衣／下装／鞋——"
                "旧判「无帧」不确，婚礼 lane 里确有正＋背两帧）。两条「升 pass」的读法都不由我方裁，见 §6。</li>"
                "</ol>")

    body.append("<h2>1 · 清点：316 帧从哪来</h2>")
    body.append(inline("关键数（%d 行帧表去别名后）" % uniq, [
        ("登记帧行", "%d 行" % len(inv)),
        ("跨仓别名去重后独立帧", "%d 帧" % uniq),
        ("主库照片 yaml（E-P）", "89 帧（73 张有本地图，16 张只有外链）"),
        ("本地图在库但 yaml 未写 local_path", "24 张（按文件名＋题名＋像素对读补记，未改 yaml）"),
        ("短边 <400 px（照旧单列）", "%d 帧" % len(px_fail)),
        ("短边未知", "%d 帧" % len(px_unk)),
        ("严格面中「可用于 ①」", "%d 帧（群体 %d、平放侧面 1、无面 %d）"
         % (usable.get("yes", 0), usable.get("no-group", 0), usable.get("no-face", 0))),
        ("同件组", "%d 组（硬同件 %d／unknown %d）" % (len(grp), len(same), len(unknown))),
        ("正＋侧＋背齐全", "%d 组（%s）" % (len(fsb), "、".join(g["object_id"] for g in fsb))),
        ("正＋背", "%d 组" % len(fb)),
        ("跨仓对上帧号", "%d 帧（登记 sha256 与主库同值）" % len(alias)),
        ("① 判定", "pass %d／band %d／blank %d" % (c1.get("pass", 0), c1.get("band", 0), c1.get("blank", 0))),
    ]))
    body.append("<p><b>边界。</b><code>docs/atlas-form-round11/evidence.csv</code> 是 290 帧的取景／可辨度账（2030 行按部位拆行），"
                "不含角度带，且与 r7 观远组重叠；本轮只取其中兰坪唯一一帧（<code>gyshang-001</code>）挂 b-lanping-head，"
                "其余 289 帧不重复清点。这条边界写进 <code>linkage-rule.md</code> §1。</p>")

    body.append("<h2>2 · ① 逐格重判（51 格）</h2>")
    body.append("<p>口径：<b>pass</b>＝≥2 严格面且同件可达缝线／破损／编号／同框尺任一；"
                "<b>band</b>＝≥2 严格面但同件只到「同一人／同一场／同一源」级；"
                "<b>blank</b>＝只有 1 面或 0 面，或那一面只存在于群体照／离体他件。<b>群体照不因人多算多帧。</b></p>")
    body.append(table("逐格 ①（one-frame-checklist.csv，%d 行）" % len(chk),
                      ["cell_id", "c1_before", "c1_after", "change", "faces_present",
                       "missing_face", "missing_face_where", "note"], chk))

    body.append("<h2>3 · 同件归并（27 组）</h2>")
    body.append("<p>只许硬依据：<b>器物号</b>／<b>图注原句</b>／<b>同框同件</b>。判不了的记 unknown 并写为什么；"
                "「看起来像」不作依据——鹤庆 E-P009（佩戴）与 E-P010（卸下）同背景，只能提示同物，仍记 unknown。</p>")
    body.append(table("同件组（same-object-groups.csv，%d 行）" % len(grp),
                      ["object_id", "branch_cn", "frame_count", "angle_coverage",
                       "strict_face_count", "basis_type", "strength", "verdict", "cross_source"], grp))

    body.append("<h2>4 · 400 px 与遮挡：照旧单列</h2>")
    body.append("<p>短边 <400 px 或遮挡严重的帧一律单列，<b>不因「能凑够两面」而放宽</b>；"
                "平放器物的侧面只判厚度，不冒充穿戴侧面。下表 %d 帧（%d 帧短边不足、%d 帧短边未知）。</p>"
                % (len(stays), len(px_fail), len(px_unk)))
    body.append(table("门槛不达标／未知的帧（%d 行）" % len(stays),
                      ["frame_id", "source_repo", "angle_label", "short_side_px", "measure_gate", "notes"],
                      [{**r, "notes": r["notes"][:60]} for r in stays]))

    body.append("<h2>5 · 跨仓对齐</h2>")
    body.append(inline("逐仓账（对上／对不上／为什么）", [
        ("atlas-collection-r7 · 37 帧", "对上 9（G10-R1..R4＝Z23-25/26/30/31；G11-R1..R5＝C26-01/12/23/28/42）；对不上 28（E-PJ／gy100／TAS-08／AC8／AC4／AC11 号与主库 E-P 册不互认，16 帧无 record）"),
        ("atlas-r20-faces · 10 帧", "对上 0：faces.csv 无 record_id，来源 S01/S03/S04/S06/S07 与主库 E-P 来源不同；F-DN 五帧只挂到对象层 OBJ-DN-HATA，不挂 record"),
        ("atlas-overseas-r8 · 92 帧", "对上 0：55 帧原表未给支系，37 帧只有 r8 号（AC8-*）；全仓 collection_id 无重复 → 没有同器物多面"),
        ("atlas-form-pilot ↔ r7 别名", "10 帧（另 old-115＝E-P059，甸南 lane 与主库同帧）"),
        ("对不上的硬理由", "r7 别名按登记 sha256 同值确认；其余对不上是「号不互认」，不是「图不同」——不得据此改写任何上游表"),
    ]))
    body.append("<p>逐帧明细与每条理由见 <code>unmatched.md</code>；周城冠挂账链见 <code>linkage-rule.md</code> §4。</p>")

    body.append("<h2>6 · 两条必须用户裁的读法（我不裁）</h2>")
    body.append("<ol>"
                "<li><b>「同一新人同一场婚礼」算不算 ① 的同件可核？</b>　算 → 周城冠 ① 记 pass（1 格，器物级成立）；"
                "不算 → 记 band（0 格 pass，器物级不成立）。本报告按不算记 band，因为 ① 原文只认缝线／破损／编号／同框尺四类。</li>"
                "<li><b>「同支系同部件他变体」能不能充当 ① 证据？</b>　能 → 周城上衣 ① 记 pass（CTCCC 6125 中年女装正＋背，"
                "器物号硬同件）；不能 → 记 band（本报告按不能）。两条都改「pass 几格」，所以不给终裁。</li>"
                "</ol>")
    body.append("<p><b>另外两件事实性的更正</b>（不是读法）：① 上游「背面帧在 atlas-r20-faces 仓」记错仓，实帧在主库周城婚礼 lane；"
                "② B 案原判周城冠 pass 所据的 SP-G10「正面」是正斜（Z23-25），不是 0° 正面（Z23-30）。</p>")

    body.append("<h2>7 · 纪律与边界</h2>")
    body.append("<p>净新 <b>0</b> 幅；strict／publishable 一律 <b>0</b>；只用 <code>evidence_grade</code>；"
                "不新采、不下载新图、不改上游 yaml（24 张「图在库、yaml 未写 local_path」只在本目录记一笔，不动上游）；"
                "不合并同名（盘盘帽≠土锅帽、格格装是套名）；不用风格推对象；不推送、不联系机构、不登录、不绕墙。</p>")

    doc = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
           '<meta name="viewport" content="width=device-width, initial-scale=1">'
           '<title>① 帧号挂接</title><style>'
           'body{margin:0 auto;padding:24px 20px 64px;font:16px/1.7 -apple-system,"PingFang SC",'
           '"Hiragino Sans GB","Microsoft YaHei",sans-serif;color:#1a1a1a;background:#faf8f5;max-width:1180px}'
           'h1{font-size:26px;margin:0 0 8px}h2{font-size:19px;margin:34px 0 10px;padding-bottom:6px;'
           'border-bottom:1px solid #e0d8cc}p.lead{color:#666;margin:0 0 24px}'
           'table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-size:13px;background:#fff}'
           'caption{caption-side:top;text-align:left;font-size:12.5px;color:#777;padding:4px 0 6px;display:table-caption}'
           'th,td{border:1px solid #e3ddd3;padding:5px 7px;text-align:left;vertical-align:top;'
           'word-break:break-word;overflow-wrap:anywhere}'
           'th{background:#f2eee7;font-weight:600}'
           'td.ok{color:#1d6b3f;font-weight:700}td.no{color:#8a3a2a}td.warn{color:#8a5a12;font-weight:600}'
           'ol{padding-left:22px}li{margin:6px 0}code{background:#f1ede6;padding:0 3px;border-radius:3px}'
           '@media (max-width:520px){body{padding:16px 12px 48px;font-size:15px}'
           'h1{font-size:20px}h2{font-size:16px}table{font-size:11.5px}th,td{padding:4px}'
           'thead{display:none}table{display:block;background:transparent}tbody{display:block}'
           'caption{display:block;width:100%;}'
           'tr{display:block;background:#fff;border:1px solid #e3ddd3;border-radius:6px;margin:0 0 10px}'
           'td{display:block;border:0;border-bottom:1px dashed #ece6dc;padding:6px 9px}'
           'td:last-child{border-bottom:0}td::before{content:attr(data-label);display:block;'
           'font-size:10.5px;color:#8a7f70;font-weight:600;margin-bottom:2px}}'
           '</style></head><body>' + "".join(body) + "</body></html>")

    with open(os.path.join(OUT, "report.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(doc)
    print("OK report.html：%d 张表 / %d 字节" % (doc.count("<table"), len(doc.encode("utf-8"))))
    print(json.dumps({k: stats[k] for k in ("frames_unique", "groups", "same_object", "checklist")},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
