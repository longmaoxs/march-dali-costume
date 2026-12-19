"""Compare the fixed index to its continuation and generate the local report."""
import argparse
import base64
import io
import json
import subprocess
import sys
import tempfile
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image

from build import COUNTS, LOCAL, atomic, axis_values, csv_file, json_file
from continuation import Batch, PILOT_REVISION
from inputs import IMAGE_KINDS, JINHUA, digest, git, rows


def table(directory, name):
    return rows((directory / f"{name}.csv").read_bytes())


def compare(before, after, keys, fields):
    old = {tuple(row[k] for k in keys): row for row in before}
    new = {tuple(row[k] for k in keys): row for row in after}
    for key in sorted(old.keys() | new.keys()):
        left, right = old.get(key, {}), new.get(key, {})
        if any(left.get(f) != right.get(f) for f in fields):
            yield dict(zip(keys, key), **{
                f"{side}_{f}": row.get(f, "") for side, row in (("old", left), ("new", right)) for f in fields})


def page_key(address):
    parsed = urlsplit(address)
    return (parsed.netloc, parsed.path.rstrip("/"), parsed.query)


class ReportImages(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.images = []
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            uri = dict(attrs)["src"]
            assert uri.startswith("data:image/")
            self.images.append(base64.b64decode(uri.split(",", 1)[1], validate=True))


def figure(raw, identifiers, annotation):
    with Image.open(io.BytesIO(raw)) as image:
        image.load()
        mime = Image.MIME[image.format]
    encoded = base64.b64encode(raw).decode()
    return (f'<figure><img alt="{escape(identifiers)}" src="data:{mime};base64,{encoded}">'
            f"<figcaption><b>{escape(identifiers)}</b><p>{escape(annotation)}</p></figcaption></figure>")


def html_table(headers, body):
    return ("<table><thead><tr>" + "".join(f"<th>{escape(s)}</th>" for s in headers)
            + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{escape(str(s))}</td>"
                for s in row) + "</tr>" for row in body) + "</tbody></table>")


def verify_jinhua(batch, output):
    with tempfile.TemporaryDirectory(dir=output) as staging:
        root = Path(staging)
        scripts = root / "scripts"
        records = root / "quota-records"
        scripts.mkdir()
        records.mkdir()
        paths = git(batch.pilot, "ls-tree", "-rz", "--name-only", PILOT_REVISION,
                    f"{JINHUA}/quota-records").decode().strip("\0").split("\0")
        for path in paths:
            (records / Path(path).name).write_bytes(git(batch.pilot, "show", f"{PILOT_REVISION}:{path}"))
        for name in ("audit_metrics", "check_records", "check_image_audit", "check_photo_quota", "check_package"):
            path = f"skills/dali-costume-evidence-intake/scripts/{name}.py"
            (scripts / Path(path).name).write_bytes(git(batch.pilot, "show", f"{PILOT_REVISION}:{path}"))
        audit_path = "build/jinhua-branch/batch-07-merge/batch07m.audit.csv"
        audit = root / "audit.csv"
        audit.write_bytes(git(batch.pilot, "show", f"{PILOT_REVISION}:{audit_path}"))
        report = []
        for name, flags, expected_exit, expected_parts in (
            ("check_image_audit", ["--strict", "--audit", str(audit)], 0,
             ("记录数：18", "错误：0", "警告：0")),
            ("check_photo_quota", ["--matrix", "--professional"], 1,
             ("photos=18 (人物 13 / 成衣部件 5)", "FAIL")),
            ("check_package", ["--professional"], 1,
             ("照片=18, 文献=7", "literature records / independent = 7 / 6", "publishable=0/18")),
        ):
            command = [sys.executable, str(scripts / f"{name}.py"), "--records", str(records),
                       "--branch", "jianchuan-jinhua", *flags]
            result = subprocess.run(command, text=True, capture_output=True)
            assert result.returncode == expected_exit and all(s in result.stdout for s in expected_parts), (
                name, result.stdout, result.stderr)
            report.extend([f"## {name}", result.stdout, f"exit={result.returncode}", ""])
        atomic(output / "jinhua-gates.txt", "\n".join(report).encode())


