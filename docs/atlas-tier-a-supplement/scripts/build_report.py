# -*- coding: utf-8 -*-
"""Build single-file offline report for atlas-tier-a-supplement.

Reads safe-text tables in docs/atlas-tier-a-supplement/ and local evidence
originals in build/atlas-tier-a-supplement/selected/ (Git-ignored), embeds
resized JPEG data URIs, and writes:
  build/atlas-tier-a-supplement/report/offline-report.html
  docs/atlas-tier-a-supplement/report-image-map.csv
  docs/atlas-tier-a-supplement/build-manifest.json

No external links/resources, no network access, no image bytes in docs/.
"""
import base64, csv, hashlib, html, io, json
from collections import Counter
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
WS = BASE.parent.parent
WORK = WS / 'build' / 'atlas-tier-a-supplement'
SEL = WORK / 'selected'
OUT_DIR = WORK / 'report'
REPORT = OUT_DIR / 'offline-report.html'

THEMES = {
    'T1': ('周城实婚同场新人/周城型馆藏', '目标A格：DR-0414–DR-0426（13格）+ 周城婚后/日常语境'),
    'T2': ('凤羽镇老年日常全套与实名原注', '目标A格：DR-0552–DR-0556（5格）+ 凤凰帽原摄影/授权'),
    'T3': ('金华严格人物工艺/同人侧背/原图署名', '目标A格：DR-0819–DR-0823（5格）'),
    'T4': ('甸南新娘头饰与织物局部高清/逐图图注', '目标A格：DR-0699–DR-0700（2格）'),
}

