"""Audit the two pinned supplements and build a private, portable component book."""
import argparse
from collections import Counter, defaultdict
import csv
from html import escape
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

from build import LOCAL, atomic, csv_file, dhash, ham, json_file
from inputs import digest, git, relative, rows
from verify_continuation import ReportImages, figure, page_key, table

BASELINE = "2bbfd4e"
DEFAULT_BASE = LOCAL / "build/atlas-index-continuation"
DATA = LOCAL / "docs/atlas-supplements"
PILOT = ("atlas-form-pilot", "63c5c8b", "atlas-diannan-zhoucheng",
         "build/atlas-diannan-zhoucheng")
COLLECTION = ("atlas-collection", "811a2bd", "atlas-binchuan-wase",
              "evidence/cache/atlas-binchuan-wase")
BASELINE_TABLE_HASHES = {
    "observations": "85972ecdfdc094af5f7aeecf097ba514b7ba853663572d873e43bb125c02b88e",
    "evidence": "f5fc9fbfaa1633beeb3489ef1f52950e69d5f467d9d13ada29aa31f7ea295585",
    "matrix": "e6a92180fb4233a478acaa847ace940d3af153a3695fb71d57a10d0508ee2705",
}


def committed(batch, name):
    sibling, rev, folder, _ = batch
    return rows(git(LOCAL.parent / sibling, "show", f"{rev}:docs/{folder}/{name}.csv"))


def load_batch(batch):
    sibling, rev, _, cache = batch
    root = LOCAL.parent / sibling
    pilot = batch == PILOT
    mapping = {} if pilot else {r["record_id"]: r for r in committed(batch, "report-image-map")}
    source = committed(batch, "image-delta" if pilot else "evidence-delta")
    embedded = ReportImages(root / cache / "research-report.html").images
    expected = 59 if pilot else 42
    if len(source) != expected or len(embedded) != expected or (not pilot and len(mapping) != expected):
        raise ValueError(f"{sibling}: unexpected report length")
    for row, display in zip(source, embedded):
        rid = row["id" if pilot else "record_id"]
        file_name = relative(row["path" if pilot else "original_file"])
        permitted = (f"{cache}/originals/",) if not pilot else (
            f"{cache}/originals/", "build/atlas-existing-review/origin/",
            "01-evidence/photos/heqing-diannan/",
        )
        if not file_name.startswith(permitted):
            raise ValueError(f"{rev}:{rid}: outside the pinned handoff's image locations")
        path = root / file_name
        original = path.read_bytes()
        expected_display = row["sha256"] if pilot else mapping[rid]["embedded_sha256"]
        if (digest(original) != row["sha256"] or digest(display) != expected_display
                or (not pilot and mapping[rid]["original_sha256"] != row["sha256"])):
            raise ValueError(f"{rev}:{rid}: image checksum mismatch")
        with Image.open(io.BytesIO(original)) as pixels:
            pixels.load()
            if pixels.size != (int(row["width"]), int(row["height"])):
                raise ValueError(f"{rev}:{rid}: unexpected image size")
        with Image.open(io.BytesIO(display)) as pixels:
            pixels.load()
        yield {
            "id": rid, "revision": rev, "scope": row["scope" if pilot else "branch"],
            "source": row["source" if pilot else "source_id"],
            "page": row["source_page" if pilot else "source_url"],
            "media": row["media_url" if pilot else "original_media_url"],
            "locator": row["locator" if pilot else "original_caption_or_context"],
            "view": row["view"], "visible": row["visible" if pilot else "visible_structure"],
            "limits": row["limits"], "prior_match": row["baseline" if pilot else "prior_same_view"],
            "reported_delta": int(row["net_frames" if pilot else "net_views"]),
            "strict_delta": int(row["strict" if pilot else "strict_delta"]),
            "publishable_delta": int(row["publishable" if pilot else "licensed_delta"]),
            "sha256": digest(original), "embedded_sha256": digest(display),
            "hash64": dhash(io.BytesIO(original)), "hash256": dhash(io.BytesIO(original), 16),
            "original": original, "display": display,
        }


