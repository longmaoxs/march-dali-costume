# -*- coding: utf-8 -*-
"""生成 atlas-attribution-fix 单文件离线报告（安全文本，无外链/图片/外部请求）。

输出到工作区 Git 忽略目录 build/atlas-attribution-fix/offline-report.html；
不在 docs/atlas-attribution-fix/ 下写入 HTML 或图片（遵守“报告只留本地忽略目录”）。
"""
import csv
import hashlib
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
WS = BASE.parent.parent
OUT_DIR = WS / 'build' / 'atlas-attribution-fix'
REPORT = OUT_DIR / 'offline-report.html'

TOPICS = {
    'T1': '上关鱼尾帽（省博2020展签/图录原注；上关镇 vs 喜洲镇上关村）',
    'T2': '云南民族博物馆4104“勒墨人/云南兰坪”与拉玛人/那马人关系及征集卡线索',
    'T3': '“荛村”原报道原文与所指（是否萂村之误）',
    'T4': '六合彝族乡是否有白族妇女装证据（白依人火彝勿混用）',
    'T5': '喜洲本村、邓川镇、保山阿石寨公开实拍证据',
    'T6': '彩龙社区原帖与甸南/金墩乡片区归属',
    'T7': '松鹤村属茈碧湖镇等已确认项与待考项交叉核对',
}

