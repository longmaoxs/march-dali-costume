from playwright.sync_api import sync_playwright
import os
H="file://"+os.path.abspath("report.html")
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome")
    for w,h,name in [(1280,900,"qa-1280.png"),(390,844,"qa-390.png")]:
        pg=b.new_page(viewport={"width":w,"height":h},device_scale_factor=2)
        pg.goto(H); pg.wait_for_timeout(400)
        pg.screenshot(path=f"verification/{name}")
        pg.screenshot(path=f"verification/{name.replace('.png','-full.png')}",full_page=True)
        print(name, pg.evaluate("document.documentElement.scrollWidth"), pg.evaluate("document.body.scrollWidth"))
        if w==390:
            # 中段
            pg.evaluate("window.scrollTo(0, document.body.scrollHeight*0.45)")
            pg.wait_for_timeout(300)
            pg.screenshot(path="verification/qa-390-b.png")
    b.close()
