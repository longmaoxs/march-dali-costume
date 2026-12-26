#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import csv, html, os
from PIL import Image

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TH = os.path.join(R, 'report', 'thumbs')
os.makedirs(TH, exist_ok=True)

def rows(name):
    with open(os.path.join(R, name), encoding='utf-8') as f:
        return list(csv.DictReader(f))

ep = rows('exhibit-photos.csv'); lb = rows('labels.csv'); un = rows('unusable.csv')
zn = rows('zones.csv'); mr = rows('museum-report.csv')

# thumbs
for r in ep:
    src = os.path.join(R, r['file'])
    out = os.path.join(TH, r['frame_id'].lower() + '.jpg')
    im = Image.open(src).convert('RGB'); im.thumbnail((760, 760), Image.LANCZOS); im.save(out, quality=86)

unp = {'U01': 'evidence/frames/U_w07_dup4tai.jpg', 'U02': 'evidence/frames/U_w08_reflect.jpg',
       'U03': 'evidence/frames/U_a3_floor2_zone.jpg'}
for k, v in unp.items():
    p = os.path.join(R, v)
    if os.path.exists(p):
        im = Image.open(p).convert('RGB'); im.thumbnail((760, 760), Image.LANCZOS)
        im.save(os.path.join(TH, k.lower() + '.jpg'), quality=84)

CSS = """
:root{--ink:#1d1d1f;--sub:#6b6b70;--line:#e5e5ea;--bg:#fafafa}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.7 -apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif}
header{padding:38px 28px 22px;background:#fff;border-bottom:1px solid var(--line)}
h1{margin:0 0 8px;font-size:26px;letter-spacing:.4px}
.sub{color:var(--sub);font-size:14px}
.stats{display:flex;gap:22px;flex-wrap:wrap;margin-top:18px}
.stat b{display:block;font-size:24px;line-height:1.2}
.stat span{color:var(--sub);font-size:12.5px}
main{padding:20px 28px 56px}
h2{font-size:18px;margin:34px 0 12px;padding-bottom:7px;border-bottom:1px solid var(--line)}
h2 .n{font-size:13px;color:var(--sub);font-weight:400;margin-left:10px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:16px}
figure{margin:0;background:#fff;border:1px solid var(--line);border-radius:10px;overflow:hidden}
figure img{width:100%;height:200px;object-fit:cover;display:block;background:#eee}
figcaption{padding:9px 11px 13px;font-size:12.5px;line-height:1.6;color:#333}
figcaption b{font-size:13px}
.v{color:var(--sub)}
.g{display:inline-block;margin-top:6px;padding:1px 8px;border-radius:9px;font-size:11.5px;color:#fff;background:#8a8a8f}
.g.gB{background:#2f6f4f}.g.gX{background:#8a2f2f}
table{width:100%;border-collapse:collapse;font-size:13px;background:#fff;margin:8px 0 4px}
th,td{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
th{background:#f2f2f4;font-weight:600}
.wrap{overflow-x:auto}
.note{background:#fff;border:1px solid var(--line);border-left:3px solid #2f6f4f;padding:10px 14px;font-size:13.5px;border-radius:6px;margin:14px 0}
footer{padding:26px 28px 56px;color:var(--sub);font-size:12.5px;border-top:1px solid var(--line)}
html,body{max-width:100%;overflow-x:hidden}
img{max-width:100%}
@media (max-width:640px){
 header,main,footer{padding-left:14px;padding-right:14px}
 h1{font-size:21px;line-height:1.35}
 .stats{gap:14px 18px}.stat b{font-size:20px}
 .grid{grid-template-columns:1fr}
 figure img{height:auto}
 th,td{font-size:12px;padding:5px 6px}
}
"""
e = html.escape
parts = []
parts.append('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">')
parts.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
parts.append('<title>r20 剑川县民族博物馆·剑川民族服饰馆 公开面首轮</title>')
parts.append('<style>' + CSS + '</style></head><body>')
parts.append('<header><h1>剑川县民族博物馆 ·「剑川民族服饰馆」公开面首轮</h1>')
parts.append('<div class="sub">金华镇景风公园内 ｜ 2025 年提升改造后以"剑川民族服饰"为专题陈展 ｜ 只挖公开面：报道 + 展厅实拍 + 展签 ｜ 净新 4 幅，strict 0 / publishable 0</div>')
parts.append('<div class="stats">')
for n, k in [(len(mr), '报道与入口'), (len(ep), '净新可用帧'), (len(un), '不可用 / 未取回'),
             (len(lb), '展签行'), (2, '展签可辨'), (len(zn), '展陈分区')]:
    parts.append(f'<div class="stat"><b>{n}</b><span>{k}</span></div>')