FINDINGS = [
    ('上关鱼尾帽：省博2020展签/预告只写“上关鱼尾帽金花服”，未注镇/村/馆藏号，图录未获',
     '云南省博物馆2020“蝴蝶泉边好梳妆——白族服饰精品展”的公众号预告、云南网、昆明信息港/春城文艺三处文字一致：只作“上关鱼尾帽金花服”+形制描述，无“上关镇/上关村”字样；公开检索未获该展图录或藏品卡。2017七彩云南民族赛装文化节同型名获银奖，称“上关地区的传统鱼尾服”，仍只到“地区”。',
     'T1 / EV-01 / EV-02 / AF01–AF03'),
    ('“上关”两义并存；口述把“上关”与“江尾”并列，提示不能直接等同',
     '上关镇=原洱源县江尾镇（2004年1月划归大理市并更名，13村含江尾）；喜洲镇另有上关村（龙首关/上关花故里）。云南网2024访谈把鱼尾帽流行范围写作“邓川、右所、上关、江尾和双廊一带”，其中“上关”与“江尾”并列；云南民族博物馆月历又称鱼尾帽流行于凤羽镇和邓川镇一带。上述只能作间接线索，省博“上关”仍标“镇/村未定”。',
     'T1 / EV-03 / EV-04 / EV-05 / AF04 / AF05 / AF51–AF53'),
    ('4104“勒墨人/云南兰坪”：族称并置有民族志依据，不再是简单冲突；具体支系仍待征集卡',
     '馆卡原文“白族女服/传统服装/云南兰坪 麻、贝质/白族支系‘勒墨人’传统服装”，无馆藏号/年代/尺寸/征集信息。大理州博物馆把“那马”“勒墨”并列为白族他称，并称兰坪是大理州外白族人口较集中地区；民族志/学术摘要载兰坪那马人（拉玛）被当地傈僳族称为“勒墨人”，《维西夷人图》称喇马，傈僳称勒墨（拉玛谐音）；工具书称“勒墨”即“那马”的转音，那马住澜沧江、勒墨住怒江，约四五百年前自澜沧江迁怒江。云南日报/云岭先锋报道云南民族博物馆“来自怒江边的白族妇女服饰”为麻布、几何纹，融怒族麻织与傈僳几何纹，与4104麻、贝质/拼贴围裙特征相符（报道未给编号）。',
     'T2 / EV-06–EV-11 / EV-37 / AF06–AF17'),
    ('4104结论：保留馆卡原文，由“冲突存疑”改标“部分确认（族称可通、具体支系待征集卡）”',
     '既不能把4104直接等同兰坪拉玛标准器，也不能把它直接等同碧江勒墨支系；不改馆卡，另立“兰坪拉玛人/那马人”档；仍缺馆方征集卡/分类依据/馆藏号/采集村/年代/尺寸，以及4104与“怒江边白族女服”是否同一件的直接对应。',
     'T2 / RV-02 / AF06 / AF14'),
    ('“荛村”：公开检索无云南/大理/宾川地名结果，旧账round3–8无“荛村”，不能证实为萂村之误',
     'web_search与必应精确检索“荛村”+白族/大理/宾川，仅见“荛”字字典/词条、山西太谷“荛村孙公”（号荛村）、贵州从江“下荛村”、湖南安化“大荛村”等与云南白族无关条目。旧账round4/5/8均作“萂村”。萂（Wō）村属宾川县大营镇萂村村委会，千年白族古村，2006省级非遗保护区、中国传统村落、2007历史文化名村；“萂”字字典不收、外地书信作窝/凹/挝等同音字。仍未找到含“荛村”的原报道/上下文。',
     'T3 / EV-12 / EV-13 / EV-42 / AF18–AF20'),
    ('六合彝族乡：白族共居有官方记载，但白族妇女装公开图文证据仍为0；白依人火草衣是彝族支系，不得混用',
     '六合彝族乡官方概况：鹤庆县唯一民族乡，13村委会145村民小组，主要居住着白、彝、汉、苗等民族；白依人自称夸萼氏、为彝族支系。王文铭《鹤庆白族服饰》（《大理文化》2005(1):43-44）列“朴实醒目的松桂六合姑娘妇女装”，但全文无内容配图、无六合乡具体村/形制描述，原刊图未获。鹤庆县松桂镇龙珠村“尖尖帽/啾啾帽”属松桂镇，不能移作六合乡证据。六合乡公开服饰影像/培训为白依人火草衣；中江1957从六合划出，今属龙开口镇中江村委会，无直接服饰图文。',
     'T4 / EV-14–EV-18 / AF21–AF27'),
    ('松鹤村属洱源县茈碧湖镇（交叉核对确认）',
     '大理州政府2026《梅乡秘境引客来》明写“洱源县茈碧湖镇松鹤村”；大理日报2026-09-08同稿同句；《洱源概述》列茈碧湖镇13村委会含松鹤；云南省行政区划代码DB53/T 1176.14-2023列松鹤村532930100212。2025梅花文化季梅林走秀只写“洱源县松鹤村”、逐图无队伍题注，仅活动语境；不归凤羽/邓川/右所。',
     'T7 / EV-34 / RV-09 / AF32–AF35'),
    ('喜洲本村：行政/中心镇区明确，本村可定位服饰图/馆藏仍0；芸作在周城村',
     '喜洲镇13行政村含喜洲村、周城村、上关村；中心镇区主要为喜洲村；喜洲村/周城村均为中国传统村落。央广网明确芸作银绣工作坊在“喜洲镇周城村”，9位绣娘均周城村民。新增微信公众号“一年一度喜洲栽秧会”线索：村民群众在喜洲镇正义坊下穿白族盛装、头饰（记者杨丹妮/谢华新；微信验证页未绕，仅检索摘要）；正义坊位于喜洲古镇/喜洲村核心，但报道只写“喜洲镇”，未写“喜洲村”，无逐图村籍题注。',
     'T5 / EV-19 / EV-20 / AF41 / AF42 / AF48'),
    ('邓川镇：行政与右所镇分开；本镇新增文本/活动线索，但日常服饰实拍单图仍0',
     '邓川镇4村（新州/旧州/腾龙/中和）；右所镇14村（含团结/腊坪）；城西自然村属团结村委会，不是行政村。旧账round6 4图为右所镇团结村/城西村，不是邓川镇本镇；round8杨富花籍贯邓川但照片摄于大理古城摆摊，不能当邓川镇实地服饰图。新增：云南日报2026-08-07记邓川镇新州村白家小院白族妇女火把节凤仙花染甲（非服饰）；微信公众号邓川火把节“演员身着绚丽民族服饰”（舞台表演，微信验证页未绕）；《洱源县民族宗教志》有“1960年代邓川地区白族少女头饰”仅目录（付费未取）。',
     'T5 / EV-21–EV-25 / AF36 / AF37 / AF47'),
    ('阿石寨：新增2018保山市纪委阿石寨村宣讲实拍1图（两位老人着民族服饰，会议场景）；7米包头/日常服饰图仍缺',
     '保山市纪委市监委2018-01-31《隆阳瓦窑：用少数民族语言宣讲十九大精神》明写“1月30日宣讲组首先到阿石寨村……两位身着民族服饰的老人在会议室认真聆听宣讲”，并附1图；隆阳区政府2022-11-06阿石寨村法治宣传附1图（文字未述服饰）。故“阿石寨无公开实地服饰图”可改为“有1幅2018年官方会议报道实拍（村籍明确、无服饰细目/人物题注）”。阿石寨=瓦窑镇行政村，白族96%以上；瓦窑三寨=阿石寨/阿依寨/旧寨三个行政村；旧账瓦窑2020/2019图逐图未注村寨/民族，仍不能当阿石寨单村图；7米多长白/黑布包头、对襟衣/彩袖筒/长围腰仍只有文本。',
     'T5 / EV-26–EV-28 / EV-38 / AF39 / AF40 / AF43–AF45'),
    ('彩龙社区是网络互动平台，不是村；2021帖只到鹤庆/甸南、18图题注无村名',
     '彩龙社区（clzg.cn）是昆明信息港旗下网络互动社区（2007-01-01上线，2008年纳入），内容来自用户创作。2021-02-25帖《鹤庆甸南白族婚礼》（作者踏雪轻鸿）标题“鹤庆甸南”，正文只到“大理鹤庆/甸南”，18图逐图题注无村名；图18“新娘子就是我，嘻嘻”是作者自述新娘；作者姓名/年龄/村籍/摄影者/授权/肖像同意均未证。旧账round4/5已取同帖；应从“具体村”名单剔除彩龙。',
     'T6 / EV-30 / EV-31 / AF30 / AF31'),
    ('甸南不是乡镇，是鹤庆坝子最南部传统片区名，官方明确主要流传于金墩乡',
     '《甸南刺绣》明确“主要流传于坝子最南端甸南地区的金墩乡”；金墩乡辖17村委会（含银河、化龙），白族占80%，称“文化甸南”；现行鹤庆县无甸南镇/乡。杨文焕=金墩乡化龙村；杨芝雄=金墩乡银河村赵家登自然村（现居云鹤镇）。旧账“鹤庆·甸南”应写“鹤庆县金墩乡（甸南片区）”；多数报道/帖文仍只到片区，具体村名未注。',
     'T6 / EV-32 / EV-33 / EV-41 / AF28 / AF29 / AF49 / AF50'),
    ('交叉核对：上关、六合/中江、兰坪、阿石寨/瓦窑、喜洲/周城、邓川/右所、彩龙/甸南、萂村/荛村',
     '已确认项与待考项逐项复核见review.csv RV-09–RV-17与corrections.tsv 110条对照：行政归属（松鹤→茈碧湖、甸南→金墩、中江→龙开口、城西→团结村委会、上关镇/上关村两义、喜洲/周城/芸作三层）可据官方页确认；服饰形制/村籍/授权仍按原层级保留待考，不把推断当定论。',
     'T7 / RV-09–RV-17 / corrections.tsv'),
    ('访问边界与证据净增：只公开网络、未登录/未绕限制/未联系机构；本轮图片与严格/可发布净增均0',
     '微信验证页（省博月历/喜洲栽秧会/邓川火把节/兰坪白族稿等）、云南民族博物馆证书过期站点、360doc/中研院直连超时、史志库付费内页、CNKI全文均未绕；只引公开检索摘要或沿用旧账缓存。本目录不含图片字节，报告仅存本地忽略目录 build/atlas-attribution-fix/；所有来源未见可分发许可/肖像同意，严格/可发布净增仍为0。',
     '边界 / search-log.csv / README.md'),
]


