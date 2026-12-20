"""Build and verify the private report against the batch's archived image bytes."""

import base64
import csv
import hashlib
import html
import re
from pathlib import Path


HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[1] / "build" / HERE.name


def table(name, delimiter=","):
    with (HERE / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter=delimiter))


def escape(value):
    return html.escape(str(value))


def render_table(rows):
    headings = "".join(f"<th>{escape(key)}</th>" for key in rows[0])
    body = "".join(
        "<tr>" + "".join(f"<td>{escape(value)}</td>" for value in row.values()) + "</tr>"
        for row in rows
    )
    return f'<div class="table" tabindex="0"><table><tr>{headings}</tr>{body}</table></div>'


def render_figure(row, label, source):
    raw = (CACHE / row["file"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == row["sha256"], row["id"]
    encoded = base64.b64encode(raw).decode("ascii")
    return (
        f'<figure id="{escape(row["id"])}"><h3>{escape(row["id"])} · {escape(label["status"])}</h3>'
        f'<img src="data:{escape(row["mime"])};base64,{encoded}" alt="{escape(label["visible"])}">'
        f'<figcaption><b>{escape(label["locator"])}</b> · {escape(label["angle"])} · {escape(label["subject"])}'
        f'<p>{escape(label["visible"])}</p><p>{escape(label["limits"])}</p>'
        f'<p>{escape(source["source"])}</p><p>{escape(row["media_url"])}</p></figcaption></figure>'
    )


def main():
    sources = {row["id"]: row for row in table("sources.tsv", "\t")}
    labels = {row["id"]: row for row in table("figures.tsv", "\t")}
    delta = table("image-delta.csv")
    selected = [row for row in delta if row["file"]]
    assert set(labels) == {row["id"] for row in selected}
    pictures = "".join(render_figure(row, labels[row["id"]], sources[row["source"]]) for row in selected)
    report = f"""<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<title>周城与苍洱婚礼服饰补采</title>
<style>
:root{{color-scheme:light;background:#f5f0e7;color:#272322;font:16px/1.5 system-ui,sans-serif}}
body{{margin:auto;max-width:1280px;padding:24px;overflow-wrap:anywhere}} h1,h2,h3{{line-height:1.2}}
nav a{{color:#853d2b;margin-right:1em}} figure{{margin:0;background:#fffefa;padding:14px;border:1px solid #d1c7b8}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:16px}}
img{{display:block;max-width:100%;width:auto;max-height:620px;margin:auto}} figcaption{{font-size:.88rem}}
pre{{white-space:pre-wrap;font:inherit}} .table{{overflow:auto;background:#fffefa}} td,th{{min-width:7em;padding:.45em;text-align:left;vertical-align:top;border-bottom:1px solid #e2d9c8}}
</style>
<h1>周城与苍洱婚礼服饰补采</h1><p>仅供本地研究 · 2026-12-20 · {len(selected)} 张刊载图内嵌</p>
<nav><a href="#findings">研究结论</a><a href="#plates">逐图</a><a href="#people">人物</a><a href="#sources">来源</a><a href="#cells">研究格</a><a href="#audit">增量</a><a href="#search">检索断点</a></nav>
<h2 id="findings">研究结论</h2><pre>{escape((HERE / "README.md").read_text(encoding="utf-8"))}</pre>
<h2 id="plates">逐图</h2><div class="grid">{pictures}</div>
<h2 id="people">人物</h2>{render_table(table("people.tsv", chr(9)))}
<h2 id="sources">来源</h2>{render_table(list(sources.values()))}
<h2 id="cells">研究格</h2>{render_table(table("research-cells.tsv", chr(9)))}
<h2 id="audit">逐图增量</h2>{render_table(delta)}
<h2 id="search">检索断点</h2><pre>{escape((HERE / "search.md").read_text(encoding="utf-8"))}</pre>
</html>"""
    for actual, row in zip(re.findall(r'src="data:[^,]+,([^"]+)"', report), selected):
        assert hashlib.sha256(base64.b64decode(actual, validate=True)).hexdigest() == row["sha256"]
    assert report.count('<img src="data:') == len(selected)
    (CACHE / "research-report.html").write_text(report, encoding="utf-8")
    print(f"{len(selected)} embedded originals matched SHA-256")


if __name__ == "__main__":
    main()