parts.append('</div></header><main>')

parts.append('<div class="note"><b>一句话结论：</b>县级馆第一次做服饰专题，展厅确实按「一楼世居民族并列 · 二楼人生礼仪与「传统—现代」对照」来叙事，'
             '但<b>展签只写到「征集地：剑川县」</b>——没有支系、没有村名。本轮可读展签 2 条（傈僳族男女各一），'
             '其余 12 个展签行只能记 unknown。展陈设计（这家馆怎么讲服饰）与服饰事实（形制）已分表记录，不得混用。</div>')

parts.append(f'<h2>净新可用帧<span class="n">exhibit-photos.csv · {len(ep)} 行 · 短边均 ≥400px</span></h2><div class="grid">')
for r in ep:
    parts.append('<figure>')
    parts.append(f'<img src="thumbs/{r["frame_id"].lower()}.jpg" alt="{e(r["frame_id"])}">')
    parts.append('<figcaption>')
    parts.append(f'<b>{e(r["frame_id"])} · {e(r["zone_id"])} {e(r["floor"])} {e(r["case_id"])}</b><br>')
    parts.append(f'<span class="v">{e(r["pixel_size"])} · 人台 {e(r["mannequin_count"])} · 套 {e(r["garment_sets"])} · 族属 {e(r["ethnicity_on_label"])}</span><br>')
    parts.append(f'{e(r["parts_visible_zh"][:120])}…<br>')
    parts.append(f'<span class="v">来源 {e(r["source_id"])} {e(r["publisher"])} {e(r["published_at"])}</span><br>')
    parts.append(f'<span class="v">展签可辨：{e(r["label_legible"])} · {e(r["label_ids"]) or "—"}</span>')
    parts.append(f'<span class="g g{r["evidence_grade"]}">grade {e(r["evidence_grade"])}</span>')
    parts.append('</figcaption></figure>')
parts.append('</div>')

parts.append(f'<h2>不可用 / 未取回<span class="n">unusable.csv · {len(un)} 行</span></h2><div class="grid">')
for k, lab in [('U02', '平铺挂展柜（反光）'), ('U03', '二楼长柜（斜视过小）'), ('U01', '四人台柜（重复帧）')]:
    if os.path.exists(os.path.join(TH, k.lower() + '.jpg')):
        parts.append(f'<figure><img src="thumbs/{k.lower()}.jpg" alt="{k}"><figcaption><b>{k} · {e(lab)}</b><br>'
                     f'<span class="g gX">不可用</span></figcaption></figure>')
parts.append('</div>')
parts.append('<div class="wrap"><table><thead><tr><th>file</th><th>对象</th><th>尺寸</th><th>短边</th><th>代码</th><th>原因</th></tr></thead><tbody>')
for r in un:
    parts.append(f'<tr><td>{e(r["file_id"])}</td><td>{e(r["subject_zh"])}</td><td>{e(r["pixel_size"])}</td>'
                 f'<td>{e(r["short_side"])}</td><td>{e(r["reason_code"])}</td><td>{e(r["reason_zh"])}</td></tr>')
parts.append('</tbody></table></div>')

