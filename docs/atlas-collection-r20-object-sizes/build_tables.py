#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R20 尺幅专项：把「藏品页上的尺寸字段」落成四张表。

输入：本文件内 CURATED 列表（逐条抄自公开藏品页，原样保留 size 原文）。
输出：object-sizes.csv / by-part.csv / sizeless.csv / museum-audit.csv / stats.json

原则：
- 只记页面印出来的数字，不换算、不四舍五入、不补单位。
- 单位一律按页面原文，未标就写 not-stated。
- 「长／宽」这类馆方泛字段不硬指派部位：能对上（围腰、裤、帽、头帕、腰带）的按部位落，
  不能对上的（上衣的「宽」到底通袖还是胸宽）落到 broad_width 并注明未定。
"""
import csv
import json
import os
import statistics

OUT = os.path.dirname(os.path.abspath(__file__))
ACCESSED = "2026-12-26"

# ---------------------------------------------------------------- 数据
# 字段：id, holder, obj, reg_no, era, collected, dims_raw, parts(part,label,value,value2),
#       unit, url, channel, grade, locality, dedup_of, net_new, note
# part 取值：garment_length（衣/褂/长衫/背心/坎肩/裤长）、broad_width（馆方「宽」未定部位）、
#            apron_length / apron_width、sleeve_span（通袖）、hem_width（下摆宽/摆宽）、
#            trouser_length、vest_length、hat_diameter、hat_height、headscarf_length、
#            headscarf_width、belt_length、belt_width、shoe_length、bag_height、bag_width、
#            back_carrier_height、back_carrier_width、other

YNM = "https://www.ynmuseum.org/html/ethnic/"
GZS = "https://www.gzsmzmuseum.cn/collection_show.html?ID="

CURATED = [
    # ---------------- 云南省博物馆（藏品页「规格」字段；页面未注馆藏号、未注单位）
    dict(id="R20OS-001", holder="云南省博物馆", obj="白族女子套装", reg_no="",
         era="现代", collected="大理地区（页面只写『大理地区少女装』）",
         dims_raw="头饰：44*15 上衣：通高88 宽117 摆55 褂：通高57 摆55 裤子：腰25 长98 围腰：57*46",
         parts=[("hat_headband", "头饰 44*15", 44, 15),
                ("garment_length", "上衣 通高", 88, None),
                ("broad_width", "上衣 宽", 117, None),
                ("hem_width", "上衣 摆", 55, None),
                ("vest_length", "褂 通高", 57, None),
                ("hem_width", "褂 摆", 55, None),
                ("waist", "裤 腰", 25, None),
                ("trouser_length", "裤 长", 98, None),
                ("apron_length", "围腰 57*46", 57, 46)],
         unit="not-stated", url=YNM + "2020/2/25/dcc4ce33-6064-4efb-85e3-5835a2697ce8.html",
         channel="museum_page", grade="B", locality="大理（未注村）",
         dedup_of="E-M001", net_new="no",
         note="与库内 E-M001 同数（第三方聚合页转录），本轮在省博官网原页复核一致；页面无馆藏号，故 B。数字未标单位。"),
    dict(id="R20OS-002", holder="云南省博物馆", obj="白族绣花背被", reg_no="",
         era="现代", collected="未注",
         dims_raw="规格：高64 宽43",
         parts=[("back_carrier_height", "高", 64, None),
                ("back_carrier_width", "宽", 43, None)],
         unit="not-stated", url=YNM + "2020/2/25/1ddd934f-5751-41ba-8718-768f24def7a5.html",
         channel="museum_page", grade="B", locality="大理（未注村）",
         dedup_of="", net_new="yes",
         note="背被／背扇，非穿着件；宽度指整幅横向。单位未标。"),
    dict(id="R20OS-003", holder="云南省博物馆", obj="白族绣花香包", reg_no="",
         era="现代", collected="未注",
         dims_raw="规格：高23 上宽19 下宽23.5",
         parts=[("bag_height", "高", 23, None),
                ("bag_top_width", "上宽", 19, None),
                ("bag_bottom_width", "下宽", 23.5, None)],
         unit="not-stated", url=YNM + "2020/2/25/0b1aec05-0d02-4f64-8e3e-2e3572f417b2.html",
         channel="museum_page", grade="B", locality="大理（未注村）",
         dedup_of="", net_new="yes",
         note="挎包类；上宽＜下宽，页面明写梯形。单位未标。"),

    # ---------------- 贵州省民族博物馆（藏品登记号 + 尺寸(厘米cm)字段）
    dict(id="R20OS-004", holder="贵州省民族博物馆", obj="当代云南大理白族白布机绣花纹对襟女上衣",
         reg_no="GM.1.3897", era="当代", collected="云南大理",
         dims_raw="长69宽128", parts=[("garment_length", "长", 69, None), ("broad_width", "宽", 128, None)],
         unit="not-stated", url=GZS + "3882", channel="museum_page", grade="A", locality="大理（未注村）",
         dedup_of="", net_new="yes", note="页面字段头写『尺寸(厘米cm)』但本条数值未带单位；按字段头归厘米。"),
    dict(id="R20OS-005", holder="贵州省民族博物馆", obj="当代云南大理白族白布机绣花纹裤",
         reg_no="GM.1.3898", era="当代", collected="云南大理",
         dims_raw="长96宽25", parts=[("trouser_length", "长", 96, None), ("broad_width", "宽", 25, None)],
         unit="not-stated", url=GZS + "3883", channel="museum_page", grade="A", locality="大理（未注村）",
         dedup_of="", net_new="yes", note="裤长 96；『宽』应为裤腰／臀宽，页面未写。"),
    dict(id="R20OS-006", holder="贵州省民族博物馆", obj="当代云南大理白族红布机绣牡丹纹背心",
         reg_no="GM.1.3899", era="当代", collected="云南大理",
         dims_raw="长57宽47", parts=[("vest_length", "长", 57, None), ("broad_width", "宽", 47, None)],
         unit="not-stated", url=GZS + "3884", channel="museum_page", grade="A", locality="大理（未注村）",
         dedup_of="", net_new="yes", note="背心（比甲类）长 57、宽 47。"),
    dict(id="R20OS-007", holder="贵州省民族博物馆", obj="当代云南大理白族机绣牡丹纹围腰",
         reg_no="GM.1.3900", era="当代", collected="云南大理",
         dims_raw="长56宽50", parts=[("apron_length", "长", 56, 50)],
         unit="not-stated", url=GZS + "3885", channel="museum_page", grade="A", locality="大理（未注村）",
         dedup_of="", net_new="yes", note="围腰 长56×宽50。"),
    dict(id="R20OS-008", holder="贵州省民族博物馆", obj="当代云南大理白族机绣牡丹纹流苏女帽",
         reg_no="GM.1.3901", era="当代", collected="云南大理",
         dims_raw="直径24高15", parts=[("hat_diameter", "直径", 24, None), ("hat_height", "高", 15, None)],
         unit="not-stated", url=GZS + "3886", channel="museum_page", grade="A", locality="大理（未注村）",
         dedup_of="", net_new="yes", note="帽径 24、帽高 15。"),

    dict(id="R20OS-009", holder="贵州省民族博物馆", obj="当代大方县白族红色机绣牡丹花纹套头女上衣",
         reg_no="GM.1.11227", era="当代", collected="贵州大方",
         dims_raw="长66cm@宽120cm@重230g",
         parts=[("garment_length", "长", 66, None), ("broad_width", "宽", 120, None)],
         unit="cm", url=GZS + "11228", channel="museum_page", grade="A", locality="贵州大方",
         dedup_of="", net_new="yes", note="单位 cm 明写。"),
    dict(id="R20OS-010", holder="贵州省民族博物馆", obj="当代大方县白族簪花流苏女童帽",
         reg_no="GM.1.11226", era="当代", collected="贵州大方",
         dims_raw="长51cm@直径26cm@高16cm@重305克",
         parts=[("hat_diameter", "直径", 26, None), ("hat_height", "高", 16, None)],
         unit="cm", url=GZS + "11227", channel="museum_page", grade="A", locality="贵州大方",
         dedup_of="", net_new="yes", note="另有『长51cm』一处，疑为流苏或整体长边，页面未说明，未入部位表。"),
    dict(id="R20OS-012", holder="贵州省民族博物馆", obj="当代大方县白族黑绒布右衽马甲",
         reg_no="GM.1.11228", era="当代", collected="贵州大方",
         dims_raw="长60cm@宽46cm@重180g",
         parts=[("vest_length", "长", 60, None), ("broad_width", "宽", 46, None)],
         unit="cm", url=GZS + "11229", channel="museum_page", grade="A", locality="贵州大方",
         dedup_of="", net_new="yes", note=""),
    dict(id="R20OS-013", holder="贵州省民族博物馆", obj="当代大方县白族红绒布缀塑料串珠花围腰",
         reg_no="GM.1.11229", era="当代", collected="贵州大方",
         dims_raw="长47cm@宽54cm@重165g",
         parts=[("apron_length", "长", 47, 54)],
         unit="cm", url=GZS + "11230", channel="museum_page", grade="A", locality="贵州大方",
         dedup_of="", net_new="yes", note=""),
    dict(id="R20OS-014", holder="贵州省民族博物馆", obj="当代大方县白族机绣花纹女裤",
         reg_no="GM.1.11230", era="当代", collected="贵州大方",
         dims_raw="长99cm@宽26cm@重265g",
         parts=[("trouser_length", "长", 99, None), ("broad_width", "宽", 26, None)],
         unit="cm", url=GZS + "11231", channel="museum_page", grade="A", locality="贵州大方",
         dedup_of="", net_new="yes", note=""),
    dict(id="R20OS-015", holder="贵州省民族博物馆", obj="当代大方县白族蓝布流苏头帕(风帕)",
         reg_no="GM.1.11231", era="当代", collected="贵州大方",
         dims_raw="长320cm@宽11cm@重145克",
         parts=[("headscarf_length", "长", 320, None), ("headscarf_width", "宽", 11, None)],
         unit="cm", url=GZS + "11232", channel="museum_page", grade="A", locality="贵州大方",
         dedup_of="", net_new="yes", note="头帕是长条布，320×11 是全展开平铺尺寸，不等于包头后的周长。"),
    dict(id="R20OS-016", holder="贵州省民族博物馆", obj="当代大方县白族白布对襟男上衣",
         reg_no="GM.1.11232", era="当代", collected="贵州大方",
         dims_raw="长76cm@宽153cm@重165g",
         parts=[("garment_length", "长", 76, None), ("broad_width", "宽", 153, None)],
         unit="cm", url=GZS + "11233", channel="museum_page", grade="A", locality="贵州大方",
         dedup_of="", net_new="yes", note="门襟上衣，宽 153 明显大于衣长，应为两袖展开的总幅。"),
    dict(id="R20OS-017", holder="贵州省民族博物馆", obj="当代大方县白族蜡染花纹对襟男马甲",
         reg_no="GM.1.11233", era="当代", collected="贵州大方",
         dims_raw="长59cm@宽40cm@重270g",
         parts=[("vest_length", "长", 59, None), ("broad_width", "宽", 40, None)],
         unit="cm", url=GZS + "11234", channel="museum_page", grade="A", locality="贵州大方",
         dedup_of="", net_new="yes", note=""),
    dict(id="R20OS-018", holder="贵州省民族博物馆", obj="当代大方县白族机绣花纹腰带",
         reg_no="GM.1.11234", era="当代", collected="贵州大方",
         dims_raw="长70cm@宽10cm@重45g",
         parts=[("belt_length", "长", 70, None), ("belt_width", "宽", 10, None)],
         unit="cm", url=GZS + "11235", channel="museum_page", grade="A", locality="贵州大方",
         dedup_of="", net_new="yes", note=""),
    dict(id="R20OS-019", holder="贵州省民族博物馆", obj="当代大方县白族白布机绣花纹男裤",
         reg_no="GM.1.11235", era="当代", collected="贵州大方",
         dims_raw="长91cm@宽29cm@重255g",
         parts=[("trouser_length", "长", 91, None), ("broad_width", "宽", 29, None)],
         unit="cm", url=GZS + "11236", channel="museum_page", grade="A", locality="贵州大方",
         dedup_of="", net_new="yes", note=""),
    dict(id="R20OS-020", holder="贵州省民族博物馆", obj="当代大方县白族簪花流苏女帽",
         reg_no="GM.1.11236", era="当代", collected="贵州大方",
         dims_raw="长47cm@直径26cm@高17cm@重300克",
         parts=[("hat_diameter", "直径", 26, None), ("hat_height", "高", 17, None)],
         unit="cm", url=GZS + "11237", channel="museum_page", grade="A", locality="贵州大方",
         dedup_of="", net_new="yes", note="另有『长47cm』，未说明指流苏或前后径，未入部位表。"),
    dict(id="R20OS-021", holder="贵州省民族博物馆", obj="当代大方县白族玫红色机绣牡丹花纹套头女上衣",
         reg_no="GM.1.11237", era="当代", collected="贵州大方",
         dims_raw="长75cm@宽134cm@重295g",
         parts=[("garment_length", "长", 75, None), ("broad_width", "宽", 134, None)],
         unit="cm", url=GZS + "11238", channel="museum_page", grade="A", locality="贵州大方",
         dedup_of="", net_new="yes", note=""),
    dict(id="R20OS-022", holder="贵州省民族博物馆", obj="当代大方县白族红绒布右衽马甲",
         reg_no="GM.1.11238", era="当代", collected="贵州大方",
         dims_raw="长60cm@宽41cm@重175g",
         parts=[("vest_length", "长", 60, None), ("broad_width", "宽", 41, None)],
         unit="cm", url=GZS + "11239", channel="museum_page", grade="A", locality="贵州大方",
         dedup_of="", net_new="yes", note=""),
    dict(id="R20OS-023", holder="贵州省民族博物馆", obj="当代大方县白族红绒布缀塑料串珠花围腰",
         reg_no="GM.1.11239", era="当代", collected="贵州大方",
         dims_raw="长46cm@宽56cm@重165g",
         parts=[("apron_length", "长", 46, 56)],
         unit="cm", url=GZS + "11240", channel="museum_page", grade="A", locality="贵州大方",
         dedup_of="", net_new="yes", note=""),
    dict(id="R20OS-024", holder="贵州省民族博物馆", obj="当代大方县白族白布机绣花纹女裤",
         reg_no="GM.1.11240", era="当代", collected="贵州大方",
         dims_raw="长94cm@宽24cm@重265g",
         parts=[("trouser_length", "长", 94, None), ("broad_width", "宽", 24, None)],
         unit="cm", url=GZS + "11241", channel="museum_page", grade="A", locality="贵州大方",
         dedup_of="", net_new="yes", note=""),
    dict(id="R20OS-025", holder="贵州省民族博物馆", obj="当代水城白族白底蓝条纹缨络男帽",
         reg_no="GM.1.11241", era="当代", collected="贵州水城",
         dims_raw="直径26cm@高15cm@重70克",
         parts=[("hat_diameter", "直径", 26, None), ("hat_height", "高", 15, None)],
         unit="cm", url=GZS + "11242", channel="museum_page", grade="A", locality="贵州水城",
         dedup_of="", net_new="yes", note=""),
    dict(id="R20OS-026", holder="贵州省民族博物馆", obj="当代水城白族白底机绣花纹对襟男上衣",
         reg_no="GM.1.11242", era="当代", collected="贵州水城",
         dims_raw="长73cm@宽144cm@重360g",
         parts=[("garment_length", "长", 73, None), ("broad_width", "宽", 144, None)],
         unit="cm", url=GZS + "11243", channel="museum_page", grade="A", locality="贵州水城",
         dedup_of="", net_new="yes", note=""),
    dict(id="R20OS-027", holder="贵州省民族博物馆", obj="当代水城白族蓝绒布对襟马甲",
         reg_no="GM.1.11243", era="当代", collected="贵州水城",
         dims_raw="长69cm@宽44cm@重195g",
         parts=[("vest_length", "长", 69, None), ("broad_width", "宽", 44, None)],
         unit="cm", url=GZS + "11244", channel="museum_page", grade="A", locality="贵州水城",
         dedup_of="", net_new="yes", note=""),
    dict(id="R20OS-028", holder="贵州省民族博物馆", obj="当代水城白族白布机绣花纹男裤",
         reg_no="GM.1.11244", era="当代", collected="贵州水城",
         dims_raw="长100cm@宽24cm@重345g",
         parts=[("trouser_length", "长", 100, None), ("broad_width", "宽", 24, None)],
         unit="cm", url=GZS + "11245", channel="museum_page", grade="A", locality="贵州水城",
         dedup_of="", net_new="yes", note=""),
    dict(id="R20OS-029", holder="贵州省民族博物馆", obj="当代水城白族机绣牡丹纹流苏女帽",
         reg_no="GM.1.11245", era="当代", collected="贵州水城",
         dims_raw="直径23cm@高15cm@重125克",
         parts=[("hat_diameter", "直径", 23, None), ("hat_height", "高", 15, None)],
         unit="cm", url=GZS + "11246", channel="museum_page", grade="A", locality="贵州水城",
         dedup_of="", net_new="yes", note=""),
    dict(id="R20OS-030", holder="贵州省民族博物馆", obj="当代水城白族蓝色机绣牡丹花纹套头女上衣",
         reg_no="GM.1.11246", era="当代", collected="贵州水城",
         dims_raw="长73cm@宽118cm@重295g",
         parts=[("garment_length", "长", 73, None), ("broad_width", "宽", 118, None)],
         unit="cm", url=GZS + "11247", channel="museum_page", grade="A", locality="贵州水城",
         dedup_of="", net_new="yes", note=""),
    dict(id="R20OS-031", holder="贵州省民族博物馆", obj="当代水城白族绿色机绣花纹围腰",
         reg_no="GM.1.11247", era="当代", collected="贵州水城",
         dims_raw="长49cm@宽108cm@重210g",
         parts=[("apron_length", "长", 49, 108)],
         unit="cm", url=GZS + "11248", channel="museum_page", grade="A", locality="贵州水城",
         dedup_of="E-M003", net_new="no",
         note="与库内 E-M003 同登记号同数，本轮按复核计，不计净新。宽 108 与其它围腰 46–56 差距过大，疑含飘带或系带全长，页面未说明。"),
    dict(id="R20OS-032", holder="贵州省民族博物馆", obj="当代水城白族白布机绣花纹女裤",
         reg_no="GM.1.11248", era="当代", collected="贵州水城",
         dims_raw="长96cm@宽27cm@重320g",
         parts=[("trouser_length", "长", 96, None), ("broad_width", "宽", 27, None)],
         unit="cm", url=GZS + "11249", channel="museum_page", grade="A", locality="贵州水城",
         dedup_of="", net_new="yes", note=""),

    # ---------------- 第三方转载的馆藏著录（非馆方藏品页，故 C，且不可用作判据②）
    dict(id="R20OS-033", holder="未注明（馆藏著录体例，疑大理州博物馆）", obj="白族女服（青年女装，1980 年代喜洲征）",
         reg_no="", era="20世纪80年代", collected="大理市喜洲镇",
         dims_raw="衣长111厘米，前襟长50厘米，袖长31厘米，后襟长92厘米，坎肩长49厘米",
         parts=[("garment_length", "衣长", 111, None), ("front_length", "前襟长", 50, None),
                ("sleeve_length", "袖长", 31, None), ("back_length", "后襟长", 92, None),
                ("vest_length", "坎肩长", 49, None)],
         unit="cm", url="http://m.ef43.com.cn/data/2016-04-12/220254.html",
         channel="thirdparty_reprint", grade="C", locality="大理喜洲",
         dedup_of="", net_new="yes",
         note="全库第一次出现『前襟长／后襟长／袖长』三个分开的量；但只见于第三方转载的著录文字，未见馆方藏品页，不能当判据②。"),
    dict(id="R20OS-034", holder="未注明（馆藏著录体例，疑大理州博物馆）", obj="白族女长衫（1950 年代下关征）",
         reg_no="", era="20世纪50年代", collected="大理下关",
         dims_raw="衣长95.5厘米，袖通长149厘米",
         parts=[("garment_length", "衣长", 95.5, None), ("sleeve_span", "袖通长", 149, None)],
         unit="cm", url="http://m.ef43.com.cn/data/2016-04-12/220254.html",
         channel="thirdparty_reprint", grade="C", locality="大理下关",
         dedup_of="", net_new="yes",
         note="全库第一条明写『袖通长』的数（149）。"),
    dict(id="R20OS-035", holder="未注明（馆藏著录体例，疑大理州博物馆）", obj="白族女装（1950 年代江尾沙坪征）",
         reg_no="", era="20世纪50年代", collected="大理江尾乡沙坪",
         dims_raw="衣长108厘米，褂长61.5厘米，摆宽61厘米，围腰74厘米，摆宽95厘米，鞋通长22厘米",
         parts=[("garment_length", "衣长", 108, None), ("vest_length", "褂长", 61.5, None),
                ("hem_width", "摆宽（褂）", 61, None), ("apron_length", "围腰", 74, None),
                ("hem_width", "摆宽（围腰）", 95, None), ("shoe_length", "鞋通长", 22, None)],
         unit="cm", url="http://m.ef43.com.cn/data/2016-04-12/220254.html",
         channel="thirdparty_reprint", grade="C", locality="大理沙坪",
         dedup_of="", net_new="yes",
         note="原文两个『摆宽』并列（61 与 95），按上下文 61 属褂、95 属围腰；属本专项对原句的读法，非原文标注。"),
    dict(id="R20OS-036", holder="未注明（馆藏著录体例，疑大理州博物馆）", obj="白族新娘服（1980 年代周城征）",
         reg_no="", era="20世纪80年代", collected="大理市喜洲镇周城",
         dims_raw="帽高40厘米，径15厘米，衣长96厘米，通长124厘米",
         parts=[("hat_height", "帽高", 40, None), ("hat_diameter", "帽径", 15, None),
                ("garment_length", "衣长", 96, None), ("other_total_length", "通长", 124, None)],
         unit="cm", url="http://m.ef43.com.cn/data/2016-04-12/220254.html",
         channel="thirdparty_reprint", grade="C", locality="大理周城",
         dedup_of="", net_new="yes",
         note="『帽高40／径15』是塔形新娘帽；『通长124』未说是帽＋衣总高还是全展开，按原词记 other。"),
]

# ---------------------------------------------------------------- 仅描述无尺寸
SIZELESS = [
    dict(holder="云南民族博物馆", obj="白族女服（大理中老年五件套）", reg_no="—",
         page="https://www.ynnmuseum.cn/collection-1/show-43.html",
         what="页面只有『云南大理 棉、丝绒质』＋五件构成（头帕／长袖衣／坎肩／长围裙／长裤）",
         why="该馆服饰类藏品页统一只写产地与质地，无尺寸栏；整类不可用",
         code="NO_FIELD"),
    dict(holder="云南民族博物馆", obj="白族女服（兰坪勒墨人，麻、贝质）", reg_no="—",
         page="https://www.ynnmuseum.cn/collection-1/show-44.html",
         what="只有『云南兰坪 麻、贝质』＋九件构成描述",
         why="同上；兰坪支系全库无任何实测数",
         code="NO_FIELD"),
    dict(holder="云南省博物馆", obj="白族扎染", reg_no="",
         page="https://www.ynmuseum.org/html/ethnic/2020/2/19/a6abf4fc-563d-48ce-b41a-22fa0766d49e.html",
         what="只有工艺介绍（扎花、浸染、针法 30 余种），无『规格』行",
         why="同馆其它三件都有『规格：』行，此件缺；不是漏抄，是页面本身没有",
         code="NO_FIELD"),
    dict(holder="云南民族博物馆", obj="白族背扇底样（杨慧英作）", reg_no="—",
         page="https://www.ynnmuseum.cn/collection-6/show-228.html",
         what="长53 厘米 宽36 厘米（有尺寸，非本条对象）",
         why="列此仅作对照：同馆『民间工艺』类有尺寸，『服饰配饰』类没有——缺的不是全馆，是服饰类",
         code="CONTRAST"),
    dict(holder="中国民族博物馆", obj="藏品集萃栏目整体", reg_no="—",
         page="https://www.cnmuseum.com/cn/category/2410/0053-1.htm",
         what="栏目为图文报道式条目，正文无尺寸字段",
         why="不是单件缺，是栏目层面没有尺寸位；无法据此判定任何一件的尺幅",
         code="NO_FIELD"),
    dict(holder="Museum Rietberg", obj="中国藏品（陶瓷／漆器为主）", reg_no="—",
         page="https://rietberg.ch/sammlungen",
         what="线上藏品按地域分馆陈列，未见白族或云南民族服饰条目",
         why="馆藏结构不含此类；不是缺字段，是没有对象",
         code="NO_OBJECT"),
    dict(holder="The Metropolitan Museum of Art", obj="Yunnan 相关 21 条", reg_no="—",
         page="https://collectionapi.metmuseum.org/public/collection/v1.1/search?q=Yunnan",
         what="21 条全为佛教造像、甲胄、鼓、钱币、照片，无白族服饰",
         why="MET 的云南收藏不含民族服饰；有尺寸字段但无对象可记",
         code="NO_OBJECT"),
]

# ---------------------------------------------------------------- 馆别审计
AUDIT = [
    dict(holder="云南省博物馆", url="http://www.ynmuseum.org/html/ethnic/index.html", reach="ok",
         size_field="有（『规格：』行，数字相连，未标单位）", bai_items="4（1 套装／1 背被／1 香包／1 扎染）",
         with_size="3", note="唯一给出『通高／宽／摆』分项的中国馆；无馆藏号"),
    dict(holder="云南民族博物馆", url="https://www.ynnmuseum.cn/collection-1/list-60.html", reach="ok",
         size_field="服饰类无；银饰／古籍／工具类有（直径／全长／重量）", bai_items="2（大理中老年五件套／兰坪勒墨人）",
         with_size="0", note="服饰配饰栏 12 件逐页核过，服饰无一有尺寸栏；背扇底样（民间工艺栏）例外有 53×36"),
    dict(holder="大理州博物馆", url="https://www.dlzbwg.com", reach="blocked-403",
         size_field="未能核（Cloudflare 403）", bai_items="未知（馆藏 1.6 万件，白族服饰为其核心）",
         with_size="0", note="官网被 Cloudflare 拦截；其馆藏著录数值仅见第三方转载（见 R20OS-032～035）"),
    dict(holder="大理市博物馆", url="—", reach="no-site",
         size_field="未发现公开藏品数据库", bai_items="未知", with_size="0", note="未检索到可访问的官网藏品页"),
    dict(holder="中国民族博物馆", url="https://www.cnmuseum.com", reach="ok",
         size_field="无（栏目为图文报道，无尺寸位）", bai_items="未见单件著录", with_size="0",
         note="『藏品集萃』按专题成组展示，不逐件给尺寸"),
    dict(holder="中国国家博物馆", url="https://www.chnmuseum.cn", reach="ok",
         size_field="部分展览页有；云南民族服饰未见", bai_items="0", with_size="0",
         note="检索未见白族服饰藏品页；馆藏云南民族文物以银器研究项目为主"),
    dict(holder="贵州省博物馆", url="https://www.gzmuseum.com", reach="blocked-maint",
         size_field="未能核（站点维护中）", bai_items="1（白素衣，库内 E-M005）", with_size="0",
         note="全站返回『网站维护中』；E-M005 本身也无尺寸"),
    dict(holder="贵州省民族博物馆", url="https://www.gzsmzmuseum.cn/collection_search.html", reach="ok",
         size_field="有（『尺寸(厘米cm)重量(克g)』独立字段）", bai_items="129（检索『白族』）",
         with_size="129（服饰类 28）", note="本轮唯一成规模给出厘米尺寸的馆；含 5 件云南大理白族"),
    dict(holder="广西民族博物馆", url="—", reach="no-site",
         size_field="未发现可访问的官方藏品库（gxmb.com 域名已易主）", bai_items="未知", with_size="0",
         note="原域名现为无关站点；未找到替代官方藏品检索入口"),
    dict(holder="SMVK（Världskulturmuseerna）", url="https://samlingar.varldskulturmuseet.se", reach="partial",
         size_field="单条 API 可取（/api/object/{id}），但被测条目无 Mått 字段；检索接口需 POST 未公开", bai_items="未定位",
         with_size="0", note="站点已改 Next.js，检索页客户端渲染；未能按民族检索到白族藏品"),
    dict(holder="The British Museum", url="https://www.britishmuseum.org/collection", reach="blocked-403",
         size_field="未能核（Cloudflare 人机校验）", bai_items="未定位", with_size="0", note="未绕校验"),
    dict(holder="The Metropolitan Museum of Art", url="https://collectionapi.metmuseum.org", reach="ok",
         size_field="有（Dimensions 字段，英制＋厘米）", bai_items="0（Yunnan 21 条无服饰）", with_size="0",
         note="有尺寸字段但无对象；不作为覆盖"),
    dict(holder="V&A", url="https://collections.vam.ac.uk", reach="ok",
         size_field="有（Dimensions）；检索 yunnan 15 条", bai_items="未见白族服饰", with_size="0",
         note="检索结果需 JS 渲染，未见白族条目"),
    dict(holder="Brooklyn Museum", url="https://www.brooklynmuseum.org/opencollection", reach="blocked-429",
         size_field="未能核（429 Vercel 校验）", bai_items="未定位", with_size="0", note="未绕校验"),
    dict(holder="Museum Rietberg", url="https://rietberg.ch/sammlungen", reach="ok",
         size_field="线上藏品无逐件尺寸栏", bai_items="0", with_size="0", note="中国藏品以陶瓷／漆器为主"),
    dict(holder="Musée du quai Branly", url="https://collections.quaibranly.fr", reach="timeout",
         size_field="未能核（连接超时）", bai_items="未定位", with_size="0", note="多次连接超时"),
    dict(holder="Wereldmuseum（Leiden 民族学藏品）", url="https://collectie.wereldmuseum.nl", reach="ok",
         size_field="有（Dimensions 检索项）", bai_items="Yunnan 64 条以照片为主；未见白族服饰", with_size="0",
         note="有字段无对象"),
    dict(holder="Pitt Rivers Museum", url="https://prm.web.ox.ac.uk", reach="ok",
         size_field="在线藏品库未检索到白族条目", bai_items="0", with_size="0", note=""),
]

PART_CN = {
    "garment_length": "衣长（上衣/长衫/长衣）",
    "vest_length": "褂/马甲/背心长",
    "trouser_length": "裤长",
    "apron_length": "围腰长",
    "apron_width": "围腰宽",
    "sleeve_span": "通袖长（袖通长）",
    "sleeve_length": "单袖长",
    "hem_width": "下摆宽（摆宽）",
    "broad_width": "馆方『宽』（部位未注明）",
    "hat_diameter": "帽径（直径）",
    "hat_height": "帽高",
    "hat_headband": "头饰（长×宽）",
    "headscarf_length": "头帕长",
    "headscarf_width": "头帕宽",
    "belt_length": "腰带长",
    "belt_width": "腰带宽",
    "shoe_length": "鞋通长",
    "waist": "裤腰",
    "front_length": "前襟长",
    "back_length": "后襟长",
    "bag_height": "香包高",
    "bag_top_width": "香包上宽",
    "bag_bottom_width": "香包下宽",
    "back_carrier_height": "背被高",
    "back_carrier_width": "背被宽",
    "other_total_length": "通长（未定所指）",
}


def main():
    rows = []
    for i, rec in enumerate(CURATED, 1):
        rec["id"] = "R20OS-%03d" % i
    for rec in CURATED:
        for p in rec["parts"]:
            part, label, v, v2 = p
            rows.append(dict(
                id=rec["id"], holder=rec["holder"], object_name=rec["obj"], reg_no=rec["reg_no"],
                era=rec["era"], collected_at=rec["collected"], part=part, part_cn=PART_CN.get(part, part),
                label_raw=label, value_cm=v, value2_cm="" if v2 is None else v2,
                dims_raw=rec["dims_raw"], unit_stated=rec["unit"], source_url=rec["url"],
                source_channel=rec["channel"], evidence_grade=rec["grade"], locality=rec["locality"],
                dedup_of=rec["dedup_of"], net_new=rec["net_new"], note=rec["note"],
            ))

    fields = ["id", "holder", "object_name", "reg_no", "era", "collected_at", "part", "part_cn",
              "label_raw", "value_cm", "value2_cm", "dims_raw", "unit_stated", "source_url",
              "source_channel", "evidence_grade", "locality", "dedup_of", "net_new", "note"]
    with open(os.path.join(OUT, "object-sizes.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    # ---- by-part：只做部位比较，只收部位明确的
    comparable = {"garment_length", "vest_length", "trouser_length", "apron_length",
                  "sleeve_span", "sleeve_length", "hem_width", "hat_diameter", "hat_height"}
    groups = {}
    for r in rows:
        if r["part"] not in comparable:
            continue
        if r["net_new"] == "no":       # 与库内已有记录同物，不重复进统计
            continue
        g = r["locality"]
        groups.setdefault((r["part"], g), []).append(r)

    out = []
    for (part, g), rs in sorted(groups.items()):
        vals = [float(r["value_cm"]) for r in rs]
        ids = sorted({r["id"] for r in rs})
        chans = sorted({r["source_channel"] for r in rs})
        out.append(dict(
            part=part, part_cn=PART_CN[part], unit="cm", group=g, n=len(vals),
            median=round(statistics.median(vals), 1), min=min(vals), max=max(vals),
            values="/".join(("%g" % v) for v in vals),
            object_ids=";".join(ids), channels=";".join(chans),
            tier="A" if chans == ["museum_page"] else "mixed",
            note=("同一件的两处（褂／围腰各一" if len({r["id"] for r in rs}) == 1 and len(vals) > 1
                  else ("单条，不足以称区间" if len(vals) < 2 else "")),
        ))
    with open(os.path.join(OUT, "by-part.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["part", "part_cn", "unit", "group", "n", "median",
                                          "min", "max", "values", "object_ids", "channels", "tier", "note"],
                           lineterminator="\n")
        w.writeheader()
        w.writerows(out)

    # ---- sizeless
    with open(os.path.join(OUT, "sizeless.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["holder", "object", "reg_no", "page", "what_page_has",
                                          "why_unusable", "code"], lineterminator="\n")
        w.writeheader()
        for s in SIZELESS:
            w.writerow({"holder": s["holder"], "object": s["obj"], "reg_no": s["reg_no"],
                        "page": s["page"], "what_page_has": s["what"],
                        "why_unusable": s["why"], "code": s["code"]})

    # ---- museum audit
    with open(os.path.join(OUT, "museum-audit.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["holder", "url", "reach", "size_field", "bai_items",
                                          "with_size", "note"], lineterminator="\n")
        w.writeheader()
        w.writerows(AUDIT)

    # ---- stats
    objs = [r for r in CURATED if r["net_new"] == "yes"]
    total_objs = len(CURATED)
    stats = dict(
        objects_total=total_objs,
        objects_net_new=len(objs),
        objects_dup=total_objs - len(objs),
        museum_rows=len(rows),
        holders_total=len({r["holder"] for r in CURATED}),
        museums_audited=len(AUDIT),
        museums_with_size_field=len({a["holder"] for a in AUDIT if a["size_field"].startswith("有")}),
        museums_no_size_field=len({a["holder"] for a in AUDIT if a["size_field"].startswith("无")}),
        museums_blocked=len([a for a in AUDIT if a["reach"] not in ("ok",)]),
        grade_A=len({r["id"] for r in CURATED if r["grade"] == "A"}),
        grade_B=len({r["id"] for r in CURATED if r["grade"] == "B"}),
        grade_C=len({r["id"] for r in CURATED if r["grade"] == "C"}),
        unit_cm_objects=len({r["id"] for r in CURATED if r["unit"] == "cm"}),
        unit_unknown_objects=len({r["id"] for r in CURATED if r["unit"] == "not-stated"}),
        part_groups=len(out),
        sizeless=len(SIZELESS),
        strict_delta=0, publishable_delta=0,
    )
    json.dump(stats, open(os.path.join(OUT, "stats.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps(stats, ensure_ascii=False, indent=1))
    print("rows:", len(rows))


if __name__ == "__main__":
    main()
