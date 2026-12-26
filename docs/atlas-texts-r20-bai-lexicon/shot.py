import subprocess, os, struct
from PIL import Image
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
HERE=os.path.dirname(os.path.abspath(__file__))
ACC=os.path.join(HERE,"report","acceptance")
os.makedirs(ACC,exist_ok=True)

def chrome(url,out,w,h):
    subprocess.run([CH,"--headless=new","--disable-gpu","--hide-scrollbars",
        "--force-device-scale-factor=1","--virtual-time-budget=4000",
        f"--window-size={w},{h}",f"--screenshot={out}",url],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# 全页高度足够，再裁两条
url="file://"+os.path.join(HERE,"report","index.html")
full=os.path.join(ACC,"_full1280.png")
chrome(url, full, 1280, 5200)
im=Image.open(full); print("full", im.size)
im.crop((0,0,1280,1500)).save(os.path.join(ACC,"1280.png"))
im.crop((0,1500,1280,3000)).save(os.path.join(ACC,"1280-b.png"))
# 表格区靠后，取中下段
im.crop((0,2300,1280,3800)).save(os.path.join(ACC,"1280-tables.png"))

# 390 视口：用 390 宽 iframe 承载，避免 macOS 窗口最小宽度
wrap=os.path.join(ACC,"_wrap390.html")
open(wrap,"w").write(
 '<!doctype html><meta charset=utf-8><body style="margin:0;background:#faf8f4">'
 '<iframe src="../index.html" style="width:390px;height:9000px;border:0;display:block"></iframe>')
out390=os.path.join(ACC,"_full390.png")
chrome("file://"+wrap, out390, 390, 5200)
im2=Image.open(out390); print("full390", im2.size)
im2.crop((0,0,390,1500)).save(os.path.join(ACC,"390.png"))
im2.crop((0,2600,390,4100)).save(os.path.join(ACC,"390-tables.png"))
for f in ["_full1280.png","_full390.png","_wrap390.html"]:
    p=os.path.join(ACC,f)
    if os.path.exists(p): os.remove(p)
print(sorted(os.listdir(ACC)))
