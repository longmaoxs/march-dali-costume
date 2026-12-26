#!/usr/bin/env python3
"""Build report.html for docs/atlas-collection-r20-baishuyi.

Reads the six CSVs in this directory and emits a self-contained, responsive
report page. Wide tables show a curated column subset (full columns stay in CSV).
"""
import csv
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))

COLS = {
    'baishuyi-pieces.csv': ['pid', 'name', 'face', 'collection', 'period',
                            'material', 'prov_place', 'prov_date', 'image', 'grade'],
    'white-face-form.csv': ['fid', 'item', 'verdict', 'src', 'grade', 'status'],
    'color-face-form.csv': ['fid', 'item', 'verdict', 'src', 'grade', 'status'],
    'rites.csv': ['rid', 'scene', 'matter', 'quote', 'src', 'grade'],
    'catalog-entries.csv': ['cid', 'institution', 'name', 'period', 'material',
                            'prov', 'prov_date', 'completeness', 'grade'],
    'distribution.csv': ['did', 'place', 'status', 'object', 'basis', 'grade'],
}

LABEL = {
    'pid': '编号', 'fid': '编号', 'rid': '编号', 'cid': '编号', 'did': '编号',
    'quote': '原文', 'verdict': '判定', 'completeness': '著录完整度',
    'prov': '来源／征集地', 'prov_place': '征集地', 'prov_date': '征集时间',
    'material': '质地', 'period': '年代', 'image': '图像', 'name': '名称',
    'face': '面', 'collection': '收藏单位', 'status': '状态', 'object': '对象／形制',
    'basis': '依据', 'scene': '场景', 'matter': '事项', 'institution': '机构',
    'item': '项目', 'place': '地点', 'grade': '级', 'src': '出处',
}

CSS = """
:root{--ink:#1b1b1f;--sub:#5c5f66;--line:#e2e0da;--bg:#faf8f4;--accent:#8c3b2e;--chip:#f0ece3}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Songti SC",serif;
 line-height:1.78;font-size:16px;-webkit-font-smoothing:antialiased}
.wrap{max-width:1180px;margin:0 auto;padding:48px 40px 80px}
header{border-bottom:2px solid var(--ink);padding-bottom:20px;margin-bottom:30px}
.kicker{font-size:12px;letter-spacing:.22em;color:var(--accent);margin-bottom:10px}
h1{font-size:33px;line-height:1.3;margin:0 0 12px;font-weight:700;letter-spacing:-.01em}
.sub{color:var(--sub);font-size:14px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}
.chip{background:var(--chip);border:1px solid var(--line);border-radius:999px;
 padding:3px 12px;font-size:12px;color:#4a4d53;white-space:nowrap}
h2{font-size:19px;margin:42px 0 6px;padding-left:12px;border-left:4px solid var(--accent)}
.lede{color:var(--sub);font-size:13.5px;margin:0 0 14px}
p{margin:10px 0}
blockquote{margin:14px 0;padding:10px 16px;border-left:3px solid #c9c2b4;
 background:#fffdf8;color:#3a3c41;font-size:15px}
blockquote cite{display:block;margin-top:6px;font-size:12px;color:var(--sub);font-style:normal}
.tw{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--line);
 border-radius:8px;background:#fff;margin:14px 0 8px}
table{border-collapse:collapse;width:100%;font-size:13px;
 font-family:-apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif}
thead th{background:#f4f1ea;text-align:left;font-weight:600;color:#33363b;
 padding:10px 12px;border-bottom:1px solid var(--line);font-size:12.5px;white-space:nowrap}
tbody td{padding:9px 12px;border-bottom:1px solid #f0eee8;vertical-align:top;color:#2a2c31}
tbody tr:last-child td{border-bottom:none}
tbody tr:nth-child(even){background:#fcfbf8}
tbody td:first-child{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;
 font-size:12px;color:var(--accent);white-space:nowrap}
.g{font-weight:700;white-space:nowrap}
.g-A{color:#1f6b3d}.g-B{color:#8a6410}.g-C{color:#7a4a2a}.g-D{color:#8a8a8a}
.miss{color:#a8a29a}
footer{margin-top:52px;padding-top:20px;border-top:1px solid var(--line);
 font-size:12.5px;color:var(--sub)}
@media (max-width:640px){
 .wrap{padding:26px 16px 56px}
 h1{font-size:23px}
 h2{font-size:17px}
 .tw{border:none;background:transparent;overflow:visible}
 table,tbody,tr,td{display:block;width:100%}
 thead{display:none}
 tbody tr{background:#fff!important;border:1px solid var(--line);border-radius:10px;
  margin-bottom:10px;padding:4px 0}
 tbody td{border:none;border-bottom:1px dashed #eceae4;padding:7px 13px;font-size:13px}
 tbody td:last-child{border-bottom:none}
 tbody td::before{content:attr(data-col);display:block;font-size:11px;color:#9a948a;
  font-family:-apple-system,"PingFang SC",sans-serif;margin-bottom:2px;letter-spacing:.02em}
 tbody td:first-child{font-size:13px}
}
"""


