#!/usr/bin/env python3
import sys, os, re, hashlib, urllib.parse, subprocess
setid, url = sys.argv[1], sys.argv[2]
outdir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'raw', setid)
os.makedirs(outdir, exist_ok=True)
htmlp = os.path.join(outdir, 'page.html')
subprocess.run(['curl','-sL','--max-time','40','-A','Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36', url, '-o', htmlp], check=False)
html = open(htmlp, 'rb').read().decode('utf-8','ignore')
base = url
cands = set()
for m in re.finditer(r'(?:data-src|data-original|data-original-src|src|imgurl)=["\']([^"\']+)["\']', html, re.I):
    u=m.group(1)
    if u.startswith('data:'): continue
    if re.search(r'(\.(jpg|jpeg|png|webp)(\?|$))|(gtimg|qpic|mmbiz|sinaimg|pstat|hdslb|doubanio|zhimg|126.net|nimg|dingyue)', u, re.I):
        cands.add(u)
for m in re.finditer(r'srcset=["\']([^"\']+)["\']', html, re.I):
    for part in m.group(1).split(','):
        u = part.strip().split(' ')[0]
        if re.search(r'\.(jpg|jpeg|png|webp)', u, re.I): cands.add(u)
urls=[]
for c in cands:
    if c.startswith('//'): c='https:'+c
    elif c.startswith('/'): c=urllib.parse.urljoin(base,c)
    if not c.startswith('http'): continue
    if 'logo' in c or 'share.jpg' in c or 'icon' in c or 'qrcode' in c: continue
    urls.append(c)
print(f'# page={url} candidates={len(urls)}')
man=[]
for i,u in enumerate(sorted(urls)):
    ext = os.path.splitext(urllib.parse.urlparse(u).path)[1].lower() or '.jpg'
    fn = f'i{i:02d}{ext}'
    p = os.path.join(outdir, fn)
    r = subprocess.run(['curl','-sL','--max-time','40','-A','Mozilla/5.0', u, '-o', p], capture_output=True)
    if os.path.exists(p) and os.path.getsize(p) > 20000:
        h = hashlib.sha256(open(p,'rb').read()).hexdigest()[:16]
        # dimensions
        dim = subprocess.run(['python3','-c',f'import sys;from PIL import Image;im=Image.open(sys.argv[1]);print(f"{{im.width}}x{{im.height}}")',p],capture_output=True,text=True).stdout.strip()
        print(f'{fn}\t{dim}\t{h}\t{u}')
        man.append((fn,dim,h,u))
    else:
        if os.path.exists(p): os.remove(p)
print(f'# kept={len(man)}')