def baseline_index(directory):
    for name, expected in BASELINE_TABLE_HASHES.items():
        if digest((directory / f"{name}.csv").read_bytes()) != expected:
            raise ValueError(f"{name}.csv does not match the fixed {BASELINE} baseline")
    evidence = table(directory, "evidence")
    run = json.loads((directory / "run.json").read_text())
    if (len(evidence), run["independent_picture_keys"], run["counts"]["strict"],
            run["counts"]["publishable"]) != (1023, 752, 18, 0):
        raise ValueError(f"Expected the continuation snapshot at {BASELINE}")
    hashes, media, pages = (defaultdict(set) for _ in range(3))
    for row in table(directory, "observations") + evidence:
        for sha in {row["sha256"], row["local_sha256"]} - {""}:
            hashes[sha].add(row["record_id"])
        if row["media_url"]:
            media[page_key(row["media_url"])].add(row["record_id"])
        if row["source_url"]:
            pages[page_key(row["source_url"])].add(row["record_id"])
    thumbs = {path.stem: path for path in sorted((directory / "thumbs").glob("*.jpg"))}
    return hashes, media, pages, thumbs


def closest(row, candidates):
    return sorted((min(ham(row["hash64"], short) * 4, ham(row["hash256"], long)), key)
                  for key, short, long in candidates)


def candidate_tables(records, directory, out, sheets):
    hashes, media, pages, thumbs = baseline_index(directory)
    thumb_hashes = [(key, dhash(path), dhash(path, 16)) for key, path in thumbs.items()]
    pairs = []
    for row in records.values():
        baseline = closest(row, thumb_hashes)
        other = [(r["id"], r["hash64"], r["hash256"]) for r in records.values()
                 if r["revision"] != row["revision"]]
        same_batch = [(r["id"], r["hash64"], r["hash256"]) for r in records.values()
                      if r["revision"] == row["revision"] and r["id"] != row["id"]]
        cross = closest(row, other)
        inside = closest(row, same_batch)
        row["exact_cross"] = "|".join(key for key, _, _ in other
                                      if records[key]["sha256"] == row["sha256"])
        row["exact_inside"] = "|".join(key for key, _, _ in same_batch
                                       if records[key]["sha256"] == row["sha256"])
        row["exact_old"] = "|".join(sorted(hashes[row["sha256"]]))
        row["old_media"] = "|".join(sorted(media[page_key(row["media"])])) if row["media"] else ""
        row["old_page"] = "|".join(sorted(pages[page_key(row["page"])]))
        if sheets:
            pairs.append((row["id"], [row["display"]] + [thumbs[key].read_bytes()
                          for _, key in baseline[:3]] + [records[key]["display"]
                          for _, key in cross[:2]] + [records[inside[0][1]]["display"]]))
        for label, matches in (("旧库", baseline), ("跨批", cross), ("批内", inside)):
            for distance, key in matches[:3]:
                pairs_row = {"id": row["id"], "pool": label, "match": key,
                             "index_ids": "|".join(sorted(hashes[key])), "distance": distance}
                yield pairs_row
    if sheets:
        write_sheets(pairs, out)


def write_sheets(pairs, out):
    for offset in range(0, len(pairs), 12):
        group = pairs[offset:offset + 12]
        sheet = Image.new("RGB", (1148, len(group) * 119), "white")
        draw = ImageDraw.Draw(sheet)
        for line, (rid, images) in enumerate(group):
            draw.text((4, line * 119), rid, fill="black")
            for col, raw in enumerate(images):
                with Image.open(io.BytesIO(raw)) as img:
                    tile = ImageOps.contain(img.convert("RGB"), (158, 100))
                sheet.paste(tile, (col * 164, line * 119 + 16))
        sheet.save(out / f"candidates-{offset // 12 + 1:02d}.jpg", quality=86)


def tsv(name):
    return list(csv.DictReader((DATA / name).read_text().splitlines(), delimiter="\t"))


