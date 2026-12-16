# -*- coding: utf-8 -*-
"""第八批离线报告：嵌入候选与跨支系对照，明确不计入18张合格配额。"""
import base64
import re
import subprocess
from html import escape
from pathlib import Path

BASE = Path('/Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot')
REPORT = BASE / 'build/jinhua-branch/report.html'
RAW = BASE / 'build/jinhua-branch/batch-08/raw'
frames = [
    ('B8-A01', RAW / 'path-a/douyin-733713-cover.jpg', '县域婚礼候选·不占配额', '剑川婚礼新娘四格', '仅县级标题，公开页为JS壳；帽式待与X01分核。'),
    ('B8-C01', RAW / 'harvest-chunjie/h008.jpg', '舞台/展演候选', '春节剑阳楼少女盛装', '背景为舞台，无姓名和年龄文字；不填少女档。'),
    ('B8-C02', RAW / 'harvest-chunjie/h014.jpg', 'X01同族帽式候选', '春节非遗市集红衣妇女', '事件地点硬锚，但帽式与X01同族且属展演/市集语境。'),
    ('B8-C03', RAW / 'harvest-chunjie/h015.jpg', 'X01同族帽式候选', '春节非遗市集绿背心妇女', '挂工作证件，年龄和村籍均无逐字依据。'),
    ('B8-C06', RAW / 'harvest-chunjie/h011.jpg', '非鞋物件线索', '春节摊位两顶绣花帽', '无制作者、征集地、件号和尺寸，不进头饰配额。'),
    ('B8-L01', RAW / 'harvest-liuyi/h019.jpg', '校园舞台主持候选', '金华二小男女主持人', '正文锚金华镇，但舞台角色且无姓名/年龄，不填少年或青年。'),
    ('B8-H01', RAW / 'heqing-bride/h008.jpg', '跨支系对照·鹤庆甸南', '甸南新娘装穿衣场景', '正文逐字锚鹤庆县金墩乡，永不占金华配额。'),
    ('B8-H02', RAW / 'heqing-bride/h009.jpg', '跨支系对照·鹤庆甸南', '甸南青年女性盛装', '黑包头、彩绣袖和围腰；与金华分账。'),
    ('B8-H03', RAW / 'heqing-bride/h006.jpg', '跨支系对照·童鞋童帽', '甸南虎头帽、童鞋与围腰一组', '只作非鞋部件和儿童服饰比较，不是金华实物。'),
]

cards = []
for lid, path, status, title, note in frames:
    info = subprocess.check_output(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', str(path)], text=True)
    w = re.search(r'pixelWidth: (\d+)', info).group(1)
    h = re.search(r'pixelHeight: (\d+)', info).group(1)
    mime = 'image/png' if path.suffix.lower() == '.png' else 'image/jpeg'
    enc = base64.b64encode(path.read_bytes()).decode('ascii')
    cards.append(f'''<figure style="margin:0 0 20px;background:#fff;border:1px solid #d9d4c7;border-radius:12px;overflow:hidden">
<div class="image"><img src="data:{mime};base64,{enc}" alt="{escape(title)}" width="{w}" height="{h}"></div>
<figcaption style="padding:14px 16px"><small>{lid} · {escape(status)} · {w}×{h}</small>
<h3>{escape(title)}</h3><p>{escape(note)}</p>
<p class="rights">内部研究；license unknown / internal-only，publishable=false；不作为第八批合格照片计数。</p>
</figcaption></figure>''')

section = f'''<section id="batch08" style="background:#f7fbf8;border:2px solid #386b4d;border-radius:12px;padding:22px;margin-bottom:40px">
<h2>第八批 · 村社婚礼／青少年／非鞋部件新路径（2026-12-16）</h2>
<p><strong>本批合格照片净增 0，严格计数仍为 18／101：人物 13、部件 5；文献 7 条／独立来源 6；可发布 0。</strong>
冻结问题见 <code>acceptance-batch08/questions.frozen.yaml</code> 与 <code>answers.yaml</code>：Q05 来源增量已证，背面、少女、中年、新娘新郎和非鞋部件新增均未证。</p>
<p>两条主路径各跑两轮，另做政务村社站内补查：360 结果 A1 985 行、A2 703 行，B1 431 行、B2 500 行；政务 20 个村社词返回 1,045 条泛匹配，精读 4 篇并验 71 张新下载图。下列 9 帧均为候选或跨支系对照，不是合格入册照。</p>
<div class="gallery" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:18px">{''.join(cards)}</div>
</section>'''

src = REPORT.read_text(encoding='utf-8')
src = re.sub(r'<section id="batch08".*?</section>', '', src, flags=re.S)
assert '<main>' in src
src = src.replace('<main>', '<main>' + section, 1)
REPORT.write_text(src, encoding='utf-8')
print('images', src.count('data:image'), 'figcaptions', src.count('<figcaption'), 'remote', len(re.findall(r'<img[^>]+src="https?://', src)))