def read_csv(path, delim=','):
    with path.open(encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter=delim))


def esc(x):
    return html.escape('' if x is None else str(x), quote=True)


def table(section_id, header, rows, row_class, data_attr=None):
    out = [f'<div class="tablewrap"><table id="{section_id}"><thead><tr>']
    for h in header:
        out.append(f'<th>{esc(h)}</th>')
    out.append('</tr></thead><tbody>')
    for i, r in enumerate(rows, 1):
        attrs = f' class="{row_class}"'
        if data_attr:
            attrs += f' {data_attr}="{esc(r.get("action", ""))}"'
        out.append(f'<tr{attrs}>')
        for h in header:
            val = esc(r.get(h, ''))
            out.append(f'<td>{val}</td>')
        out.append('</tr>')
    out.append('</tbody></table></div>')
    return ''.join(out)


def main():
    corr = read_csv(BASE / 'corrections.tsv', '\t')
    ev = read_csv(BASE / 'evidence.csv')
    rev = read_csv(BASE / 'review.csv')
    src = read_csv(BASE / 'sources.csv')
    dd = read_csv(BASE / 'dedup.csv')
    sl = read_csv(BASE / 'search-log.csv')

    # stats
    from collections import Counter
    actions = Counter(r['action'] for r in corr)
    statuses = Counter(r['status'] for r in corr)
    tiers = Counter(r['evidence_tier'] for r in ev)
    rev_res = Counter(r['resolution'] for r in rev)
    frames = [
        ('补证主题', 7, 'T1–T7：上关鱼尾帽 / 4104 / 荛村 / 六合 / 喜洲·邓川·阿石寨 / 彩龙·甸南 / 交叉核对'),
        ('新证据条目', len(ev), f"明确记载 {tiers['明确记载']} / 间接推断 {tiers['间接推断']} / 存疑 {tiers['存疑']}"),
        ('旧账更正/标注条目', len(corr), f"更正 {actions['更正']} / 标注 {actions['标注']} / 确认 {actions['确认']}；仍待考 {statuses['仍待考']}"),
        ('复核小项', len(rev), '7项主问题 + 10项已确认/待考交叉核对'),
        ('来源', len(src), f"新检索 {sum(1 for d in dd if d['match_status']=='new')} / 旧账或已引 {len(dd)-sum(1 for d in dd if d['match_status']=='new')}"),
        ('外链/图片/外部请求', '0 / 0 / 0', '单文件离线报告；URL 以纯文本展示，不嵌图'),
    ]
    stat_cards = ''.join(
        f'<div class="stat"><div class="num">{esc(v)}</div><div class="lab">{esc(k)}</div><div class="sub">{esc(sub)}</div></div>'
        for k, v, sub in frames)

    findings = ''.join(
        f'<article class="finding"><h3>{i+1}. {esc(t)}</h3><p>{esc(b)}</p><div class="refs">{esc(ref)}</div></article>'
        for i, (t, b, ref) in enumerate(FINDINGS))

    topic_cards = []
    for r in rev:
        topic_cards.append(
            f'<article class="topic-card" data-topic="{esc(r["topic_id"])}">'
            f'<div class="cardhead"><code>{esc(r["review_id"])}</code> <b>{esc(TOPICS.get(r["topic_id"], r["topic_id"]))}</b>'
            f'<span class="badge res-{esc(r["resolution"])}">{esc(r["resolution"])}</span>'
            f'<span class="badge ev-{esc(r["evidence_level"])}">{esc(r["evidence_level"])}</span></div>'
            f'<p><b>问题：</b>{esc(r["question"])}</p>'
            f'<p><b>结论/发现：</b>{esc(r["finding"])}</p>'
            f'<p><b>已确认：</b>{esc(r["confirmed"])}</p>'
            f'<p><b>待证/未决：</b>{esc(r["ambiguous_or_unresolved"])}</p>'
            f'<p><b>建议动作：</b>{esc(r["recommended_action"])}</p>'
            f'<div class="refs">来源：{esc(r["source_ids"])} ｜ 影响记录：{esc(r["affected_records"])}</div>'
            f'</article>')
    topic_cards = ''.join(topic_cards)

    corr_table = table('corrections',
                       ['correction_id', 'topic_id', 'round', 'record_type', 'record_id', 'action', 'status',
                        'evidence_level', 'old_attribution_issue', 'correction_or_annotation', 'evidence_ids', 'notes'],
                       corr, 'corr-row', 'data-action')
    ev_table = table('evidence',
                     ['evidence_id', 'topic_id', 'item_or_claim', 'source_ids', 'source_urls', 'quote_excerpt',
                      'evidence_tier', 'resolution', 'old_records', 'pending', 'notes'],
                     ev, 'ev-row')
    rev_table = table('review',
                      ['review_id', 'topic_id', 'question', 'finding', 'evidence_level', 'resolution', 'confirmed',
                       'ambiguous_or_unresolved', 'recommended_action', 'source_ids', 'affected_records', 'notes'],
                      rev, 'review-row')
    src_table = table('sources',
                      ['source_id', 'title', 'publisher', 'author', 'published_at', 'accessed_at', 'url', 'page_type',
                       'access_status', 'reliability', 'quote_excerpt', 'used_for', 'notes'],
                      src, 'source-row')
    dd_table = table('dedup', ['dedup_id', 'topic_id', 'source_id', 'url', 'match_status', 'matched_ref', 'action', 'notes'],
                     dd, 'dedup-row')
    sl_table = table('searchlog',
                     ['seq', 'topic_id', 'route', 'method', 'query_or_url', 'public_status', 'result_summary',
                      'stop_or_switch', 'notes'],
                     sl, 'search-row')

    buttons = ''.join(
        f'<button class="fbtn" data-filter-action="{esc(a)}">{esc(label)}</button>'
        for a, label in [('ALL', '全部'), ('更正', '更正'), ('标注', '标注'), ('确认', '确认')])

    html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>白族服饰地名与支系归属补证（atlas-attribution-fix）</title>
