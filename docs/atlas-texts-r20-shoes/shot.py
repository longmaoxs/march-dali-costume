# -*- coding: utf-8 -*-
"""1280／390 双视口验收：先量版面（溢宽、破图、表格数），再截屏。"""
import subprocess, os, sys, re, json
from PIL import Image

CH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
HERE = os.path.dirname(os.path.abspath(__file__))
ACC = os.path.join(HERE, "report", "acceptance")
os.makedirs(ACC, exist_ok=True)
PAGE = os.path.join(HERE, "report", "index.html")


def chrome(url, out, w, h):
    subprocess.run([CH, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=1", "--virtual-time-budget=6000",
                    f"--window-size={w},{h}", f"--screenshot={out}", url],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def measure(w, h):
    """量真实布局。1280 可直接量；390 受无头 Chrome 最小窗宽限制（500），
    改用 390 宽 iframe 承载，并开 --allow-file-access-from-files 让子页把结果写回父页 title。"""
    if w >= 500:
        html = open(PAGE, encoding="utf-8").read()
        probe = os.path.join(HERE, "report", f"_probe{w}.html")
        js = """<script>window.addEventListener('load',()=>{
          const de=document.documentElement, imgs=[...document.images];
          document.title=JSON.stringify({viewport:%d,scrollWidth:de.scrollWidth,
            clientWidth:de.clientWidth,scrollHeight:de.scrollHeight,
            overflowX:de.scrollWidth>de.clientWidth+1,
            tables:document.querySelectorAll('table').length,
            rows:document.querySelectorAll('tr').length,
            images:imgs.length,
            brokenImages:imgs.filter(i=>i.complete&&i.naturalWidth===0).length});});</script>""" % w
        open(probe, "w", encoding="utf-8").write(html.replace("</html>", js + "</html>"))
        r = subprocess.run([CH, "--headless=new", "--disable-gpu", "--virtual-time-budget=6000",
                            f"--window-size={w},{h}", "--dump-dom", "file://" + probe],
                           capture_output=True, text=True)
        os.remove(probe)
    else:
        inner = os.path.join(HERE, "report", f"_inner{w}.html")
        html = open(PAGE, encoding="utf-8").read()
        js = """<script>window.addEventListener('load',()=>{
          const de=document.documentElement, imgs=[...document.images];
          parent.document.title=JSON.stringify({viewport:%d,scrollWidth:de.scrollWidth,
            clientWidth:de.clientWidth,scrollHeight:de.scrollHeight,
            overflowX:de.scrollWidth>de.clientWidth+1,
            tables:document.querySelectorAll('table').length,
            rows:document.querySelectorAll('tr').length,
            images:imgs.length,
            brokenImages:imgs.filter(i=>i.complete&&i.naturalWidth===0).length});});</script>""" % w
        open(inner, "w", encoding="utf-8").write(html.replace("</html>", js + "</html>"))
        probe = os.path.join(HERE, "report", f"_probe{w}.html")
        open(probe, "w", encoding="utf-8").write(
            f'<!doctype html><meta charset=utf-8><title>pending</title><body style="margin:0">'
            f'<iframe src="_inner{w}.html" style="width:{w}px;height:{h}px;border:0"></iframe>')
        r = subprocess.run([CH, "--headless=new", "--disable-gpu", "--allow-file-access-from-files",
                            "--virtual-time-budget=8000", "--window-size=1400,1000",
                            "--dump-dom", "file://" + probe],
                           capture_output=True, text=True)
        os.remove(probe)
        os.remove(inner)
    m = re.search(r"<title>(\{.*?\})</title>", r.stdout, re.S)
    if not m:
        sys.exit(f"{w} 视口测量失败")
    return json.loads(m.group(1))


res = {}
for w, full_h in ((1280, 16000), (390, 24000)):
    res[w] = measure(w, full_h)
    print(w, res[w])

# ---- 截屏
full = os.path.join(ACC, "_full1280.png")
chrome("file://" + PAGE, full, 1280, 16000)
im = Image.open(full)
H = im.size[1]
print("1280 full", im.size)
im.crop((0, 0, 1280, 1500)).save(os.path.join(ACC, "1280.png"))
im.crop((0, 1500, 1280, 3000)).save(os.path.join(ACC, "1280-b.png"))
im.crop((0, 3000, 1280, 4500)).save(os.path.join(ACC, "1280-tables.png"))
im.crop((0, 4500, 1280, 6000)).save(os.path.join(ACC, "1280-forms.png"))
im.crop((0, 6000, 1280, 7500)).save(os.path.join(ACC, "1280-craft.png"))

wrap = os.path.join(ACC, "_wrap390.html")
open(wrap, "w", encoding="utf-8").write(
    '<!doctype html><meta charset=utf-8><body style="margin:0;background:#faf8f4">'
    '<iframe src="../index.html" style="width:390px;height:24000px;border:0;display:block"></iframe>')
out390 = os.path.join(ACC, "_full390.png")
chrome("file://" + wrap, out390, 390, 24000)
im2 = Image.open(out390)
print("390 full", im2.size)
im2.crop((0, 0, 390, 1500)).save(os.path.join(ACC, "390.png"))
im2.crop((0, 1500, 390, 3000)).save(os.path.join(ACC, "390-b.png"))
im2.crop((0, 3000, 390, 4500)).save(os.path.join(ACC, "390-tables.png"))
im2.crop((0, 4500, 390, 6000)).save(os.path.join(ACC, "390-forms.png"))

for f in ["_full1280.png", "_full390.png", "_wrap390.html"]:
    p = os.path.join(ACC, f)
    if os.path.exists(p):
        os.remove(p)

json.dump(res, open(os.path.join(ACC, "measure.json"), "w"), ensure_ascii=False, indent=1)
print("saved:", sorted(os.listdir(ACC)))
