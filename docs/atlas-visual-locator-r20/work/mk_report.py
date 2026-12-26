# -*- coding: utf-8 -*-
import csv, os, html
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A=list(csv.DictReader(open(os.path.join(BASE,'locator-audit.csv'),encoding='utf-8')))
Q=list(csv.DictReader(open(os.path.join(BASE,'ocr-quotes.csv'),encoding='utf-8')))
def img_for(q):
    p=q['img']
    if not p.startswith('raw/'): return ''
    f=os.path.join(BASE,'report','img', p.replace('/','_').rsplit('.',1)[0]+'.png')
    j=os.path.join(BASE,'report','img', p.replace('/','_'))
    for cand in (f,j):
        if os.path.exists(cand): return os.path.relpath(cand, os.path.join(BASE,'report'))
    return ''
rows=''.join(f"<tr><td>{html.escape(a['cell_id'])}</td><td>{html.escape(a['village'])}</td><td>{html.escape(a['occasion'])}</td><td>{html.escape(a['image_px_recorded'])}</td><td>{html.escape(a['reopened_state'])}</td><td>{html.escape(a['readable_text'])}</td><td><span class='lv lv{'1' if a['proof_level']=='直接证明' else '2' if a['proof_level']=='间接证明' else '3'}'>{a['proof_level']}</span></td><td>{a['occasion_match']}</td><td>{a['px_gate_ok']}</td><td>{a['booked']}</td></tr>" for a in A)
qblocks=''
for q in Q:
    im=img_for(q)
    imtag=f"<figure><img src='{im}' alt='{html.escape(q['qid'])}'/><figcaption>{html.escape(q['img'])} · 框 {html.escape(q['bbox'])}</figcaption></figure>" if im else "<figure class='noimg'>原图未入报告</figure>"
    qblocks+=f"<article class='q'><header><b>{q['qid']}</b><span class='cls'>{html.escape(q['cls'])}</span><span class='lv lv{'1' if q['proof']=='直接证明' else '2' if q['proof']=='间接证明' else '3'}'>{q['proof']}</span></header>{imtag}<blockquote>{html.escape(q['text'])}</blockquote><p class='how'>读法：{html.escape(q['how'])}</p><p class='note'>{html.escape(q['note'])}</p><p class='cells'>格：{html.escape(q['cell_id'])}</p></article>"