<style>
:root{{--ink:#1d2733;--muted:#5b6b7c;--line:#d8e0e8;--bg:#f5f7fa;--card:#ffffff;--accent:#8a3b2e;--accent2:#2e5d7a;}}
*{{box-sizing:border-box;}}
html,body{{margin:0;padding:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;line-height:1.68;}}
body{{font-size:15px;}}
.wrap{{max-width:1240px;margin:0 auto;padding:20px 18px 56px;}}
header.hero{{background:linear-gradient(135deg,#263849,#4d2f2a);color:#fff;border-radius:14px;padding:26px 26px 20px;margin-bottom:18px;}}
header.hero h1{{margin:0 0 8px;font-size:26px;line-height:1.35;}}
header.hero p{{margin:6px 0;color:#e8eef5;}}
header.hero .meta{{font-size:13px;color:#cfdae5;}}
section{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px 18px 16px;margin:16px 0;}}
h2{{font-size:20px;margin:0 0 12px;border-left:4px solid var(--accent);padding-left:10px;}}
h3{{font-size:16px;margin:0 0 6px;}}
p{{margin:7px 0;}}
code{{background:#eef2f6;border:1px solid #dbe3ea;border-radius:4px;padding:1px 5px;font-size:12.5px;word-break:break-word;}}
.stats{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:12px 0 4px;}}
.stat{{background:#f8fafc;border:1px solid var(--line);border-radius:10px;padding:12px;}}
.stat .num{{font-size:20px;font-weight:700;color:var(--accent2);}}
.stat .lab{{font-weight:600;}}
.stat .sub{{font-size:12.5px;color:var(--muted);}}
.findings{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;}}
.finding{{background:#fbfcfd;border:1px solid var(--line);border-left:4px solid var(--accent2);border-radius:8px;padding:10px 12px;}}
.finding h3{{color:#243b4e;}}
.finding p{{font-size:13.6px;color:#2a3744;margin:4px 0;}}
.refs{{font-size:12px;color:var(--muted);margin-top:4px;word-break:break-word;}}
.topic-card{{border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:8px;padding:12px 14px;margin:10px 0;background:#fcfbfa;}}
.cardhead{{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:6px;}}
.badge{{display:inline-block;border-radius:999px;padding:1px 8px;font-size:12px;border:1px solid var(--line);background:#f2f6fa;color:#33475b;}}
.res-更正{{background:#eaf6ee;border-color:#a9d5b6;color:#1f6b3a;}}
.res-部分确认{{background:#fff7e6;border-color:#e6c37a;color:#7a5410;}}
.res-存疑,.res-未找到{{background:#fdecec;border-color:#e4a3a3;color:#8a2c2c;}}
.ev-明确记载{{background:#eaf3fb;border-color:#a8c8e6;color:#1f4f78;}}
.ev-间接推断{{background:#f5f0fb;border-color:#cbb8e6;color:#55357a;}}
.ev-存疑{{background:#fdecec;border-color:#e4a3a3;color:#8a2c2c;}}
.controls{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:6px 0 12px;}}
input#q{{flex:1 1 220px;min-width:0;padding:8px 10px;border:1px solid #b9c6d3;border-radius:8px;font-size:14px;background:#fff;}}
.fbtn{{padding:6px 12px;border:1px solid #b9c6d3;border-radius:999px;background:#fff;cursor:pointer;font-size:13px;}}
.fbtn.active{{background:var(--accent2);border-color:var(--accent2);color:#fff;}}
.tablewrap{{width:100%;max-width:100%;overflow-x:auto;border:1px solid var(--line);border-radius:8px;margin:8px 0 4px;}}
table{{width:100%;border-collapse:collapse;font-size:12.4px;table-layout:fixed;}}
th,td{{border-bottom:1px solid #e5ebf1;padding:7px 8px;vertical-align:top;text-align:left;word-break:break-word;overflow-wrap:anywhere;}}
th{{background:#eef3f8;color:#26384a;position:sticky;top:0;}}
tr:last-child td{{border-bottom:0;}}
tbody tr:nth-child(even){{background:#fbfcfd;}}
td code{{font-size:11.5px;}}
.small{{font-size:12.5px;color:var(--muted);}}
.legend{{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 10px;}}
footer{{color:var(--muted);font-size:12.5px;margin-top:18px;text-align:center;}}
@media (max-width:760px){{
  .wrap{{padding:12px 10px 40px;}}
  header.hero{{padding:18px 14px;border-radius:10px;}}
  header.hero h1{{font-size:20px;}}
  .stats{{grid-template-columns:repeat(2,minmax(0,1fr));}}
  .findings{{grid-template-columns:1fr;}}
  table{{font-size:11.4px;}}
  th,td{{padding:5px 5px;}}
  section{{padding:12px 10px;border-radius:10px;}}
  h2{{font-size:17px;}}
}}
@media (max-width:420px){{
  .stats{{grid-template-columns:1fr;}}
}}
</style>
</head>
<body>
<div class="wrap">
<header class="hero">
  <h1>白族服饰地名与支系归属补证（atlas-attribution-fix）</h1>
  <p>针对 <code>docs/atlas-geography-check</code> 列出的7组歧义/更正逐项补证，并对 atlas-collection 第3–8轮受影响记录编号另立更正/标注对照表（不改旧账）。</p>
  <p class="meta">2026-12-20 ｜ 只公开网络、不登录、不绕限制、不联系机构 ｜ 图片与报告仅存本地 Git 忽略目录 ｜ 安全文本交付：docs/atlas-attribution-fix/</p>
</header>

<section>
  <h2>报数</h2>
  <div class="stats">{stat_cards}</div>
  <p class="small">说明：本轮不新增图片，所有图片计数/授权/肖像结论维持0；证据层级只用“明确记载 / 间接推断 / 存疑”；“补充线索”表示只作线索、不作定论。旧账（round3–8、geography-check、branch-history、rounds-r3r4）均未修改。</p>
</section>

<section id="findings">
  <h2>关键发现（14条）</h2>
  <div class="findings">{findings}</div>
</section>

<section id="topics">
  <h2>7项补证结果与交叉核对（17条复核）</h2>
  <div class="legend"><span class="badge">结论</span><span class="badge res-更正">更正</span><span class="badge res-部分确认">部分确认</span><span class="badge res-存疑">存疑</span><span class="badge res-未找到">未找到</span></div>
  {topic_cards}
</section>

<section id="corrections-sec">
  <h2>第三至八轮受影响的记录编号更正/标注对照表（{len(corr)}条）</h2>
  <p class="small">按旧账实际记录编号逐条给出：原归属问题 → 处理动作（更正/标注/确认）→ 新表述/待证项。证据记录包含 round3/4/5/6/7/8 的 <code>ACx-…</code>；round6白依人为 <code>dedup/review</code> cid；分支档为 <code>BRANCH:…</code>。旧账不改，仅本表另立。</p>
  <div class="controls">
    <input id="q" type="search" placeholder="搜索地名/记录号/证据号/关键词（如：上关、4104、甸南、松鹤）" autocomplete="off">
    {buttons}
  </div>
  {corr_table}
  <p class="small" id="corr-count"></p>
</section>

<section id="evidence-sec">
  <h2>证据台账（{len(ev)}条：出处URL、原文摘录、证据层级、待证项）</h2>
  {ev_table}
</section>

<section id="review-sec">
  <h2>复核表（{len(rev)}行）</h2>
  {rev_table}
</section>

<section id="sources-sec">
  <h2>来源台账（{len(src)}条；URL以纯文本展示，可搜索/复制回查）</h2>
  {src_table}
</section>

<section id="dedup-sec">
  <h2>去重对照（{len(dd)}条；本轮无新增图片，按来源/证据去重）</h2>
  {dd_table}
</section>

<section id="searchlog-sec">
  <h2>检索日志与止点（{len(sl)}条）</h2>
  {sl_table}
</section>

<section id="method">
  <h2>口径与边界</h2>
  <p><b>1. 只公开网络：</b>仅访问公开无登录页面/公开检索结果/馆方公开页/政府公开页/公开PDF；微信验证页、360doc超时、中研院超时、史志库付费内页、云南民族博物馆证书过期站点均未绕；只引检索摘要或沿用旧账缓存。未联系任何机构、未登录、未上传图片。</p>
  <p><b>2. 不改旧账：</b>atlas-collection round3–8、atlas-geography-check、atlas-evidence-index（branch-history / rounds-r3r4）均未修改；本目录只新增安全文本与对照表。</p>
  <p><b>3. 证据层级：</b>“明确记载”=官方页/馆卡/权威媒体原文直接写出行政隶属/族称/标签；“间接推断”=上下文/他称/转音/同类特征可推但原文未直书；“存疑”=来源冲突、仅检索摘要或未找到。推断不写成定论。</p>
  <p><b>4. 不把推断当结论：</b>省博“上关”镇/村未定；4104具体支系待征集卡；“荛村”未找到、仅疑误；六合乡白族妇女装公开图文0；喜洲本村/邓川镇本镇日常服饰单图0；阿石寨2018会议图无服饰细目、7米包头实物仍缺；彩龙帖村籍/授权未证。</p>
  <p><b>5. 图片/授权：</b>本目录不含任何图片字节；报告仅存本地忽略目录 build/atlas-attribution-fix/，不推送；图片/报告/原始缓存均留本地忽略目录。所有来源未见可分发许可/肖像同意，严格/可发布增量仍为0。</p>
</section>

<footer>atlas-attribution-fix · 单文件离线报告 · 外链0 / 图片0 / 外部请求0 · 2026-12-20</footer>
</div>
<script>
(function(){{
  var state = {{q: '', action: 'ALL'}};
  var q = document.getElementById('q');
  var rows = Array.prototype.slice.call(document.querySelectorAll('#corrections tbody tr.corr-row'));
  var allRows = Array.prototype.slice.call(document.querySelectorAll('tbody tr'));
  var countEl = document.getElementById('corr-count');
  var btns = Array.prototype.slice.call(document.querySelectorAll('.fbtn'));
  function matchesAction(row){{
    return state.action === 'ALL' || row.getAttribute('data-action') === state.action;
  }}
  function apply(){{
    var needle = state.q.trim().toLowerCase();
    var corrVisible = 0;
    allRows.forEach(function(row){{
      var isCorr = row.classList.contains('corr-row');
      var text = (row.textContent || '').toLowerCase();
      var ok = (!needle || text.indexOf(needle) !== -1) && (!isCorr || matchesAction(row));
      row.classList.toggle('hidden', !ok);
      row.style.display = ok ? '' : 'none';
      if (isCorr && ok) corrVisible++;
    }});
    if (countEl) countEl.textContent = '当前显示 ' + corrVisible + ' / ' + rows.length + ' 条更正/标注对照。';
  }}
  q.addEventListener('input', function(){{ state.q = q.value; apply(); }});
  btns.forEach(function(btn){{
    btn.addEventListener('click', function(){{
      btns.forEach(function(b){{ b.classList.remove('active'); }});
      btn.classList.add('active');
      state.action = btn.getAttribute('data-filter-action');
      apply();
    }});
  }});
  var allBtn = btns.filter(function(b){{ return b.getAttribute('data-filter-action') === 'ALL'; }})[0];
  if (allBtn) allBtn.classList.add('active');
  apply();
}})();
</script>
</body>
</html>
'''
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(html_doc, encoding='utf-8')
    raw = REPORT.read_bytes()
    manifest = {
        'generated_at': '2026-12-20',
        'report_path': str(REPORT.relative_to(WS)),
        'report_bytes': len(raw),
        'report_sha256': hashlib.sha256(raw).hexdigest(),
        'counts': {
            'corrections': len(corr), 'evidence': len(ev), 'review': len(rev),
            'sources': len(src), 'dedup': len(dd), 'search_log': len(sl),
            'findings': len(FINDINGS), 'topic_cards': len(rev),
        },
        'outputs': {},
    }
    for name in ['corrections.tsv', 'evidence.csv', 'review.csv', 'sources.csv', 'dedup.csv', 'search-log.csv']:
        b = (BASE / name).read_bytes()
        manifest['outputs'][name] = {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}
    (BASE / 'build-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('report:', REPORT, len(raw), 'bytes')
    print('manifest:', BASE / 'build-manifest.json')


if __name__ == '__main__':
    main()
