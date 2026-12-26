#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Capture 4 acceptance screenshots (1280 / 390, top / tables) via CDP."""
import json, os, subprocess, time, urllib.request, base64
import websocket

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HTML = "file://" + os.path.join(BASE, "report", "index.html")
CH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PORT = 9334


def wait_ws():
    for _ in range(80):
        try:
            return json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/version", timeout=1))["webSocketDebuggerUrl"]
        except Exception:
            time.sleep(0.3)
    raise SystemExit("devtools not ready")


proc = subprocess.Popen([CH, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                         f"--remote-debugging-port={PORT}", "--user-data-dir=/tmp/cdp-prof2",
                         "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
ws = websocket.create_connection(wait_ws(), timeout=40)
_id = [0]


def cmd(method, params=None, sid=None):
    _id[0] += 1
    m = {"id": _id[0], "method": method, "params": params or {}}
    if sid:
        m["sessionId"] = sid
    ws.send(json.dumps(m))
    while True:
        r = json.loads(ws.recv())
        if r.get("id") == _id[0]:
            return r


tgt = cmd("Target.createTarget", {"url": "about:blank"})["result"]["targetId"]
sid = cmd("Target.attachToTarget", {"targetId": tgt, "flatten": True})["result"]["sessionId"]
cmd("Page.enable", {}, sid)
cmd("Runtime.enable", {}, sid)

SHOTS = [("v1280-top", 1280, 900, 1, False, 0),
         ("v1280-tables", 1280, 900, 1, False, -1),
         ("v390-top", 390, 844, 2, True, 0),
         ("v390-tables", 390, 844, 2, True, -1)]

for name, w, h, dsf, mobile, off in SHOTS:
    cmd("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": dsf, "mobile": mobile}, sid)
    cmd("Page.navigate", {"url": HTML}, sid)
    time.sleep(2.2)
    y = 0
    if off == -1:
        r = cmd("Runtime.evaluate", {"expression": "document.querySelector('#gaps').getBoundingClientRect().top + window.scrollY - 8",
                                     "returnByValue": True}, sid)
        y = max(0, r["result"]["result"]["value"])
    res = cmd("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": True,
                                         "clip": {"x": 0, "y": y, "width": w, "height": h, "scale": 1}}, sid)
    out = os.path.join(BASE, "report", "acceptance", name + ".png")
    open(out, "wb").write(base64.b64decode(res["result"]["data"]))
    print(name, w, h, "dsf", dsf, "y", round(y), "->", os.path.getsize(out) // 1024, "KB")

proc.terminate()