def scope_and_state(row):
    scope = row["scope"]
    if scope in ("甸南", "鹤庆甸南"):
        area = "甸南"
    elif scope == "周城":
        area = scope
    elif scope in ("萂村", "宾川县范围"):
        area = "宾川"
    elif scope in ("挖色", "挖色镇范围"):
        area = scope
    else:
        return scope, "旁支摄影"
    if row["id"].startswith("zhou-"):
        return area, "周城语境"
    if row["reported_delta"] == 0:
        return area, ""
    return area, "镇域语境" if scope == "挖色镇范围" else "主线摄影"


def source_group(source):
    if source.startswith("m6"):
        return "高建辉"
    return {"F625": "辅仁", "F124": "辅仁", "F126": "辅仁",
            "w2": "上科大", "w17": "上科大"}.get(source, source)


def compare_research(directory):
    matrix = {(r["branch"], r["axis"], r["value"]): r for r in table(directory, "matrix")}
    output = []
    for row in committed(COLLECTION, "research-delta")[:10]:
        key = (row["scope"], row["axis"], row["value"])
        if row["axis"] != "专项" and matrix[key]["evidence_state"] != "未证":
            raise ValueError(f"Baseline matrix already has {key}")
        output.append(row)
    for number, identity in (("006125", "AF-120"), ("001124", "AF-121"), ("001126", "AF-122")):
        for suffix, view in (("01", "平铺正面"), ("02", "平铺背面")):
            output.append(dict(scope="dali-zhoucheng", axis="器物×视角", value=f"{identity} {view}",
                               baseline="仅馆卡／背面候选未获图", records=f"{number}-{suffix}",
                               research_result="旧图廊平铺清晰可核", strict_delta=0, licensed_delta=0))
    for value, photos, result in (
        ("人台前侧袖缘", "m6203-02|m6203-03|m6203-04", "玻璃展柜中的蓝绣袖与相邻绿层"),
        ("人台后腰结", "m6203-05", "浅色带结及绿布叠层可见，固定内部待证"),
    ):
        output.append(dict(scope="heqing-diannan", axis="专项", value=value,
                           baseline="同组未见", records=photos, research_result=result,
                           strict_delta=0, licensed_delta=0))
    return output


def add_comparison_images(records, directory):
    wase = next(r for r in table(directory, "observations")
                if r["record_id"] == "AC-82cb47250a606e87-ac2655")
    for rid, root, file_name, link, label, reference in (
        ("R2-S06", LOCAL.parent / COLLECTION[0], wase["local_path"], wase["source_url"],
         "基线｜挖色老年赶会女服馆陈前视，拍摄元数据 2023-04-15", wase["sha256"]),
        ("min-07", LOCAL.parent / PILOT[0], f"{PILOT[3]}/originals/min-07",
         "https://www.minwang.com.cn/mzwhzyk/674771/682705/682708/810802/index.html",
         "资源库第7图｜县政府转载异版", ""),
    ):
        raw = (root / file_name).read_bytes()
        if reference and digest(raw) != reference:
            raise ValueError(f"{rid}: reference checksum mismatch")
        records[rid] = dict(id=rid, source=rid, page=link, locator=label, view="对照",
                            visible="", limits="", display=raw, state="附对照",
                            embedded_sha256=digest(raw))