FINDINGS = [
    ('周城同人同套正/侧/背与细节：腾讯转载26画面25幅为旧库同/近，0新增帧；同场新人正/侧后/背仍缺纯侧全身/四视图',
     '腾讯转载云南广播电视台交通之声《苍洱婚韵》（2026-11-11）可读全文与26幅画面，其25幅与旧库同/近（dMin 0–2），仅1幅末尾栏目海报排除；原文明确新郎杨启相/新娘杨全敏与婚仪段标题（搭彩棚/正席之日/戴花冠/新郎披红戴花/新娘吃“辞娘饭”/迎亲马车/拜大四方/新娘进夫家门/喜门牌/三道茶），但无逐幅摄影署名；未新增任何同场/同套画面。',
     'TAS-01;TAS-02 / RV-01 / S05'),
    ('周城已婚/日常新入口：学习强国《不一样的衣服·白族》周城已婚日常视频封面1幅 + 搜狐《老物件》织布奶奶1幅（马雯摄，未具名）',
     '学习强国页面（标注2026-12-22；镜像页2026-12-24）经公开boot-source取回摘要、制作/出镜名单（出镜人员杨美池、段树金；支持单位芸作银绣坊）与pc-poster-big封面（1899×1068；非视频帧）；封面含版式字遮挡，未逐人绑定。搜狐桌面页解析得“周城村织布奶奶 马雯 摄”（2025-10-03中共大理州委宣传部；未具名，不绑定杨来发）。两图补日常/老人入口，非婚服A格直接补证。',
     'TAS-01;TAS-02 / RV-03 / S01;S02'),
    ('周城型馆藏原摄影/采集地/授权：CTCCC新站仅4件、无采集地/征集卡/摄影者/年代/尺标，页脚权利链接为占位',
     'CTCCC数位博物馆新站检索“周城”仅4件：上衣0061250000（AF-120）、背心0011240000（AF-121）、长衫0011260000（AF-122）、围腰0011270000（旧AC3）；字段仍为登錄編號/族群/性別/地區(中國)/時期(空白)/藏品類型/材質/技法/尺寸/描述/Hashtag；4图均旧图、净新0；法律聲明/隱私政策/Cookie/授權規則链接均为href="#"占位。无采集村/征集卡/摄影者/授权线索，“周城型”仍为类型名≠村籍。',
     '' + ' / RV-02 / S06'),
    ('凤羽老年日常全套/实名原注：本轮无新增凤羽穿戴人物图；凌峰凤凰帽页3图与旧库同字节；新增1篇肖像展口述文献与1幅凤凰帽书版器物图',
     '洱源县政府《图说洱源·凤凰帽》（2025-10-14，摄影师凌峰）3图重下SHA与旧库round3 newmedia同字节，净新0；文字补别名（鱼尾帽/凤冠帽/姑姑帽/底弟帽/鼓钉帽）与形制（两片鱼尾形帽帮缝合、后沿翘起）。云南网2026-11-16书屋/肖像展稿补15次采风/105志愿者/81位口述/200余位肖像/2025-11五展区/李启顺、曾丽霞、田飞，但无逐图实名绑定/服饰图。华服志/腾讯镜像得“白族刺绣鱼尾帽（又称凤凰帽）传世实物，藏于中国民族文化宫”书版图（TAS-03，采集地/支系未注，归未归支系器物）。',
     'TAS-03 / RV-04;RV-05;RV-06 / S10;S12;S13'),
    ('金华镇工艺语境新增13幅（杨银梅/新仁村妈妈工坊/云南艺术学院拼图），但仍非严格人物四视图；杨银梅原图署名明确',
     '春城晚报2026-12-14《银针载匠心 巧手暖乡邻》1幅：“杨银梅（中）带着绣娘制作布扎”，本报记者李丽摄影报道；正文金华镇新仁村、2019省级非遗代表性传承人。剑川县政府2026-08-19“妈妈工坊”培训班11幅：金华镇新仁村银梅布扎体验馆；正文提及赵怀珠/史寿美/李红霞；无逐图题注/摄影署名。云南艺术学院2024-01-16调研1幅4拼图：金华镇布扎/黑陶，正文提赵怀珠/刘丽湖/张瑞珍。均为工艺/教学场景，多现代便装，无同人侧背/盛装四视图。',
     'TAS-04;TAS-05..TAS-16 / RV-07 / S07;S08;S09'),
    ('金华同人侧背与原图署名：华服志/腾讯镜像得欧阳子龙署名与三河村“背后”群像，但三河村为独立支系、同人同套未证，不入金华A格',
     '逐图署名：剑川坝区中年/老年妇女服饰 欧阳子龙 摄；剑川县金华镇三河村白族妇女服饰 欧阳子龙 摄；剑川县金华镇三河村白族妇女服饰背后 欧阳子龙 摄（图片选自大理床单厂艺术区公众号）。新增4幅：剑川坝区老年妇女群像（TAS-17，未注金华镇）、三河村政府图群像（TAS-18）、三河村欧阳子龙群像（TAS-19）、三河村服饰背后群像（TAS-20）。原图注未标同人同套，背后仅群像；“金华镇三河村”属三河支系档，不作金华A格严格计数。',
     'TAS-17;TAS-18;TAS-19;TAS-20 / RV-08 / S10'),
    ('金华严格18张授权/肖像仍是首要缺口；省博金华白族新娘服仍无藏品号/高清图/图录',
     '旧账金华严格18（人物13/鞋5）可发布0；本轮新增的工艺/教学图同样无开放许可/肖像同意；华服志镜像复核省博2020展“剑川金华白族新娘服”图为旧库同帧（dMin 0），文字列黑包头/青色右衽衬衫/黑蓝拼接比甲/白羊皮披毡/挑花飘带浅蓝镶边大围腰/千层底圆口绣花鞋，仍无藏品号/原图/图录；非鞋部件背面/人物背面仍缺。',
     '/ RV-09;RV-13 / S10'),
    ('甸南逐图图注补全8幅旧图（人民网英文版）+ 新增1幅视频封面海报；头饰/织物局部高清与同人侧背仍未新增',
     'People’s Daily Online英文版（2025-05-14）8幅图全部与旧库people-dn-01..08同/近（0新画面），提供8条英文逐图图注与摄影署名（姜泽/李庆芳）：试戴新娘装/教刺绣/带培训班/妇女学绣/儿童虎头帽/居家刺绣等；英文原文“Diannan town”与行政不符（甸南为金墩乡片区），保留原文。学习强国/鹤庆县融媒体2026-01-08视频页经公开boot-source取回摘要与pc-poster-big封面（TAS-21；海报字“福马贺新岁/非遗润童心/敬茶服”），非头饰/织物局部高清。',
     'TAS-21 / RV-10 / S03;S04'),
    ('甸南盘盘帽/帽花左右/镜像文字依据与止点：60道褶/帽口15cm/帽花在左/8cm金链为口述报道；微信“约7cm葵花/4层次”仅检索摘要，未读全文',
     '大理文旅2022-05-28（谢同希）引杨文焕：盘盘帽平顶圆形、分平顶与帽口两层连体、下层60道褶、上下层用篾环作衬、帽口边两道黑辫子、帽花“穿戴时帽花在左”、帽花中心约8cm金链、帽口直径15cm；2016年据老绣品复原云肩；甸南五村化龙/金墩/银河/邑头/孝廉。微信《惊艳时光的甸南白族新娘装》验证页止点，仅检索摘要提“葵花直径约7厘米/4层次/8cm金链”；民族时报原页404仅摘要；均非图像实测/未读全文，帽花左右与镜像仍待独立同件正反/未镜像原图核验。',
     '/ RV-10;RV-11 / S11;S15;S19'),
    ('净增与去重：109唯一候选 → 纳入净新研究/补充线索21、旧图同/近41、排除47；严格净增0、可发布净增0、同人同套正/侧/背全身0',
     '旧库扫描15,935图（SHA 9,602、dHash 8,120）；候选109唯一文件：new 21（T1 2/T2 1/T3 17/T4 1）、old-near 34、old-duplicate 7、excluded-out-of-scope 40、excluded-ambiguous 5、excluded-scope 1、excluded-video-frame 1。新增21幅仅研究/补充线索（图片与报告留本地忽略目录），严格准入+0、可发布+0；旧账零修改、零上传、零外联机构。',
     'dedup.csv / RV-12;RV-13 / search-log SL-22'),
    ('访问路线与止点：学习强国boot-source公开接口部分解除JS壳止点；微信5条验证页、小红书2帖、搜狗验证码、站点超时/404均按规则停止',
     '新路线：学习强国 /data/app/<id>.js 公开元数据可取回摘要/名单/视频封面（无登录；未取视频帧）；CTCCC新站可检索但无采集地/授权；微信公众号多篇返回“环境异常/完成验证”验证页、小红书“页面不见了”/登录提示、搜狗验证码、必应结果偏泛化、yunnan.china.com与Podscan超时、ccwb杨来发2026与民族时报原页404；全部记录止点，未绕验证/登录/付费，未反复重试。',
     '/ RV-14 / search-log.csv / sources.csv'),
]

