#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Viewport harness for the offline report.

Chrome headless refuses window widths below 500px, so the report is loaded inside
an iframe of an exact CSS width (390 / 1280) and measured from the parent frame.
Checks horizontal overflow, broken images, element counts; writes viewport-check.json
and screenshots into report/.
"""
import json, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
REPORT = os.path.join(HERE, "report", "atlas-collection-r18-dali-south-east.html")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

TEMPLATE = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;padding:0;background:#ddd}}
iframe{{border:0;display:block;background:#fff}}
</style></head><body>
<iframe id="f" src="{src}" width="{w}" height="{h}"></iframe>
<script>
const W = {w};
const SCROLL_JS = {scroll};
document.getElementById('f').addEventListener('load', () => {{
  const d = document.getElementById('f').contentDocument;
  const win = d.defaultView;
  if (SCROLL_JS) {{ try {{ new Function('d','win',SCROLL_JS)(d, win); }} catch (e) {{}} }}
  const over = [];
  d.querySelectorAll('*').forEach(el => {{
    const r = el.getBoundingClientRect();
    if (r.right > win.innerWidth + 1 && !el.closest('.scroll')) {{
      over.push(el.tagName + (el.className ? '.' + String(el.className).split(' ')[0] : '') + ':' + Math.round(r.right));
    }}
  }});
  const scrollables = [...d.querySelectorAll('.scroll')].map(e => ({{
    w: Math.round(e.getBoundingClientRect().width),
    sw: e.scrollWidth,
    overflow: e.scrollWidth > Math.round(e.getBoundingClientRect().width) + 1
  }}));
  const res = {{
    frame_width: W,
    innerWidth: win.innerWidth,
    docScrollWidth: d.documentElement.scrollWidth,
    horizontal_overflow_px: Math.max(0, d.documentElement.scrollWidth - win.innerWidth),
    overflowing_outside_scroll_containers: over.slice(0, 8),
    overflow_count: over.length,
    scroll_containers: scrollables,
    cards: d.querySelectorAll('.card').length,
    tables: d.querySelectorAll('table').length,
    imgs_broken: [...d.images].filter(i => !i.complete || i.naturalWidth === 0).length,
    doc_height: d.documentElement.scrollHeight
  }};
  document.title = 'RESULT ' + JSON.stringify(res);
}});
</script></body></html>"""


def build(path, width, height, scroll_js=None):
    html = TEMPLATE.format(src="file://" + REPORT, w=width, h=height,
                           scroll=json.dumps(scroll_js))
    open(path, "w", encoding="utf-8").write(html)


def chrome(args):
    return subprocess.run([CHROME, "--headless=new", "--disable-gpu",
                           "--allow-file-access-from-files",
                           "--virtual-time-budget=20000"] + args,
                          capture_output=True, text=True).stdout


def measure(width, height=1000):
    path = f"/tmp/r18_harness_{width}.html"
    build(path, width, height)
    out = chrome([f"--window-size={max(width, 560)},1600", "--dump-dom", f"file://{path}"])
    i = out.find("<title>RESULT ")
    if i < 0:
        return None
    j = out.find("</title>", i)
    return json.loads(out[i + len("<title>RESULT "):j].strip())


def shot(width, out_path, scroll_js=None, height=2400):
    path = f"/tmp/r18_shot_{width}_{os.path.basename(out_path)}.html"
    build(path, width, height, scroll_js)
    chrome(["--hide-scrollbars", f"--window-size={max(width, 560)},{height + 40}",
            f"--screenshot={out_path}", f"file://{path}"])


if __name__ == "__main__":
    res = {}
    for w in (1280, 390):
        res[w] = measure(w)
    shot(1280, os.path.join(HERE, "report", "shot-1280.png"), height=2200)
    shot(390, os.path.join(HERE, "report", "shot-390.png"), height=2000)
    shot(390, os.path.join(HERE, "report", "shot-390-cards.png"), height=2000,
         scroll_js="d.querySelectorAll('.card')[0].scrollIntoView();")
    shot(390, os.path.join(HERE, "report", "shot-390-sources.png"), height=2000,
         scroll_js="d.querySelectorAll('h2')[2].scrollIntoView();")
    with open(os.path.join(HERE, "report", "viewport-check.json"), "w") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps(res, ensure_ascii=False, indent=2))
