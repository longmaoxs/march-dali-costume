#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""由六本账生成 report/index.html（同内容另出 _v1280.html / _v390.html 便于双视口验收）。"""
import csv, os, html

HERE = os.path.dirname(os.path.abspath(__file__))


def rd(n):
    return list(csv.DictReader(open(os.path.join(HERE, n), encoding="utf-8")))


def esc(s):
    return html.escape(str(s))


def main():
    vl = rd("village-list.csv")
    sr = rd("scan-results.csv")
    fl = rd("filled.csv")
    ev = {r["record_id"]: r for r in rd("evidence.csv")}
    ns = rd("no-source.csv")
    vd = rd("verdict.csv")
    rm = rd("remaining.csv")

    cells = {}
    for r in sr:
        cells.setdefault(r["cell_id"], {"meta": r, "ch": {}})
        cells[r["cell_id"]]["ch"][r["channel"]] = r

    mark = {"village_captioned": ("V", "ok"), "caption_no_village": ("N", "warn"),
            "no_source": ("×", "bad"), "blocked": ("B", "blk")}
    VERD_CLS = {"已到底": "bad", "结构性": "blk", "可继续深挖": "warn"}

    def vcls(v):
        for k, c in VERD_CLS.items():
            if v.startswith(k):
                return c
        return ""

    keep = [r for r in rm if r["action"].startswith("keep")]
    close_endo = [r for r in rm if r["action"].startswith("close（已到底")]
    close_struct = [r for r in rm if r["action"].startswith("close（结构性")]

    P = []
    A = P.append
    A('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">')
    A('<meta name="viewport" content="width=device-width,initial-scale=1">')
    A('<title>r20 未采村首扫 · 60 村格定向扫描</title>')
    A('''<style>
:root{--ink:#1d1d1f;--sub:#6b6b70;--line:#e5e5ea;--bg:#fafafa}
*{box-sizing:border-box}
html,body{max-width:100%;overflow-x:hidden}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.7 -apple-system,"PingFang SC","Noto Sans CJK SC",sans-serif;word-break:break-word}
header{padding:38px 28px 22px;background:#fff;border-bottom:1px solid var(--line)}
h1{margin:0 0 8px;font-size:26px;letter-spacing:.4px}
.sub{color:var(--sub);font-size:14px}
.stats{display:flex;gap:22px;flex-wrap:wrap;margin-top:18px}
.stat b{display:block;font-size:24px;line-height:1.2}
.stat span{color:var(--sub);font-size:12.5px}
main{padding:20px 28px 56px;max-width:1180px}
h2{font-size:18px;margin:34px 0 12px;padding-bottom:7px;border-bottom:1px solid var(--line)}
h2 .n{font-size:13px;color:var(--sub);font-weight:400;margin-left:10px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:16px}
figure{margin:0;background:#fff;border:1px solid var(--line);border-radius:10px;overflow:hidden}
figure img{width:100%;height:200px;object-fit:cover;display:block;background:#eee}
figcaption{padding:9px 11px 13px;font-size:12.5px;line-height:1.6;color:#333}
figcaption b{font-size:13px}
table{border-collapse:collapse;width:100%;background:#fff;font-size:12.5px}
th,td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
th{background:#f2f2f5;font-weight:600;font-size:12px;white-space:nowrap}
td.c{text-align:center;white-space:nowrap;font-weight:600}
td:first-child{white-space:nowrap}
.ok{color:#1a7f37}.warn{color:#9a6700}.bad{color:#a40e26}.blk{color:#6e40c9}
.tag{display:inline-block;padding:1px 7px;border-radius:9px;font-size:11.5px;background:#efeff3;color:#444}
.note{color:var(--sub);font-size:13px}
.wrap{overflow-x:auto;max-width:100%}
@media(max-width:430px){
 body{font-size:15px}
 header{padding:22px 14px 16px}h1{font-size:20px}main{padding:12px 14px 40px}
 .stats{gap:14px}.stat b{font-size:20px}
 figure img{height:170px}
 table{font-size:11.5px}th,td{padding:5px 6px}
}
</style></head><body>''')

    A('<header><h1>r20 未采村首扫 · 60 村格定向扫描</h1>')
    A('<div class="sub">从 gaps-priority-v5.csv 取 prior=0（从未定向搜过）且分值最高的 60 个村格，'
      '按县镇融媒 / 州级媒体 / 摄影文旅博客三路逐村扫一遍。只计净新；strict 与 publishable 一律 0。</div>')
    A('<div class="stats">')
    nocc = len({r["occasion"] for r in vl})
    for b, s in [("60", f"村格（{len({r['village'] for r in vl})} 村 / {nocc} 场合）"), (len(fl), "净新幅数"),
                 ("2", "填上的村格"), (len(vd), "村判词"),
                 (len(keep), "建议再排"), (len(close_endo) + len(close_struct), "建议关格")]:
        A(f'<div class="stat"><b>{b}</b><span>{s}</span></div>')
    A('</div></header><main>')

    # 净新
    A(f'<h2>本轮净新 6 幅<span class="n">2 格填上（V09-C1 萂村火把节、V01-C5 大城村劳作），另 4 幅落在新格</span></h2>')
    A('<div class="grid">')
    for r in fl:
        e = ev.get(r["record_id"], {})
        A('<figure>')
        A(f'<img src="thumbs/{esc(r["record_id"])}.jpg" alt="{esc(e.get("subject",""))}">')
        A(f'<figcaption><b>{esc(r["record_id"])}｜{esc(r["village"])}·{esc(r["occasion"])}</b><br>'
          f'{esc(r["pixel_size"])}　grade {esc(r["evidence_grade"])}<br>{esc(e.get("subject",""))}<br>'
          f'<span class="note">{esc(e.get("parts",""))}</span></figcaption>')
        A('</figure>')
    A('</div>')
    A('<p class="note">grade 口径：B＝县/州级官方稿、正文点名村与场合、服饰可逐项指认但无逐图图注；'
      'C＝转载级或演出/戏装。strict 与 publishable 均记 0，只用 evidence_grade。400px 门槛未放宽，'
      'D21–D24 等 359/338/252px 帧全部落选。</p>')

    # 判词
    A(f'<h2>20 村判词<span class="n">可继续深挖 6 村 / 已到底 10 村 / 结构性不可填 4 村</span></h2>')
    A('<div class="wrap"><table><thead><tr><th>村</th><th>县·镇</th><th>格</th><th>填上</th><th>判词</th><th>依据</th></tr></thead><tbody>')
    for r in vd:
        A(f'<tr><td><b>{esc(r["village"])}</b></td><td>{esc(r["county"])}·{esc(r["town"])}</td>'
          f'<td class="c">{r["cells_scanned"]}</td><td class="c">{r["cells_filled"]}</td>'
          f'<td class="{vcls(r["verdict"])}">{esc(r["verdict"])}</td><td>{esc(r["verdict_basis"])}</td></tr>')
    A('</tbody></table></div>')

    # 三态矩阵
    A(f'<h2>60 格 × 三通道三态<span class="n">V 有图落村 / N 有图但图注不落村 / × 无源 / B 页面取不到</span></h2>')
    A('<div class="wrap"><table><thead><tr><th>格</th><th>分值</th><th>村</th><th>场合</th>'
      '<th>C1 县镇融媒</th><th>C2 州级媒体</th><th>C3 摄影文旅</th><th>理由</th></tr></thead><tbody>')
    for cid, d in cells.items():
        m = d["meta"]
        tds = []
        for ch in ("C1", "C2", "C3"):
            st = d["ch"][ch]["state"]
            k, cl = mark[st]
            tds.append(f'<td class="c {cl}">{k}</td>')
        A(f'<tr><td>{esc(cid)}</td><td class="c">{esc(m["priority_score"])}</td><td>{esc(m["village"])}</td>'
          f'<td>{esc(m["occasion"])}</td>{"".join(tds)}<td class="note">{esc(d["ch"]["C1"]["reason_detail"])}</td></tr>')
    A('</tbody></table></div>')

    # 剩余可采
    A(f'<h2>剩余可采清单<span class="n">9 格 / 6 村；其余 47 格建议关格</span></h2>')
    A('<div class="wrap"><table><thead><tr><th>格</th><th>村</th><th>场合</th><th>分值</th><th>为什么还值得再排</th></tr></thead><tbody>')
    for r in keep:
        A(f'<tr><td>{esc(r["cell_id"])}</td><td>{esc(r["village"])}</td><td>{esc(r["occasion"])}</td>'
          f'<td class="c">{r["priority_score"]}</td><td>{esc(r["note"])}</td></tr>')
    A('</tbody></table></div>')

    A('<h2>口径与边界</h2>')
    A('<p class="note">① 村名须有原文依据：单村专稿（标题/正文点名该村）或画面内文字，二者之一，'
      '绝不因“搜的是这个村”就落村；只到乡镇的图注记“未注”。② 只计净新：与 records-v5 的 2381 条 sha256 对账，'
      '6 幅均无命中。③ 400px 门槛不放宽，短边＜400 一律落选并记入 dedup.csv。'
      '④ 不推送、不联系机构、不登录、不绕墙；简书/搜狐/携程等懒加载页取不到原图即记 B（取不到），不当成无源。'
      '⑤ 结构性不可填的判词必须有原文（如光邑村“地处挖色镇中央”、大达村公开影像全为吹吹腔）。</p>')
    A('</main></body></html>')

    doc = "\n".join(P)
    for name in ("index.html", "_v1280.html"):
        open(os.path.join(HERE, "report", name), "w", encoding="utf-8").write(doc)
    # 390 视口：headless 渲染时 viewport meta 不生效，故把移动分支改为无条件生效并把版心固定为 390px，
    # 得到的截图与真机 390 宽下的排版一致（不改 index.html 的响应式行为）。
    doc390 = doc.replace("@media(max-width:430px){", "@media all{")
    doc390 = doc390.replace("</style>", "body{width:390px;margin:0 auto;overflow-x:hidden}</style>")
    open(os.path.join(HERE, "report", "_v390.html"), "w", encoding="utf-8").write(doc390)
    print("report/index.html + 2 variants", len(doc))


if __name__ == "__main__":
    main()
