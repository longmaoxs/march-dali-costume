from playwright.sync_api import sync_playwright
import os
base=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
url='file://'+os.path.join(base,'report','index.html')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
    for w,h,name in [(1280,900,'report-1280.png'),(390,844,'report-390.png')]:
        pg=b.new_page(viewport={'width':w,'height':h},device_scale_factor=2 if w==390 else 1)
        pg.goto(url); pg.wait_for_timeout(800)
        pg.screenshot(path=os.path.join(base,'report','acceptance',name),full_page=True)
        # overflow check
        m=pg.evaluate("()=>({docW:document.documentElement.scrollWidth,winW:window.innerWidth})")
        print(name,m)
        pg.close()
    b.close()
