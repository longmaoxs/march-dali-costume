#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r20 银饰专项：离线报告生成。

运行：python3 docs/atlas-collection-r20-silver/build_report.py
输出：
  docs/atlas-collection-r20-silver/report.html
  docs/atlas-collection-r20-silver/report-summary.txt

表格用 <td data-label> 标注列名，窄视口（≤720px）整表转卡片竖排；
图片走 evidence/cache 相对路径（.gitignore 已忽略，报告随仓库提交、图不随）。
"""
import csv, html
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN = 'atlas-collection-r20-silver'

CSS = """
:root{--ink:#1b1b1b;--mut:#6b6b6b;--line:#dcd7ce;--bg:#fbf9f4;--accent:#2f5d62;--warn:#8a4b12}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:15px/1.7 -apple-system,"PingFang SC","Noto Sans CJK SC","Microsoft YaHei",sans-serif}
.wrap{max-width:1120px;margin:0 auto;padding:32px 20px 64px}
h1{font-size:26px;margin:0 0 4px;letter-spacing:.5px}
h2{font-size:19px;margin:36px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:15px;margin:22px 0 8px;color:var(--accent)}
.sub{color:var(--mut);font-size:13px;margin-bottom:18px}
.tw{overflow-x:auto;max-width:100%}
table{width:100%;border-collapse:collapse;font-size:13px;background:#fff}
th,td{border:1px solid var(--line);padding:7px 8px;vertical-align:top;text-align:left}
th{background:#f1ece1;font-weight:600}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
figure{margin:0;background:#fff;border:1px solid var(--line)}
figure img{display:block;width:100%;height:auto;background:#fff}
a{overflow-wrap:anywhere;word-break:break-word}
figcaption{font-size:12px;color:var(--mut);padding:7px 9px}
.warn{background:#fff6e5;border:1px solid #e8cf9b;padding:10px 12px;font-size:13px;margin:14px 0}
.q{color:#333;background:#f7f5ef;border-left:3px solid #cfc6b3;padding:6px 10px;margin:0;font-size:13px}
code{font-family:ui-monospace,Menlo,monospace;font-size:12px}
.k{display:inline-block;font-size:11px;padding:1px 6px;border-radius:9px;background:#e8efe9;color:#2f5d62}
.kb{background:#f3ece1;color:#8a4b12}
@media (max-width:720px){
 .wrap{padding:20px 14px 48px}
 h1{font-size:22px}
 .grid{grid-template-columns:1fr}
 .tw{overflow:visible}
 .tw table,.tw tbody,.tw tr,.tw td{display:block;width:100%}
 .tw thead{display:none}
 .tw tr{border:1px solid var(--line);margin:0 0 12px;background:#fff}
 .tw td{border:0;border-bottom:1px dashed #e6e1d7;padding:6px 10px;font-size:13px}
 .tw td:last-child{border-bottom:0}
 .tw td:before{content:attr(data-label);display:block;font-size:11px;color:var(--mut);
  letter-spacing:.5px;margin-bottom:2px}
 .q{padding:4px 8px}
}
"""


def load(name):
    with (HERE / name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def esc(s):
    return html.escape(str(s if s is not None else ''))


def table(cols, rows):
    out = ['<div class="tw"><table><thead><tr>']
    out.append(''.join(f'<th>{esc(c[0])}</th>' for c in cols))
    out.append('</tr></thead><tbody>')
    for r in rows:
        out.append('<tr>')
        for label, fn in cols:
            out.append(f'<td data-label="{esc(label)}">{fn(r)}</td>')
        out.append('</tr>')
    out.append('</tbody></table></div>')
    return ''.join(out)


def q(v):
    return f'<div class="q">{v}</div>'


def g(v):
    cls = 'k' if v == 'A' else 'kb'
    return f'<span class="{cls}">{esc(v)}</span>'


def main():
    acc = load('accessories.csv')
    craft = load('craft-steps.csv')
    wear = load('wear-rules.csv')
    reg = load('regions.csv')
    txt = load('texts.csv')
    src = load('sources.csv')
    ev = load('evidence.csv')
    dlt = load('image-delta.csv')
    rev = load('review.csv')

    net = sum(1 for r in dlt if r['net_new'] == 'yes')
    A = sum(1 for r in acc + craft + wear + reg + txt if r['evidence_grade'] == 'A')
    B = sum(1 for r in acc + craft + wear + reg + txt if r['evidence_grade'] == 'B')
    counties = ['鹤庆县', '大理市', '洱源县', '剑川县', '云龙县']

    o = ['<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width,initial-scale=1">',
         '<title>大理白族服饰图鉴 · r20 银饰专项</title>',
         f'<style>{CSS}</style></head><body><div class="wrap">',
         '<h1>大理白族服饰图鉴 · r20 银饰专项</h1>',
         f'<div class="sub">docs/{RUN} · 离线报告 · 2026-12-26 · '
         f'佩饰 {len(acc)} 条 · 工艺 {len(craft)} 条 · 佩戴规矩 {len(wear)} 条 · '
         f'地域 {len(reg)} 条 · 原文 {len(txt)} 段 · 来源 {len(src)} 条 · 影像 {len(ev)} 幅</div>',
         '<div class="warn"><b>先读这一条：</b>本轮只做佩饰的<b>形制谱系</b>，不画图。'
         '银饰是白族服饰里辨识度最高的部件，但全库此前只有零散提及，没有形制谱系；'
         '本轮把「件—工—人—地—文」五条线各立一表，'
         f'共 <b>{A} 条 A 级 / {B} 条 B 级</b>，影像净新 <b>{net}</b> 幅。'
         'strict 与 publishable 按本轮要求一律 0，只用 evidence_grade。</div>',
         '<div class="warn"><b>去重口径：</b>基线两套——'
         '① atlas-index-v2b 影像台账 1 256 条（含 sha256 / dhash64）；'
         '② r20-textile 织物帐 6 条影像 + 34 条工艺环节。'
         f'本轮 {len(ev)} 幅逐幅比对：SHA 精确命中即判重，dHash64 汉明距离 ≤6 判近重复；'
         f'结果 <b>{net} 幅净新</b>，最小距离 8。文字侧：与 textile 已计的「三须 12 条 40cm」'
         '「手镯三型」「空心银纽扣」三处标 dup_of，不重复计数。</div>']

    # 一、总览
    o.append('<h2>一、一句话结论</h2>')
    o.append('<p>白族银饰的形制核心不是「多」，而是<b>一条链</b>：'
             '三须／五须把针筒、牙签、耳挖串成一个可拆可戴的胸前单元，'
             '再向两头延伸——向上是颈部的百家锁，向下是帽上的银铃、腕上的扭丝镯。'
             '做这件链的地方只有一个：鹤庆新华村。'
             '所以本轮的写法是「形制在甸南、工艺在新华、名目在大理、缺口在云龙」。</p>')

    o.append('<h2>二、佩饰分类（%d 条）</h2>' % len(acc))
    o.append('<p>按「先有件、再有名」排：须链与银三件打头，其后项饰、耳饰、手饰、发饰、'
             '儿童银饰、服饰银件、婚丧专用，最后是非白族对照件与同城汉族的旁证件。'
             '<b>对照件不进白族形制</b>，只用来把「针筒＋牙签＋耳挖」这一组说清楚。</p>')
    for grp in dict.fromkeys(r['group'] for r in acc):
        rows = [r for r in acc if r['group'] == grp]
        o.append(f'<h3>{esc(grp)}　{len(rows)} 条</h3>')
        o.append(table(
            [('编号', lambda r: esc(r['piece_id'])),
             ('原文称谓', lambda r: f"<b>{esc(r['name_original'])}</b>"),
             ('部位', lambda r: esc(r['part'])),
             ('材质／尺寸', lambda r: esc(r['material']) + ('　' + esc(r['size']) if r['size'] not in ('', '—') else '')),
             ('纹样／工艺', lambda r: esc(r['pattern']) + '<br>' + esc(r['craft'])),
             ('佩戴位置', lambda r: esc(r['wear_position'])),
             ('原文', lambda r: q(esc(r['quote_original']))),
             ('源', lambda r: esc(r['source_id'])),
             ('级', lambda r: g(r['evidence_grade']))],
            rows))
        notes = [r for r in rows if r['note']]
        if notes:
            o.append('<p style="font-size:13px;color:#6b6b6b">'
                     + '；'.join(f"{esc(r['piece_id'])}：{esc(r['note'])}" for r in notes) + '</p>')

    # 影像
    o.append(f'<h2>三、影像（{len(ev)} 幅，净新 {net}）</h2>')
    o.append('<p>馆藏九幅全部来自云南民族博物馆「服饰配饰」目录，逐件带族属、出土地、'
             '尺寸、重量；甸南两幅是唯一拍到三须实际佩戴状态的照片。'
             '<b>九幅馆藏中没有一件是白族</b>——这正是本轮最重要的发现之一。</p>')
    o.append('<div class="grid">')
    for e in ev:
        o.append(f"<figure><img src='../../evidence/cache/{RUN}/images/{esc(e['file'])}' alt=''>"
                 f"<figcaption><b>{esc(e['ev_id'])}</b> {esc(e['title'])}<br>"
                 f"{esc(e['ethnicity'])}·{esc(e['place'])} · {esc(e['dimensions'])}<br>"
                 f"{esc(e['holder'])} · {esc(e['license_class'])} · {esc(e['evidence_grade'])} 级</figcaption></figure>")
    o.append('</div>')

    # 工艺
    o.append(f'<h2>四、制作工艺（{len(craft)} 条）</h2>')
    o.append('<p>分组不按「非遗名录的六步」，而按新华村匠人自己说的十法——'
             '铸、敲、锤、镂、掐、錾、嵌、焊、镀、鎏——归成五组：'
             '备料成型、錾刻、连接、装饰、后处理。'
             'r20-textile 已记 7 个环节，本轮不重复；新增的是<b>焊接三代演变</b>、'
             '<b>錾法四式</b>、<b>拉丝／压片的手工与机器两条路线</b>、<b>清洗与煮洗</b>。</p>')
    for th in dict.fromkeys(r['theme'] for r in craft):
        rows = [r for r in craft if r['theme'] == th]
        o.append(f'<h3>{esc(th)}　{esc(rows[0]["theme_name"])}　{len(rows)} 条</h3>')
        o.append(table(
            [('#', lambda r: esc(r['step_no'])),
             ('环节', lambda r: esc(r['step_name'])),
             ('做法', lambda r: esc(r['detail'])),
             ('原文', lambda r: q(esc(r['quote_original']))),
             ('工具', lambda r: esc(r['tool'])),
             ('地点', lambda r: esc(r['place'])),
             ('级', lambda r: g(r['evidence_grade']))],
            rows))

    # 佩戴规矩
    o.append(f'<h2>五、佩戴规矩（{len(wear)} 条）</h2>')
    o.append('<p>骨架来自一句原文：「什么样的年龄、什么样的礼仪佩戴什么银饰都有严格的规定」。'
             '分层为未婚、已婚、老年、儿童、丧期、日常、身份七组。'
             '<b>丧期这一组是负证据</b>：只查到孝期长度与逝者口含「百合」，'
             '查不到「丧期禁戴银饰」——所以本表写「未见」，不写「禁」。</p>')
    for grp in dict.fromkeys(r['group'] for r in wear):
        rows = [r for r in wear if r['group'] == grp]
        o.append(f'<h3>{esc(grp)}　{esc(rows[0]["group_name"])}</h3>')
        o.append(table(
            [('件', lambda r: esc(r['piece'])),
             ('规矩', lambda r: esc(r['rule'])),
             ('原文', lambda r: q(esc(r['quote_original']))),
             ('地', lambda r: esc(r['place'])),
             ('强度', lambda r: esc(r['strength'])),
             ('级', lambda r: g(r['evidence_grade']))],
            rows))

    # 地域
    o.append(f'<h2>六、地域差异（{len(reg)} 条）</h2>')
    o.append('<p>五县覆盖率：'
             + '；'.join(
                 f'{c}：' + ('有' if any(r['county'] == c and r['silver_status'].startswith('有') for r in reg)
                             else ('仅童帽' if any(r['county'] == c and '童帽' in r['silver_status'] for r in reg)
                                   else '部分'))
                 for c in counties)
             + '。鹤庆要拆成三层看：新华是产地、甸南重银、甸北重玉。</p>')
    o.append(table(
        [('区', lambda r: esc(r['region_id'])),
         ('县／村', lambda r: f"<b>{esc(r['county'])}</b><br>{esc(r['sub_area'])}"),
         ('银饰状态', lambda r: esc(r['silver_status'])),
         ('器目', lambda r: esc(r['inventory'])),
         ('特点', lambda r: esc(r['distinctive'])),
         ('原文', lambda r: q(esc(r['quote_original']))),
         ('源', lambda r: esc(r['source_id'])),
         ('级', lambda r: g(r['evidence_grade']))],
        reg))

    # 原文
    o.append(f'<h2>七、文字依据（{len(txt)} 段原文）</h2>')
    o.append('<p>六路并置：非遗名录、方志辞条、政府专文、民族志期刊、工艺调查、馆藏著录、媒体。'
             '同一件事至少两源才写进形制；单源的只进本表，不进结论。</p>')
    for br in ['非遗名录', '方志·辞条', '政府专文', '县级专文', '民族志·期刊',
               '工艺调查', '博物馆著录', '媒体']:
        rows = [r for r in txt if r['branch'] == br]
        if not rows:
            continue
        o.append(f'<h3>{esc(br)}　{len(rows)} 段</h3>')
        o.append(table(
            [('编号', lambda r: esc(r['text_id'])),
             ('主题', lambda r: esc(r['theme'])),
             ('原文', lambda r: q(esc(r['quote_original']))),
             ('说明', lambda r: esc(r['context_note'])),
             ('源', lambda r: esc(r['source_id'])),
             ('级', lambda r: g(r['evidence_grade']))],
            rows))

    # 复核
    o.append(f'<h2>八、复核与缺口（{len(rev)} 条）</h2>')
    o.append('<p>排除 5 条、冲突 2 条、负证据 3 条、缺口 3 条、风险 6 条。'
             '缺口写「缺」，不拿对照件顶替。</p>')
    o.append(table(
        [('编号', lambda r: esc(r['item_id'])),
         ('事项', lambda r: esc(r['item'])),
         ('类型', lambda r: esc(r['type'])),
         ('处理', lambda r: esc(r['decision'])),
         ('理由', lambda r: esc(r['reason']))],
        rev))

    # 来源
    o.append(f'<h2>九、来源清单（{len(src)} 条）</h2>')
    o.append(table(
        [('ID', lambda r: esc(r['source_id'])),
         ('层级', lambda r: esc(r['source_layer'])),
         ('机构', lambda r: esc(r['publisher'])),
         ('题名', lambda r: esc(r['title'])),
         ('发布', lambda r: esc(r['published_at'])),
         ('链接', lambda r: f'<a href="{esc(r["source_url"])}">{esc(r["source_url"])}</a>'),
         ('取文', lambda r: esc(r['access']))],
        src))

    o.append('<h2>十、缺口（下一轮才动）</h2>')
    o.append('<p>① 白族项圈、白族银花、白族长命锁三项目前<b>只有名目没有实物</b>，'
             '馆藏同型器物全部是别的民族，不能移用。'
             '② 洱源、云龙两县没有银饰专文，只能靠五县并列的童帽条与一篇类型学文章支撑。'
             '③ 三须的胸前挂位有「左前侧」与「右衣襟」两说，需田野核实后才能定左右。'
             '④ 丧期是否禁戴银饰仍无原文，若做图注只能写「文献未见记载」。</p>')

    o.append('</div></body></html>')
    (HERE / 'report.html').write_text('\n'.join(o), encoding='utf-8')

    summary = f"""r20 银饰专项 · 报告摘要
生成日期：2026-12-26
交付目录：docs/{RUN}/

表：accessories {len(acc)} / craft-steps {len(craft)} / wear-rules {len(wear)} /
    regions {len(reg)} / texts {len(txt)} / sources {len(src)} /
    evidence {len(ev)} / dedup {len(ev)} / image-delta {len(ev)} / review {len(rev)}
证据分级：A {A} 条，B {B} 条；strict 0，publishable 0
影像净新：{net} 幅（基线 v2b 1256 + r20-textile 6，SHA 全无命中，最小 dHash 距离 8）
五县覆盖：鹤庆有（新华产源/甸南重银/甸北重玉）、大理有、洱源有（薄）、
          剑川有（耳环形制独有）、云龙仅童帽
三条硬结论：
  1. 三须/五须是一条可拆可戴的胸前链组，针筒+牙签+耳挖同链；甸南新娘件 12 条各 40cm。
  2. 嫁妆四件（蛇骨链、麻花镯、雕花耳环、收头簪）婚后第一天戴起、终身不卸。
  3. 焊接「地坑土炉→煤油灯吹火筒→液化气鼓风机」三代演变，是本轮工艺侧最硬的新增。
三个缺口：白族项圈/银花/长命锁无实物；洱源、云龙无专文；三须挂位左右两说。
负证据：未见「丧期禁戴银饰」原文；未见「劳作摘银」原文。
"""
    (HERE / 'report-summary.txt').write_text(summary, encoding='utf-8')
    print(f"report.html / report-summary.txt 已生成；净新 {net} 幅；A {A} / B {B}")


if __name__ == '__main__':
    main()
