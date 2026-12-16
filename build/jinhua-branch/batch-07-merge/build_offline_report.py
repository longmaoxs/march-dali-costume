# -*- coding: utf-8 -*-
"""把第七批终审帧加入离线报告；E-PJ038 明确标为研究候选、不计配额。"""
import base64
import io
import re
from html import escape
from pathlib import Path
import subprocess

BASE = Path('/Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot')
REPORT = BASE / 'build/jinhua-branch/report.html'
IMG = BASE / 'build/jinhua-branch/batch-07-merge/imgs'

frames = [
    ('E-PJ035', 'E-PJ035.webp', '入册·儿童／严格侧面',
     '2026 剑川古城二月八太子会女童',
     '事件硬锚；发布者逐字「孩童执灯，街巷焚香」是儿童档依据；整帖只取此张代表帧。',
     'https://www.xiaohongshu.com/explore/69c87d4c0000000023016461'),
    ('E-PJ036', 'E-PJ036.jpg', '入册·年龄未标／斜侧',
     '2026 太子街三名单持纸花杖妇女',
     '帧内剑阳楼、文献名邦和方志馆匾额构成地点硬证据；多主体整帧计1张，不逐人赋村籍。',
     'https://weibo.com/1672345224/QykPcrKyx'),
    ('E-PJ037', 'E-PJ037.jpg', '入册·年龄未标／正面／男性',
     '2023 剑川古城太子会男性抬八抬大轿',
     '2023 正文锚定古城，八抬大轿与“古城坐轿／沙溪骑马”礼俗判别相合；本帧无年龄文字，不把2021泛指当年龄证据。',
     'https://www.jianchuan.gov.cn/jcxrmzf/c102087/pc/content/1984299880703692800/content_1984299880703692800.html'),
    ('E-PJ038', 'E-PJ038.jpg', '研究候选·不占配额／同事件同正面',
     '2023 太子会黑包头妇女器乐队列',
     '原图复核与 E-PJ037 同事件且同为正面；每事件每视角最多1张，故撤册留研究候选，标题不称老年。',
     'https://www.jianchuan.gov.cn/jcxrmzf/c102087/pc/content/1984299880703692800/content_1984299880703692800.html'),
    ('E-PJ039', 'E-PJ039.jpg', '入册·年龄未标／正面',
     '杨银梅蓝领褂持布扎近景',
     '镇籍由 E-PJ032/033 的身份延续确立；与 E-PJ033 不同稿、不同机位，非同一构图连拍。',
     'https://www.jianchuan.gov.cn/jcxrmzf/c102087/pc/content/1984344724432064512/content_1984344724432064512.html'),
    ('E-PJ040', 'E-PJ040.jpg', '入册·部件／鞋',
     '赵怀珠家绿缎红缘绣花童鞋一排',
     '与 E-PJ034 的杨银梅托盘鞋在制作者、构图和来源上均不同，按独立 part 记录。',
     'https://www.jianchuan.gov.cn/jcxrmzf/c102087/pc/content/1984343530338881536/content_1984343530338881536.html'),
]

src = REPORT.read_text(encoding='utf-8')
summary = ('完整包复核 FAIL。18／101 张（人物 13／71、成衣部件 5／30）；可发布 0。'
           '第七批终审入册 5 张，E-PJ038 因同事件同正面仅列研究候选。')
old_summary = '完整包复核 FAIL。47 张内部图版中有 7 张合格原照，人物 4 张、部件 3 张。'
if old_summary in src:
    src = src.replace(old_summary, summary, 1)
else:
    src, n = re.subn(r'完整包复核 FAIL。.*?(?=</p>)', summary, src, count=1, flags=re.S)
    assert n == 1, 'cannot locate report summary'

cards = []
for eid, filename, status, title, basis, url in frames:
    path = IMG / filename
    info = subprocess.check_output(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', str(path)], text=True)
    width = int(re.search(r'pixelWidth: (\d+)', info).group(1))
    height = int(re.search(r'pixelHeight: (\d+)', info).group(1))
    original = f'{width}×{height}'
    mime = 'image/webp' if path.suffix.lower() == '.webp' else 'image/jpeg'
    encoded = base64.b64encode(path.read_bytes()).decode('ascii')
    rights = '摄影再版及可识别人物肖像同意未核；license=unknown，publishable=false，仅供内部研究。'
    if eid == 'E-PJ040':
        rights = '摄影再版授权未核；publishable=false，仅供内部研究。'
    cards.append(f'''<figure style="margin:0 0 22px;background:#fff;border:1px solid #d9d4c7;border-radius:12px;overflow:hidden">
<div class="image"><img src="data:{mime};base64,{encoded}" alt="{escape(title)}" width="{width}" height="{height}"></div>
<figcaption style="padding:15px 17px"><small>{eid} · {escape(status)} · 原图 {original}</small>
<h3>{escape(title)}</h3><p>{escape(basis)}</p><p class="rights">{escape(rights)}</p>
<p><a href="{escape(url)}" rel="noreferrer">原发布页</a></p></figcaption></figure>''')

section = f'''<section id="batch07m" style="background:#fffdfa;border:2px solid #b04a3a;border-radius:12px;padding:22px;margin-bottom:40px">
<h2>第七批五路合并 · 2026-12-16 终审口径</h2>
<p><strong>严格计数 18／101：人物 13、成衣/部件 5；可发布 0。</strong>人物为女性 12、男性 1；年龄为老年 7、儿童 1、未标 5。人物视角正面 6、斜侧 6、严格侧面 1；纯背面和特写仍为 0。</p>
<p>下列 6 帧均实际内嵌；其中 E-PJ038 是研究候选，不计入 18 张。本节省数字优先于报告前半部分保留的历史阶段叙述。</p>
<div class="gallery" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:18px">{''.join(cards)}</div>
</section>'''

src = re.sub(r'<section id="batch07m".*?</section>', '', src, flags=re.S)
assert '<main>' in src
src = src.replace('<main>', '<main>' + section, 1)
REPORT.write_text(src, encoding='utf-8')
print('written', REPORT)
print('embedded images', src.count('data:image'), 'figcaption', src.count('<figcaption'))
print('remote img src', len(re.findall(r'<img[^>]+src="https?://', src)))
