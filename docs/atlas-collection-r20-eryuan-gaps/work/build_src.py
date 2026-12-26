#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Source / text / literature metadata for r20-eryuan-gaps (imported by build_tables.py)."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import SOURCES, SEARCHLOG, TEXT  # noqa: E402

LIT = [
    dict(id="LIT-01", type="政府网站条目", citation="大理白族自治州人民政府《白族服饰》（dlzrmzf/c100008），载山区白族服饰以太邑、云龙、洱源为主要代表",
         url="https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html",
         use="山区白族头饰的“黑布缠筒＋三角形帽正＋银泡＋红琉璃珠”制式，用于西山、乔后格的口径", grade="B"),
    dict(id="LIT-02", type="政府网站条目", citation="大理市人民政府《大理白族服饰》“白族头巾”条：刺绣头巾流行于洱源西山、乔后等山区",
         url="http://www.yndali.gov.cn/dlsrmzf/c103383/pc/content/1981555781886119936/content_1981555781886119936.html",
         use="西山、乔后“天蓝或浅绿底、锯齿形彩线挑花、大红大绿”的头巾制式（TP-19）", grade="B"),
    dict(id="LIT-03", type="期刊论文（转载页）", citation="《大理地区白族女性服饰的类型》§1.2 洱源型、§1.2.2 中老年服饰（shturl.cc 转载，原刊信息未在页面标注）",
         url="http://www.shturl.cc/cbde68449401298f323ac24ebeda68c2",
         use="洱源型五组件构成、凤羽“淡蓝/灰/浅黑”与红绿相间绣花、分乡镇头饰差异（TP-13、TP-14）", grade="C"),
    dict(id="LIT-04", type="展览图录（线上预告）", citation="云南省博物馆“蝴蝶泉边好梳妆——白族服饰精品展”（2020-06-13 至 08-16）展览结构与展品门类",
         url="http://wl.km.gov.cn/c/2020-06-09/3572659.shtml",
         use="白族服饰“包头—右衽上衣—比甲—绣花围腰—直筒裤—绣花鞋”基本款式的分件命名参照", grade="B"),
    dict(id="LIT-05", type="政府网站节庆条目", citation="大理白族自治州人民政府《白族火把节》：农历六月二十五、白语“夫旺舞”",
         url="https://www.dali.gov.cn/dlzrmzf/c101707/pc/content/1968886854429282304/content_1968886854429282304.html",
         use="火把节节期与白语称谓（TP-20）", grade="B"),
    dict(id="LIT-06", type="政府网站节庆条目", citation="大理白族自治州人民政府《“栽秧会”和“田家乐”》：流行于洱海北部及洱源、剑川等地，开秧门为插秧第一天",
         url="https://www.dali.gov.cn/dlzrmzf/c101707/pc/content/1968886691279245312/content_1968886691279245312.html",
         use="栽秧会的族属与四环节（TP-02），补齐 S01 未写“白族”的缺口", grade="B"),
]
