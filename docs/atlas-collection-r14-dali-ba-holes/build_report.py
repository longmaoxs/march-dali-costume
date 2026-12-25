#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R14 大理坝区空洞补采 —— 离线报告生成

读同目录 evidence.csv / coverage.csv / dedup.csv / sources.csv / literature.csv /
search-log.csv，把 38 幅净新图的缩略图内联为 base64，产出 report/index.html（单文件、
离线可看、不依赖外网与字体）。图片原图取自 build/atlas-collection-r14-dali-ba-holes/images/originals/。

用法：python3 build_report.py [--img-root PATH]
"""
import argparse
import base64
import csv
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
DEF_IMG = os.path.join(REPO, 'build', 'atlas-collection-r14-dali-ba-holes', 'images', 'originals')

ap = argparse.ArgumentParser()
ap.add_argument('--img-root', default=DEF_IMG)
a = ap.parse_args()


def rd(name):
    with open(os.path.join(HERE, name), newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def thumb(path, maxw=420, q=72):
    try:
        from PIL import Image
    except ImportError:
        return ''
    if not os.path.exists(path):
        return ''
    im = Image.open(path).convert('RGB')
    im.thumbnail((maxw, maxw * 3))
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=q, optimize=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


EV = rd('evidence.csv')
COV = rd('coverage.csv')
DD = rd('dedup.csv')
SRC = rd('sources.csv')
LIT = rd('literature.csv')
SL = rd('search-log.csv')

GRADE_LABEL = {'A': '结构性可判读', 'B': '受限可读', 'C': '仅群体层面'}
OCC_LABEL = [('daily', '日常'), ('market_fair', '赶街/赶会'), ('rice_planting', '栽秧会'),
             ('sanyuejie', '三月街'), ('torch_festival', '火把节'), ('raosanling', '绕三灵'),
             ('benzhujie', '本主节'), ('kaihaijie', '开海节'), ('wedding', '婚礼')]


def occ_cell(v):
    if '→' not in v:
        return '<span class="z">%s</span>' % v if v == '0' else v
    b, af = v.split('→')
    return '<span class="up">%s ↑ %s</span>' % (b, af)


def cov_table():
    cols = ''.join('<th>%s</th>' % l for _, l in OCC_LABEL)
    rows = ''
    for r in COV:
        cells = ''.join('<td>%s</td>' % occ_cell(r['%s(before→after)' % k]) for k, _ in OCC_LABEL)
        cls = ' class="hl"' if int(r['net_new_r14']) > 0 else ''
        rows += ('<tr%s><td class="vn">%s</td>%s<td class="tot">%s</td>'
                 '<td class="neu">+%s</td><td class="tot">%s</td>'
                 '<td class="note">%s</td></tr>'
                 % (cls, r['venue'], cells, r['total_before'], r['net_new_r14'],
                    r['total_after'], r['note']))
    return ('<table class="cov"><thead><tr><th>村/地点</th>%s<th>before</th><th>净新</th>'
            '<th>after</th><th>说明</th></tr></thead><tbody>%s</tbody></table>' % (cols, rows))


def cards():
    out = ''
    for e in EV:
        img = thumb(os.path.join(a.img_root, e['local_path'].split('images/originals/')[-1])
                    if 'images/originals/' in e['local_path'] else '')
        g = e['evidence_grade']
        out += f'''<article class="card g{g}">
  <div class="ph">{('<img src="%s" alt="" loading="lazy">' % img) if img else '<div class="noimg">缩略图缺失</div>'}</div>
  <div class="body">
    <div class="hd"><b>{e['record_id']}</b><span class="tag">{e['locality']}</span><span class="tag o">{e['occasion'].split('（')[0]}</span><span class="tag g">grade {g}·{GRADE_LABEL[g]}</span></div>
    <div class="kv"><span>视角</span>{e['view']}</div>
    <div class="kv"><span>人物</span>{e['person_or_object']}</div>
    <div class="kv"><span>构件</span>{e['parts']}</div>
    <div class="kv"><span>穿着状态</span>{e['wear_state']}　<span>像素</span>{e['pixel_size']}</div>
    <div class="kv"><span>村籍依据</span>{e['identity_basis']}</div>
    <div class="qv">「{e['caption']}」</div>
    <div class="kv"><span>来源</span><a href="{e['source_url']}" target="_blank" rel="noreferrer">{e['attribution']}</a>　{e['published_at']}</div>
    <div class="kv"><span>哈希</span><code>{e['sha_dhash']}</code></div>
  </div>
</article>'''
    return out


def ex_table():
    rows = ''
    for d in DD:
        if d['decision'] != 'exclude':
            continue
        rows += ('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td><code>%s</code></td>'
                 '<td class="note">%s</td></tr>'
                 % (d['cand_id'], d['family_id'], d['locality'], d['exclude_reason'],
                    d['sha_dhash'], d['note']))
    return ('<table class="mini"><thead><tr><th>#</th><th>来源族</th><th>地点</th>'
            '<th>落选理由</th><th>dHash</th><th>说明</th></tr></thead><tbody>%s</tbody></table>' % rows)


def src_table():
    rows = ''
    for s in SRC:
        rows += ('<tr><td class="nw">%s</td><td><a href="%s" target="_blank" rel="noreferrer">%s</a></td>'
                 '<td class="nw">%s</td><td class="num">%s</td><td class="note">%s</td></tr>'
                 % (s['family_id'], s['url'], s['publisher'], s['published'],
                    s['admitted_count'], s['status_note']))
    return ('<table class="mini"><thead><tr><th>族</th><th>来源</th><th>发布方</th>'
            '<th>日期</th><th>入册</th><th>说明</th></tr></thead><tbody>%s</tbody></table>' % rows)


def lit_list():
    return ''.join(
        '<li><b>%s</b> %s —— %s<br><span class="qv">「%s」</span><br>'
        '<span class="note">用于：%s；备注：%s（文本，不计图）</span></li>'
        % (l['lit_id'], l['title'], l['media'] + ' ' + l['published'],
           l['claim_verbatim'][:260], l['use_in_round'], l['recorded_note'])
        for l in LIT)


def sl_table():
    rows = ''.join('<tr><td class="num">%s</td><td>%s</td><td>%s</td><td class="note">%s</td></tr>'
                   % (s['seq'], s['action'], (s['query_or_url'] or '')[:90], s['result'])
                   for s in SL)
    return ('<table class="mini"><thead><tr><th>#</th><th>动作</th><th>查询/地址</th>'
            '<th>结果</th></tr></thead><tbody>%s</tbody></table>' % rows)


n_new = len(EV)
graded = {g: sum(1 for e in EV if e['evidence_grade'] == g) for g in 'ABC'}
tot_b = sum(int(r['total_before']) for r in COV)
tot_n = sum(int(r['net_new_r14']) for r in COV)
tot_a = sum(int(r['total_after']) for r in COV)

HTML = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>R14 大理坝区空洞定向补采 · 离线报告</title>
<style>
:root{{--ink:#1b1d21;--sub:#5c6470;--line:#dfe3e8;--bg:#fbfbfa;--acc:#8a5a2b;--up:#2f7d4f;--no:#9aa3ad}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 -apple-system,"PingFang SC","Helvetica Neue",Arial,sans-serif;-webkit-font-smoothing:antialiased}}
.wrap{{max-width:1180px;margin:0 auto;padding:40px 24px 80px}}
h1{{font-size:clamp(22px,4vw,32px);line-height:1.3;margin:0 0 8px;font-weight:700;letter-spacing:.01em}}
h2{{font-size:clamp(18px,2.6vw,22px);margin:56px 0 14px;padding-bottom:8px;border-bottom:1px solid var(--line);font-weight:700}}
h3{{font-size:16px;margin:28px 0 8px}}
.lede{{color:var(--sub);font-size:15px;margin:0 0 24px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:26px 0 8px}}
.kpi{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 16px}}
.kpi b{{display:block;font-size:clamp(22px,3vw,28px);line-height:1.15;color:var(--acc)}}
.kpi span{{font-size:13px;color:var(--sub)}}
.tbl{{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:14px 0;border:1px solid var(--line);border-radius:12px;background:#fff}}
table{{border-collapse:collapse;width:100%;font-size:13.5px;min-width:720px}}
th,td{{padding:9px 11px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}}
th{{background:#f4f2ee;font-weight:600;white-space:nowrap;position:sticky;top:0}}
tr.hl td{{background:#fdfbf6}}
td.vn{{font-weight:600;white-space:nowrap}}
td.tot{{text-align:center;color:var(--sub)}}
td.neu{{text-align:center;font-weight:700;color:var(--up)}}
td.nw{{white-space:nowrap}}
td.note{{color:var(--sub);font-size:12.5px;min-width:180px}}
.span{{color:var(--no)}}
.up{{color:var(--up);font-weight:600;white-space:nowrap}}
.z{{color:var(--no)}}
table.mini{{min-width:640px}}
table.mini td.num{{text-align:center}}
.cards{{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px;margin-top:16px}}
.card{{background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden;display:flex;flex-direction:column}}
.card .ph{{background:#111;display:flex;align-items:center;justify-content:center;min-height:180px}}
.card .ph img{{width:100%;height:auto;display:block}}
.card .noimg{{color:#888;font-size:13px;padding:40px}}
.card .body{{padding:12px 14px 16px;font-size:13px}}
.hd{{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:8px}}
.tag{{font-size:11.5px;background:#efeee9;color:#5a5348;border-radius:999px;padding:2px 9px;white-space:nowrap}}
.tag.o{{background:#eaf1ec;color:#2f7d4f}}
.tag.g{{background:#f2ece2;color:#8a5a2b}}
.kv{{color:var(--sub);margin:3px 0}}
.kv span:first-child{{display:inline-block;min-width:64px;color:#8d949e;font-size:12px}}
.qv{{margin:8px 0;padding:8px 10px;background:#faf9f6;border-left:3px solid var(--line);color:#3a3f46;font-size:12.5px}}
code{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11.5px;color:#6b7280;word-break:break-all}}
a{{color:var(--acc)}}
.row2{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:18px}}
.panel{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 18px;font-size:14px}}
.panel h3{{margin-top:0}}
ul{{margin:8px 0 0;padding-left:1.1em}}
li{{margin:6px 0}}
.note{{color:var(--sub);font-size:12.5px}}
.foot{{margin-top:56px;padding-top:18px;border-top:1px solid var(--line);color:var(--sub);font-size:12.5px}}
@media (max-width:760px){{
 .wrap{{padding:24px 14px 56px}}
 table{{min-width:600px}}
 .cards{{grid-template-columns:1fr}}
}}
@media (max-width:420px){{
 h1{{font-size:21px}}
 .kpis{{grid-template-columns:repeat(2,1fr)}}
 table{{font-size:12.5px;min-width:520px}}
 th,td{{padding:7px 8px}}
}}
</style></head><body><div class="wrap">
<h1>R14 · 大理坝区空白补采（按 R13 空洞定向）</h1>
<p class="lede">对象：周城村、喜洲村、环湖村（双廊/康廊/长育/湾桥/银桥/海东/仁里邑/桃源/才村/龙龛）、上关一带。<br>
口径：只做定向补采，不重扫全坝区；只计净新；严格（strict）与可发布（publishable）恒为 0（无授权、无身份）；证据强弱仅用 evidence_grade 表达。</p>

<div class="kpis">
  <div class="kpi"><b>{n_new}</b><span>本轮净新幅数</span></div>
  <div class="kpi"><b>{len(DD) - n_new}</b><span>落选候选（去重/无主体/格式）</span></div>
  <div class="kpi"><b>{tot_b} → {tot_a}</b><span>坝区账总量（before→after）</span></div>
  <div class="kpi"><b>{graded['A']}/{graded['B']}/{graded['C']}</b><span>grade A/B/C</span></div>
  <div class="kpi"><b>0</b><span>strict 与 publishable</span></div>
</div>

<h2>一、四个空洞的补齐情况</h2>
<div class="row2">
  <div class="panel"><h3>① 周城村：节庆仅 1 幅 → 11 幅</h3>
    <ul>
      <li>火把节 1 → 4（补 3 幅：红衣女童、女性群像、扛竹火把行进）</li>
      <li>本主节 0 → 5（盛装女性队伍正/侧、洞经男乐手、篝火围圈、舞龙）</li>
      <li>日常 18 幅未动；政府页「周城老年妇女」3 幅经 SHA 全等判为旧账同图</li>
    </ul></div>
  <div class="panel"><h3>② 喜洲村：日常与赶街由 0 起</h3>
    <ul>
      <li>赶街/早市 0 → 8，日常 0 → 1（扎染商户侧身）</li>
      <li>栽秧会 14 幅保持；本主节、绕三灵仍 0（未找到村籍可判的喜洲本村图）</li>
      <li>早市四家来源（新浪两家、喜林苑、云南网）互不重复，dHash 最近距离 ≥12</li>
    </ul></div>
  <div class="panel"><h3>③ 环湖村：由 0 起的 5 个落点</h3>
    <ul>
      <li>双廊大建旁（本主节 1）、长育（本主节 1＋日常 1）、红山本主庙（本主节 4）、仁里邑（本主节 1）、海东镇（赶会 1）</li>
      <li>才村、龙龛、桃源、康廊仍为 0；湾桥古生、银桥西城尾只有 R13 的日常</li>
      <li>开海节：两页 9 幅全部因「常服/远景/船阵」落选，仍为 0</li>
    </ul></div>
  <div class="panel"><h3>④ 上关：本轮净增 0</h3>
    <ul>
      <li>江尾街 3＋沙坪 3（R13 赶街）保持不变；节庆与日常仍 0</li>
      <li>河尾村耆老会（正月十五送本主）只有文字，无图像；上关风土人情 100 幅在美篇，SPA 不可抽取</li>
      <li>结论：上关的空洞属「来源结构问题」，不是「不存在」</li>
    </ul></div>
</div>

<h2>二、村 × 场合矩阵（本轮前后对比）</h2>
<p class="note">before 列取自 R13 大理坝区 coverage.csv 原值（含其「喜洲镇周城村」重复登记行，仅作对账）；after = before + 本轮净新。灰字为 0，「a ↑ b」为本轮有增量。</p>
<div class="tbl">{cov_table()}</div>

<h2>三、净新 38 幅（按 record_id）</h2>
<p class="note">每张卡片的哈希为 16 位 dHash；像素为实际落盘尺寸；「构件」栏只写画面可判读者，原文未著录年龄的一律留空。</p>
<div class="cards">{cards()}</div>

<h2>四、落选候选 {len(DD) - n_new} 幅（含去重判定）</h2>
<div class="tbl">{ex_table()}</div>

<h2>五、来源族与入册数</h2>
<div class="tbl">{src_table()}</div>

<h2>六、文献与文本依据（不计图）</h2>
<ul>{lit_list()}</ul>

<h2>七、检索与下载日志</h2>
<div class="tbl">{sl_table()}</div>

<div class="foot">
<p>本报告为内部研究件：全部图像仅 media-copyright，未获再发布授权、未取得肖像权授权，strict / publishable 恒为 0，不得对外分发或用于生成式训练。</p>
<p>生成方式：<code>python3 build_report.py</code>（读同目录 CSV，缩略图内联 base64，单文件离线可看）。</p>
</div>
</div></body></html>'''

out = os.path.join(HERE, 'report')
os.makedirs(out, exist_ok=True)
p = os.path.join(out, 'index.html')
with open(p, 'w', encoding='utf-8') as f:
    f.write(HTML)
print('report ->', p, '%.1f KB' % (os.path.getsize(p) / 1024))