parts.append(f'<h2>展陈分区与件数<span class="n">zones.csv · {len(zn)} 行 · claim_type=design 即"展陈设计"而非服饰事实</span></h2>')
parts.append('<div class="wrap"><table><thead><tr><th>zone</th><th>楼层</th><th>分区</th><th>人台</th><th>依据</th><th>陈列逻辑（设计）</th><th>置信</th></tr></thead><tbody>')
for r in zn:
    parts.append(f'<tr><td>{e(r["zone_id"])}</td><td>{e(r["floor"])}</td><td>{e(r["zone_name_zh"])}</td>'
                 f'<td>{e(r["mannequins"])}</td><td>{e(r["mannequins_basis"])}</td><td>{e(r["partition_logic"])}</td>'
                 f'<td>{e(r["confidence"])}</td></tr>')
parts.append('</tbody></table></div>')

parts.append(f'<h2>展签逐件<span class="n">labels.csv · {len(lb)} 行 · 只有 2 条可辨，其余 unknown</span></h2>')
parts.append('<div class="wrap"><table><thead><tr><th>签号</th><th>帧</th><th>件</th><th>展签品名</th><th>族属</th><th>性别</th><th>年代</th><th>征集地</th><th>村名</th><th>可辨</th></tr></thead><tbody>')
for r in lb:
    parts.append(f'<tr><td>{e(r["label_id"])}</td><td>{e(r["frame_id"])}</td><td>{e(r["object_no"])}</td>'
                 f'<td>{e(r["item_name_on_label"])}</td><td>{e(r["ethnicity"])}</td><td>{e(r["gender"])}</td>'
                 f'<td>{e(r["era"])}</td><td>{e(r["collection_place"])}</td><td>{e(r["village"])}</td>'
                 f'<td>{e(r["label_legible"])}</td></tr>')
parts.append('</tbody></table></div>')

parts.append(f'<h2>报道与入口台账<span class="n">museum-report.csv · {len(mr)} 行</span></h2>')
parts.append('<div class="wrap"><table><thead><tr><th>ID</th><th>发布方</th><th>标题</th><th>日期</th><th>页面图数</th><th>服饰帧</th><th>≥400 取回</th><th>净新</th><th>全文</th></tr></thead><tbody>')
for r in mr:
    parts.append(f'<tr><td>{e(r["source_id"])}</td><td>{e(r["publisher"])}</td><td>{e(r["title_zh"])}</td>'
                 f'<td>{e(r["published_at"])}</td><td>{e(r["images_on_page"])}</td><td>{e(r["costume_frames_on_page"])}</td>'
                 f'<td>{e(r["frames_retrieved_ge400"])}</td><td>{e(r["net_new_frames"])}</td><td>{e(r["opened_full_text"])}</td></tr>')
parts.append('</tbody></table></div>')

parts.append('<div id="selfcheck" style="font-size:12px;color:#6b6b70;padding:10px 0">self-check</div>')
parts.append('</main><footer>r20 · 剑川县民族博物馆「剑川民族服饰馆」 ｜  museum-report.csv / exhibit-photos.csv / labels.csv / '
             'unusable.csv / zones.csv ｜ 内部图录，不作对外发布；strict 0 · publishable 0 · 仅 evidence_grade。</footer>')
parts.append('''<script>
window.addEventListener('load',check,false);
setTimeout(check,300);
function check(){
  var imgs=[].slice.call(document.images);
  var broken=imgs.filter(function(i){return !i.complete||i.naturalWidth===0}).length;
  var ext=[].slice.call(document.querySelectorAll('[src],[href]')).filter(function(n){
    var v=n.getAttribute('src')||n.getAttribute('href')||'';
    return /^(https?:)?\\/\\//.test(v)&&!/^https?:\\/\\/www\\.w3\\.org/.test(v);}).length;
  var ov=document.documentElement.scrollWidth-document.documentElement.clientWidth;
  document.getElementById('selfcheck').textContent=
    'inline-images '+imgs.length+' / broken '+broken+' / external-refs '+ext+' / h-overflow '+ov+'px / viewport '+window.innerWidth+'px';
}
</script>''')
parts.append('</body></html>')
open(os.path.join(R, 'report', 'index.html'), 'w', encoding='utf-8').write('\n'.join(parts))
print('index.html written', os.path.getsize(os.path.join(R, 'report', 'index.html')))
print('thumbs', len(os.listdir(TH)))
