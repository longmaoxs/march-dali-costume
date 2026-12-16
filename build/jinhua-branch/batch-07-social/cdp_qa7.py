# -*- coding: utf-8 -*-
"""第七批 CDP 自检：file:// 打开离线报告，双视口核全解码/0远程/无横向溢出。stdlib only。"""
import base64
import json
import os
import socket
import struct
import subprocess
import sys
import time
import urllib.parse
from http.client import HTTPConnection

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
URL = 'file:///Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot/build/jinhua-branch/batch-07-social/report-batch7.html'


def ws_connect(url):
    u = urllib.parse.urlparse(url)
    sock = socket.create_connection((u.hostname, u.port), timeout=5)
    sock.settimeout(5)
    key = base64.b64encode(os.urandom(16)).decode()
    target = u.path + (('?' + u.query) if u.query else '')
    req = (f'GET {target} HTTP/1.1\r\nHost: {u.hostname}:{u.port}\r\nUpgrade: websocket\r\n'
           f'Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n')
    sock.sendall(req.encode())
    resp = b''
    while b'\r\n\r\n' not in resp:
        resp += sock.recv(4096)
    if b' 101 ' not in resp.split(b'\r\n')[0]:
        raise RuntimeError('ws handshake failed')
    return sock


def ws_send(sock, payload):
    data = payload.encode()
    header = bytearray([0x81])
    mask = os.urandom(4)
    n = len(data)
    if n < 126:
        header.append(0x80 | n)
    elif n < 65536:
        header.append(0x80 | 126)
        header += struct.pack('!H', n)
    else:
        header.append(0x80 | 127)
        header += struct.pack('!Q', n)
    header += mask
    sock.sendall(bytes(header) + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))


def ws_recv(sock):
    head = sock.recv(2)
    if len(head) < 2:
        return None
    b1, b2 = head
    n = b2 & 0x7F
    if n == 126:
        n = struct.unpack('!H', sock.recv(2))[0]
    elif n == 127:
        n = struct.unpack('!Q', sock.recv(8))[0]
    buf = b''
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            return None
        buf += chunk
    if b1 & 0x0F == 8:
        return None
    return buf


def run(width, height):
    port = 9344 + width % 100
    profile = tempfile.mkdtemp(prefix='chrome-qa7-')
    proc = subprocess.Popen([
        CHROME, '--headless=new', '--disable-gpu', '--no-sandbox',
        f'--remote-debugging-port={port}', f'--user-data-dir={profile}',
        f'--window-size={width},{height}', 'about:blank'],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        targets = None
        for _ in range(50):
            try:
                conn = HTTPConnection('127.0.0.1', port, timeout=2)
                conn.request('GET', '/json')
                targets = json.loads(conn.getresponse().read())
                break
            except OSError:
                time.sleep(0.3)
        page = next(t for t in targets if t['type'] == 'page')
        sock = ws_connect(page['webSocketDebuggerUrl'])
        counter = 0

        def call(method, params=None):
            nonlocal counter
            counter += 1
            ws_send(sock, json.dumps({'id': counter, 'method': method, 'params': params or {}}))
            while True:
                msg = json.loads(ws_recv(sock))
                if msg.get('id') == counter:
                    return msg

        call('Page.enable')
        call('Emulation.setDeviceMetricsOverride', {
            'width': width, 'height': height, 'deviceScaleFactor': 1,
            'mobile': width < 600,
        })
        call('Page.navigate', {'url': URL})
        time.sleep(5.0)
        expr = '''(function(){const im=[...document.images];
        return JSON.stringify({viewport: window.innerWidth,
          count: im.length,
          valid: im.filter(i=>i.complete&&i.naturalWidth>0).length,
          remote: im.filter(i=>!i.src.startsWith('data:')).length,
          captions: document.querySelectorAll('figcaption').length,
          batch7: !!document.querySelector('#batch7'),
          scrollW: document.documentElement.scrollWidth,
          clientW: document.documentElement.clientWidth,
          overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
          ready: document.readyState});})()'''
        result = None
        for _ in range(6):
            result = call('Runtime.evaluate', {'expression': expr, 'returnByValue': True})
            value = result['result'].get('result', {}).get('value')
            if value and json.loads(value)['count']:
                break
            time.sleep(1.5)
        return json.loads(result['result']['result']['value'])
    finally:
        proc.kill()


if __name__ == '__main__':
    import tempfile
    out = {}
    for w, h in ((1400, 1000), (390, 844)):
        out[f'{w}x{h}'] = run(w, h)
    print(json.dumps(out, ensure_ascii=False, indent=1))
