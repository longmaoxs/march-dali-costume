# -*- coding: utf-8 -*-
"""第八批新增两篇政务文献的正式 YAML 与原文摘录。"""
import json
from pathlib import Path

BASE = Path('/Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot')
LEDGER = BASE / '01-evidence/jianchuan-jinhua-branch'
RECORDS = LEDGER / 'quota-records'
EXCERPTS = LEDGER / 'excerpts'
EXCERPTS.mkdir(exist_ok=True)

items = [
    {
        'id': 'E-LJ017',
        'title': '【文脉剑川 博物春秋】剑川县民族博物馆与历史文化博物馆：文脉双璧映名城',
        'source': 'https://www.jianchuan.gov.cn/jcxrmzf/c102087/pc/content/2064606064328888320/content_2064606064328888320.html',
        'source_family': 'E33',
        'publisher': '剑川县人民政府门户网站（2026-06-09）',
        'locator': '正文第4–6段（县民族博物馆位置与2025年服饰展）、第8段（历史文化博物馆位置）',
        'excerpt': '主馆位于剑川县金华镇景风公园内……2025年，展馆经提升改造后以见证民族交流交融的剑川民族服饰为主题进行陈展。展览分两个部分，第一部分为各美其美 美美与共为主题的剑川世居民族传统服饰展，第二部分为手艺守艺 传统与现代交织为主题的中央美院白族服装改良设计展。……剑川县历史文化博物馆位于剑川县金华镇南门社区忠义巷。',
        'excerpt_note': '只证明馆址、展览主题和改展时间；没有给任何单件服饰的征集地、村社、件号或尺寸，不能据此把馆藏定为金华镇本地物件。',
        'dimension': ['literature'],
    },
    {
        'id': 'E-LJ018',
        'title': '2026年全国“我们的节日·春节”主题文化活动精彩纷呈',
        'source': 'https://www.jianchuan.gov.cn/jcxrmzf/c102087/pc/content/2020756624711389184/content_2020756624711389184.html',
        'source_family': 'E34',
        'publisher': '剑川县人民政府门户网站（2026-02-09）',
        'locator': '正文第1段（时间、剑阳楼广场、写春联/年画/非遗/美食）及非遗布扎受访者段',
        'excerpt': '2月8日，2026年全国“我们的节日﹒春节”主题文化活动暨“联墨飘香迎新春﹒古韵新风颂文明”原创楹联诗词展示活动在我县剑阳楼广场热闹开启，活动现场，写春联、画年画、逛非遗、品美食，丰富多样、精彩纷呈的活动带给群众浓厚的新春氛围。……今天在全国春节活动现场非遗展上展出，把我们本地美食文化亮出来我很开心。',
        'excerpt_note': '证明活动地点与非遗展语境；不能把摊位商品、展演者或围观者自动赋为金华镇某村服饰来源。',
        'dimension': ['literature', 'customs_use'],
    },
]

for item in items:
    eid = item['id']
    excerpt_path = EXCERPTS / f'{eid}.md'
    excerpt_path.write_text(
        f"# {eid} 原文摘录\n\n来源：{item['source']}\n\n定位：{item['locator']}\n\n"
        f"> {item['excerpt']}\n\n边界：{item['excerpt_note']}\n\n"
        "采集日期：2026-12-16；仅内部研究。\n", encoding='utf-8')
    rec = {
        'id': eid,
        'type': 'literature',
        'branch': 'jianchuan-jinhua',
        'grade': 'B',
        'license': 'internal-only',
        'publishable': False,
        'reference_only': False,
        'independent': True,
        'recorded_by': 'Claude',
        'observed_at': '2026-12-16',
        **item,
        'excerpt_file': f'excerpts/{eid}.md',
        'license_note': '政府网页文字与图片再利用范围未核，内部研究。',
    }
    (RECORDS / f'{eid}.yaml').write_text(json.dumps(rec, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('wrote', eid)
