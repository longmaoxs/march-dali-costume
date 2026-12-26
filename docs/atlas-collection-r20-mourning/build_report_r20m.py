# -*- coding: utf-8 -*-
"""离线报告：读同目录 CSV → report/index.html（无外链，图引用 report/thumbs）。"""
import csv, html, os

HERE = os.path.dirname(os.path.abspath(__file__))
REP = os.path.join(HERE, 'report')


def rd(n):
    p = os.path.join(HERE, n)
    return list(csv.DictReader(open(p, encoding='utf-8'))) if os.path.exists(p) else []


def e(s):
    return html.escape(s or '')


CSS = """
:root{--ink:#1b1b1b;--sub:#5c5c5c;--line:#e3ded5;--bg:#faf8f4;--acc:#3f3a44;--red:#8a3b2e;--gold:#b8862b}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.75 "Noto Serif CJK SC","Songti SC",serif}
.wrap{max-width:1180px;margin:0 auto;padding:28px 22px 64px}
header{border-bottom:3px double var(--line);padding-bottom:18px;margin-bottom:24px}
h1{font-size:26px;margin:0 0 6px;letter-spacing:.02em}
h1 small{font-size:13px;color:var(--sub);font-weight:400}
h2{font-size:18px;margin:40px 0 10px;padding-left:10px;border-left:4px solid var(--acc)}
h3{font-size:15px;margin:22px 0 6px;color:var(--red)}
p.lede{color:var(--sub);margin:8px 0 0}
.kpi{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0 4px}
.kpi div{background:#fff;border:1px solid var(--line);border-radius:6px;padding:8px 14px;min-width:100px}
.kpi b{display:block;font-size:22px;color:var(--red);line-height:1.2}
.kpi span{font-size:12px;color:var(--sub)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:16px;margin:14px 0}
figure{margin:0;background:#fff;border:1px solid var(--line);border-radius:6px;overflow:hidden}
figure img{width:100%;display:block}
figcaption{padding:8px 10px;font-size:12.5px;line-height:1.6;color:var(--sub)}
figcaption b{color:var(--ink);font-size:13px;display:block;margin-bottom:2px}
.tag{display:inline-block;font-size:11px;padding:0 6px;border:1px solid var(--line);border-radius:9px;color:var(--sub);margin-right:4px}
blockquote{margin:10px 0;padding:10px 14px;background:#fff;border-left:3px solid var(--gold);font-size:14px}
blockquote cite{display:block;margin-top:6px;font-size:12px;color:var(--sub);font-style:normal}
table{width:100%;border-collapse:collapse;margin:10px 0 6px;font-size:13px;background:#fff}
th,td{border:1px solid var(--line);padding:6px 8px;vertical-align:top;text-align:left}
th{background:#f2efe8;font-weight:600}
td.num{white-space:nowrap;font-family:ui-monospace,monospace;font-size:12px}
.muted{color:var(--sub);font-size:13px}
footer{margin-top:44px;padding-top:14px;border-top:1px solid var(--line);color:var(--sub);font-size:12px}
.warn{background:#fdf6ec;border:1px solid #ecd9b0;border-radius:6px;padding:10px 14px;font-size:13.5px}
@media(max-width:640px){.wrap{padding:18px 12px 48px}h1{font-size:21px}.grid{grid-template-columns:1fr}table{display:block;width:100%;overflow-x:auto;-webkit-overflow-scrolling:touch}td.num{white-space:normal}blockquote{padding:8px 10px}}
"""


def card(ev):
    return ('<figure><img src="thumbs/%s.jpg" alt="%s" loading="lazy">'
            '<figcaption><b>%s ｜ %s</b><span class="tag">%s 级</span>'
            '<span class="tag">%s</span><br>%s<br><span class="muted">%s ｜ %s ｜ %s</span>'
            '</figcaption></figure>') % (
        e(ev['record_id']), e(ev['item_title']), e(ev['record_id']), e(ev['item_title']),
        e(ev['evidence_grade']), e(ev['locality'] or '未注'), e(ev['caption']),
        e(ev['pixelsize'] if 'pixelsize' in ev else ev['pixel_size']),
        e(ev['published_at']), e(ev['attribution']))