def load(fn):
    with open(os.path.join(HERE, fn), encoding='utf-8') as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:]


def render(fn):
    head, rows = load(fn)
    cols = COLS[fn]
    idx = [head.index(c) for c in cols]
    out = ['<div class="tw"><table>']
    out.append('<thead><tr>' + ''.join(
        '<th>%s</th>' % html.escape(LABEL.get(head[i], head[i])) for i in idx) + '</tr></thead><tbody>')
    for r in rows:
        tds = []
        for j, i in enumerate(idx):
            v = r[i] if i < len(r) else ''
            cls = ''
            if head[i] == 'grade' and v and v[0] in 'ABCD':
                cls = 'g g-%s' % v[0]
            if v in ('缺', '未见', '无') or v.startswith('未详') or v == '未公开':
                cls = (cls + ' miss').strip()
            attr = ' class="%s"' % cls if cls else ''
            if j == 0:
                tds.append('<td%s>%s</td>' % (attr, html.escape(v)))
            else:
                tds.append('<td data-col="%s"%s>%s</td>' % (
                    html.escape(LABEL.get(head[i], head[i])), attr, html.escape(v)))
        out.append('<tr>' + ''.join(tds) + '</tr>')
    out.append('</tbody></table></div>')
    return '\n'.join(out)


SECTIONS = [
    ('表 1　件级表', '彩面／白面／1954 采集件／同批大襟衣——四面分列，不混成一件的描述', 'baishuyi-pieces.csv'),
    ('表 2　白色面形制逐项', '10 项：有据 1（面料）＋部分 1（两面结构）＋缺 8', 'white-face-form.csv'),
    ('表 3　彩面形制逐项', '12 项：有据 8，襟式为倾向判定（B），扣型缺', 'color-face-form.csv'),
    ('表 4　制度层原文', '19 条：婚 5、丧 4、流传 2、说法核验 2、展陈 2、礼服属性 2、评价 1、丧服对照 1', 'rites.csv'),
    ('表 5　馆藏著录', '8 条：含官网检索零命中、省博无此藏、大方县未见', 'catalog-entries.csv'),
    ('表 6　同类分布', '7 地：大方有实物、织金有同类文证，其余未见', 'distribution.csv'),
]


def section(title, lede, fn):
    return ('<h2>%s</h2>\n<p class="lede">%s</p>\n%s'
            % (html.escape(title), html.escape(lede), render(fn)))


