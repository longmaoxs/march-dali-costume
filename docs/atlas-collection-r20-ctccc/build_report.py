#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 report.html（1280／390 双视口验收载体）。数据读同目录 CSV 快照。"""
import csv, json, os, html, re

HERE = os.path.dirname(os.path.abspath(__file__))


def rd(p):
    return list(csv.DictReader(open(os.path.join(HERE, p), encoding="utf-8")))


objs = rd("ctccc-objects.csv")
dims = rd("dims.csv")
vs = rd("vs-diannan.csv")
ni = rd("new-independent.csv")
blk = rd("blocked.csv")

from collections import Counter
cat = Counter(r["type_leaf"] for r in objs)
cat_rows = "".join(
    f"<tr><td>{k}</td><td class=num>{v}</td><td class=num>{sum(1 for r in objs if r['type_leaf']==k and r['desc_flag'].startswith('有'))}</td></tr>"
    for k, v in cat.most_common())

premise = [
    ("97.8×68.3", "CTCCC 0011270000「手縫壓線花蝶紋圍腰」周城型老妇盛装", "是本轮 CTCCC", "数字与卡片逐字相符"),
    ("57×46", "云南省博物馆藏「白族女子套装」藏品卡（鸿蒙艺术云库转载，S-OBJ-ZC-01）", "不是", "本轮未复访该页"),
    ("80×55", "《滇之锦绣》画册摘录（S-OBJ-ZC-03，页码待查）", "不是", "该书由云南省标准化研究院编著、中国质检出版社出版，与 CTCCC 无关"),
]
premise_rows = "".join(f"<tr><td class=num>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in premise)

field_rows = [
    ("登錄編號", "209 / 209", "10 位数字，与 URL 一致"),
    ("藏品類型", "209 / 209", "三级路径，如「服裝 / 下身衣著 / 圍腰」"),
    ("中文名稱", "209 / 209", "其中 185 件只是通名（「上衣」「背心」「鞋」「帽」），无型名"),
    ("使用地理範圍", "209 / 209", "粒度只到州：雲南省 157、大理州 51、大理白族自治州 1"),
    ("族群", "209 / 209", "白族 205；另 4 件为「白族工廠製／白族及其周圍民族／白族、漢族／白族、彝族」"),
    ("使用時間（年代）", "0 / 209", "全空"),
    ("材質", "0 / 209", "全空；材质只出现在简述文字里"),
    ("技法", "0 / 209", "全空"),
    ("藏品簡述", "24 / 209", "185 件只有名称＋尺寸"),
    ("長／寬／高", "208 / 161 / 57", "公分一位小数；0.0 意为未量，无量法、无测量人、无日期"),
    ("征集地／征集人／征集日期／原始授权", "0 / 209", "模板里根本没有这些字段"),
]
field_html = "".join(f"<tr><td>{a}</td><td class=num>{b}</td><td>{c}</td></tr>" for a, b, c in field_rows)

axis_rows = [
    ("0011270000", "手縫壓線花蝶紋圍腰", "97.8 × 68.3", "1.349", "1.432", "長＝横向幅宽，寬＝垂高", "B"),
    ("0011240000", "立領右衽黑絨布背心", "71.5 × 61.0", "0.832", "0.853", "長＝衣长（纵），寬＝身宽（横）", "B"),
    ("0011260000", "立領右衽長衫", "111.5 × 122.8", "1.050", "1.101", "長＝衣长，寬＝通袖长", "B"),
    ("0061250000", "上衣（中年妇女盛装）", "87.0 × 107.0", "1.000", "1.230", "長＝衣长，寬＝通袖长（拍摄带俯角，只算方向）", "C"),
]
axis_html = "".join(
    f"<tr><td class=num>{a}</td><td>{b}</td><td class=num>{c}</td><td class=num>{d}</td><td class=num>{e}</td><td>{f}</td><td>{g}</td></tr>"
    for a, b, c, d, e, f, g in axis_rows)

vs_html = "".join(
    f"<tr><td>{r['part_diannan']}</td><td>{r['diannan_value']}</td><td>{r['ctccc_best_candidate']}</td>"
    f"<td class=num>{r['ctccc_value']}</td><td>{r['comparability']}</td><td><b>{r['verdict']}</b></td><td>{r['note']}</td></tr>"
    for r in vs)

ni_html = "".join(
    f"<tr><td>{r['cid']}</td><td>{r['part']}</td><td>{r['scope']}</td><td class=num>{r['n_before']}</td>"
    f"<td class=num>{r['tier_before']}</td><td class=num>{r['n_after']}</td><td class=num>{r['tier_after']}</td>"
    f"<td><b>{r['change']}</b></td><td>{r['note']}</td></tr>" for r in ni)

blk_html = "".join(
    f"<tr><td>{r['resource']}</td><td>{r['kind']}</td><td class=num>{r['status']}</td><td>{r['what_is_blocked']}</td><td>{r['action_taken']}</td></tr>"
    for r in blk)

HTML = f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>R20-CTCCC｜辅仁大学中华服饰文化中心·白族馆藏逐件核录</title>
<style>
  :root {{ --ink:#1c1c1e; --mut:#5b5b60; --line:#d9d9de; --bg:#faf9f7; --accent:#8a1f2b; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
         font:16px/1.7 -apple-system,"PingFang SC","Hiragino Sans GB","Noto Sans CJK SC",sans-serif; }}
  .wrap {{ max-width:1120px; margin:0 auto; padding:40px 24px 72px; }}
  h1 {{ font-size:30px; line-height:1.3; margin:0 0 8px; letter-spacing:-.01em; }}
  h2 {{ font-size:21px; margin:44px 0 12px; padding-bottom:6px; border-bottom:2px solid var(--ink); }}
  h3 {{ font-size:17px; margin:24px 0 8px; }}
  .meta {{ color:var(--mut); font-size:14px; }}
  .lead {{ background:#fff; border:1px solid var(--line); border-left:4px solid var(--accent);
           padding:16px 18px; margin:20px 0 8px; border-radius:4px; }}
  .lead b {{ color:var(--accent); }}
  ul {{ padding-left:22px; }} li {{ margin:4px 0; }}
  .tw {{ overflow-x:auto; -webkit-overflow-scrolling:touch; margin:14px 0 8px; border:1px solid var(--line); border-radius:6px; background:#fff; }}
  table {{ border-collapse:collapse; width:100%; min-width:560px; font-size:14.5px; }}
  th,td {{ text-align:left; vertical-align:top; padding:9px 12px; border-bottom:1px solid var(--line); }}
  th {{ background:#f1efec; font-weight:600; white-space:nowrap; }}
  tr:last-child td {{ border-bottom:0; }}
  .num {{ font-variant-numeric:tabular-nums; white-space:nowrap; }}
  .cap {{ color:var(--mut); font-size:13px; margin:4px 0 0; }}
  code {{ background:#efeee9; padding:1px 5px; border-radius:3px; font-size:13.5px; }}
  .kv {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:10px; margin:14px 0; }}
  .kv div {{ background:#fff; border:1px solid var(--line); border-radius:6px; padding:12px 14px; }}
  .kv span {{ display:block; color:var(--mut); font-size:13px; }}
  .kv b {{ font-size:22px; }}
  footer {{ margin-top:48px; padding-top:14px; border-top:1px solid var(--line); color:var(--mut); font-size:13px; }}
  @media (max-width:640px) {{
    .wrap {{ padding:24px 16px 56px; }}
    h1 {{ font-size:23px; }}
    h2 {{ font-size:19px; }}
    table {{ min-width:0; }}
    table, thead, tbody, tr, td {{ display:block; width:100%; }}
    thead {{ display:none; }}
    tr {{ border-bottom:2px solid var(--line); padding:6px 0; }}
    tr:last-child {{ border-bottom:0; }}
    td {{ border:0; padding:5px 12px; }}
    td::before {{ content:attr(data-l); display:block; color:var(--mut); font-size:12px; }}
    .num {{ white-space:normal; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <h1>R20-CTCCC｜辅仁大学中华服饰文化中心·白族馆藏逐件核录</h1>
  <p class="meta">2026-12-26（UTC+8）｜只计净新｜strict = 0、publishable = 0｜只用 evidence_grade（A／B／C）</p>

  <div class="lead">
    <b>一句话：</b>209 件白族馆藏逐件读完，件件有号有尺寸，但<b>没有年代、没有材质、没有技法、没有量法、没有村籍</b>；
    甸南在库里是 0 件，<b>拿不到第二独立源</b>；同时查出任务前提里 57×46 与 80×55 并不是 CTCCC 的数。
  </div>

  <div class="kv">
    <div><span>抓到件数</span><b>209 件</b></div>
    <div><span>有尺寸的件数</span><b>208 / 161 / 57</b><span>長 / 寬 / 高</span></div>
    <div><span>能升 2＋ 的部件</span><b>0 个</b></div>
    <div><span>甸南第二独立源</span><b>未得</b></div>
    <div><span>打不开的页</span><b>2 个 403</b></div>
    <div><span>净新图像</span><b>0 幅</b></div>
  </div>

  <h2>一、任务前提要先订正两处</h2>
  <p>任务把「57×46、97.8×68.3、80×55」都记在 CTCCC 名下。逐条核完，只有中间一件是它的。</p>
  <div class="tw"><table>
    <thead><tr><th>数值</th><th>真实出处</th><th>是本轮 CTCCC</th><th>备注</th></tr></thead>
    <tbody>{premise_rows}</tbody>
  </table></div>
  <p class="cap">同理，「衣长 87/107、71.5/61、111.5/122.8」三组确为 CTCCC，但分属上衣、背心、长衫三个品类，不是同品类三件。</p>

  <h2>二、这个源的字段实况（209 张馆卡逐件直读）</h2>
  <div class="tw"><table>
    <thead><tr><th>字段</th><th>有值</th><th>说明</th></tr></thead>
    <tbody>{field_html}</tbody>
  </table></div>
  <p class="cap">关键反证：同库苗族件 0044971000 能登记到「從江縣 / 西山鎮岑扛村」，说明白族件只到州是编目事实，不是系统能力上限。</p>

  <h2>三、量法：209 件全 unknown，四件可用照片反推方向</h2>
  <p>馆卡只写「長／寬／高（單位：公分）」。图测＝平铺照中藏品的像素包围盒宽高比（水印已排除）；数值比＝卡片兩數之比。</p>
  <div class="tw"><table>
    <thead><tr><th>藏品号</th><th>品名</th><th>卡片数值</th><th>图测宽高比</th><th>数值比</th><th>判定</th><th>级</th></tr></thead>
    <tbody>{axis_html}</tbody>
  </table></div>
  <p class="cap">围腰那条：若按「長＝垂高」读，图测比应为 68.3/97.8＝0.694，与实测 1.349 正相反 → 97.8 是横向幅宽，IC08「围腰长 97.8」读反了。衣长／摆宽那条：CTCCC <b>没有「摆宽」字段</b>，有袖的 122.8／107.0 是通袖长，唯一无袖背心的 61.0 才是身宽 → IC22「摆宽」一栏在本源不成立。</p>

  <h2>四、甸南：八个部件，一件对不上</h2>
  <div class="tw"><table>
    <thead><tr><th>甸南部件事项</th><th>甸南数值</th><th>CTCCC 最近候选</th><th>CTCCC 数值</th><th>可比性</th><th>判定</th><th>说明</th></tr></thead>
    <tbody>{vs_html}</tbody>
  </table></div>

  <h2>五、增量判定（与 IC01—IC24 对齐）</h2>
  <div class="tw"><table>
    <thead><tr><th>cid</th><th>部件</th><th>范围</th><th>原独立源</th><th>原档</th><th>现独立源</th><th>现档</th><th>变化</th><th>说明</th></tr></thead>
    <tbody>{ni_html}</tbody>
  </table></div>
  <p class="cap">CTCCC 不是新源：v0.2 判据表已有 FAM-CTCCC（S-OBJ-ZC-04）。本轮把它从「一个数字」做成「209 件可核账目」，结论是<b>零点五条腿变不成一条腿</b>——它能给量级，不能给量法，也不给村籍。</p>

  <h2>六、按类目分布（209 件）</h2>
  <div class="tw"><table>
    <thead><tr><th>类目</th><th>件数</th><th>其中有简述</th></tr></thead>
    <tbody>{cat_rows}</tbody>
  </table></div>

  <h2>七、打不开与做不到</h2>
  <div class="tw"><table>
    <thead><tr><th>资源</th><th>性质</th><th>状态</th><th>挡了什么</th><th>处理</th></tr></thead>
    <tbody>{blk_html}</tbody>
  </table></div>

  <h2>八、账目</h2>
  <ul>
    <li>净新图像 <b>0 幅</b>：209 件 299 图已在 <code>atlas-collection</code> round3 入账（纳入 177 件 254 图），本轮不重复计。</li>
    <li>表：物件 209 行、尺寸 105 行、甸南对照 8 行、增量判定 8 行、阻断 7 行、来源 14 行。</li>
    <li>strict = 0、publishable = 0；评级只用 A／B／C。A 只给「本轮直读原页」的字段值；量法语义一律 B／C；推断性数字标 C。</li>
  </ul>

  <footer>R20-CTCCC · 2026-12-26 · docs/atlas-collection-r20-ctccc · 不推送、不联系机构、不登录、不绕墙</footer>
</div>
</body>
</html>
"""

# 移动端卡片模式需要 data-l：按表格顺序逐表加标签（不跨表覆盖）
BLOCKS = [
    ["数值", "真实出处", "是本轮 CTCCC", "备注"],                                       # 1 前提订正
    ["字段", "有值", "说明"],                                                           # 2 字段实况
    ["藏品号", "品名", "卡片数值", "图测宽高比", "数值比", "判定", "级"],                # 3 量法
    ["甸南部件", "甸南数值", "CTCCC 候选", "CTCCC 数值", "可比性", "判定", "说明"],      # 4 甸南
    ["cid", "部件", "范围", "原独立源", "原档", "现独立源", "现档", "变化", "说明"],     # 5 增量
    ["类目", "件数", "其中有简述"],                                                     # 6 分布
    ["资源", "性质", "状态", "挡了什么", "处理"],                                       # 7 阻断
]


def label_rows(block_html, labels):
    def repl(m):
        row = m.group(0)
        cells = re.findall(r"<td[^>]*>.*?</td>", row, flags=re.S)
        if len(cells) != len(labels):
            return row
        new = row
        for c, lab in zip(cells, labels):
            new = new.replace(c, c.replace("<td", f'<td data-l="{lab}"', 1), 1)
        return new
    return re.sub(r"<tr><td.*?</tr>", repl, block_html, flags=re.S)


parts = HTML.split("<table>")
assert len(parts) - 1 == len(BLOCKS), (len(parts) - 1, len(BLOCKS))
out = [parts[0]]
for chunk, labels in zip(parts[1:], BLOCKS):
    out.append(label_rows(chunk, labels))
HTML = "<table>".join(out)

open(os.path.join(HERE, "report.html"), "w", encoding="utf-8").write(HTML)
print("report.html written", len(HTML))
