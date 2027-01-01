# -*- coding: utf-8 -*-
"""双视口验收：1280 / 390 各截全页与首屏，并检横向溢出。

不依赖 playwright：直接调用本机 Google Chrome 的无头模式。
- 量溢出与页高：把页面放进指定宽度的 iframe 里量 scrollWidth / clientWidth /
  body.scrollWidth / body.scrollHeight（Chrome 无头窗口宽度有 500px 下限，窄视口
  只能靠 iframe 模拟；此前 playwright 的 viewport 也是等效做法）。
- 全页图：把「窗口高」设成量出来的页高再截图；首屏图：1280x900 / 390x844。
"""
import os, pathlib, re, subprocess, tempfile

D = os.path.dirname(os.path.abspath(__file__))
URL = pathlib.Path(D, "report", "index.html").as_uri()
OUT = os.path.join(D, "report")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SIZES = [(1280, 900, "1280"), (390, 844, "390")]

HOST = """<!doctype html><html><body style="margin:0">
<iframe id="f" src="__URL__" style="width:__W__px;height:800px;border:0"></iframe>
<script>document.getElementById('f').addEventListener('load',function(){
var d=this.contentDocument, r=d.documentElement;
document.title='PROBE|SW'+r.scrollWidth+'|CW'+r.clientWidth+'|BSW'+d.body.scrollWidth+'|H'+d.body.scrollHeight;
});</script></body></html>"""


def measure(w):
    fh = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8")
    fh.write(HOST.replace("__URL__", URL).replace("__W__", str(w)))
    fh.close()
    dom = subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
         "--allow-file-access-from-files", "--virtual-time-budget=4000",
         "--window-size=1600,1000", "--dump-dom", pathlib.Path(fh.name).as_uri()],
        capture_output=True, text=True).stdout
    os.unlink(fh.name)
    m = re.search(r"PROBE\|SW(\d+)\|CW(\d+)\|BSW(\d+)\|H(\d+)", dom)
    if not m:
        raise RuntimeError("measure failed for width %s" % w)
    return {"sw": int(m.group(1)), "cw": int(m.group(2)),
            "bsw": int(m.group(3)), "h": int(m.group(4))}


def shot(w, h, path):
    subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
         "--virtual-time-budget=3000", "--screenshot=" + path,
         "--window-size=%d,%d" % (w, h), URL],
        capture_output=True, text=True)


for w, h, tag in SIZES:
    ov = measure(w)
    flag = "OVERFLOW" if max(ov["sw"], ov["bsw"]) > ov["cw"] + 1 else "no-overflow"
    print(tag, "scrollWidth", ov["sw"], "bodyScrollWidth", ov["bsw"],
          "clientWidth", ov["cw"], "pageHeight", ov["h"], flag)
    shot(w, ov["h"], os.path.join(OUT, "view-%s.png" % tag))
    shot(w, h, os.path.join(OUT, "crop-view-%s.png" % tag))
print("done")
