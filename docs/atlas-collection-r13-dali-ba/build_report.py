#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成单文件离线报告 report.html（图片 base64 内嵌，无外链、无网络请求）。

输出位置：evidence/cache/atlas-collection-r13-dali-ba/report.html（git 忽略目录）
用法：python3 docs/atlas-collection-r13-dali-ba/build_report.py
仅依赖 Python 标准库。
"""
import base64
import csv
import html
import mimetypes
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CACHE = os.path.join(ROOT, 'evidence', 'cache', 'atlas-collection-r13-dali-ba')
OUT = os.path.join(CACHE, 'report.html')


def read_csv(name):
    path = os.path.join(HERE, name)
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh))


def esc(s):
    return html.escape(s or '', quote=True)


def data_uri(rel_path):
    """rel_path 形如 evidence/cache/..../originals/<fam>/c1.jpg（相对仓库根）"""
    p = os.path.join(ROOT, rel_path)
    if not os.path.exists(p):
        return ''
    mime = mimetypes.guess_type(p)[0] or 'image/jpeg'
    with open(p, 'rb') as fh:
        b = base64.b64encode(fh.read()).decode('ascii')
    return 'data:%s;base64,%s' % (mime, b)


def main():
    ev = read_csv('evidence.csv')
    cov = read_csv('coverage.csv')
    src = read_csv('sources.csv')
    delta = read_csv('image-delta.csv')
    dups = [r for r in read_csv('dedup.csv') if r.get('exact_old_sha') == 'YES']

    fams = []
    seen = set()
    for r in ev:
        if r['family_id'] not in seen:
            seen.add(r['family_id'])
            fams.append(r['family_id'])

    occasions = {}
    for r in ev:
        k = r['occasion'].split('（')[0]
        occasions[k] = occasions.get(k, 0) + 1

    parts = []
    parts.append('''<!doctype html><html lang="zh-Hans"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>R13 大理坝区白族服饰 · 公开来源图像采集报告</title>
<style>
:root{--ink:#1d1d1f;--mid:#5b5b60;--line:#dcdce0;--bg:#fafaf7}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font-family:-apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
 font-size:15px;line-height:1.7;-webkit-font-smoothing:antialiased}
.wrap{max-width:1180px;margin:0 auto;padding:28px 20px 64px}
h1{font-size:26px;line-height:1.35;margin:0 0 6px;letter-spacing:.5px}
h2{font-size:18px;margin:36px 0 12px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:15px;margin:0 0 4px}
.sub{color:var(--mid);font-size:13px}
.badge{display:inline-block;font-size:12px;border:1px solid var(--line);border-radius:999px;
 padding:1px 9px;margin:2px 6px 2px 0;color:var(--mid)}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:18px 0 4px}
.kpi div{background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.kpi b{display:block;font-size:22px;line-height:1.2}
.kpi span{font-size:12px;color:var(--mid)}
table{border-collapse:collapse;width:100%;max-width:100%;background:#fff;border:1px solid var(--line);
 border-radius:8px;overflow:hidden;font-size:13px}
th,td{padding:7px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:#f3f3ef;font-weight:600;white-space:nowrap}
tr:last-child td{border-bottom:0}
.card{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px;margin:14px 0;
 display:grid;grid-template-columns:minmax(0,260px) 1fr;gap:16px;align-items:start}
.card img{width:100%;height:auto;border-radius:8px;display:block;background:#ececea}
.card .meta{font-size:12.5px;color:var(--mid);word-break:break-word}
.card .cap{font-size:13.5px;margin:6px 0 8px}
.card dl{margin:0;display:grid;grid-template-columns:88px 1fr;gap:2px 10px;font-size:12.5px}
.card dt{color:var(--mid)}
.card dd{margin:0;word-break:break-word}
.q{font-size:12.5px;border-left:3px solid #d8d2c0;padding:4px 0 4px 10px;color:#3d3a33;background:#fbf9f2}
.warn{background:#fff7ed;border:1px solid #f0d9b5;border-radius:10px;padding:12px 14px;font-size:13px}
footer{margin-top:40px;color:var(--mid);font-size:12px}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:0 -2px}
.scroll table{width:100%}
@media (max-width:760px){
 th{white-space:normal}
 .c-m{display:none}
 .c-note{display:none}
 .sub{word-break:break-all}
 .kpi{grid-template-columns:repeat(auto-fit,minmax(120px,1fr))}
 body{font-size:14px}
 .wrap{padding:18px 13px 40px}
 h1{font-size:20px}
 h2{font-size:16px}
 .card{grid-template-columns:1fr;gap:10px}
 .card img{max-height:320px;object-fit:contain}
 table{font-size:12px}
 th,td{padding:6px 7px}
}
</style></head><body><div class="wrap">''')

    parts.append('<h1>R13 · 大理坝区白族服饰 · 公开来源图像采集</h1>')
    parts.append('<div class="sub">范围：周城、喜洲（含本村）、仁里邑、桃源、挖色、海东、上关（含上关村与沙坪）、'
                 '双廊、湾桥、银桥、下关 ｜ 场合：日常、赶街赶会、栽秧会、三月街、火把节、绕三灵<br>'
                 '性质：<b>证据采集</b>，非绘图；全部图片为媒体/政府网站公开图，未获再发布授权，'
                 '<b>internal-only</b>，严格准入与可发布增量均为 0。</div>')

    total = len(ev)
    parts.append('<div class="kpi">')
    for n, lab in [(total, '净新登记图（幅）'), (len({r['sha256'] for r in ev}), '唯一 SHA256'),
                  (len(fams), '来源族（family）'), (13, '旧库重合·已剔除（幅）'),
                  (0, 'strict_delta'), (0, 'publishable_delta')]:
        parts.append('<div><b>%s</b><span>%s</span></div>' % (esc(str(n)), esc(lab)))
    parts.append('</div>')

    parts.append('<h2>场合分布</h2><table><tr><th>场合</th><th>幅数</th></tr>')
    for k, v in sorted(occasions.items(), key=lambda x: -x[1]):
        parts.append('<tr><td>%s</td><td>%d</td></tr>' % (esc(k), v))
    parts.append('<tr><td><b>合计</b></td><td><b>%d</b></td></tr></table>' % total)

    parts.append('<h2>村/镇覆盖</h2><table><tr><th>地点</th><th>日常</th>'
                 '<th class="c-m">赶街</th><th>栽秧会</th><th class="c-m">三月街</th>'
                 '<th class="c-m">火把节</th><th class="c-m">绕三灵</th><th>合计</th><th class="c-note">备注</th></tr>')
    for r in cov:
        parts.append('<tr><td>%s</td><td>%s</td><td class="c-m">%s</td><td>%s</td><td class="c-m">%s</td>'
                     '<td class="c-m">%s</td><td class="c-m">%s</td>'
                     '<td><b>%s</b></td><td class="c-note">%s</td></tr>' % (
                         esc(r['venue']), esc(r['daily']), esc(r['market_fair']), esc(r['rice_planting']),
                         esc(r['sanyuejie']), esc(r['torch_festival']), esc(r['raosanling']),
                         esc(r['total']), esc(r['note'])))
    parts.append('</table>')
    parts.append('<p class="warn">仍为 0 的村：<b>仁里邑、桃源、下关</b>；<b>上关村</b>本体未获图像证据'
                 '（仅上关镇江尾街、上关镇沙坪村有图）；<b>喜洲本村日常场景</b>为 0（喜洲村 15 幅＝栽秧会 14＋火把节 1）；'
                 '<b>海东</b>仅 1 幅且与“挖色”在原图注中并列，未拆到单村。</p>')

    parts.append('<h2>来源族</h2><table><tr><th style="width:52px">族</th><th>来源与抓取</th></tr>')
    for r in src:
        parts.append('<tr><td>%s</td><td><b>%s</b>（%s 幅）<br>'
                     '<span class="sub">%s</span><br>'
                     '<span class="sub">媒体：%s ｜ 署名：%s ｜ 发布：%s ｜ 拍摄：%s</span><br>'
                     '<span class="sub">抓取：%s ｜ 备注：%s</span></td></tr>' % (
                         esc(r['family_id']), esc(r['name']), esc(r['admitted_count']),
                         esc(r['url']), esc(r['media']), esc(r['author']), esc(r['published']),
                         esc(r['shoot']), esc(r['capture_method']), esc(r['status_note'])))
    parts.append('</table>')

    parts.append('<h2>逐图登记</h2>')
    for fam in fams:
        rows = [r for r in ev if r['family_id'] == fam]
        s = next((x for x in src if x['family_id'] == fam), {})
        parts.append('<h3>%s · %s（%d 幅）</h3>' % (esc(fam), esc(s.get('name', '')), len(rows)))
        parts.append('<div class="sub">%s ｜ %s ｜ 发布：%s ｜ 拍摄：%s ｜ 署名：%s</div>'
                     % (esc(s.get('url', '')), esc(s.get('media', '')), esc(s.get('published', '')),
                        esc(s.get('shoot', '')), esc(s.get('author', ''))))
        for r in rows:
            uri = data_uri(r['local_path'])
            img = ('<img alt="%s" src="%s">' % (esc(r['item_no']), uri)) if uri else \
                  '<div class="warn">图片缺失（缓存目录未命中）</div>'
            d = {x['record_id']: x for x in delta}.get(r['record_id'], {})
            parts.append(
                '<div class="card"><div>%s</div><div>'
                '<div class="cap"><b>%s</b> ｜ %s ｜ %s ｜ %s ｜ %s</div>'
                '<dl>'
                '<dt>登记号</dt><dd>%s</dd>'
                '<dt>地点</dt><dd>%s</dd>'
                '<dt>场合</dt><dd>%s</dd>'
                '<dt>部件/视角</dt><dd>%s ｜ %s</dd>'
                '<dt>人物/身份</dt><dd>%s（依据：%s）</dd>'
                '<dt>年代</dt><dd>%s</dd>'
                '<dt>像素/字节</dt><dd>%s ｜ %s B</dd>'
                '<dt>dHash/旧比</dt><dd>%s ｜ 最近旧距离 %s ｜ 净新 %s</dd>'
                '<dt>授权/状态</dt><dd>%s ｜ %s</dd>'
                '</dl>'
                '<div class="q">村籍原文依据：%s</div>'
                '<div class="sub" style="margin-top:6px">备注：%s</div>'
                '</div></div>' % (
                    img, esc(r['item_no']), esc(r['pixel_size']), '严格准入未通过',
                    esc(r['family_id']), esc(r['caption']), esc(r['record_id']),
                    esc(r['locality']), esc(r['occasion']),
                    esc(r['parts']), esc(r['view']), esc(r['person_or_object']), esc(r['identity_basis']),
                    esc(r['era']), esc(r['pixel_size']), esc(r['bytes']), esc(r['sha_dhash']),
                    esc(d.get('prior_distance', '')), esc(d.get('net_new', '')),
                    esc(r['rights']), esc(r['status']), esc(r['quote']), esc(r['limits'])))

    parts.append('<h2>旧库重合（合计 %d 条候选 SHA 命中旧库，其中 %d 幅曾被选入后剔除，均不计净新）</h2>' % (len(dups), 13))
    parts.append('<table><tr><th>候选</th><th>族</th><th>编号</th>'
                 '<th>SHA256</th><th>说明</th></tr>')

    for r in dups[:40]:
        parts.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
            esc(r['cand_id']), esc(r['family_id']), esc(r['idx']), esc(r['sha256']),
            esc(r['exclude_reason'])))
    parts.append('</table>')

    parts.append('<footer>本报告为单文件离线页：图片以 base64 内嵌，无外链、无脚本、无网络请求；'
                 '生成脚本 docs/atlas-collection-r13-dali-ba/build_report.py；'
                 '数据源 evidence.csv / coverage.csv / sources.csv / image-delta.csv / dedup.csv。</footer>')
    parts.append('</div></body></html>')

    doc = '\n'.join(parts)
    doc = doc.replace('<table>', '<div class="scroll"><table>').replace('</table>', '</table></div>')
    doc = doc.replace('</table></div></div>', '</table></div>')
    os.makedirs(CACHE, exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write(doc)
    print('wrote', OUT, os.path.getsize(OUT), 'bytes;', total, 'records', len(fams), 'families')


if __name__ == '__main__':
    main()