def render(records, components, counts, out):
    seen = []

    def card(rid):
        row = records[rid]
        seen.append(rid)
        caption = "｜".join(row[key] for key in ("locator", "view", "visible", "limits", "state", "page")
                           if row[key])
        return figure(row["display"], f"{rid} · {row['source']}", caption)

    panels, navbar = [], []
    for index, row in enumerate(components, 1):
        rid = f"part-{index}"
        title = escape(row["title"])
        navbar.append(f'<a href="#{rid}">{title}</a>')
        images = "".join(card(key) for key in row["records"].split("|"))
        notes = "".join(f"<dt>{label}</dt><dd>{escape(row[key])}</dd>" for key, label in (
            ("trace", "可勾画轮廓"), ("limits", "证据边界"), ("next", "下一张图或原注")))
        panels.append(f'<section id="{rid}"><h2>{title}</h2><div class="grid">{images}</div>'
                      f"<dl>{notes}</dl></section>")
    remaining = "".join(card(key) for key in records if key not in seen)
    output = out / "component-book.html"
    html = """<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<title>四地服饰部件对照册</title><style>
body{margin:0;background:#f5f2eb;color:#252925;font:16px/1.65 system-ui,sans-serif}
main{max-width:1120px;margin:auto;padding:20px}
h1,h2{line-height:1.25;color:#233d36}h1{font-size:clamp(28px,6vw,48px)}
nav{display:flex;flex-wrap:wrap;gap:8px 18px}a{color:#285c53}
section{margin-top:26px;padding:16px;background:white;border-top:3px solid #799185}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
figure{margin:0;min-width:0;background:#f6f5f0;padding:10px}
img{display:block;width:100%;height:clamp(145px,35vw,390px);object-fit:contain}
figcaption{font-size:.9rem;overflow-wrap:anywhere}figcaption p{margin:.35rem 0}
dt{font-weight:bold}dd{margin:0 0 .6em}p{overflow-wrap:anywhere}
</style><main><h1>四地服饰部件对照册</h1>
<p>基线 2bbfd4e · 甸南／周城 63c5c8b · 宾川／挖色 811a2bd</p>
<p>内部离线核证。图题保留出处编号，册内轮廓提示限画面中确实可见的边界。尺寸按原注归属，展陈、真人及文字分开登记。</p>
"""
    html += (f"<p>两批共 101 幅交付图，另附 2 幅校核参照。四地主要研究画面 "
             f"{counts['primary']} 项，旁支 {counts['side']} 项，严格准入及可发布各 +0。</p>")
    html += ("<nav>" + "".join(navbar) + '<a href="#appendix">逐图补录</a></nav>' + "".join(panels)
             + '<section id="appendix"><h2>逐图补录</h2><div class="grid">' + remaining
             + "</div></section></main></html>")
    atomic(output, html.encode())
    expected = [records[rid]["embedded_sha256"] for rid in seen]
    if len(seen) != 103 or sorted(seen) != sorted(records):
        raise ValueError("Each handoff and reference image must appear once")
    if [digest(raw) for raw in ReportImages(output).images] != expected:
        raise ValueError("Portable component book lost embedded image bytes")


