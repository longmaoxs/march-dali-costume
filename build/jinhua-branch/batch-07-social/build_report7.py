# -*- coding: utf-8 -*-
"""第七批离线报告：复制正式报告，修正过期计数，加建议件专区（明确未计数）。"""
import base64
import re
from html import escape
from io import BytesIO
from pathlib import Path

from PIL import Image

BASE = Path('/Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot')
SOCIAL = BASE / 'build/jinhua-branch/batch-07-social'
src = (BASE / 'build/jinhua-branch/report.html').read_text(encoding='utf-8')

# 1) 修正页头过期计数（原文停在 47 图版/7 合格）
old = '完整包复核 FAIL。47 张内部图版中有 7 张合格原照，人物 4 张、部件 3 张。'
new = '完整包复核 FAIL。56 张内部图版中有 13 张合格原照，人物 9 张、部件 4 张；第七批社交授权路线另产出 1 张建议合格待复审帧，未计入计数。'
assert old in src
src = src.replace(old, new)

# 2) 嵌入建议件
raw = SOCIAL / 'imgs/69c87d4c0000000023016461/01.webp'
im = Image.open(raw).convert('RGB')
dims = f'{im.width}×{im.height}'
im.thumbnail((1100, 1100))
buf = BytesIO()
im.save(buf, format='JPEG', quality=90)
enc = base64.b64encode(buf.getvalue()).decode()
rights = '小红书 YuYu 公开发帖；摄影再版与肖像同意未核，license=unknown，仅供内部阅览，可发布计数为 0。'
card = (
    '<section id="batch7" style="background:#fffdfa;border:2px solid #b04a3a;border-radius:12px;padding:22px;margin-bottom:40px">'
    '<h2>第七批建议合格件（待协调方 v2.9.0 复审，未计入任何计数）</h2>'
    '<p>拟号 E-PJ035 · 来源 E12（小红书 YuYu《2026剑川太子会》）· 镇/古城级文字锚点：正文逐字「2026年，二月八太子会如期而至」「太子游四门，是祈福，也是重逢」。</p>'
    '<figure style="max-width:560px;margin:0;background:#fff;border:1px solid #d9d4c7;border-radius:12px;overflow:hidden">'
    f'<div class="image"><img src="data:image/jpeg;base64,{enc}" width="{im.width}" height="{im.height}" alt="太子会盛装女童严格侧面"></div>'
    f'<figcaption style="padding:15px 17px"><small>F70（拟）· E12 · 建议合格·待复审·未计数 · {dims} · SHA d767f1bc…</small>'
    '<h3>2026 剑川古城二月八太子会盛装女童严格侧面头饰特写</h3>'
    '<p>完整侧脸、仅露单耳，严格侧面；单人主体；规则 5 年龄留空（正文仅泛称「孩童执灯」）。同帖其余 10 帧为群像/仪仗/街景，不计数。</p>'
    f'<p class="rights">{escape(rights)}</p>'
    '<p><a href="https://www.xiaohongshu.com/explore/69c87d4c0000000023016461">原帖（需登录态）</a></p></figcaption></figure></section>'
)
marker = '<main>'
assert marker in src
src = src.replace(marker, marker + card, 1)

out = SOCIAL / 'report-batch7.html'
out.write_text(src, encoding='utf-8')
print('written', out, len(src), 'bytes')
print('embedded data images:', src.count('data:image'))
print('remote img refs:', len(re.findall(r'<img[^>]+src="https?://', src)))