def main():
    ev = rd('evidence.csv')
    ob = rd('objects.csv')
    ro = rd('roles.csv')
    gr = rd('grades.csv')
    tp = rd('text-passages.csv')
    lit = rd('literature.csv')
    so = rd('sources.csv')
    de = rd('dedup.csv')
    rv = rd('review.csv')
    co = rd('coverage.csv')
    SRC = {s['sid']: s['publisher'] for s in so}
    SRC_T = {s['sid']: s['title'] for s in so}

    n_img = len(ev)
    n_tp = len(tp)
    n_obj = len(ob)
    seen = sum(int(s['images_seen']) for s in so)

    P = ['<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width,initial-scale=1">',
         '<title>白族服饰图鉴 · R20 丧服专项</title><style>%s</style></head><body><div class="wrap">' % CSS,
         '<header><h1>丧服专项：孝布、孝帽与服色等级<small>',
         '　白族服饰图鉴 · 采集第 20 轮（专项目）｜大理州六县市｜只计净新</small></h1>',
         '<p class="lede">丧服是全库最薄的一环：此前全库 funeral 场合的可用图接近空白，'
         '文字依据也只有州政府页与两条二手词条。本轮把「孝服形制—服色等级—仪式角色—逐县分布」'
         '四件事分开立表，并把「文字依据」当主产出——因为这条线真正缺的是原文，不是照片。</p>',
         '<div class="kpi">'
         '<div><b>%d</b><span>净新图（全部 In 库）</span></div>'
         '<div><b>%d</b><span>原文段落</span></div>'
         '<div><b>%d</b><span>孝服件目</span></div>'
         '<div><b>%d</b><span>仪式角色</span></div>'
         '<div><b>%d</b><span>服色等级</span></div>'
         '<div><b>%d</b><span>来源（候选图 %d）</span></div>'
         '<div><b>0 / 0</b><span>strict / publishable Δ</span></div>'
         '</div></header>' % (n_img, n_tp, n_obj, len(ro), len(gr), len(so), seen)]

    P.append('<div class="warn"><b>先说结论。</b>孝服的「形制」这一层比预期更靠文字：'
             '孝布有尺码分档（剑川本城六尺／八尺，马登三尺五；通用词条口径 1.8m×0.3m），'
             '孝帽有材质差（白布／白麻布），孝鞋是白色胶鞋，腰系麻绳，孝男另加黑袖圈；'
             '「白—红—黄」三级色阶有三处独立记述且彼此一致。但<b>服饰实景图仍然极缺</b>：'
             '六县中只有大理市有 3 幅可用，剑川仅 1 幅门联旁证，鹤庆／洱源／云龙／宾川为 0。'
             '这不是没找，是这类照片公开可下载的极少，且大量低于 400px 门槛。</div>')

    P.append('<h2>一、逐帧记档（%d 幅）</h2>' % n_img)
    P.append('<p class="muted">最小边 ≥400px、净新、白族、能见到孝布或孝帽之一者方入册。'
             '每幅记作者／媒体／日期／原图注／村籍原文依据／授权；村籍无原文依据记「未注」，不入村统计。</p>')
    P.append('<div class="grid">')
    for x in ev:
        P.append(card(x))
    P.append('</div>')

    P.append('<h2>二、服色等级：白—红—黄，与「喜丧」是两套规则</h2>')
    P.append('<p class="muted">三级色阶按<b>代际</b>分，不按死者年龄分；「喜丧」（八十岁以上）改的是门联与'
             '哭丧要求，并不改孝服颜色。这一点常被混为一谈，本轮特别分开记。</p>')
    P.append('<table><tr><th>号</th><th>颜色</th><th>穿戴者</th><th>场合</th><th>时长</th><th>依据</th><th>说明</th></tr>')
    for g in gr:
        P.append('<tr><td class="num">%s</td><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td>'
                 '<td class="num">%s</td><td>%s</td></tr>' % (
                     g['grade_id'], e(g['color']), e(g['wearer']), e(g['occasion']),
                     e(g['duration']), e(g['text_ref']), e(g['note'])))
    P.append('</table>')

    P.append('<h2>三、孝服件目（逐件）</h2>')
    P.append('<table><tr><th>号</th><th>件</th><th>类</th><th>族属</th><th>地</th>'
             '<th>尺寸</th><th>材质／工艺</th><th>图</th><th>记</th></tr>')
    for o in ob:
        P.append('<tr><td class="num">%s</td><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td>'
                 '<td>%s</td><td>%s<br><span class="muted">%s</span></td><td class="num">%s</td>'
                 '<td>%s</td></tr>' % (
                     o['obj_id'], e(o['name']), e(o['cls']), e(o['eth']), e(o['prov']),
                     e(o['size']), e(o['material']), e(o['tech']), e(o['img_record']),
                     e(o['note'])))
    P.append('</table>')

    P.append('<h2>四、仪式角色与着装</h2>')
    P.append('<p class="muted">「有原文」与「只有职能」分开标：外家（死主）、道士／阿吒力、洞经会／经帮'
             '三类在本次可见材料里只有职能、没有任何着装描述——这是明确的缺口，不做推断填充。</p>')
    P.append('<table><tr><th>号</th><th>角色</th><th>县</th><th>头</th><th>衣</th><th>腰</th>'
             '<th>足</th><th>其他／职司</th><th>依据</th><th>级</th></tr>')
    for r in ro:
        P.append('<tr><td class="num">%s</td><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td>'
                 '<td>%s</td><td>%s</td><td>%s</td><td class="num">%s</td>'
                 '<td class="num">%s</td></tr>' % (
                     r['role_id'], e(r['role']), e(r['county']), e(r['headwear']),
                     e(r['garment']), e(r['sash']), e(r['footwear']), e(r['other']),
                     e(r['text_ref']), e(r['grade'])))
    P.append('</table>')

    P.append('<h2>五、逐县有／无</h2>')
    P.append('<table><tr><th>县市</th><th>净新图</th><th>原文段</th><th>件目</th><th>状态</th><th>说明</th></tr>')
    for c in co:
        P.append('<tr><td><b>%s</b></td><td class="num">%s</td><td class="num">%s</td>'
                 '<td class="num">%s</td><td>%s</td><td>%s</td></tr>' % (
                     e(c['county']), c['images_net_new'], c['text_passages'],
                     c['items_recorded'], e(c['status']), e(c['note'])))
    P.append('</table>')

    P.append('<h2>六、原文摘句（%d 段）</h2>' % n_tp)
    P.append('<p class="muted">逐段照录，不做改写。判据三要的是「同代原文依据」，所以凡只有转述、'
             '无直链的，一律不进此表。</p>')
    for t in tp:
        P.append('<blockquote>%s<cite>%s ｜ %s ｜ %s · %s ｜ 用途：%s</cite></blockquote>' % (
            e(t['quote']), t['tp_id'], e(SRC.get(t['sid'], t['sid'])),
            e(SRC_T.get(t['sid'], '')), e(t['locator']), e(t['use'])))

    P.append('<h2>七、去重</h2>')
    P.append('<p class="muted">基线＝atlas-index-v2b 的 image-ledger（sha256／dHash 全部键）＋ 各 worktree '
             'docs/**/evidence.csv 的 sha256／sha_dhash，去重后 6988 条 distinct 键（sha256 4769 条、dHash64 1986 条，余为旧表其他格式哈希）。'
             'sha256 全等判重复；dHash64 汉明距离 ≤4 判近似。本轮 6 帧最近距离 12–18，全部净新。</p>')
    P.append('<table><tr><th>记录</th><th>dHash64</th><th>sha256 前 16</th><th>最近基线</th>'
             '<th>距离</th><th>判定</th></tr>')
    for d in de:
        P.append('<tr><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td>'
                 '<td class="num">%s</td><td class="num">%s</td><td>%s</td></tr>' % (
                     d['candidate'], d['sha_dhash'], d['sha256_16'],
                     d['nearest_prior_hash'], d['ham_distance'], e(d['verdict'])))
    P.append('</table>')
    P.append('<h3>被剔除的候选</h3><table><tr><th>记录</th><th>判定</th><th>理由／内容</th></tr>')
    for r in rv:
        if r['decision'].startswith('reject'):
            P.append('<tr><td class="num">%s</td><td>%s</td><td>%s</td></tr>' % (
                r['record_id'], e(r['decision']), e(r['limits'])))
    P.append('</table>')

    P.append('<h2>八、文献与来源</h2>')
    for l in lit:
        P.append('<h3>%s ｜ %s ｜ %s</h3><p class="muted">%s</p>' % (
            l['lit_id'], e(l['locality']), e(l['title']), e(l['extract'])))
    P.append('<table><tr><th>号</th><th>题名</th><th>发布方</th><th>日期</th>'
             '<th>图（见／入）</th><th>备注</th></tr>')
    for s in so:
        P.append('<tr><td class="num">%s</td><td>%s</td><td>%s</td><td class="num">%s</td>'
                 '<td class="num">%s / %s</td><td>%s</td></tr>' % (
                     s['sid'], e(s['title']), e(s['publisher']), s['published_at'],
                     s['images_seen'], s['images_admitted'], e(s['note'])))
    P.append('</table>')

    P.append('<footer>离线自包含报告｜由 build_report_r20m.py 依据同目录 CSV 生成｜'
             'strict Δ=0、publishable Δ=0，仅记 evidence_grade｜不推断族属、年龄、村籍｜'
             '未登录、未绕墙、未联系机构</footer></div></body></html>')

    os.makedirs(REP, exist_ok=True)
    open(os.path.join(REP, 'index.html'), 'w', encoding='utf-8').write(''.join(P))
    print('report/index.html written')


if __name__ == '__main__':
    main()
