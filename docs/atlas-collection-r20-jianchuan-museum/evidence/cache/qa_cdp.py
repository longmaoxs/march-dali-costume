#!/usr/bin/env python3
"""用 CDP（原生 socket 实现 WebSocket）做断网双视口验收：
390 / 1280 两个真实 CSS 视口，强制 Emulation.setDeviceMetricsOverride，
读取页面内联自检（横向溢出 / 外链资源 / 内嵌图数量），并截图存证。
"""
import base64, json, os, socket, struct, subprocess, sys, time, urllib.request, hashlib, random

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PORT = 9333
DOC = os.path.abspath(sys.argv[1])
OUT = os.path.abspath(sys.argv[2])
os.makedirs(OUT, exist_ok=True)

ud = f"/tmp/cr12cdp-{int(time.time())}"
proc = subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", "--no-first-run",
                         "--no-default-browser-check", f"--user-data-dir={ud}",
                         f"--remote-debugging-port={PORT}",
                         # 模拟断网：所有域名解析到本机黑洞，外部资源必然取不到
                         '--host-resolver-rules=MAP * 127.0.0.1',
                         "about:blank"],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def targets():
    for _ in range(60):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/list", timeout=2) as r:
                return json.loads(r.read())
        except Exception:
            time.sleep(0.3)
    raise SystemExit("chrome 未就绪")

def ws_connect(url):
    _, rest = url.split("://", 1)
    hostport, path = rest.split("/", 1)
    host, port = hostport.split(":")
    s = socket.create_connection((host, int(port)), timeout=10)
    key = base64.b64encode(os.urandom(16)).decode()
    req = (f"GET /{path} HTTP/1.1\r\nHost: {hostport}\r\nUpgrade: websocket\r\n"
           f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n")
    s.sendall(req.encode())
    buf = b""
    while b"\r\n\r\n" not in buf:
        buf += s.recv(4096)
    assert b"101" in buf.split(b"\r\n")[0], buf[:80]
    return s

def send(s, obj):
    data = json.dumps(obj).encode()
    mask = os.urandom(4)
    n = len(data)
    hdr = b"\x81"
    if n < 126: hdr += bytes([0x80 | n])
    elif n < 65536: hdr += bytes([0x80 | 126]) + struct.pack(">H", n)
    else: hdr += bytes([0x80 | 127]) + struct.pack(">Q", n)
    s.sendall(hdr + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

def recv_exact(s, n):
    b = b""
    while len(b) < n:
        c = s.recv(n - len(b))
        if not c: raise IOError("closed")
        b += c
    return b

def recv(s):
    h = recv_exact(s, 2)
    ln = h[1] & 0x7F
    if ln == 126: ln = struct.unpack(">H", recv_exact(s, 2))[0]
    elif ln == 127: ln = struct.unpack(">Q", recv_exact(s, 8))[0]
    payload = recv_exact(s, ln)
    return json.loads(payload)

tgt = [t for t in targets() if t["type"] == "page"][0]
s = ws_connect(tgt["webSocketDebuggerUrl"])
_id = 0
def cmd(method, params=None):
    global _id
    _id += 1
    send(s, {"id": _id, "method": method, "params": params or {}})
    while True:
        m = recv(s)
        if m.get("id") == _id:
            if "error" in m: raise RuntimeError(m["error"])
            return m.get("result", {})

cmd("Page.enable")
cmd("Runtime.enable")
for width, height, tag in [(390, 844, "w390"), (1280, 900, "w1280")]:
    cmd("Emulation.setDeviceMetricsOverride",
        {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": width < 600})
    cmd("Page.navigate", {"url": "file://" + DOC})
    time.sleep(2.5)
    res = cmd("Runtime.evaluate", {"expression":
        "document.getElementById('selfcheck').textContent", "returnByValue": True})
    shot = cmd("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": True})
    png = base64.b64decode(shot["data"])
    open(os.path.join(OUT, f"report-{tag}.png"), "wb").write(png)
    print(f"[{tag}] {res['result']['value']} | screenshot {len(png)//1024}KB "
          f"sha256={hashlib.sha256(png).hexdigest()[:12]}")

# 顺带验证：断网下若强行请求外链会失败（证明 host-resolver 生效）
r = cmd("Runtime.evaluate", {"expression":
    "fetch('https://example.com/').then(r=>'OK '+r.status).catch(e=>'FAIL '+e.message)",
    "awaitPromise": True, "returnByValue": True})
print("[offline-probe]", r["result"]["value"])

proc.terminate()
