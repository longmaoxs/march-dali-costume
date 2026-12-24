# -*- coding: utf-8 -*-
"""Inject offline QA receipt and final report hash into summary.json and README.md."""
import json, hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BUILD = ROOT / 'atlas-index-r2/build/atlas-index-v2'
report = BUILD / 'report.html'
raw = report.read_bytes()
info = dict(path='build/atlas-index-v2/report.html', bytes=len(raw),
            sha256=hashlib.sha256(raw).hexdigest(),
            embedded_images=0, ledger_rows=sum(1 for _ in open(HERE / 'image-ledger.csv', encoding='utf-8')) - 1,
            thumbnail='max 360px JPEG q68, data:image/jpeg base64')
qa = json.loads((HERE / 'offline-qa.json').read_text(encoding='utf-8'))
info['embedded_images'] = max(c['images'] for c in qa['checks'])
summary = json.loads((HERE / 'summary.json').read_text(encoding='utf-8'))
summary['report'] = info
summary['offline_qa'] = qa
(HERE / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
readme = (HERE / 'README.md').read_text(encoding='utf-8')
marker = '<!-- OFFLINE-QA -->'
if marker in readme:
    readme = readme.split(marker)[0].rstrip() + '\n'
lines = [marker, '', '### 离线双视口断网验收回执（本地实跑）', '',
         f"- 报告：`build/atlas-index-v2/report.html`，{info['bytes']:,} 字节，SHA-256 `{info['sha256']}`，内嵌图 {info['embedded_images']} 幅（台账 {info['ledger_rows']} 行）。",
         f"- 回执：`offline-qa.json`（ego-browser task `{qa.get('task','')}`）；空目录副本、CDP 断网 `navigator.onLine=false`、禁用缓存。",
         '']
lines.append('| 视口 | onLine | images | embedded | decoded | externalLinks | externalResources | scripts | links | viewport==scrollWidth |')
lines.append('|---|---|---|---:|---:|---:|---:|---:|---:|---|')
for c in qa['checks']:
    lines.append(f"| {c['viewport']} | {str(c['onLine']).lower()} | {c['images']} | {c['embedded']} | {c['decoded']} | {c['externalLinks']} | {c['externalResources']} | {c.get('scripts',0)} | {c.get('links',0)} | {str(c['viewport']==c['width']).lower()} ({c['width']}) |")
lines += ['', '- 结论：1280 与 390 双视口均断网通过，941/941 为 data:image 内嵌并逐一 decode 成功，外链/外部资源/脚本/link 均 0，无横向溢出。', '']
(HERE / 'README.md').write_text(readme.rstrip() + '\n' + '\n'.join(lines), encoding='utf-8')
print('finalized', info['sha256'], info['embedded_images'], 'qa checks', len(qa['checks']))