doc=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>标识取证 · 57 格</title><style>
:root{{--ink:#1b1b1f;--mut:#6b6b75;--line:#e4e2dc;--bg:#faf9f6;--acc:#8c1d1d}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.65 -apple-system,"PingFang SC","Noto Sans SC",sans-serif}}
.wrap{{max-width:1180px;margin:0 auto;padding:40px 24px 64px}}
h1{{font-size:30px;line-height:1.25;margin:0 0 8px;letter-spacing:.5px}}
.sub{{color:var(--mut);font-size:14px;margin:0 0 28px}}
.stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:0 0 12px}}
.stat{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px 16px}}
.stat b{{display:block;font-size:28px;line-height:1.1}} .stat span{{color:var(--mut);font-size:12px}}
.key{{border-left:3px solid var(--acc);background:#fff;padding:14px 18px;margin:18px 0 34px}}
h2{{font-size:20px;margin:38px 0 12px;padding-bottom:8px;border-bottom:1px solid var(--line)}}
h3{{font-size:15px;margin:22px 0 8px;color:var(--mut)}}
p{{margin:8px 0}}
.lv{{display:inline-block;padding:1px 7px;border-radius:4px;font-size:12px;white-space:nowrap}}
.lv1{{background:#e7f3ea;color:#1f6b3a}} .lv2{{background:#fdf1dc;color:#8a5a12}} .lv3{{background:#f2f2f4;color:#666}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}
.q{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px;margin:0;display:flex;flex-direction:column}}
.q header{{display:flex;align-items:center;gap:8px;font-size:13px;margin-bottom:8px}}
.q .cls{{color:var(--mut);font-size:12px}}
figure{{margin:0 0 8px;background:#f6f4ef;border-radius:6px;overflow:hidden}}
figure img{{width:100%;display:block}}
figcaption{{font-size:11px;color:var(--mut);padding:5px 7px;word-break:break-all}}
figure.noimg{{padding:28px 8px;text-align:center;color:var(--mut);font-size:12px}}
blockquote{{margin:0;font-size:18px;font-weight:600;letter-spacing:.5px;padding:6px 0}}
.q .how,.q .note,.q .cells{{font-size:12px;color:var(--mut);margin:4px 0}}
table{{width:100%;border-collapse:collapse;font-size:12px;background:#fff}}
th,td{{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}}
th{{background:#f3f1ea;position:sticky;top:0}}
.tw{{overflow:auto;max-height:560px;border:1px solid var(--line);border-radius:8px}}
footer{{margin-top:30px;color:var(--mut);font-size:12px}}
@media(max-width:900px){{.grid{{grid-template-columns:1fr 1fr}}.stats{{grid-template-columns:repeat(2,1fr)}}}}
@media(max-width:520px){{.wrap{{padding:24px 14px 48px}}.grid{{grid-template-columns:1fr}}h1{{font-size:24px}}table{{font-size:11px}}}}
</style></head><body><div class="wrap">
<h1>标识取证：57 格里，照片上的字能不能证明村籍</h1>
<p class="sub">atlas-visual-locator-r20 · 2026-12-26 · 上游 closure-exec / no-source.csv · image_no_caption 57 格</p>
<div class="stats">
<div class="stat"><b>57</b><span>待救格</span></div>
<div class="stat"><b>51</b><span>重开（含 6 格替代版）</span></div>
<div class="stat"><b>11</b><span>读到现场文字</span></div>
<div class="stat"><b>0</b><span>入账 · 救回率 0.0%</span></div>
</div>
<div class="key"><b>结论：靠画面内文字，一格也没救回来。</b><br>
直接证明找到 1 处（海印「以火之名 齐聚海印」），但画面是火把节，格是日常/劳作/其他明注，对不上格；间接 4 处（上关市场牌坊、挖色镇旗与背心、大城崇福禅寺匾、萂村大营镇横幅）；其余 40 格抄不出落村的字。找到字 ≠ 救回格。</div>
<h2>一、读到的字，逐个摊开</h2>
<p>每条给原文、原图像素框、读法。截图界面文字与非汉字符号也一并列出，因为"看起来有字"恰恰是最容易误判的地方。</p>
<div class="grid">{qblocks}</div>
<h2>二、57 格逐格台账</h2>
<p>重开状态 O=已重开原图、O-part=只能取到低于原记录的压缩版、O-sub=同题替代版、U=未取得。入账全部为 no。</p>
<div class="tw"><table><thead><tr><th>格</th><th>村</th><th>场合</th><th>原记录像素</th><th>重开</th><th>可读文字</th><th>判定</th><th>对格</th><th>≥400</th><th>入账</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>三、为什么救不回来</h2>
<p><b>1. 牌子不进镜头。</b>人群、服饰、仪式、宴席的近景，村名牌和门牌在景框之外。</p>
<p><b>2. 镜头里的字是"上一层"的。</b>市场牌坊写「上关」、背心写「大理市挖色镇」、横幅写「欢度2026年火把节」、庙额写「崇福禅寺」——都能读，都不落村。</p>
<p><b>3. 能落村的字，场合不对格。</b>海印背景板是硬证据，画面却是火把节。</p>
<p><b>4. 有的"字"不是字。</b>七宣寨门横枋是彝族纹样符号；西城尾是 App 截图文字；桃源那张展板写「周城村」，是反证。</p>
<p><b>5. 有的图本来就不到 400px。</b>古生 660×256、文兴 553×312、三河 640×382、新华/天池 360×240。</p>
<h2>四、边界</h2>
<p>本轮只认画面里的字。不许用建筑风格、地形、植被、服饰形制推断村籍——三坊一照壁、苍洱岸线、甸南型服饰都只能定片区，不能定村。抄不出字，就写不能证明。</p>
<footer>净新口径 · strict=0 · publishable=0 · 仅用 evidence_grade A/B/C · 400px 门槛未放宽 · 不推送/不联系机构/不登录/不绕墙 · 仅公开页引用，不转载整图</footer>
</div></body></html>"""
open(os.path.join(BASE,'report','index.html'),'w',encoding='utf-8').write(doc)
print('ok',len(doc))
