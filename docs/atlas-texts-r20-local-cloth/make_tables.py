#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R20 本地口径（本地布料）：唯一数据源。

    python3 make_tables.py all        # 六个 CSV + verify/report.html
    python3 make_tables.py local      # 单表重算

只抄原文；凡「按全省推算」「按全国平均」一律 is_local=no，不进本地面。
"""

import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 来源台账
SOURCES = [
    dict(source_id="LS01",
         name="云南省棉业调查报告摘要",
         author_publisher="全國經濟委員會棉業統制委員會編印",
         type="民国调查统计（影印本，26 页残卷）",
         year="1933—1937（棉業統制委員會任内）",
         url="https://upload.wikimedia.org/wikipedia/commons/5/5d/NTUT-9910016668_%E9%9B%B2%E5%8D%97%E7%9C%81%E6%A3%89%E6%A5%AD%E8%AA%BF%E6%9F%A5%E5%A0%B1%E5%91%8A%E6%91%98%E8%A6%81.pdf",
         locator_note="公有领域扫描（國立臺北科技大學圖書館藏，Taiwan eBook 计划）；书页 = PDF 页 − 3（PDF 13 = 书页 10）；无文本层，逐页目视转录",
         grade="A", status="ok",
         used_for="大理县土布年产量 517,000 疋、织布机 5,000 只、土布幅长重量规格、全省土布总量、入口棉布每疋售价"),
    dict(source_id="LS02",
         name="大理统计年鉴 2001",
         author_publisher="大理白族自治州统计局",
         type="统计年鉴（扫描 PDF）",
         year="2001",
         url="https://www.dali.gov.cn/dlzrmzf/c105898/1971023061267353600/siGhWuy3.pdf",
         locator_note="表 1-15「全州历年主要工业产品产量」，书页 16—17；表 5-22 书页 110—112",
         grade="A", status="ok",
         used_for="全州 1952—2000 年布产量（万米）序列、2000 年棉布 938 万米与构成"),
    dict(source_id="LS03",
         name="大理统计年鉴 2004",
         author_publisher="大理白族自治州统计局",
         type="统计年鉴（扫描 PDF）",
         year="2004",
         url="https://www.dali.gov.cn/dlzrmzf/c105898/1971023061267353600/tfVDrTWh.pdf",
         locator_note="表 5-5「分县市列主要工业产品产量」，书页 54（PDF 第 70 页）",
         grade="A", status="ok",
         used_for="2003 年全州布 1000.12 万米、其中棉布 816.43 万米；大理市 663.12／479.43 万米"),
    dict(source_id="LS04",
         name="大理统计年鉴 2016",
         author_publisher="大理白族自治州统计局",
         type="统计年鉴（扫描 PDF）",
         year="2016",
         url="https://www.dali.gov.cn/dlzrmzf/c105898/1971024343323480064/zgNrskxX.pdf",
         locator_note="表 1-2 主要指标，书页 1—2",
         grade="A", status="ok",
         used_for="2014 年布 156 万米、2015 年 118 万米"),
    dict(source_id="LS05",
         name="大理统计年鉴 2018",
         author_publisher="大理白族自治州统计局",
         type="统计年鉴（扫描 PDF）",
         year="2018",
         url="https://www.dali.gov.cn/dlzrmzf/c105898/1971024343323480064/8DYY9juM.pdf",
         locator_note="表 1-2 主要指标，书页 1—2",
         grade="A", status="ok",
         used_for="2016 年布 104 万米、2017 年 93 万米"),
    dict(source_id="LS06",
         name="云南大理周城志稿",
         author_publisher="中国人民大学历史系《云南大理周城志稿》编写组",
         type="村志稿（1985 年印本，扫描 PDF，130 页残卷）",
         year="1985",
         url="https://upload.wikimedia.org/wikipedia/commons/e/ed/SSID-11534906_%E9%9B%B2%E5%8D%97%E5%A4%A7%E7%90%86%E5%91%A8%E5%9F%8E%E5%BF%97%E7%A8%BF.pdf",
         locator_note="书页 = PDF 页 − 7（PDF 32 = 书页 25；PDF 33 = 书页 26；PDF 34 = 书页 27）；扫描无文本层，逐页目视转录",
         grade="A", status="ok",
         used_for="周城织布 58 户／450 余架织布机、缝纫约 15 家、缝纫业四次组织变化、1984 年 22 台缝纫机与 13 元/套加工费、扎染每匹 17.3 米"),
    dict(source_id="LS07",
         name="1962 年—1970 年大理大事记（内容来源《大理市志》1998 年 1 月第一版，中华书局）",
         author_publisher="大理市融媒体中心（转《大理市志》）",
         type="媒体转载市志大事记",
         year="2026-07-09",
         url="http://news.qq.com/rain/a/20260709A04VYD00",
         locator_note="1962 年条",
         grade="B", status="ok",
         used_for="1962 年大理县对鞋子等日用工业品凭票供应、对针织品凭购物券购买"),
    dict(source_id="LS08",
         name="1979 年—1981 年大理大事记（内容来源《大理市志》）",
         author_publisher="大理市融媒体中心（转《大理市志》）",
         type="媒体转载市志大事记",
         year="2026-07-23",
         url="http://news.qq.com/rain/a/20260723A03C7800",
         locator_note="1981 年条",
         grade="B", status="ok",
         used_for="1981 年市辖区取消使用布票、布匹敞开供应"),
    dict(source_id="LS09",
         name="1982 年—1984 年大理大事记（内容来源《大理市志》）",
         author_publisher="大理市融媒体中心（转《大理市志》）",
         type="媒体转载市志大事记",
         year="2026-07-31",
         url="https://www.163.com/dy/article/L3590SUV0550AN9P.html",
         locator_note="1983 年、1984 年条",
         grade="B", status="ok",
         used_for="1983 年大理县对各针棉织品免票供应；1984 年大理市取消纺织品统购统销、取消布票"),
    dict(source_id="LS10",
         name="社会文化变迁中的白族农民——大理周城村民段绍升个人生活史研究",
         author_publisher="（学位论文，2006 年 7 月访谈；豆丁网转载）",
         type="口述史／学术论文",
         year="2006",
         url="https://m.book118.com/html/2015/0520/17328178.shtm",
         locator_note="「裁缝承包」段",
         grade="C", status="ok",
         used_for="周城 1970 年前后每人布票只有四尺；裁缝承包按月交 42 元；按件计工"),
    dict(source_id="LS11",
         name="建国 70 周年有感（大理大学离退休工作处）",
         author_publisher="大理大学离退休工作处网站",
         type="个人回忆",
         year="2019-11-07",
         url="https://www.dali.edu.cn/ltxc/tzgg/29151.htm",
         locator_note="「衣」段",
         grade="C", status="ok",
         used_for="最困难年间每人一尺七寸布票，最多时每人一丈七尺"),
    dict(source_id="LS12",
         name="洱海区域城镇经济的发展（《洱海区域古代城市体系研究》第五章第四节）",
         author_publisher="墨客网转载书稿",
         type="学术著作节选",
         year="2017",
         url="https://www.mokecn.com/culture/info_15242.html",
         locator_note="「（二）商品种类、数量的增多和商品流通范围的扩大」段，注 44",
         grade="B", status="ok",
         used_for="引《大理县志稿》：「大理从前所产土布甚劣，光绪间川人来榆设机授徒……每年约出十万匹，销行迤西各县」"),
    dict(source_id="LS13",
         name="白族扎染技艺（国家级非遗名录）",
         author_publisher="大理市文化馆",
         type="文化馆专题页",
         year="2020",
         url="https://dali-szwhg.chaoxing.com/portal1/category/read?id=669&nid=73",
         locator_note="纺织业沿革段",
         grade="B", status="ok",
         used_for="引《大理县志稿》「今各乡妇女争习纺，织机计数千计，销行北路各县，为邑中出口大宗」；明代洱海卫红布、清代喜洲布"),
    dict(source_id="LS14",
         name="大理市皮毛服装厂 工商信息",
         author_publisher="天眼查（工商登记信息转载）",
         type="企业登记信息",
         year="2026",
         url="https://www.tianyancha.com/company/2705853322",
         locator_note="企业基本信息、经营范围",
         grade="C", status="ok",
         used_for="1956 年成立、集体所有制、经营范围「棉布服装、裘皮服装制造销售」、2005-07-05 注销"),
    dict(source_id="LS15",
         name="为什么说布票是中国人心中新时代的文化记忆（云南省布票段）",
         author_publisher="喜马拉雅问答（UGC）",
         type="UGC 自媒体",
         year="2023",
         url="https://m.ximalaya.com/ask/a21393650",
         locator_note="「云南省布票」节",
         grade="C", status="ok",
         used_for="称云南不分大人小孩每人每年一丈五尺七寸（与贵州 1982 年布票面额同数，存疑，标非本地）"),
    dict(source_id="LS16",
         name="云南省第一个五年计划的编制与实施（省档案局公布档案之五）",
         author_publisher="云南省档案局（馆）／云南网",
         type="档案公布＋报道",
         year="2021",
         url="https://m.yunnan.cn/system/2021/07/17/031559419.shtml",
         locator_note="正文",
         grade="A", status="ok",
         used_for="1952 年云南人均年消费棉布 10.11 市尺（省域，非大理本地）"),
    dict(source_id="LS17",
         name="1956，大理建州、「白族」定名（大理融媒）",
         author_publisher="大理市融媒体中心",
         type="媒体专题",
         year="2026-05-19",
         url="http://m.toutiao.com/group/7641529903461548596/",
         locator_note="1956 年 1 月条",
         grade="B", status="ok",
         used_for="1956 年全州组建手工业合作社 246 个、生产小组 44 个、社（组）员 10651 人"),
]

# ---------------------------------------------------------------- 本地口径（成衣用料）
LOCAL = [
    dict(case_id="LC20-01", outfit="日常女装一套（上衣＋长裤）", scope="大理市（含周城、喜洲）",
         local_original="0", local_source_count="0",
         best_nonlocal_reference="9—10 尺／套（外地作者，套裁）", nonlocal_source_id="r20-yardage/LY20-02",
         status="本地零",
         note="本地只有「布票四尺／人」这类定量，没有任何一条把成衣折算成尺数"),
    dict(case_id="LC20-02", outfit="新娘装全套（围腰＋头帕＋比甲）", scope="大理市（含周城、鹤庆甸南）",
         local_original="0", local_source_count="0",
         best_nonlocal_reference="无（外地亦无整件用布）", nonlocal_source_id="r20-yardage/RS18",
         status="本地零",
         note="鹤庆甸南只有厘米部件尺寸，没有用布尺数，也没有排料图；折算亦不可行"),
    dict(case_id="LC20-03", outfit="男装一套", scope="大理市",
         local_original="0", local_source_count="0",
         best_nonlocal_reference="12.4—17.3 尺（外地，幅宽未注）", nonlocal_source_id="r20-yardage/LY20-11",
         status="本地零", note="无本地原文"),
    dict(case_id="LC20-04", outfit="孝服一套", scope="大理市",
         local_original="0", local_source_count="0",
         best_nonlocal_reference="孝衣 7 尺×4.2 尺（青海汉族，州外）", nonlocal_source_id="r20-yardage/RS19",
         status="本地零", note="白族／云南一条没有"),
    dict(case_id="LC20-05", outfit="童装一套", scope="大理市",
         local_original="0", local_source_count="0",
         best_nonlocal_reference="6—8 尺（外省）", nonlocal_source_id="r20-yardage/LY20-16",
         status="本地零", note="无本地原文"),
    dict(case_id="LC20-06", outfit="白族全套民族服装（头饰、鞋除外）", scope="周城村",
         local_original="0", local_source_count="0",
         best_nonlocal_reference="只有加工费 13 元／套，无尺数", nonlocal_source_id="LS06",
         status="本地零（有价无量）",
         note="《周城志稿》书页 27：「他加工全套服装（头饰和鞋除外）收费13元左右」——记价不记布"),
    dict(case_id="LC20-07", outfit="扎染用白布一匹", scope="周城村",
         local_original="匹长 17.3 米（以 16.5 米核算加工费）", local_source_count="1",
         best_nonlocal_reference="—", nonlocal_source_id="LS06",
         status="有匹长，无成衣",
         note="《周城志稿》书页 26。这是「一匹布多长」的本地原文，不是「一套衣几尺」"),
]

# ---------------------------------------------------------------- 定量
QUOTA = [
    dict(quota_id="LQ20-01", scope="周城村（大理市喜洲镇）", period="1970 年前后",
         quota_value="4", unit="市尺／人·年", basis="布票（按人）",
         quote="每人的衣服布票只有四尺，只能够缝缝补补，能有几个做新衣裳?",
         source_id="LS10", locator="「裁缝承包」段，段绍升 2006-07-13 访谈",
         is_local="yes", evidence_grade="C",
         note="大理境内唯一一条给出具体尺数的本地口述；四尺远低于全国与省级常规定量，疑为困难年份或仅指补助票，原文本人未说明年份口径"),
    dict(quota_id="LQ20-02", scope="大理（作者所居城镇）", period="1950—1970 年代",
         quota_value="1.7—17", unit="市尺／人·年（区间）", basis="布票（按人）",
         quote="最困难的年间，每人只发一尺七寸布票，最多时也只每人发一丈七尺。",
         source_id="LS11", locator="「衣」段",
         is_local="yes", evidence_grade="C",
         note="本地回忆给出的上下限，不是某一年的定数；作者未写年份"),
    dict(quota_id="LQ20-03", scope="大理县", period="1962", quota_value="—（未记尺数）",
         unit="—", basis="鞋子等日用工业品凭票；针织品凭购物券",
         quote="4月，大理县对鞋子等日用工业品实行凭票供应，对针织品实行凭购物券购买。",
         source_id="LS07", locator="1962 年条", is_local="yes", evidence_grade="B",
         note="只有票证种类，没有定量数字"),
    dict(quota_id="LQ20-04", scope="大理市辖区（原下关市、大理县）", period="1981",
         quota_value="0（取消）", unit="—", basis="取消布票，布匹敞开供应",
         quote="是年，市辖区取消使用布票，实行布匹敞开供应。",
         source_id="LS08", locator="1981 年条", is_local="yes", evidence_grade="B",
         note="与 1983／1984 两条并存，属分批取消；见 r20-yardage/ticket-crosscheck 的异说处理"),
    dict(quota_id="LQ20-05", scope="大理县", period="1983",
         quota_value="0（免票）", unit="—", basis="针棉织品免票供应",
         quote="是年：大理县对各种针棉织品实行免票供应。",
         source_id="LS09", locator="1983 年条", is_local="yes", evidence_grade="B",
         note="范围大于棉布（针棉织品）"),
    dict(quota_id="LQ20-06", scope="大理市", period="1984",
         quota_value="0（取消）", unit="—", basis="取消纺织品统购统销、取消布票",
         quote="是年：大理市对纺织品取消统购统销，取消布票供应，食糖、糕点也免票供应。",
         source_id="LS09", locator="1984 年条", is_local="yes", evidence_grade="B",
         note="1983 年 9 月大理县改市，1983「县」与 1984「市」可能是同一主体前后两年"),
    dict(quota_id="LQ20-07", scope="云南省（省级）", period="1950—1970 年代",
         quota_value="15.7", unit="市尺／人·年", basis="布票（不分大人小孩）",
         quote="不分大人小孩，每年每人一丈五尺七寸。",
         source_id="LS15", locator="「云南省布票」节",
         is_local="no", evidence_grade="C",
         note="非本地。且 15.7 尺正是贵州 1982 年布票全套面额（玖市尺＋伍市尺＋壹市尺＋伍市寸＋贰市寸），疑为跨省混记；不进本地列"),
    dict(quota_id="LQ20-08", scope="云南省（省级）", period="1952",
         quota_value="10.11", unit="市尺／人·年（消费量，非定量）", basis="人均消费",
         quote="1952年，全省人均原粮只有273公斤……人均年消费棉布仅为10.11市尺",
         source_id="LS16", locator="正文",
         is_local="no", evidence_grade="A",
         note="非本地：省域人均消费，不是大理定量。已在本项目 r20-production-chain 用过，此处仅作本地列的对照片"),
]

# ---------------------------------------------------------------- 产量序列
BUF_1952_2000 = [
    (1952, "43.50"), (1953, "63.10"), (1954, "76.60"), (1955, "119.60"), (1956, "94.10"),
    (1957, "155.10"), (1958, "254.70"), (1959, "501.10"), (1960, "166.30"), (1961, "28.30"),
    (1962, "53.84"), (1963, "40.63"), (1964, "73.20"), (1965, "123.70"), (1966, "119.40"),
    (1967, "65.20"), (1968, "94.00"), (1969, "114.00"), (1970, "108.00"), (1971, "110.00"),
    (1972, "124.00"), (1973, "338.00"), (1974, "595.00"), (1975, "625.40"), (1976, "487.25"),
    (1977, "736.09"), (1978, "1211.00"), (1979, "1914.51"), (1980, "2240.98"), (1981, "2564.66"),
    (1982, "2795.64"), (1983, "2413.50"), (1984, "2141.96"), (1985, "2337.90"), (1986, "2962.30"),
    (1987, "3357.25"), (1988, "3473.41"), (1989, "3984.66"), (1990, "4311.00"), (1991, "4768.41"),
    (1992, "4605.64"), (1993, "4365.78"), (1994, "3844.04"), (1995, "4546.00"), (1996, "4154.00"),
    (1997, "3620.00"), (1998, "3231.00"), (1999, "2656.00"), (2000, "1280.00"),
]

SALES = []
for y, v in BUF_1952_2000:
    SALES.append(dict(year=str(y), region="大理州", metric="布产量", value=v, unit="万米",
                      is_local="yes", source_id="LS02", locator="表 1-15，书页 16—17",
                      note="全州口径，含棉布、棉混纺交织布、纯化纤布"))
SALES += [
    dict(year="2000", region="大理州", metric="棉布产量", value="938", unit="万米", is_local="yes",
         source_id="LS02", locator="表 5-22 续表 2，书页 111",
         note="同年布 1280 万米；棉布占 73.3%"),
    dict(year="2003", region="大理州", metric="布产量", value="1000.12", unit="万米", is_local="yes",
         source_id="LS03", locator="表 5-5 续表 2，书页 54", note="全州"),
    dict(year="2003", region="大理州", metric="棉布产量", value="816.43", unit="万米", is_local="yes",
         source_id="LS03", locator="表 5-5 续表 2，书页 54", note="全州；棉布占 81.6%"),
    dict(year="2014", region="大理州", metric="布产量", value="156", unit="万米", is_local="yes",
         source_id="LS04", locator="表 1-2，书页 1—2", note="口径可能已缩为规模以上工业"),
    dict(year="2015", region="大理州", metric="布产量", value="118", unit="万米", is_local="yes",
         source_id="LS04", locator="表 1-2，书页 1—2", note="同上"),
    dict(year="2016", region="大理州", metric="布产量", value="104", unit="万米", is_local="yes",
         source_id="LS05", locator="表 1-2，书页 1—2", note="同上"),
    dict(year="2017", region="大理州", metric="布产量", value="93", unit="万米", is_local="yes",
         source_id="LS05", locator="表 1-2，书页 1—2", note="同上"),
]

# ---------------------------------------------------------------- 布价与规格
PRICES = [
    dict(price_id="LP20-01", year="1930 年代", item="土布（云南全省）规格",
         value="宽 6 寸—1 尺 4 寸；长 2 丈 4 尺—5 丈；重 10 两—4 斤，间有重至 6 斤者",
         unit="市尺／市斤", region="云南省（含大理县样本）", is_local="partial",
         source_id="LS01", locator="书页 13（PDF 16）",
         quote="土布之種類，隨地而異，惟其寬自六寸至一尺四寸長自二丈四尺至五丈（均為市尺），其重自十兩至四斤，間亦有重至六斤者，各地產量於次。",
         evidence_grade="A",
         note="本目录唯一一条「一匹多长多宽」的原文；上限 5 丈即 16.7 米，与周城 1980 年代每匹 17.3 米接近，但两者不互证"),
    dict(price_id="LP20-02", year="1930 年代", item="白市布（入口机织布）", value="每疋 12 元",
         unit="元／疋（云南新币）", region="云南省", is_local="no", source_id="LS01",
         locator="书页 17（PDF 20）", quote="白市布……十二元", evidence_grade="A",
         note="非本地：入口洋布在云南的售价，不是大理土布价"),
    dict(price_id="LP20-03", year="1930 年代", item="阴丹士林布（入口机织布）", value="每疋 13 元",
         unit="元／疋", region="云南省", is_local="no", source_id="LS01",
         locator="书页 16（PDF 19）", quote="陰丹士林布……十三元", evidence_grade="A",
         note="非本地"),
    dict(price_id="LP20-04", year="1930 年代", item="花哔叽（入口机织布）", value="每疋 7.8 元",
         unit="元／疋", region="云南省", is_local="no", source_id="LS01",
         locator="书页 18（PDF 21）", quote="花嗶嘰……七元八角", evidence_grade="A",
         note="非本地"),
    dict(price_id="LP20-05", year="1930 年代", item="士林布（入口机织布）", value="每疋 12—15.5 元",
         unit="元／疋", region="云南省", is_local="no", source_id="LS01",
         locator="书页 16（PDF 19）", quote="士林布……十四元至十五元五角", evidence_grade="A",
         note="非本地；OCR 与目视互校后取 14—15.5 元区间，标 12—15.5 为保险区间"),
    dict(price_id="LP20-06", year="1984", item="周城扎染白布每匹长度", value="17.3 米（以 16.5 米核算加工费）",
         unit="米／匹", region="周城村", is_local="yes", source_id="LS06",
         locator="书页 26（PDF 33）",
         quote="第一，撕白布，每匹长17.3米（以16.5米核算加工费）。",
         evidence_grade="A", note="本地「一匹」的实际长度；比 1930 年代土布上限（5 丈＝16.7 米）长 0.6 米"),
    dict(price_id="LP20-07", year="1984", item="周城扎染加工费（按匹，分花型）",
         value="18／16／17.5／9.4", unit="元／匹", region="周城村", is_local="yes",
         source_id="LS06", locator="书页 26（PDF 33）",
         quote="这四种扎花布加工费不同，每匹分别为18元、16元、17.5元、9.4元。",
         evidence_grade="A", note="按匹计，不是按尺计；四种花型价格差近一倍"),
    dict(price_id="LP20-08", year="1984", item="周城全套白族服装加工费（头饰、鞋除外）",
         value="13", unit="元／套", region="周城村", is_local="yes", source_id="LS06",
         locator="书页 27（PDF 34）",
         quote="他加工全套服装（头饰和鞋除外）收费13元左右。",
         evidence_grade="A", note="本地唯一一条「按套」收费的原文；仍无尺数"),
    dict(price_id="LP20-09", year="1990 年代初", item="周城白族服装售价（蝴蝶泉摊点）",
         value="100", unit="元／套", region="周城村", is_local="yes", source_id="LS10",
         locator="「改革开放」段", quote="第一次我们缝起三套白旋服装，他早上去……三套衣服每套一百块",
         evidence_grade="C", note="口述，非票据；用于看 1984 年 13 元加工费到 1990 年代 100 元成衣价的跳变"),
]

# ---------------------------------------------------------------- 裁缝
TAILORS = [
    dict(tailor_id="LT20-01", period="1955", place="周城", form="私营织布户（工商登记）",
         count="58 户", staff="—", fee_basis="—", fee="—", source_id="LS06",
         locator="书页 25（PDF 32）", quote="織布 58 戶，資本 134.788.100 元",
         evidence_grade="A", note="织布不是缝纫，但这是本地「户」级手工业规模的基准数"),
    dict(tailor_id="LT20-02", period="1956—1959", place="周城", form="高级社统一经营",
         count="约 15 家", staff="—", fee_basis="—", fee="—", source_id="LS06",
         locator="书页 25（PDF 32）", quote="缝纫，约15家。",
         evidence_grade="A", note="合作社时期的缝纫户数；同期织布约 450 多架织布机"),
    dict(tailor_id="LT20-03", period="1966 年以前", place="周城", form="公社副业组（含缝纫）",
         count="—", staff="50—80 人", fee_basis="—", fee="—", source_id="LS06",
         locator="书页 27（PDF 34）",
         quote="一九六六年以前公社组织了付业组，包括缝纫业，大约有50至80人。",
         evidence_grade="A", note="集体化时期的人数峰值"),
    dict(tailor_id="LT20-04", period="1967—1971", place="周城", form="私人经营", count="—", staff="—",
         fee_basis="—", fee="—", source_id="LS06", locator="书页 27（PDF 34）",
         quote="一九六七年至一九七一年私人经营。", evidence_grade="A", note="集体副业组中断后的私人阶段"),
    dict(tailor_id="LT20-05", period="1971—1978", place="周城", form="交集体管理", count="—", staff="—",
         fee_basis="—", fee="—", source_id="LS06", locator="书页 27（PDF 34）",
         quote="一九七一年至一九七八年又交集体管理。", evidence_grade="A", note=""),
    dict(tailor_id="LT20-06", period="1979—1980", place="周城", form="社员独立经营", count="—", staff="—",
         fee_basis="—", fee="—", source_id="LS06", locator="书页 27（PDF 34）",
         quote="一九七九年、一九八〇年社员多独立经营", evidence_grade="A", note=""),
    dict(tailor_id="LT20-07", period="1984", place="周城", form="缝纫专业户",
         count="22 台缝纫机", staff="—", fee_basis="按套（全套，头饰鞋除外）", fee="13 元／套",
         source_id="LS06", locator="书页 27（PDF 34）",
         quote="一九八四年底统计，全【镇】缝纫专业户有缝纫机22台，全年收入22,000元……他加工全套服装（头饰和鞋除外）收费13元左右",
         evidence_grade="A", note="专业户 20 多家、业余 50 多家（同页）；农闲缝纫、农忙务农"),
    dict(tailor_id="LT20-08", period="1964 年起", place="周城", form="个体裁缝（杨胜开）",
         count="1 人", staff="—", fee_basis="按套", fee="13 元／套（1984）", source_id="LS06",
         locator="书页 27（PDF 34）",
         quote="杨胜开师傅（他于一九六四年开始从事缝纫业）历经这些过程。他从一九七九年私人经营后，每天纯收入平均在五元左右",
         evidence_grade="A", note="个体裁缝的完整时间线样本：1964 起、集体—私人—集体—私人四段"),
    dict(tailor_id="LT20-09", period="1970 年前后", place="周城", form="生产队裁缝承包",
         count="—", staff="—", fee_basis="按月包交", fee="42 元／月",
         source_id="LS10", locator="「裁缝承包」段",
         quote="我就给他们承包副业，叫裁缝承包，每个月交42块……以28天的出勤计算，每天交1块5，算下来是42块一个月",
         evidence_grade="C", note="口述；说明裁缝在集体时期的「承包—记工分」结算方式"),
    dict(tailor_id="LT20-10", period="1956—2005", place="下关（大理市）", form="集体所有制服装厂",
         count="1 厂", staff="—", fee_basis="—", fee="—", source_id="LS14",
         locator="企业基本信息",
         quote="大理市皮毛服装厂……成立日期 1956-01-01……集体所有制……经营范围 棉布服装、裘皮服装制造销售……注销 2005-07-05",
         evidence_grade="C", note="工商登记口径；补上了「裁缝铺→服装厂」的一头一尾"),
    dict(tailor_id="LT20-11", period="1956", place="大理专区", form="手工业合作社（全行业）",
         count="246 个社、44 个生产小组", staff="10651 人", fee_basis="—", fee="—",
         source_id="LS17", locator="1956 年 1 月条",
         quote="全州组建手工业合作社246个，生产小组44个，共有社(组)员10651人",
         evidence_grade="B", note="州域手工业合作化总盘子，含缝纫但未单列"),
]

# ---------------------------------------------------------------- 写 CSV
SCHEMAS = {
    "sources.csv": (["source_id", "name", "author_publisher", "type", "year", "url",
                     "locator_note", "grade", "status", "used_for"], SOURCES),
    "local-cloth.csv": (["case_id", "outfit", "scope", "local_original", "local_source_count",
                         "best_nonlocal_reference", "nonlocal_source_id", "status", "note", "dup_of"], LOCAL),
    "quota.csv": (["quota_id", "scope", "period", "quota_value", "unit", "basis", "quote",
                   "source_id", "locator", "is_local", "evidence_grade", "note", "dup_of"], QUOTA),
    "sales-series.csv": (["year", "region", "metric", "value", "unit", "is_local",
                          "source_id", "locator", "note", "dup_of"], SALES),
    "cloth-prices.csv": (["price_id", "year", "item", "value", "unit", "region", "is_local",
                          "source_id", "locator", "quote", "evidence_grade", "note", "dup_of"], PRICES),
    "tailors.csv": (["tailor_id", "period", "place", "form", "count", "staff", "fee_basis",
                     "fee", "source_id", "locator", "quote", "evidence_grade", "note", "dup_of"], TAILORS),
}


DUP = {
    "LC20-01": "r20-yardage/BO20-01", "LC20-02": "r20-yardage/BO20-02",
    "LC20-03": "r20-yardage/BO20-03", "LC20-04": "r20-yardage/BO20-04",
    "LC20-05": "r20-yardage/BO20-05", "LC20-06": "r20-yardage/BO20-06（无此行，同判为零）",
    "LC20-07": "r20-production-chain/P20-11",
    "LQ20-01": "", "LQ20-02": "",
    "LQ20-03": "r20-production-chain/T20-11", "LQ20-04": "r20-production-chain/T20-10",
    "LQ20-05": "r20-production-chain/T20-12", "LQ20-06": "r20-production-chain/T20-12",
    "LQ20-07": "r20-production-chain/T20-04", "LQ20-08": "r20-production-chain/T20-03",
    "LP20-06": "r20-production-chain/P20-11", "LP20-07": "r20-production-chain/P20-05",
    "LP20-08": "r20-production-chain/P20-09", "LP20-09": "",
    "LT20-01": "r20-production-chain/CH20-10", "LT20-02": "r20-production-chain/CH20-11",
}


def key_of(r):
    return r.get("case_id") or r.get("quota_id") or r.get("price_id") or r.get("tailor_id") or ""


def write_csv(name, cols, rows):
    path = os.path.join(HERE, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in rows:
            r = dict(r)
            if "dup_of" in cols:
                r.setdefault("dup_of", DUP.get(key_of(r), ""))
            assert set(r) == set(cols), (name, set(cols) ^ set(r))
            w.writerow(r)
    print("%-22s %d 行" % (name, len(rows)))


def check():
    src = {s["source_id"] for s in SOURCES}
    for tbl, rows in [("local-cloth", LOCAL), ("quota", QUOTA), ("sales", SALES),
                      ("prices", PRICES), ("tailors", TAILORS)]:
        for r in rows:
            sid = r.get("source_id") or r.get("nonlocal_source_id")
            if sid and sid.startswith("LS"):
                assert sid in src, (tbl, sid)
    assert sum(1 for q in QUOTA
               if q["is_local"] == "yes" and q["quota_value"][0].isdigit()
               and "（" not in q["quota_value"]) == 2
    assert sum(1 for r in LOCAL if r["local_original"] == "0") == 6


def report():
    """自包含离线报告：不引外部 CSS/JS。"""
    def esc(x):
        return (str(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

    def table(cols, rows, heads=None):
        heads = heads or cols
        out = ['<div class="scroll"><table><thead><tr>']
        out += ["<th>%s</th>" % esc(h) for h in heads]
        out.append("</tr></thead><tbody>")
        for r in rows:
            out.append("<tr>")
            for c in cols:
                cls = " class=\"long\"" if len(str(r.get(c, ""))) > 60 else ""
                out.append("<td%s>%s</td>" % (cls, esc(r.get(c, ""))))
            out.append("</tr>")
        out.append("</tbody></table></div>")
        return "".join(out)

    local_n = sum(1 for r in LOCAL if r["local_original"] == "0")
    html = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>R20 本地口径 · 大理自己的数</title>
<style>
:root{--ink:#1b1b1b;--muted:#5b5b5b;--line:#d8d4cc;--bg:#faf8f4;--accent:#8c2f1f}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:15px/1.75 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:28px 20px 60px}
h1{font-size:26px;line-height:1.35;margin:0 0 6px}
h2{font-size:19px;margin:34px 0 10px;padding-bottom:6px;border-bottom:2px solid var(--line)}
h3{font-size:16px;margin:22px 0 8px}
.sub{color:var(--muted);font-size:13px}
.lede{background:#fff;border-left:4px solid var(--accent);padding:12px 14px;margin:16px 0}
.kpi{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}
.kpi div{background:#fff;border:1px solid var(--line);border-radius:6px;padding:10px 12px;flex:1 1 150px}
.kpi b{display:block;font-size:22px;color:var(--accent)}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:10px 0 4px;border:1px solid var(--line);background:#fff}
table{border-collapse:collapse;width:100%;font-size:13px}
th,td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
th{background:#f1ede5;font-weight:600;white-space:nowrap}
td:first-child{white-space:nowrap}
td.long{min-width:260px}
@media (max-width:560px){table{min-width:760px}}
tbody tr:last-child td{border-bottom:0}
.note{font-size:12.5px;color:var(--muted);margin:6px 0 0}
</style></head><body><div class="wrap">
<h1>R20 本地口径 · 大理自己的数</h1>
<div class="sub">大理白族服饰图鉴 · 文本证据线 · 2026-12-26 · 与 r20-yardage / r20-production-chain 同批</div>
<div class="lede"><b>一句话：</b>五个套型加一套全套民族服装，本地列全是 0——大理本地没有任何一条「一套衣服用几尺布」的原文。本地拿得到的是四件事：<b>一匹多长</b>（17.3 米／2.4—5 丈）、<b>一年几尺票</b>（周城 4 尺、大理 1.7—17 尺）、<b>一年产多少布</b>（1952—2000 全序列）、<b>谁在缝</b>（周城缝纫 15 家→22 台）。</div>
<div class="kpi">
<div><b>0</b>本地成衣用料原文（条）</div>
<div><b>2</b>本地布票定量原文（条）</div>
<div><b>49</b>布产量年份（1952—2000）</div>
<div><b>11</b>裁缝／缝纫条目</div>
</div>
<h2>一、本地成衣用料：清零</h2>
@@T1@@
<p class="note">判据：只有原文同时给出「某一套本地服装」与「用布尺数」才计 1。只有加工费、只有部件厘米尺寸、只有匹长，都不计。</p>
<h2>二、本地布票定量</h2>
@@T2@@
<p class="note">LQ20-07／08 为省级，不进本地列。15.7 尺与贵州 1982 年布票面额完全同数，疑跨省混记。</p>
<h2>三、全州历年布产量（1952—2000）</h2>
@@T3@@
<p class="note">这是产量，不是销量。全州棉布销量表尚未取得，见 report 第五节。</p>
<h2>四、布价与匹长</h2>
@@T4@@
<h2>五、裁缝与缝纫社</h2>
@@T5@@
<p class="note">周城一条线完整走完：1955 工商登记 → 1956 高级社 15 家 → 1966 前副业组 50—80 人 → 1967—71 私人 → 1971—78 集体 → 1979—80 独立 → 1984 专业户 22 台、13 元/套。</p>
</div></body></html>"""
    pairs = [
        ("@@LOCALN@@", str(local_n)),
        ("@@T1@@", table(["case_id", "outfit", "local_original", "status", "best_nonlocal_reference", "note"],
                         LOCAL, ["编号", "套型", "本地原文", "状态", "外地参照", "说明"])),
        ("@@T2@@", table(["quota_id", "scope", "period", "quota_value", "unit", "is_local", "evidence_grade", "quote"],
                         QUOTA, ["编号", "范围", "时期", "定量", "单位", "本地", "等级", "原文"])),
        ("@@T3@@", table(["year", "metric", "value", "unit", "note"], SALES,
                         ["年份", "指标", "数值", "单位", "备注"])),
        ("@@T4@@", table(["price_id", "year", "item", "value", "unit", "is_local", "evidence_grade"],
                         PRICES, ["编号", "年份", "项目", "数值", "单位", "本地", "等级"])),
        ("@@T5@@", table(["tailor_id", "period", "place", "form", "count", "fee_basis", "fee"],
                         TAILORS, ["编号", "时期", "地点", "形态", "数量", "计费方式", "收费"])),
    ]
    for k, v in pairs:
        html = html.replace(k, v)
    path = os.path.join(HERE, "verify", "report.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print("verify/report.html 已生成")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd in ("all", "csv"):
        for name, (cols, rows) in SCHEMAS.items():
            write_csv(name, cols, rows)
        check()
    if cmd in ("all", "report"):
        report()


if __name__ == "__main__":
    main()