DOC = """<!doctype html>
<html lang="zh-Hans"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>白素衣｜单件专档 R20-baishuyi</title>
<style>%s</style></head>
<body><div class="wrap">
<header>
 <div class="kicker">R20-BAISHUYI · 贵州白族 · 单件专档</div>
 <h1>白素衣：彩面查清八分，白面一分没有</h1>
 <div class="sub">贵州省民族博物馆藏 白族「白素衣」｜1955 年 4 月征集于大定（今大方）青山｜验收 2026-12-26</div>
 <div class="chips">
  <span class="chip">净新 0 幅</span><span class="chip">strict 0</span><span class="chip">publishable 0</span>
  <span class="chip">白色面实拍 0 张</span><span class="chip">白面形制 有据 1 / 缺 8</span>
  <span class="chip">制度原文 19 条</span><span class="chip">馆藏著录 8 条</span>
  <span class="chip">同类 1 地实物 + 1 地文证</span>
 </div>
</header>

<h2>结论</h2>
<p>白素衣是贵州大方白族（「南京人」）的<strong>礼服</strong>：娘家在女儿婚前制备，一件两面色，彩面朝外用于婚，白面朝外用于丧。</p>
<blockquote>「礼服」称「白素衣」，是娘家在女儿婚前就准备的专供婚、丧之用的珍贵衣服，分彩色和白色两面。
<cite>《贵州世居少数民族哲学思想史·下》白族章「文化概况」（S2-04）</cite></blockquote>
<p>彩面形制已可逐项落笔；<strong>白色面在实物、文献、著录三条路上同时断线</strong>——四份独立文本对白面只有两句，襟式、领型、袖型、衣长、开衩、扣型、白度一概不记，也无一张翻面照片。</p>
<blockquote>「白色面用于丧事，用白色绸布制成。」「整个丧礼过程中，妇女均穿白素衣。」
<cite>S2-01／S2-02／S2-03／S2-04 四源同文</cite></blockquote>

%s
%s
%s

<h2>判据：白素衣 ≠ 大理孝衣</h2>
<p class="lede">两者都是「白」，最易被图注并成一条，这里单列。</p>
<div class="tw"><table>
<thead><tr><th>判据</th><th>白素衣（大方·礼服）</th><th>大理白族孝衣（丧服）</th></tr></thead>
<tbody>
<tr><td>制备主体与时间</td><td data-col="白素衣">娘家，女儿婚前</td><td data-col="孝衣">丧家，丧事中制备／发放</td></tr>
<tr><td>结构</td><td data-col="白素衣">同一件双面，可翻穿</td><td data-col="孝衣">单面白布衣</td></tr>
<tr><td>色彩制度</td><td data-col="白素衣">彩＝婚／白＝丧，颜色对应场合</td><td data-col="孝衣">纯白，按亲等分白孝／红孝／黄孝</td></tr>
<tr><td>穿着者界定</td><td data-col="白素衣">丧礼中「妇女」通穿，不分亲等</td><td data-col="孝衣">按五服亲等：三代内白孝、曾孙红孝、重孙黄孝</td></tr>
<tr><td>生命周期</td><td data-col="白素衣">珍贵礼服，反复穿用（推断）</td><td data-col="孝衣">孝期用品，出殡即卸</td></tr>
<tr><td>材质</td><td data-col="白素衣">绸</td><td data-col="孝衣">布（白布衫／麻布）</td></tr>
</tbody></table></div>
<blockquote>不穿孝衣的人家披麻衣，男老人过世麻衣为侧面扣扣眼的长衫，女老人过世有孝衣孝裤，孝衣前面扣扣子。孝帕分正孝、普孝。
<cite>大方／毕节白族丧祭（S2-04）——本地丧服另有体系，与礼服并行不重合</cite></blockquote>

%s
%s
%s

<footer>
R20-baishuyi｜2026-12-26（UTC+8）｜只计净新，strict 0、publishable 0，只用 evidence_grade（A／B／C；D 仅作旁证不入评级）<br>
表内「缺／未见／未详／未公开」为如实记缺，不放宽。完整字段见同目录 CSV。
</footer>
</div></body></html>"""


def main():
    secs = [section(*s) for s in SECTIONS]
    doc = DOC % (CSS, secs[0], secs[1], secs[2], secs[3], secs[4], secs[5])
    with open(os.path.join(HERE, 'report.html'), 'w', encoding='utf-8') as f:
        f.write(doc)
    print('report.html', len(doc), 'chars')


if __name__ == '__main__':
    main()