def read_csv(path, delim=','):
    with path.open(encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter=delim))

def esc(x):
    return html.escape('' if x is None else str(x), quote=True)

def table(section_id, header, rows, row_class, cols=None):
    out = [f'<div class="tablewrap"><table id="{section_id}"><thead><tr>']
    for h in header:
        out.append(f'<th>{esc(h)}</th>')
    out.append('</tr></thead><tbody>')
    keys = cols if cols else header
    for r in rows:
        out.append(f'<tr class="{row_class}">')
        for k in keys:
            out.append(f'<td>{esc(r.get(k, ""))}</td>')
        out.append('</tr>')
    out.append('</tbody></table></div>')
    return ''.join(out)

def dhash(img):
    im = img.convert('RGB').resize((9, 8))
    px = list(im.getdata()); bits = 0
    for y in range(8):
        row = y * 9
        for x in range(8):
            l = sum(px[row + x]) / 3
            r = sum(px[row + x + 1]) / 3
            bits = (bits << 1) | (1 if l > r else 0)
    return f'{bits:016x}'

def main():
    ev = read_csv(BASE / 'evidence.csv')
    cap = read_csv(BASE / 'captions.csv')
    dd = read_csv(BASE / 'dedup.csv')
    rev = read_csv(BASE / 'review.csv')
    src = read_csv(BASE / 'sources.csv')
    lit = read_csv(BASE / 'literature.csv')
    sl = read_csv(BASE / 'search-log.csv')

    # embed images
    img_by_id = {}
    image_map_rows = []
    for e in ev:
        eid = e['evidence_id']
        p = SEL / f'{eid}.jpg'
        if not p.exists():
            raise FileNotFoundError(f'missing selected image {p}; run local collection step or restore build/')
        raw = p.read_bytes()
        orig_sha = hashlib.sha256(raw).hexdigest()
        with Image.open(p) as im:
            w, h = im.size
            disp = im.convert('RGB').copy()
            disp.thumbnail((960, 960))
            buf = io.BytesIO()
            disp.save(buf, format='JPEG', quality=78, optimize=True)
            data = buf.getvalue()
            dw, dh = disp.size
        b64 = base64.b64encode(data).decode('ascii')
        img_by_id[eid] = (f'data:image/jpeg;base64,{b64}', dw, dh)
        image_map_rows.append({
            'evidence_id': eid,
            'original_path': e['local_path'],
            'original_sha256': orig_sha,
            'original_bytes': len(raw),
            'width': w, 'height': h,
            'embedded_sha256': hashlib.sha256(data).hexdigest(),
            'embedded_bytes': len(data),
            'display_width': dw, 'display_height': dh,
        })
    with (BASE / 'report-image-map.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['evidence_id','original_path','original_sha256','original_bytes','width','height','embedded_sha256','embedded_bytes','display_width','display_height'])
        w.writeheader(); w.writerows(image_map_rows)

    cnt = Counter(r['decision'] for r in dd)
    new_imgs = len(ev)
    strict_zero = all(r['strict_delta'] == '0' for r in ev)
    pub_zero = all(r['publishable_delta'] == '0' for r in ev)
    theme_counts = Counter(r['theme'] for r in ev)
    frames = [
        ('净新增研究/补充线索图', new_imgs, f"T1 {theme_counts['T1']} / T2 {theme_counts['T2']} / T3 {theme_counts['T3']} / T4 {theme_counts['T4']}；全部internal-only"),
        ('严格准入净增', 0, '本轮21幅均未过S1–S7；严格与可发布分开计数'),
        ('可发布净增', 0, '无开放再分发许可/肖像同意；未联系机构'),
        ('同人同套正/侧/背全身', 0, '全库仍0；本轮无任何新增四视图'),
        ('唯一候选 / 去重', f"{len(dd)}", f"new {cnt['new']} / old-near {cnt['old-near']} / old-duplicate {cnt['old-duplicate']} / 排除 {cnt['excluded-out-of-scope']+cnt['excluded-ambiguous']+cnt['excluded-scope']+cnt['excluded-video-frame']}"),
        ('证据 / 图注 / 复核', f"{len(ev)} / {len(cap)} / {len(rev)}", '逐图出处、原文图注、人物与场合依据、授权状态'),
        ('来源 / 文献 / 检索日志', f"{len(src)} / {len(lit)} / {len(sl)}", '含止点（验证页/登录/超时/404）'),
        ('外链 / 外部资源 / 图片字节入库', '0 / 0 / 0', '单文件离线报告；图片仅本地忽略目录'),
        ('旧账修改', 0, 'round3–10、form-pilot、attribution-fix、readiness均未改；不推送'),
    ]
    stat_cards = ''.join(
        f'<div class="stat"><div class="num">{esc(v)}</div><div class="lab">{esc(k)}</div><div class="sub">{esc(sub)}</div></div>'
        for k, v, sub in frames)

    findings = ''.join(
        f'<article class="finding"><h3>{i+1}. {esc(t)}</h3><p>{esc(b)}</p><div class="refs">{esc(ref)}</div></article>'
        for i, (t, b, ref) in enumerate(FINDINGS))

    theme_cards = []
    for tid, (name, targets) in THEMES.items():
        erows = [r for r in ev if r['theme'] == tid]
        # find related review rows by theme token
        rrows = [r for r in rev if r['theme'] == tid]
        conclusion = '；'.join(f"{r['review_id']} {r['resolution']}" for r in rrows) or '—'
        tcards = ''.join(
            f'<li><code>{esc(r["evidence_id"])}</code> {esc(r["caption_original"][:80])} — {esc(r["branch_name"])}（{esc(r["cell_relation"])}）</li>'
            for r in erows)
        theme_cards.append(
            f'<article class="topic-card"><div class="cardhead"><code>{esc(tid)}</code> <b>{esc(name)}</b>'
            f'<span class="badge">{len(erows)}幅新增</span><span class="badge">严格+0</span><span class="badge">可发布+0</span></div>'
            f'<p class="small">{esc(targets)}</p>'
            f'<p><b>复核结论：</b>{esc(conclusion)}</p>'
            f'<ul class="tight">{tcards}</ul></article>')
    theme_cards = ''.join(theme_cards)

    # evidence gallery cards
    cards = []
    for e in ev:
        eid = e['evidence_id']
        data_uri, dw, dh = img_by_id[eid]
        cards.append(
            f'<article class="ev-card" data-theme="{esc(e["theme"])}" data-eid="{esc(eid)}">'
            f'<div class="evimg"><img src="{data_uri}" alt="{esc(eid)}" width="{dw}" height="{dh}" loading="eager" decoding="sync"></div>'
            f'<div class="evbody">'
            f'<div class="cardhead"><code>{esc(eid)}</code><span class="badge th-{esc(e["theme"])}">{esc(e["theme"])}</span>'
            f'<span class="badge">{esc(e["branch_name"])}</span><span class="badge">{esc(e["evidence_tier"])}</span></div>'
            f'<p><b>图注（原文）：</b>{esc(e["caption_original"])}</p>'
            f'<p><b>图注类型：</b>{esc(e["caption_type"])}</p>'
            f'<p><b>人物/对象：</b>{esc(e["person_or_object"])}</p>'
            f'<p><b>场合/依据：</b>{esc(e["occasion"])} ｜ {esc(e["occasion_basis"])}</p>'
            f'<p><b>身份依据：</b>{esc(e["identity_basis"])}</p>'
            f'<p><b>可见：</b>{esc(e["parts_visible"])}</p>'
            f'<p><b>署名：</b>{esc(e["photo_credit"])}</p>'
            f'<p><b>授权状态：</b>{esc(e["rights_status"])}</p>'
            f'<p><b>边界/禁推：</b>{esc(e["limits"])}</p>'
            f'<p><b>目标格/关系：</b><code>{esc(e["target_cells"])}</code> ｜ {esc(e["cell_relation"])}</p>'
            f'<div class="refs">出处：{esc(e["source_id"])} ｜ {esc(e["source_title"])} ｜ {esc(e["source_date"])} ｜ URL(纯文本)：{esc(e["source_url"])}</div>'
            f'<div class="refs">原图 SHA-256：<code>{esc(e["sha256"])}</code> ｜ dHash {esc(e["dhash"])} ｜ {esc(e["width"])}×{esc(e["height"])} / {esc(e["bytes"])} bytes</div>'
            f'</div></article>')
    cards = ''.join(cards)

    ev_table = table('evidence',
                     ['evidence_id','theme','branch_id','branch_name','cell_relation','source_id','source_date','caption_original','caption_type','person_or_object','occasion','occasion_basis','identity_basis','photo_credit','rights_status','evidence_tier','strict_delta','publishable_delta','limits','source_url','sha256'],
                     ev, 'ev-row')
    cap_table = table('captions',
                      ['caption_id','evidence_id_or_old','source_id','lang','image_status','caption_original','caption_type','person_or_object','occasion_basis','auth_status','notes'],
                      cap, 'cap-row')
    dd_table = table('dedup',
                     ['cid','source_id','file','decision','evidence_id','dhash_min_distance','matched_old','width','height','bytes','sha256','reason'],
                     dd, 'dedup-row')
    rev_table = table('review',
                      ['review_id','theme','question','old_state','new_findings','evidence_ids','resolution','strict_delta','publishable_delta','decision','limits'],
                      rev, 'review-row')
    src_table = table('sources',
                      ['source_id','family','title','publisher','date','access_status','source_level','read_scope','candidate_images','net_new_images','rights_status','stop_or_limit','url'],
                      src, 'source-row')
    lit_table = table('literature',
                      ['lit_id','author_or_institution','title','outlet','date','topic','excerpt_original','evidence_level','usage','limits','url'],
                      lit, 'lit-row')
    sl_table = table('searchlog',
                     ['log_id','route_or_query','method','url_or_tool','public_status','result_summary','images_seen','images_new','decision','stop_or_switch','notes'],
                     sl, 'search-row')

    html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>A档25格定向补证（atlas-tier-a-supplement）</title>
<style>
:root{{--ink:#1d2733;--muted:#5b6b7c;--line:#d8e0e8;--bg:#f5f7fa;--card:#ffffff;--accent:#8a3b2e;--accent2:#2e5d7a;}}
*{{box-sizing:border-box;}}
html,body{{margin:0;padding:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;line-height:1.68;}}
body{{font-size:15px;}}
.wrap{{max-width:1240px;margin:0 auto;padding:20px 18px 56px;}}
header.hero{{background:linear-gradient(135deg,#263849,#4d2f2a);color:#fff;border-radius:14px;padding:26px 26px 20px;margin-bottom:18px;}}
header.hero h1{{margin:0 0 8px;font-size:25px;line-height:1.35;}}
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
.th-T1{{background:#eaf3fb;border-color:#a8c8e6;color:#1f4f78;}}
.th-T2{{background:#f5f0fb;border-color:#cbb8e6;color:#55357a;}}
.th-T3{{background:#eaf6ee;border-color:#a9d5b6;color:#1f6b3a;}}
.th-T4{{background:#fff7e6;border-color:#e6c37a;color:#7a5410;}}
.tight{{margin:4px 0 0 18px;padding:0;font-size:13px;}}
.tight li{{margin:3px 0;}}
.controls{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:6px 0 12px;}}
input#q{{flex:1 1 220px;min-width:0;padding:8px 10px;border:1px solid #b9c6d3;border-radius:8px;font-size:14px;background:#fff;}}
.fbtn{{padding:6px 12px;border:1px solid #b9c6d3;border-radius:999px;background:#fff;cursor:pointer;font-size:13px;}}
.fbtn.active{{background:var(--accent2);border-color:var(--accent2);color:#fff;}}
.gallery{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;}}
.ev-card{{border:1px solid var(--line);border-radius:10px;overflow:hidden;background:#fff;display:flex;flex-direction:column;}}
.evimg{{background:#f0f3f6;display:flex;align-items:center;justify-content:center;padding:6px;}}
.evimg img{{max-width:100%;height:auto;display:block;border-radius:6px;}}
.evbody{{padding:10px 12px 12px;font-size:13px;}}
.evbody p{{margin:4px 0;}}
.tablewrap{{width:100%;max-width:100%;overflow-x:auto;border:1px solid var(--line);border-radius:8px;margin:8px 0 4px;}}
table{{width:100%;border-collapse:collapse;font-size:12.2px;table-layout:fixed;}}
th,td{{border-bottom:1px solid #e5ebf1;padding:6px 7px;vertical-align:top;text-align:left;word-break:break-word;overflow-wrap:anywhere;}}
th{{background:#eef3f8;color:#26384a;position:sticky;top:0;}}
tr:last-child td{{border-bottom:0;}}
tbody tr:nth-child(even){{background:#fbfcfd;}}
td code{{font-size:11.3px;}}
.small{{font-size:12.5px;color:var(--muted);}}
footer{{color:var(--muted);font-size:12.5px;margin-top:18px;text-align:center;}}
.hidden{{display:none !important;}}
@media (max-width:900px){{.gallery{{grid-template-columns:1fr;}}}}
@media (max-width:760px){{
  .wrap{{padding:12px 10px 40px;}}
  header.hero{{padding:18px 14px;border-radius:10px;}}
  header.hero h1{{font-size:19px;}}
  .stats{{grid-template-columns:repeat(2,minmax(0,1fr));}}
  .findings{{grid-template-columns:1fr;}}
  table{{font-size:11px;}}
  th,td{{padding:5px 5px;}}
  section{{padding:12px 10px;border-radius:10px;}}
  h2{{font-size:17px;}}
}}
@media (max-width:420px){{.stats{{grid-template-columns:1fr;}}}}
</style>
</head>
<body>
<div class="wrap">
<header class="hero">
  <h1>A档25格定向补证（atlas-tier-a-supplement）</h1>
  <p>只读参照 docs/atlas-draw-readiness、atlas-collection round3–10、atlas-form-pilot 婚礼/形制研究、atlas-attribution-fix；只公开无登录来源；不登录、不绕验证/付费、不联系机构、不取视频帧、不修改旧账、不推送。</p>
  <p class="meta">2026-12-20 ｜ 周城(13格) / 凤羽(5格) / 金华(5格) / 甸南(2格) ｜ 安全文本：docs/atlas-tier-a-supplement/ ｜ 图片/报告仅存本地忽略目录 build/atlas-tier-a-supplement/</p>
</header>

<section>
  <h2>报数（严格与可发布分开）</h2>
  <div class="stats">{stat_cards}</div>
  <p class="small">口径：净新研究/补充线索图 = 本轮新下载且与旧库SHA/dHash非同帧的21幅；严格准入/可发布均独立按旧门禁（S1–S7 / P1–P5）计，均为0。旧图同/近与范围外/图注图序未证均不重复计净增。所有新增均为internal-only，无开放再分发许可或肖像同意。</p>
</section>

<section id="themes">
  <h2>四主题与25格关系</h2>
  {theme_cards}
</section>

<section id="findings">
  <h2>关键发现（{len(FINDINGS)}条）</h2>
  <div class="findings">{findings}</div>
</section>

<section id="gallery-sec">
  <h2>新证据图报（{new_imgs}幅；单文件内嵌 data:image，外链0）</h2>
  <div class="controls">
    <input id="q" type="search" placeholder="搜索证据号/图注/人物/地点/关键词（如：杨银梅、凤凰帽、周城、背后）" autocomplete="off">
    <button class="fbtn active" data-theme-filter="ALL">全部</button>
    <button class="fbtn" data-theme-filter="T1">T1 周城</button>
    <button class="fbtn" data-theme-filter="T2">T2 凤羽</button>
    <button class="fbtn" data-theme-filter="T3">T3 金华</button>
    <button class="fbtn" data-theme-filter="T4">T4 甸南</button>
  </div>
  <p class="small" id="ev-count"></p>
  <div class="gallery" id="gallery">{cards}</div>
</section>

<section id="evidence-sec">
  <h2>逐图证据台账（{len(ev)}条：出处/原文图注/人物与场合依据/授权）</h2>
  {ev_table}
</section>

<section id="captions-sec">
  <h2>逐图图注表（{len(cap)}条 = 新增21 + 旧图英文图注补全8）</h2>
  {cap_table}
</section>

<section id="dedup-sec">
  <h2>去重对照（{len(dd)}条唯一候选；含旧图同/近与排除）</h2>
  <p class="small">决策计数：new {cnt['new']} / old-near {cnt['old-near']} / old-duplicate {cnt['old-duplicate']} / excluded-out-of-scope {cnt['excluded-out-of-scope']} / excluded-ambiguous {cnt['excluded-ambiguous']} / excluded-scope {cnt['excluded-scope']} / excluded-video-frame {cnt['excluded-video-frame']}。旧库扫描15,935图（SHA 9,602 / dHash 8,120）。</p>
  {dd_table}
</section>

<section id="review-sec">
  <h2>复核表（{len(rev)}条）</h2>
  {rev_table}
</section>

<section id="sources-sec">
  <h2>来源台账（{len(src)}条；URL以纯文本展示）</h2>
  {src_table}
</section>

<section id="literature-sec">
  <h2>文献/公开文本台账（{len(lit)}条；含仅检索摘要的存疑线索）</h2>
  {lit_table}
</section>

<section id="searchlog-sec">
  <h2>检索日志与止点（{len(sl)}条）</h2>
  {sl_table}
</section>

<section id="method">
  <h2>口径、边界与差异</h2>
  <p><b>1. 只公开无登录：</b>仅curl公开网页/公开JSON/公开数据接口（学习强国 /data/app/&lt;id&gt;.js、腾讯公开页嵌入数据、CTCCC公开馆藏页、政府/媒体公开页）；微信5条返回“环境异常/完成验证”，小红书返回“页面不见了”/登录提示，搜狗返回验证码，必应结果偏泛化，yunnan.china.com 与 Podscan 超时，ccwb杨来发2026与民族时报原页404；全部按规则停止，未绕验证码/登录/付费，未联系机构，未取视频帧。</p>
  <p><b>2. 不以外观推断：</b>人物姓名、年龄、婚姻、村籍、场合只录原文图注/正文/元数据；逐图无题注者记为“原文无逐图独立图注”，正文人名不逐图绑定；群像不绑定单人；海报/封面/拼图不作独立原照；采集地未注的书版器物图不硬归凤羽。</p>
  <p><b>3. 严格与可发布分开：</b>本轮净新研究/补充线索21幅；严格准入净增0；可发布净增0；同人同套正/侧/背全身仍0。严格≠可发布；公开可读≠可再分发；无肖像同意（未成年人需监护人）与影像再分发许可。</p>
  <p><b>4. 与旧账的差异（不改旧账）：</b>①学习强国两篇由旧账JS壳止点变为可取回公开元数据/视频封面（2幅新封面），但未取视频帧；②新增周城已婚日常入口1幅、周城村织布奶奶1幅、凤凰帽书版器物图1幅、金华镇工艺培训语境13幅、剑川坝区/三河村署名与背后群像4幅、甸南老少各韵视频封面1幅；③人民网英文版为旧图8幅补全逐图英文图注（0新画面）；④CTCCC新站确认仍无采集地/授权，页脚权利链接占位；⑤严格/可发布/同人同套四视图仍0，旧账与旧目录未改。</p>
  <p><b>5. 待决项：</b>周城同场新人纯侧全身/同套四视图与原摄影/采访/肖像授权；周城型馆藏采集村/征集卡/摄影者/尺标/授权；凤羽同人同套侧背与逐图实名原注、凌峰原刊/原摄影授权、换头礼/白语口述全文；金华严格18授权/肖像同意、省博金华新娘服藏品号/高清图/图录、非鞋部件/人物背面；甸南同人侧背/头饰织物局部高清/帽花左右镜像/陈萍套藏号尺标/杨文焕杨芝雄全套原图/彩龙帖授权；全部来源影像再分发许可与肖像同意。</p>
  <p><b>6. 文件边界：</b>本目录仅安全文本（evidence.csv、captions.csv、dedup.csv、review.csv、sources.csv、literature.csv、search-log.csv、report-image-map.csv、build-manifest.json、verification.json、offline-qa.json、README.md、scripts/）；图片原件与单文件报告仅存Git忽略目录 build/atlas-tier-a-supplement/，不入库、不推送、不上传。</p>
</section>

<footer>atlas-tier-a-supplement · 单文件离线报告 · 图片{new_imgs}幅内嵌 · 外链0 / 外部资源0 · 2026-12-20</footer>
</div>
<script>
(function(){{
  var state = {{q:'', theme:'ALL'}};
  var q = document.getElementById('q');
  var cards = Array.prototype.slice.call(document.querySelectorAll('.ev-card'));
  var btns = Array.prototype.slice.call(document.querySelectorAll('.fbtn'));
  var countEl = document.getElementById('ev-count');
  function apply(){{
    var needle = state.q.trim().toLowerCase();
    var vis = 0;
    cards.forEach(function(card){{
      var text = (card.textContent || '').toLowerCase();
      var ok = (state.theme === 'ALL' || card.getAttribute('data-theme') === state.theme) &&
               (!needle || text.indexOf(needle) !== -1);
      card.classList.toggle('hidden', !ok);
      card.style.display = ok ? '' : 'none';
      if (ok) vis++;
    }});
    if (countEl) countEl.textContent = '当前显示 ' + vis + ' / ' + cards.length + ' 幅新证据图。';
  }}
  q.addEventListener('input', function(){{ state.q = q.value; apply(); }});
  btns.forEach(function(btn){{
    btn.addEventListener('click', function(){{
      btns.forEach(function(b){{ b.classList.remove('active'); }});
      btn.classList.add('active');
      state.theme = btn.getAttribute('data-theme-filter');
      apply();
    }});
  }});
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
            'evidence': len(ev), 'captions': len(cap), 'dedup': len(dd), 'review': len(rev),
            'sources': len(src), 'literature': len(lit), 'search_log': len(sl),
            'findings': len(FINDINGS), 'embedded_images': len(img_by_id),
            'strict_delta': 0, 'publishable_delta': 0,
            'dedup_decisions': dict(cnt),
        },
        'outputs': {},
    }
    for name in ['evidence.csv','captions.csv','dedup.csv','review.csv','sources.csv','literature.csv','search-log.csv','report-image-map.csv']:
        b = (BASE / name).read_bytes()
        manifest['outputs'][name] = {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}
    (BASE / 'build-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('report:', REPORT, len(raw), 'bytes', hashlib.sha256(raw).hexdigest())
    print('manifest:', BASE / 'build-manifest.json')

if __name__ == '__main__':
    main()
