import json
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parents[1]
url=(HERE/"report.html").as_uri()
out={}
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",headless=True)
    for w,f in [(1280,"report-1280.png"),(390,"report-390.png")]:
        pg=b.new_page(viewport={"width":w,"height":900},device_scale_factor=1)
        pg.goto(url); pg.wait_for_timeout(300)
        m=pg.evaluate("""()=>{const im=[...document.querySelectorAll('img')];
          return {sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth,
                  sh:document.documentElement.scrollHeight,tables:document.querySelectorAll('table').length,
                  imgs:im.length,broken:im.filter(i=>!i.complete||i.naturalWidth===0).length,
                  small:im.filter(i=>i.naturalWidth>0&&i.naturalWidth<400).length}}""")
        pg.screenshot(path=str(HERE/"qc"/f),full_page=True)
        m["file"]=f; out[w]=m; pg.close()
    b.close()
print(json.dumps(out,ensure_ascii=False,indent=2))
(HERE/"qc"/"viewport.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