def deliver(records, directory, out):
    reviews = {r["id"]: r for r in tsv("review.tsv")}
    alias = reviews.pop("m6203附件6")
    aliases = committed(COLLECTION, "same-view-review")
    if not any(r["record_id"] == "m6203 附件6" and r["compare_to"] == alias["match"]
               and r["increment"] == "0" for r in aliases):
        raise ValueError("The pinned collection alias no longer matches the review")
    if reviews.keys() - records.keys():
        raise ValueError("Unknown review record")
    states = Counter()
    for rid, row in records.items():
        area, state = scope_and_state(row)
        decision = reviews.get(rid, {})
        row.update(area=area, state=decision.get("state", state), match=decision.get("match", ""),
                   review=decision.get("note", "已读候选并排，固定可读基线与对批未见同画面"),
                   group=source_group(row["source"]))
        if (not row["state"] or row["exact_cross"] or row["exact_inside"]
                or (row["exact_old"] and row["state"] not in {"旧摄影", "文献"})
                or row["strict_delta"] or row["publishable_delta"]):
            raise ValueError(f"{rid}: manual ruling needs recheck")
        states[row["state"]] += 1
    primary = {"主线摄影", "主线拼版"}
    relevant = primary | {"旁支摄影", "镇域语境"}
    net = relevant | {"周城语境", "同场补读"}
    summary = {
        "revisions": [BASELINE, PILOT[1], COLLECTION[1]],
        "input_images": {PILOT[1]: 59, COLLECTION[1]: 42},
        "statuses": dict(states),
        "primary": sum(states[s] for s in primary),
        "side": states["旁支摄影"],
        "research_and_context": sum(states[s] for s in relevant),
        "distinct_new_published_visuals": sum(states[s] for s in net),
        "distinct_new_single_frame_visuals": sum(states[s] for s in net - {"主线拼版"}),
        "areas": dict(Counter(r["area"] for r in records.values() if r["state"] in relevant)),
        "strict_delta": 0, "publishable_delta": 0,
        "baseline_strict": 18, "baseline_publishable": 0,
    }
    fields = ["id", "revision", "area", "scope", "source", "group", "page", "media", "locator",
              "sha256", "embedded_sha256", "exact_old", "old_media", "old_page", "exact_cross",
              "exact_inside", "prior_match", "reported_delta", "state", "match", "review",
              "research_frame_delta", "single_frame_delta", "strict_delta", "publishable_delta"]
    for row in records.values():
        row["research_frame_delta"] = int(row["state"] in relevant)
        row["single_frame_delta"] = int(row["state"] in net - {"主线拼版"})
    csv_file(out / "image-difference.csv", fields, [*records.values(), {
        **alias, "revision": COLLECTION[1], "area": "甸南", "source": "m6203", "group": "高建辉",
        "review": alias["note"], "research_frame_delta": 0, "single_frame_delta": 0,
        "strict_delta": 0, "publishable_delta": 0}])

    source_notes = {
        "X18": ("新增确证", "奚锡钧署名跟访"),
        "M24": ("新增确证", "孝感专题展刊载组"),
        "上科大": ("新增确证", "同团队网页与校报；同场异帧只计一条采拍链"),
        "b1": ("刊载新增，采拍待证", "今日大理图集有原图注，摄影署名及与县融媒档案关系待核"),
        "b0": ("既有", "R2-S13来源；同页10个画面补入"),
        "高建辉": ("既有", "基线R2-S06及三河6197；新品目及照片不重复计采拍者"),
        "辅仁": ("既有", "同一收藏机构3个登记号；旧馆卡已在库，补正背影像"),
        "L25": ("既有", "与旧鹤庆融媒转刊合并到2025伦敦展照片链"),
        "G17": ("既有", "资源库转刊县稿；版本与原刊归同一条链"),
        "W22": ("既有", "存量复原云肩及群像"),
        "Z25": ("既有", "周城村委会供稿原组；母图AF-202已在库"),
    }
    sources = []
    for group, (state, note) in source_notes.items():
        group_rows = [r for r in records.values() if r["group"] == group]
        new = [r for r in group_rows if r["state"] in relevant]
        sources.append(dict(group=group, state=state, note=note, images=len(group_rows),
                            new_research_and_reference=len(new),
                            positive_entries=len({r["page"] for r in new}),
                            strict_delta=0, publishable_delta=0))
    summary["new_independent_source_groups_confirmed"] = sum(s["state"] == "新增确证" for s in sources)
    summary["positive_entries"] = sum(s["positive_entries"] for s in sources)
    csv_file(out / "source-difference.csv", list(sources[0]), sources)

    research = compare_research(directory)
    summary["new_research_cells"] = dict(Counter(
        "器物×视角" if r["axis"] == "器物×视角" else "专项" if r["axis"] == "专项" else "通用索引"
        for r in research))
    csv_file(out / "research-difference.csv", list(research[0]), research)
    components = tsv("components.tsv")
    csv_file(out / "next-evidence.csv", list(components[0]),
             sorted(components, key=lambda row: int(row["priority"])))
    json_file(out / "summary.json", summary)
    add_comparison_images(records, directory)
    render(records, components, summary, out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=DEFAULT_BASE)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--sheets", action="store_true")
    args = parser.parse_args()
    out = args.out.resolve()
    if not out.is_relative_to(LOCAL / "build"):
        parser.error("Choose an output inside the ignored build directory")
    out.mkdir(parents=True, exist_ok=True)
    records = {r["id"]: r for batch in (PILOT, COLLECTION) for r in load_batch(batch)}
    candidates = list(candidate_tables(records, args.baseline, out, args.sheets))
    csv_file(out / "image-candidates.csv", list(candidates[0]), candidates)
    if args.sheets:
        return
    deliver(records, args.baseline, out)


if __name__ == "__main__":
    main()