def verify(old, new, batch, portable):
    prior, latest = table(old, "observations"), table(new, "observations")
    current = {r["record_id"]: r for r in latest}
    old_keys = {(r["origin"], r["record_id"], r["asset_id"], r["branch"]) for r in prior}
    old_pictures = {r["view_id"] for r in latest if r["kind"] in IMAGE_KINDS
                    and (r["origin"], r["record_id"], r["asset_id"], r["branch"]) in old_keys}
    old_pictures.update(r["view_id"] for r in latest if r["record_id"] == "AC-ce275ebe3071d336-1459ce")
    old_assets = {r["asset_id"] for r in prior}
    old_families = {r["source_family"] for r in prior if r["source_family"]}
    old_pages = {page_key(r[k]) for r in prior for k in ("source_url", "media_url") if r[k]}
    old_hashes = [int(row["dhash"], 16) for row in prior if len(row["dhash"]) == 16]
    r2_figures = batch.r2("report-image-map")
    new_pixels, embedded = [], ReportImages(portable).images
    assert len(embedded) == len(r2_figures) == 17
    differences, figures_html = [], []
    for metadata, raw in zip(r2_figures, embedded):
        rid = metadata["record_id"]
        row = current[rid]
        assert digest(raw) == metadata["embedded_sha256"], rid
        if metadata["photo_delta"] == "1":
            assert row["local_sha256"] == metadata["original_sha256"] == row["sha256"], rid
            assert row["asset_id"] not in old_assets and row["view_id"] not in old_pictures, rid
            assert not any(page_key(row[k]) in old_pages for k in ("source_url", "media_url") if row[k]), rid
            distances = [bin(int(row["dhash"], 16) ^ value).count("1") for value in old_hashes]
            assert min(distances) > 6, rid
            new_pixels.append(row["view_id"])
            note = f'新增画面；全库旧指纹最小距离 {min(distances)}；{metadata["variant"]}'
        else:
            assert row["kind"] == "literature" and not metadata["original_sha256"]
            note = "文献整页附图，摄影增量 0"
        differences.append(dict(scope="round2", record_id=rid, source_id=metadata["source_id"],
                                before="", after=row["view_id"], classification=note))
        figures_html.append(figure(raw, f'{metadata["source_id"]} · {rid}',
                                   "。".join([note, metadata["source_locator"], row["limits"], row["source_url"]])))
    assert len(set(new_pixels)) == len(new_pixels) == 16
    families = batch.r2("sources")
    assert len({r["source_family"] for r in families}) == 13
    for source in families:
        assert source["source_family"] not in old_families
        assert all(page_key(address) not in old_pages for address in source["source_urls"].split(" | "))
        differences.append(dict(scope="round2-family", record_id="", source_id=source["source_id"],
                                before="", after=source["source_family"], classification="全库未见该家族或刊载入口"))
    anchors = {"丽江融媒和丽菊·九河街子天", "西城尾新年肖像原摄影组（新京报转载）",
               "云南广播电视台交通之声·苍洱婚韵"}
    anchor_rows = [r for r in prior if r["source_family"] in anchors
                   and r["origin"] == "exchange:atlas-collection:docs/atlas-collection/evidence.csv"]
    assert len(anchor_rows) == 9
    for row in anchor_rows:
        differences.append(dict(scope="round2-old-family", record_id=row["record_id"], source_id=row["source_family"],
                                before=row["source_url"], after="", classification="旧刊溯源锚，画面增量0"))
    literature = batch.r2("literature")
    assert len({current[r["record_id"]]["asset_id"] for r in literature} - old_assets) == 11
    for item in literature:
        assert page_key(item["source_url"]) not in old_pages
        differences.append(dict(scope="round2-literature", record_id=item["record_id"], source_id=item["source_id"],
                                before="", after=item["locator"], classification="全库新增文献条目"))

    cells = {(r["branch"], r["axis"], r["value"]): r for r in table(old, "matrix")}
    after_cells = {(r["branch"], r["axis"], r["value"]): r for r in table(new, "matrix")}
    claims = batch.r2("matrix-delta")
    assert len(claims) == 9
    for claim in claims:
        key = tuple(claim[k] for k in ("branch", "axis", "value"))
        assert cells[key]["evidence_state"] == "未证" and cells[key]["research"] == "0"
        assert int(after_cells[key]["research"]) > 0 and after_cells[key]["strict"] == cells[key]["strict"]
        ids = claim["research_record_ids"].split("|")
        assert all(current[rid]["status"] == "research" and current[rid]["branch"] == key[0]
                   and key[2] in axis_values(current[rid], key[1]) for rid in ids)
        differences.append(dict(scope="round2-cell", record_id=claim["research_record_ids"], source_id="",
                                before="未证", after=" / ".join(key), classification=claim["limits"]))

    applied = [r for r in table(new, "image-identity-audit") if r["review_id"].startswith("AXR-")]
    assert len(applied) == 10 and all(r["application"] == "并排核验已应用" for r in applied)
    stock = batch.stock("evidence")
    assert len(batch.stock("review")) == 243 and len(batch.stock("missing-originals")) == 220
    stock_photos = [r for r in stock if r["kind"] in IMAGE_KINDS]
    assert len(stock_photos) == 10 and len(stock) == 11
    for item in stock:
        rid, legacy = item["record_id"], item["legacy_id"]
        row = current[rid]
        relation = "文字研究观察；封面保留旧候选"
        if row["kind"] in IMAGE_KINDS:
            assert row["view_id"] == current[legacy]["view_id"] and row["local_sha256"] == row["sha256"], rid
            relation = "相同原始哈希" if row["asset_id"] == current[legacy]["asset_id"] else "异字节同画面"
            relation += "；旧候选研究升级"
            source = (batch.form / row["local_path"]).resolve()
            assert source.is_relative_to(batch.form.resolve())
            raw = source.read_bytes()
            assert digest(raw) == row["sha256"]
            figures_html.append(figure(raw, f"{rid} · {legacy}",
                                       "。".join([relation, row["locator"], row["limits"], row["source_url"]])))
        differences.append(dict(scope="stock", record_id=rid, source_id=item["source_family"],
                                before=legacy, after=row["view_id"], classification=relation))
    for row in applied:
        differences.append(dict(scope="stock-identity", record_id=row["review_id"], source_id="",
                                before=row["record_a"], after=row["record_b"], classification=row["note"]))
    for directory, expected in ((old, [(120, 22), (117, 22)]), (new, [(114, 24), (106, 31)])):
        coverage = {r["branch"]: r for r in table(directory, "coverage")}
        checked = [coverage[branch] for branch in ("dali-zhoucheng", "heqing-diannan")]
        assert [(int(r["candidate"]), int(r["research"])) for r in checked] == expected

    for row in batch.first("duplicate-pairs"):
        differences.append(dict(scope="first-review-identity", record_id=row["record_id"], source_id="",
                                before=row["previous_id"], after=row["decision"], classification=row["confidence"]))
    for rid, note in {
        "AC-ce275ebe3071d336-1459ce": "候选转研究插图，静态摄影出处未核",
        "AC-1fe9a60078f49f4f-3c3c31": "仍为一张旧拼图，撤回独立坎肩与腰带判读",
        "AF-120": "仅馆卡，无可核图", "AF-121": "仅馆卡，无可核图", "AF-122": "仅馆卡，无可核图",
    }.items():
        differences.append(dict(scope="review-boundary", record_id=rid, source_id="", before="", after="", classification=note))

    strict = lambda data: {r["record_id"] for r in data if r["status"] == "strict"}
    assert strict(prior) == strict(latest) and len(strict(latest)) == 18
    assert not any(r["publishable"] for r in latest)
    jinhua = [r for r in latest if r["origin"] == "pilot"
              and "/quota-records/" in r["origin_path"] and r["branch"] == "jianchuan-jinhua"]
    jinhua_lit = [r for r in jinhua if r["kind"] == "literature"]
    assert len(jinhua_lit) == 7 and len({r["source_family"] for r in jinhua_lit}) == 6
    for rid in ("E-LJ017", "E-LJ018"):
        row = current[rid]
        differences.append(dict(scope="jinhua", record_id=rid, source_id=row["source_family"],
                                before="", after=row["locator"], classification="正式文献；照片增量0"))
    assert len(table(new, "jinhua-batch08-targets")) == len(table(new, "jinhua-batch08-figures")) == 20
    snapshots = [json.loads((d / "run.json").read_bytes()) for d in (old, new)]
    summary = {k: [d[k] for d in snapshots] for k in
               ("records", "associations", "unique_assets", "independent_units", "independent_picture_keys", "counts",
                "matrix_cells", "gap_cells", "failure_events")}
    assert summary["independent_picture_keys"][1] - summary["independent_picture_keys"][0] == 9  # 16 new, 7 old merges
    fields = ["scope", "record_id", "source_id", "before", "after", "classification"]
    csv_file(new / "evidence-delta.csv", fields, differences)
    for name, keys, values in (
            ("coverage", ["branch"], ["form_scope", "documented_families", *COUNTS]),
            ("matrix", ["branch", "axis", "value"], ["evidence_state", *COUNTS])):
        output = list(compare(table(old, name), table(new, name), keys, values))
        csv_file(new / f"{name}-delta.csv", list(output[0]), output)
    return summary, figures_html


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workspaces", type=Path, required=True)
    parser.add_argument("--round2-report", type=Path, required=True)
    args = parser.parse_args()
    assert args.out.resolve().is_relative_to(LOCAL / "build")
    batch = Batch(args.workspaces)
    summary, figures = verify(args.baseline, args.out, batch, args.round2_report)
    verify_jinhua(batch, args.out)
    priorities = rows((LOCAL / "docs/atlas-continuation-priorities.csv").read_bytes())
    assert all(len(r) == 9 and None not in r for r in priorities)
    headings = ["次序", "支系", "目标", "来源 ID", "可见结构", "禁推项", "可画范围", "补证", "已查"]
    priorities_html = html_table(headings, (r.values() for r in priorities))
    summary_html = html_table(["全库口径", "基线", "续核"], ((k, *v) for k, v in summary.items()))
    html = """<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<title>白族服饰图谱 · 二轮与存量复核</title>
<style>
body{max-width:1160px;margin:2rem auto;padding:0 1rem;background:#f8f4ea;color:#232d26;font:16px/1.6 system-ui}
h1,h2{line-height:1.2} section{margin:2.5rem 0} .scroll{overflow:auto}
table{width:100%;border-collapse:collapse;font-size:0.88rem;overflow-wrap:anywhere}
th,td{padding:.5rem;vertical-align:top;text-align:left;border-bottom:1px solid #c6bfae}
th{background:#dfe8db} td{min-width:5rem} .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:1rem}
figure{margin:0;padding:.65rem;background:#fff;overflow-wrap:anywhere} img{display:block;width:100%;height:auto;max-height:430px;object-fit:contain}
</style><body><h1>白族服饰图谱 · 二轮与存量复核</h1>
<p>内部研究。二轮全库比对检出 16 个新画面、13 个新家族、11 条文献与 9 个目标研究格。
周城与甸南的 10 幅图来自旧候选，新增一条文字观察。金华正式照片仍为 18 幅，文献 7 条、独立来源 6 家，严格和可发布增量均为 0。</p>
<p>绘图范围按单图与部件标示。正式出图门禁按同人同套与项目验收规则执行。来源地址供离线查阅。</p>
"""
    html += f'<section><h2>索引差异</h2><div class="scroll">{summary_html}</div></section>'
    html += f'<section><h2>按可画结构排补证次序</h2><div class="scroll">{priorities_html}</div></section>'
    html += f'<section><h2>二轮原图、文献附页和存量精核图</h2><div class="grid">{"".join(figures)}</div></section></body></html>'
    atomic(args.out / "research-report.html", html.encode())
    json_file(args.out / "continuation-regression.json", dict(delta=summary, embedded_images=len(figures),
              round2=dict(pictures=16, families=13, literature=11, target_cells=9),
              stock=dict(upgraded_pictures=10, net_pictures=0, missing_originals=220)))
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
