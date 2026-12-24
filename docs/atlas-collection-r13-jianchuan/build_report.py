#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 round13 单文件离线嵌图报告。

用法：
  python3 build_report.py            # 需要 Pillow（用于缩略图）
输出：evidence/cache/atlas-collection-round13/report/r13-jianchuan-report.html
（该目录已被 git 忽略；报告只读 docs/ 下的 CSV 与 candidates/ 下的原图）
"""
import base64, csv, io, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # atlas-collection/
DOCS = Path(__file__).resolve().parent              # docs/atlas-collection-r13-jianchuan
CACHE = ROOT / 'evidence' / 'cache' / 'atlas-collection-round13'
OUT = CACHE / 'report' / 'r13-jianchuan-report.html'
THUMB = 560          # 长边像素
QUAL = 72


def thumb(path):
    from PIL import Image
    im = Image.open(path).convert('RGB')
    im.thumbnail((THUMB, THUMB))
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=QUAL, optimize=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


def rows(name):
    with open(DOCS / name, encoding='utf-8') as f:
        return list(csv.DictReader(f))


def esc(s):
    return (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


ev = rows('evidence.csv')
src = rows('sources.csv')
ded = rows('dedup.csv')
lit = rows('literature.csv')
log = rows('search-log.csv')

FAM_TITLE = {r['family_id']: r['family_name'] for r in src}
FAM_CHAN = {r['family_id']: r['channel'] for r in src}
FAM_DATE = {r['family_id']: r['date_or_access'] for r in src}
FAM_CREDIT = {r['family_id']: r['notes'] for r in src}

# 覆盖矩阵（村镇 → 净新幅数 / 场合）
COVER = [
    ('金华镇（县城）', '冰壶／古城', '—', '0', '无净新服饰图：古城 巡游 图 未 定位 村籍，故 不计'),
    ('金华镇 三河村', '三河', '中老年／少女 服饰 列队', '4', 'F07 003／004＋同组 近景 2 幅（图位 就近，未逐图注明）'),
    ('金华镇 桑岭村', '桑岭', '乡愁馆 村内 活动', '1', 'F12-001（446×300，低分辨率）'),
    ('金华镇 庆华村', '庆华（东山）', '—', '0', '24 幅 候选 全 排除：农事／火塘 便装，无 白族 服饰 主体'),
    ('金华镇 文华村', '文华', '—', '0', '检索 无 命中；仅 旧库 覆盖'),
    ('沙溪镇 石龙村', '石龙', '村内 演出／霸王鞭／洞经／乡戏', '11', 'F09 组图，图注 完整，全轮 最 高 证据 密度'),
    ('沙溪镇 米子坪', '米子坪（坝子 南部）', '山花服（婚服）', '3', 'F07 002／003／015，文内 小节 有 述'),
    ('沙溪镇 寺登／华龙／北龙', '寺登等', '—', '0', '千龙网 影像志 页 图 为 JS 注入，静态 页 无 图链；未 绕'),
    ('沙溪镇 石宝山', '石宝山（歌会 会场）', '石宝山歌会 2025', '6', 'F01 组图（人民网）；旧库 仅 有 云新闻 另 一组 9 幅'),
    ('甸南镇（剑川）', '甸南', '—', '0', '检索 命中 全部 为 鹤庆 甸南（金墩乡），不计；剑川 甸南镇 无 可 取 图文'),
    ('马登镇 文屏村', '文屏', '春节 荡 秋千', '1', 'F03 6192×4128 原图'),
    ('羊岑乡 兴文村', '兴文', '—', '0', '游记 页 图 加密 data-src，未 解密；羊岑 另 有 彝族 大佛殿 图，非 白族，弃'),
    ('弥沙乡 弥井村', '弥井', '四月八 农耕文化节', '5', 'F14 组图，原文 明标“衣子比甲”'),
    ('象图乡 象图村', '象图', '日常 织布', '1', 'F13-010（2500×1666）'),
]

fail_rows = [(r['seq'], r['url'], r['public_status'], r['notes']) for r in log
             if r['public_status'].startswith('公开不可取') or '未' in r['notes'] and '绕' in r['notes']]

css = """
:root{--ink:#1b1d1f;--sub:#5d6570;--line:#e3e7ea;--bg:#fbfbfa;--accent:#7a2e2e;}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:15px/1.65 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Source Han Sans SC",sans-serif}
.wrap{max-width:1120px;margin:0 auto;padding:34px 22px 64px}
h1{font-size:26px;line-height:1.3;margin:0 0 6px;letter-spacing:.01em}
h2{font-size:19px;margin:42px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:16px;margin:26px 0 8px;color:#2a2f34}
.lead{color:var(--sub);font-size:14px;margin:0 0 22px}
.kpi{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:18px 0 6px}
.kpi div{background:#fff;border:1px solid var(--line);border-radius:8px;padding:12px 14px}
.kpi b{display:block;font-size:24px;line-height:1.2}
.kpi span{color:var(--sub);font-size:12px}
.tscroll{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:8px 0 4px}
table{width:100%;border-collapse:collapse;font-size:13.5px;background:#fff}
th,td{border:1px solid var(--line);padding:7px 9px;vertical-align:top;text-align:left;overflow-wrap:anywhere}
th{background:#f4f6f7;font-weight:600;white-space:nowrap}
td.num{text-align:right;font-variant-numeric:tabular-nums}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(258px,1fr));gap:14px;margin:12px 0 4px}
figure{margin:0;background:#fff;border:1px solid var(--line);border-radius:8px;overflow:hidden}
figure img{display:block;width:100%;height:auto;background:#eee}
figcaption{padding:8px 10px 10px;font-size:12.5px;color:#333;line-height:1.5}
.cid{font:11.5px/1 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--accent);letter-spacing:.02em}
.meta{color:var(--sub);font-size:11.5px;margin-top:3px}
.note{color:#444;font-size:12px;margin-top:4px;border-left:2px solid #d8dee3;padding-left:7px}
ul,ol{margin:6px 0 0 18px;padding:0;overflow-wrap:anywhere}
b{word-break:break-all;overflow-wrap:anywhere}
li{margin:3px 0}
.foot{margin-top:46px;padding-top:14px;border-top:1px solid var(--line);color:var(--sub);font-size:12px}
#selfcheck{display:none}
@media(max-width:640px){
 .wrap{padding:20px 14px 46px}
 h1{font-size:20px}
 .kpi{grid-template-columns:repeat(2,1fr)}
 table{font-size:12px}
 th,td{padding:5px 6px}
 .grid{grid-template-columns:1fr}
}
"""

JS = """
(function(){
  var imgs=[].slice.call(document.images);
  var broken=0, ext=0;
  imgs.forEach(function(im){
    if(!im.getAttribute('src') || im.naturalWidth===0) broken++;
    if(!/^data:/.test(im.getAttribute('src')||'')) ext++;
  });
  var ov=document.documentElement.scrollWidth - window.innerWidth;
  var links=[].slice.call(document.querySelectorAll('link[href],script[src]'))
      .filter(function(x){var u=x.getAttribute('src')||x.getAttribute('href')||'';return u && !/^data:/.test(u);}).length;
  document.getElementById('selfcheck').textContent=
    'viewport='+window.innerWidth+'x'+window.innerHeight
    +' | imgs='+imgs.length+' embedded='+(imgs.length-ext)+' broken='+broken
    +' | external_link_tags='+(ext+links)
    +' | h_overflow='+ov+'px';
})();
"""

def sec_family(fam, items):
    cards = []
    for r in items:
        p = CACHE / 'candidates' / fam / Path(r['local_path']).name
        if p.exists():
            data = thumb(p)
            img = f'<img src="{data}" alt="{esc(r["item_no"])}">'
        else:
            img = '<img src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" alt="缺图">'
        cards.append(
            f'<figure>{img}<figcaption><span class="cid">{esc(r["record_id"])} · 图位 {esc(r["item_no"])}</span><br>'
            f'{esc(r["caption"])}<div class="meta">{esc(r["pixel_size"])} · {esc(r["branch"])} · {esc(r["locality"])}</div>'
            f'<div class="note">{esc(r["person_or_object"])}</div></figcaption></figure>')
    return ('<div class="grid">' + ''.join(cards) + '</div>')


parts = []
parts.append(f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>atlas-collection r13 · 剑川县域白族服饰 净新证据报告</title><style>{css}</style></head><body>
<div class="wrap">
<h1>剑川县域白族服饰 · 公开来源净新证据报告（round13）</h1>
<p class="lead">大面积采集轮：不做形制收口、不绘图。仅取公开无登录页面，逐图登记作者／媒体／日期／原图注／村籍或支系原文依据／授权状态；
缺项写缺，不据外观推断年龄、婚况、族属。图片仅存于 git 忽略目录，未推送、未联系机构、未登录、未绕墙。</p>
<div class="kpi">
<div><b>{len(ev)}</b><span>净新幅数（严格去重后）</span></div>
<div><b>0</b><span>严格准入净增（需书面授权＋可核身份）</span></div>
<div><b>0</b><span>可发布净增（需授权＋肖像同意）</span></div>
<div><b>{len(ded)}</b><span>候选总图（`dedup.csv` 全量）</span></div>
</div>
<p class="lead">净新 ≠ 可发布：本轮 {len(ev)} 幅全部为“内部研究级”，可入 evidence，不可入对外发布库。`strict_delta`／`publishable_delta` 一律为 0，不是漏填。</p>''')

parts.append('<h2>1. 逐家族收获</h2><table><tr><th>家族</th><th>来源</th><th>渠道</th><th>日期</th><th class="num">净新</th><th class="num">旧库重图</th></tr>')
for r in src:
    parts.append(f'<tr><td>{esc(r["family_id"])}·{esc(r["family_name"])}</td><td>{esc(r["source_urls"].split(" ; ")[0])}</td>'
                 f'<td>{esc(r["channel"])}</td><td>{esc(r["date_or_access"])}</td>'
                 f'<td class="num">{esc(r["net_new_images"])}</td><td class="num">{esc(r["dedup_old_or_alias"])}</td></tr>')
parts.append('</table>')

parts.append('<h2>2. 镇村与场合覆盖矩阵</h2><table><tr><th>镇</th><th>村／点</th><th>场合</th><th class="num">净新</th><th>说明</th></tr>')
for town, vil, occ, n, note in COVER:
    parts.append(f'<tr><td>{esc(town)}</td><td>{esc(vil)}</td><td>{esc(occ)}</td><td class="num">{n}</td><td>{esc(note)}</td></tr>')
parts.append('</table>')

parts.append('<h2>3. 逐图证据（按家族）</h2>')
for fam in sorted({r['family_id'] for r in ev}, key=lambda k: int(k[1:])):
    items = [r for r in ev if r['family_id'] == fam]
    parts.append(f'<h3>{esc(fam)}·{esc(FAM_TITLE.get(fam,""))} — {len(items)} 幅</h3>')
    parts.append(f'<p class="lead">渠道：{esc(FAM_CHAN.get(fam,""))}｜日期：{esc(FAM_DATE.get(fam,""))}｜'
                 f'署名：{esc(items[0]["attribution"] if items else "缺")}</p>')
    parts.append(sec_family(fam, items))

parts.append('<h2>4. 撞墙与未取到的来源（如实保留）</h2><ul>')
for seq, url, st, note in fail_rows:
    parts.append(f'<li><b>{esc(url)}</b>：{esc(st)} —— {esc(note)}</li>')
parts.append('</ul>')

parts.append('<h2>5. 仍为 0 的镇村（本轮未获任何净新服饰图）</h2><ul>'
             '<li><b>金华镇 庆华村</b>：24 幅候选全为农事、火塘饮食与洋芋田景，人物皆现代便装。</li>'
             '<li><b>金华镇 文华村</b>：检索无命中，公开页面未出现该村服饰图。</li>'
             '<li><b>金华镇 县城（冰壶／古城）</b>：古城巡游图未带村籍注，按“不据外观推断”不予登记。</li>'
             '<li><b>剑川县甸南镇</b>：公开检索反复落到鹤庆甸南（金墩乡），与本轮范围不同县，全部剔除。</li>'
             '<li><b>沙溪镇 寺登／华龙／北龙</b>：千龙网影像志为前端 JS 注入，静态页无图链，未绕。</li>'
             '<li><b>羊岑乡 兴文村</b>：游记页图为加密 data-src，未解密未绕。</li>'
             '<li><b>马登镇 除文屏村以外村落、象图乡 除象图村以外村落</b>：无公开服饰图文。</li>'
             '</ul>')

parts.append('<h2>6. 文献与文字证据（literature.csv）</h2><table><tr><th>ID</th><th>标题</th><th>出处</th><th>日期</th><th>范围</th><th>核对</th></tr>')
for r in lit:
    parts.append(f'<tr><td>{esc(r["record_id"])}</td><td>{esc(r["title"])}</td><td>{esc(r["publisher"])}</td>'
                 f'<td>{esc(r["published_at"])}</td><td>{esc(r["branch_scope"])}</td><td>{esc(r["verification"])}</td></tr>')
parts.append('</table>')

parts.append(f'''<div class="foot">报告为单文件离线嵌图版：全部缩略图以 data URI 内嵌，断网可读。
图表数据来自 `docs/atlas-collection-r13-jianchuan/` 下 7 个 CSV；原图在 git 忽略目录 `evidence/cache/atlas-collection-round13/`。
严格／可发布两档计数为 0 的口径见 README 第 1 节。<span id="selfcheck"></span></div>
</div><script>{JS}</script></body></html>''')


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    html = ''.join(parts)
    html = html.replace('<table>', '<div class="tscroll"><table>').replace('</table>', '</table></div>')
    OUT.write_text(html, encoding='utf-8')
    print('written', OUT, OUT.stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    main()
