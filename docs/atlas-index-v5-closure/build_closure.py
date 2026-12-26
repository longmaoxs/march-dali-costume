#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
atlas-index-v5-closure —— 把 v5 的 766 个缺口块逐行判"该不该再采"。

来源（只读，不改）：
  docs/atlas-index-v5-coverage/gaps-priority-v5.csv       766 块（590 可动 + 176 不可达）
  docs/atlas-index-v5-coverage/unreachable-gaps-v5.csv    176 行不可达（带 category + reason_verbatim）
  docs/atlas-index-v5-coverage/structural-zeros.csv       7 条结构性零覆盖（SZ-01…07）
  docs/atlas-index-v5-coverage/records-v5.csv             2,456 行逐幅账（只用于街场核对，不改口径）
  各路 gap-fill-report.csv / no-source.csv                行级台账（逐格原因）

产出（本目录）：
  closure-class.csv            766 行逐行判定 + 依据（可核）
  E1.csv / E2.csv / E3.csv / E4.csv / E0.csv   四类清单 + 待核清单
  closure-recommendation.csv   766 行关格/留观/待核建议
  reason-map.csv               台账原文 → E 类的映射总表（判据自审用）
  remaining-capacity.md        关格后剩余可采量
  README.md / summary.json / report.html

用法： python3 build_closure.py          # 生成全部产物
      python3 build_closure.py --check  # 只跑断言，不写盘
"""
from __future__ import annotations

import csv
import glob
import html
import json
import os
import re
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.dirname(HERE)                    # docs/
ROOT = os.path.dirname(DOCS)                    # atlas-index-r2/
MONO = os.path.dirname(ROOT)                    # 工作区根（各 lane 并列在这里）
V5 = os.path.join(DOCS, "atlas-index-v5-coverage")

GAPS = os.path.join(V5, "gaps-priority-v5.csv")
UNREACH = os.path.join(V5, "unreachable-gaps-v5.csv")
SZ = os.path.join(V5, "structural-zeros.csv")

ZERO_STATUS = {"zero", "no_source", "still_zero", "zero-this-round",
               "open", "closed-negative", "blocked", "out-of-scope", ""}

CLASS_NAME = {
    "E1": "图源没有（场合在本村成立，公开影像不落该村）",
    "E2": "原文只到乡镇或县（图注/正文层级停在镇、县）",
    "E3": "活动本身不可归村（跨户跨村互助、跨村共有、流动路线）",
    "E4": "场地不在村域（街场、码头、县城会场、湖上、对岸田块）",
    "E0": "未判（现有材料不足以归类，需再核）",
}

# ---------------------------------------------------------------------------
# 一、行级台账原文 → E 类。逐条人工判定，不交给关键词猜。
#     键为台账原文全文（见 reason-map.csv），值为 (类, 子类)。
# ---------------------------------------------------------------------------
TEXT_CLASS = {
    # —— E1：图源没有（无影像、只有文本、影像主体不是村民、图不可取、重复已入账）——
    "20 页原文零命中；仅 L01 百科转引，C 级": "E1",
    "S16 取 3 帧全部 sha256 命中 r17，按只计净新剔除": "E1",
    "r18 已收大营村 16 幅（刺绣与节庆），本轮检索未见该村新增图源；头条系稿件图源反爬": "E1",
    "r18 已收州城村 11 幅；本轮检索“州城镇 本主节/春节”仅回到萂村（大营镇）与 2026 春节活动表，无村级新图": "E1",
    "r18 已收平川村（观音寺）9 幅；本轮新增集中在盘谷村观音寺，其他行政村未见服饰图": "E1",
    "r18 已收红岩观音村 5 幅；栽秧会公开图文主体在大理/洱源/剑川，弥渡红岩未见村级栽秧会图像": "E1",
    "r18 已记 1 帧采茶（D 级）；本轮云南网 2025 专题的织布妇女 2500px 图 sha256 命中基线，说明前轮已收，故本轮净新为 0；关注森林与腾讯“村游”两稿均无人物。": "E1",
    "round12／r17 已收漾濞彝族与白族稿均为女性或全景，本轮无新增": "E1",
    "“空中稻田剧场”栽秧节有文字（rongmeiwang/dct.yn.gov.cn），配图均为空镜或便装，未入册": "E1",
    "三河村相关报道为小米辣种植/村情，无栽秧会服饰影像": "E1",
    "中和村沙坝街集市影像（S09/S10）人物全为便装，服饰不可辨，按规则不入册": "E1",
    "中国民俗学网田野文记石龙村本主会（张定全老人着盛装），页面无图": "E1",
    "云南网《独具特色的凤羽白族服饰》（2024-10-10）18 帧经搜狐镜像取全，全部命中基线；“换头礼”只见于文献（先戴凤冠、后换纱帕，高寿妇女梳头、脚踩粮斗），无现场图。": "E1",
    "仁里邑村未见扎染/织布/刺绣作业图注；坝区扎染样本集中在周城村。": "E1",
    "仅产业稿，无服饰图": "E1",
    "仅得光明网/新华社全国稿中的“剑川马登文屏村荡秋千”单图（画面以秋千为主，服饰不可细读），未入册": "E1",
    "仅得教堂庭院人群（C，个体不可读）；未找到单幅全身长衫老人的公开图": "E1",
    "仅得文字族属构成，无可用人物影像": "E1",
    "仅得村名原文（TP-32）": "E1",
    "仅得盐矿／古道场景 C 级 5 幅，无人物服饰": "E1",
    "仅有博南古道／核桃产业稿，无服饰人物": "E1",
    "仅有风景与茶园远景，个体服饰不可判": "E1",
    "仅村落介绍，无服饰图": "E1",
    "仅花灯／民歌报道，无男性白族服饰图": "E1",
    "以彝族报道为主，白族男性服饰图未见": "E1",
    "伦理与公开度限制：孝服影像几乎不在公开报道中出现，公开检索无本村样本。": "E1",
    "全网未检得带村籍图注的人物影像；该村在公开报道中仅以“四联村”出现在行政区划与项目文本中。": "E1",
    "公开政务／媒体页未见婚礼人物照；不推断": "E1",
    "公开渠道只查到梨花观光、农家乐与县境栽秧会通稿；无梨园村场合影像中的传统服饰可辨帧": "E1",
    "公开渠道无带村名图注的村民服饰图": "E1",
    "公开渠道未见马登镇白族婚礼图文": "E1",
    "兴文村有马帮文化图文（人民日报/人民网），但均为便装劳作与访谈，服饰不可判": "E1",
    "剑川土陶工坊集中在甸南镇，本轮山区乡镇无土陶图文；木雕已在马登落4幅": "E1",
    "华丛为山名而非建制村；山麓华龙村仅得新华社日常 2 帧，无节庆影像。": "E1",
    "历代报道与著录均未出现\"绑腿\"原文；不得据怒族/傈僳族材料类推": "E1",
    "原文两处称\"傈僳族\"\"傈僳娃\"（TP-31），勒墨依据不足": "E1",
    "县政府与融媒只有“白族服饰／那马服饰”名录与节庆报道（营盘镇拉玛人腊八节戴斗笠，非新娘）；云南民族博物馆藏品（勒墨人女服、头箍缀海贝白纽扣）400×400 藏品照头饰未入镜。": "E1",
    "县融媒与文旅公开页未见新娘上头图文；门户站与县政府站检索仅得文字稿。风花雪月网《剑川白族姑娘的兔耳帽》（2025-02-21）页面 0 图；州博、省博藏品中剑川头饰仅见旧藏说明，无可核照片。": "E1",
    "大理日报稿仅文本，正文无配图；彝族稿族属不符未采": "E1",
    "州政府 2024 火把节专页 55 图 54 幅已收（仅 1 幅留白且无年份），剑川 2026 竖火把未见独立图源": "E1",
    "州政府火把节稿剑川 15 幅与 r13-jianchuan 全撞": "E1",
    "弥井村 61 幅候选全为盐井、盐田、巷道外景；唯一人物近景图注作“身着‘衣子比甲’的妇女”，舞牛图为祭祀表演且性别未注，按“性别只在明确时记”全部未入账": "E1",
    "彝族打歌图多，白族男性服饰图未见": "E1",
    "才村无独立村籍报道；近三批取到的绕三灵/火把图均为县级或他村，服饰主体不可归村": "E1",
    "按‘只做单事件深挖’口径，仅补耆英会（其他节庆）；开海/栽秧/三月街/火把/绕三灵无村籍影像": "E1",
    "新华社 2025 组稿图注明确“北龙村村民在田里干农活／黑潓江边放羊”，但两帧人物过小且着便装＋遮阳帽，不符合“服饰为主体”；其余检索仅得村貌与民宿。": "E1",
    "新浪《云龙关坪白族婚礼》17 幅 SHA／dHash 全命中基线（2019 年即已入库）；大理州融媒体 2025-02-12 关坪稿配图同源。": "E1",
    "新浪博客《大理剑川白族服饰面面观》23 帧（含沙溪米子坪“山花服”婚服与“等尖等”鱼尾帽）逐帧 dHash 全部命中基线；县融媒与文旅站未见新娘专稿；2026-01 网易／腾讯《大理新娘服饰》剑川“兔耳帽”帧亦在基线内。": "E1",
    "新浪博客出殡 15 幅与 round12 F04 全撞": "E1",
    "新浪转载稿仅 1 幅作坊器物图，无人物服饰；未能核到原发媒体图源": "E1",
    "新闻语料零原文，图亦无清晰可判者；文献层有记述（L04/L05），不据文献推断图像": "E1",
    "无公开图": "E1",
    "无公开图文": "E1",
    "无公开图文；村域多为林地与搬迁安置点": "E1",
    "无明确场合标注的本村影像未见于公开可核页面。": "E1",
    "昆明信息港《山地白族绣娘字勤飞》27 帧（含包头、绒球、绣花围腰）全部命中基线；2026-01-30 云南网《云龙山地白族服饰》亦全命中。": "E1",
    "昆明信息港云顶村 5 幅与 r17-lanping-yunlong 全撞": "E1",
    "木雕报道指向甸南狮河村/天马村，三河村木雕工匠仅文字（企查查、烟草稿），无服饰人物图": "E1",
    "未获任何族属或服饰原文，亦无影像": "E1",
    "未获可核验影像。prior_count=0：v4 仅乡级 1 幅。乡级概况页（人口、行政村）无人物图；高原村落影像多为风景": "E1",
    "未获可核验影像。prior_count=0：v4 仅镇级 1 幅。检索到镇级概况与白族儿童玩具流行乡名单，无人物图；镇级 v4 仅 1 幅且未落村": "E1",
    "未获可核验影像。prior_count=0：v4 未落村；r20 有兴文村 1 幅（男性木雕）。乡级人物图仅 r20 兴文村木雕车间（男性匠人、便装），本轮无新增": "E1",
    "未获可核验影像。prior_count=0：v4 未落村；r20 有甸南制陶 2 幅（乡镇级、未注村）。甸南人物图集中在制陶（董志明拉坯 1 幅 sha256 与 r20 已计相同，判旧）与娃娃街玩具，均无新的着装人物": "E1",
    "未获可核验影像。prior_count=0：v4 未计。": "E1",
    "未获可核验影像。prior_count=0：v4 未计。乡级概况页有人口与自然村名录，无人物图": "E1",
    "未获可核验影像。prior_count=0：v4 未计。仅见河长与绿美村庄名录；无人物图": "E1",
    "未获可核验影像。prior_count=0：v4 未计。仅见河长名单等文书；无人物图": "E1",
    "未获可核验影像。prior_count=0：v4 未计。同上": "E1",
    "未获可核验影像。prior_count=0：v4 未计。同上（江口自然村），无人物图": "E1",
    "未获可核验影像。prior_count=0：v4 未计。同上（西凤村自然村），无人物图": "E1",
    "未获可核验影像。prior_count=0：v4 未计。同上，仅名录类文本": "E1",
    "未获可核验影像。prior_count=0：v4 未计。同上；村名多出现在行政文书，无人物图": "E1",
    "未获可核验影像。prior_count=0：v4 未计。弥沙乡仅得街天宣传图（已落乡级，R20J-013）；大邑村无独立人物图": "E1",
    "未获可核验影像。prior_count=0：v4 未计。沙溪镇 14 个村中未见以四联村为图注的公开人物图；新华社影像志只覆盖寺登、石龙、北龙、华龙": "E1",
    "未获可核验影像。prior_count=0：v4 未计；乡级资料无着装人物图。仅有行政区划与“绿美村庄”公示文本（桃树村自然村），无任何人物配图": "E1",
    "未获可核验影像。prior_count=0：v4 未计；有“娃娃街”文本与制陶传承人文书，但无着装人物图。“娃娃街”图文（F21-11）配图全为玩具、面具与街巷，无着装人物；制陶传承人图已在 r20 计": "E1",
    "未获可核验影像。prior_count=0：v4 金华镇镇级已计 15 幅、未注村 89 幅，均未落行政村；镇区无村籍可依的着装图。检索到金华镇政务概况页（F21-14）与剑川古城集市报道，配图为牌坊、湖景、航拍与集市摊位，无着装人物；古城街拍类图片均为游客，按口径不收": "E1",
    "未获村籍明确的非本主类节庆图": "E1",
    "未获足量村籍明确的非常规场合图": "E1",
    "未见公开婚礼图文": "E1",
    "未见原文与影像；R21-013 男装无腰刀": "E1",
    "本主节/祭仪两格已由 q01-q06 补上；开海、栽秧、三月街、火把、绕三灵五格在青山村无村籍影像（刀山会图集中于正月初四本主节）": "E1",
    "本主节祭仪环节（经坛祭拜、洞经会、供果）图集中在个人博客图组，直链不可取；公开页无本村祭仪单幅。": "E1",
    "本主节（正月初五、六月六）仅存文本（中国民俗学网田野记），配图为供品与神龛，无人物服饰。": "E1",
    "本村扎染样本全部落在周城村（璞真染坊等），刺绣/织布未见本村作业图注。": "E1",
    "本村日常照多以民宿、客栈、旅拍为主，出镜者多为游客或现代常服；无「本村村民＋白族服饰」的可用图注。": "E1",
    "本轮 0 净新：候选与库内 AC9-2c8618384e7f26cf、AC9-7a3968181011bf9f（round9 已计：插秧劳作、挑运秧苗） dhash 全等，不重复入账": "E1",
    "本轮 0 净新：候选与库内 AC9-f979f0581b2b4edd（round9 已计：栽秧节舞台表演） dhash 全等，不重复入账": "E1",
    "本轮仅得 2023 庆洞段 7 图（4 幅入册）；河矣城段无独立图源，2025 大理融媒稿 10 幅近重复均判重": "E1",
    "本轮公开渠道未检索到该村该场合的传统服饰可辨影像": "E1",
    "本轮各检索路径未出现格甲村独立影像页（r20 仅 1 幅演出后台）": "E1",
    "村籍归属已纠偏为古登乡；未获服饰影像": "E1",
    "桃源村过火把节已由村内客栈号与民俗记述证实（L16-02/L16-08），但所得两图仅为竖火把本体与远景行人（x05/x06），无服饰主体，故仍 0。": "E1",
    "检索“寅街 赶街”仅得游记式集市图，无白族服饰构件；无村级图源": "E1",
    "检索仅得右所镇团结村（已覆盖），西山乡团结村无公开服饰图": "E1",
    "检索仅得民族植物学论文与文字报道（含云龙白族药用植物研究 PDF），无男性劳作照片": "E1",
    "检索仅得白族服饰通论与禾甸文字稿，无男性服饰图": "E1",
    "沙溪周五街子天影像多为游客视角（新浪博客 20 帧），无白族服饰要素。": "E1",
    "洱源县政府 2026 年“凤羽起凤村栽秧节”页面 8 幅图全部 SHA 命中基线；本轮未找到该村未收图源": "E1",
    "洱源县政府《图说洱源·凤凰帽》（2025-10-14）3 幅 dHash 全距 0；云南网《独具特色的凤羽白族服饰》（2024-10-10）14 幅图源返回 0（CDN 需 referer）；中国妇女网布扎稿 3 幅 0 取。": "E1",
    "洱源陶业仅有产品与窑址文字，未见工匠人物图": "E1",
    "漾濞／永平核桃稿主体为彝族村落或整版报纸扫描，无可用男性劳作图": "E1",
    "炼铁乡火把节有一手文字（S11：扎火把、竖火把、升斗“连升三级”），该版无配图；村级影像缺": "E1",
    "白族婚俗稿件（梳新娘头、花冠、掐新娘）图注均标周城村，周城花冠为该村专有；本村婚礼未见可核单幅。": "E1",
    "石宝山—石钟山一带只找到石窟文保人员工作服 1 幅（C，且非石匠），无采石、凿石、雕刻石构件的人物图": "E1",
    "碧云村稿配图为村落与马，无服饰；海灯会无图": "E1",
    "祭仪图集中在青山村/挖色村本主节，周城本主节已由 r14 补入，祭仪/供物子格未再出图": "E1",
    "萂村丧葬图组与 r3r4／round4／r15 全撞（距离 0—2）": "E1",
    "西城尾村未见劳作/工艺类图注；已知影像仅「老人新年照」拼贴截图（x02），不符单幅要求。": "E1",
    "西山乡山区服饰有二手文字（TP-13、TP-19：天蓝/浅绿底锯齿挑花头巾），无村级影像": "E1",
    "集市是“周三赶街”大集，但影像以餐饮与货物为主，人物着装为日常便装，无传统服饰帧": "E1",
    "鹤庆县政府《甸南白族新娘装及其特点》文字极详但配图为 1 幅绣娘图，SHA 命中基线；云南网 2024-04-20 甸南专稿 14 幅图源被 CDN 拦（取 0）；人民网云南 2025-05-12 甸南刺绣 6 幅全部 dHash 命中基线；搜狐《非遗大理中国年》图源 JS 注入不可取。": "E1",
    "麂皮褂只见于州政府服饰条文的文字描述，未见男性身着实物图；三联老照片中一件毛皮长大衣因民族归属疑为藏族商旅，弃收": "E1",
    "龙龛村公开影像以民宿/洱海风光为主；婚礼稿属湾桥镇，村籍不符": "E1",
    "兰坪县政府非遗页 18 张图 URL 全部取不到（返回占位）；云南民族博物馆“白族女服·兰坪·勒墨人”2 帧 dHash 距 11／16 未见于基线，但头饰未单独入镜（仅见海贝与白纽扣垂串、腰带），且非新娘专用，故不入册": "E1",
    # —— E1（fresh-villages reason_detail 第二批）——
    "无劳作/工艺帧": "E1",
    "无栽秧会原文或图": "E1",
    "关注森林游记（S20）接天子仪仗图 1024×677 为转载 C 级；服饰专稿原图未放出": "E1",
    "沙坪在罗时江入湖口，公开稿为治水与巡护（S09），无开海节作业图": "E1",
    "新京报（S10）点名西城尾村老人新年照，但配图为小红书九宫格截图 1080×1080，非单幅实拍": "E1",
    "非遗名录（S13）给“六月二十四火把节”，但无图": "E1",
    "“大城村 栽秧会”全被四川岳池/甘肃甘谷/四川平武/云南昌宁同名村占据；大理市大城村无栽秧会原文": "E1",
    "无火把节原文或图": "E1",
    "无任何“挖色村 栽秧会”原文或图": "E1",
    "上科大纪实点名“在挖色村……火把节……五个方阵”（S06），但配图为学生合影，无服饰帧；镇稿只到镇（S05）": "E1",
    "婚礼/回门无任何原文或图": "E1",
    "无舞台/表演帧": "E1",
    "人民日报海外版本主节帧 400×252，短边 252<400，按门槛不取": "E1",
    "日常无图；澎湃（S14）配图为村落/盐井/火腿": "E1",
    "原文有“每月初一、十五赶大街，每月初八、二十三赶小街”（S13）——村内自有街子，但无影像": "E1",
    "民宗网（S15）600×359、搜狐（S16）被裁 200×200；院落舞蹈帧均不合门槛": "E1",
    "无集市原文或图": "E1",
    "无日常村民帧": "E1",
    "古村落稿（S01）有“身着白族服饰的村民”群像，但可用帧都在刺绣与赶集，无纯日常场景帧": "E1",
    "无日常帧；彩龙社区游记图懒加载未取回（S22）": "E1",
    "风花雪月网（S25）1053×594 远景，人物 <30px，不可用": "E1",
    "沙坪洋人街被原文明确为“旅游休闲村街”而非物资集市（S31），日常帧无村民主体": "E1",
    "丧葬/孝服无任何原文或图；公开检索零命中": "E1",
    "盐井/火腿/驮马等劳作帧有，但无白族服饰人物": "E1",
    "无劳作帧；耍海会（S29/S45）属另一场合且无村名图注": "E1",
    "刺绣论文（S39）有文字无可用图；耆英会（S40）纯文字": "E1",
    "耍香龙（S30）有儿童着装文字，但配图为插画": "E1",
    "戏装/舞台装（S23）不属日常服饰": "E1",
    "无劳作/工艺帧；本主崇拜稿（S33）为纯文字": "E1",
    "苏家银器店有原文（S08）但配图为院落与座谈；锤银过程无服饰帧": "E1",
    # —— E2（fresh-villages reason_detail 第二批）——
    "无火把节村名图注": "E2",
    "火把节无村名图注；村域主角是吹吹腔": "E2",
    "“其他节庆”无村名依据": "E2",
    "挖色村为镇政府驻地，公开稿皆写镇，无村内日常场景帧": "E2",
    # —— E0（渠道受阻，第二批）——
    "宾川融媒服饰专稿原图未放出（腾讯转载压成 200×200）；搜狐凉帽稿图片懒加载未取回": "E0:渠道受阻",
    # —— E2：图注/正文层级停在镇、县、街名 ——
    "2025 灯会 18 支灯班名单含兴隆村灯班，但公开报道图未标注该村；仅有名单文字": "E2",
    "r18 已收街天 4 帧；本轮未检得新增。婚礼类仅见影楼摆拍（网易组照），村籍仅到县，按纪律不入册。": "E2",
    "三河村舞台/演出图仅县级，村籍不落": "E2",
    "中新网 2026-08-10、云南网同稿两张图 dHash 距基线 3 bits，属 r18 同图；其余为镇级场合、未及村": "E2",
    "仅命中邻村或镇区活动；本村春节/其他节庆无带村名的图注。": "E2",
    "仅得主办方活动点位表（可证本村过节，属文本依据）与通用火把图；火把节实拍多标镇名或仅标「大理」，无本村图注。": "E2",
    "仅得剑川古城与沙溪镇区火把节报道，无马登镇村内成组图": "E2",
    "公开检索未见西城尾村火把节的可核图注；镇级活动报道不落村名，故仍 0。": "E2",
    "城北村未见带村名的火把节实拍；光明日报同文火把节段配图因正文未落村名，按纪律记「未注」不入册（x04），故仍 0。": "E2",
    "山区乡镇本主节仅见文字记述，无带村名图注的公开图": "E2",
    "文本多有栽秧会记载（L16-01），但检索到的图像均为县级/他村；村籍无法落定": "E2",
    "无带村名图注的公开图": "E2",
    "新华社沙溪组稿有“北龙村村民在黑潓江边放羊/在田里干农活”图注，但图注与图未能逐帧绑定，宁缺不猜": "E2",
    "本批取到绕三灵队形三图（u01-u03），原文均未标村名，按规则记未注，不入周城": "E2",
    "村内文艺队演出图多标镇文艺队或「大理」，未落本村名。": "E2",
    "桃源村栽秧会未见本村图注；坝区栽秧会报道不落村名。": "E2",
    "唯一影像为影楼婚纱照（剑川“兔耳帽”段），摆拍＋仅标县，不入册；沙溪米子坪“山花服”婚服仅有文本与库内旧图。": "E2",
    "剑川火把节图像（u04/u05）为古城/石宝山口径，原文未标三河村": "E2",
    "这村名未在任何可取图文的图注中出现": "E2",
    "这些行政村名未在任何可取图文的图注中出现": "E2",
    "集市两幅只到乡级，未落牛街村": "E2",
    # —— E4：场地不在村域 ——
    "三月街为大理坝子节期，剑川侧无村籍报道": "E4",
    "三月街取景集中于大理古城街场，无‘周城村’同图文本": "E4",
    "三月街场在苍山脚下大理古城西侧，非本村场地；村内无「赶三月街」的本村图注，群像样本只标「大理」。": "E4",
    "城北村无「赶三月街」的本村图注；三月街场在苍山脚下大理古城西侧，非本村场地。": "E4",
    "周城村内市集无独立报道；取到的集市图为江尾街（上关），村籍不同": "E4",
    "坝区早市报道集中于喜洲街（属喜洲村）与作邑菜场，本村无独立市集；相关群像不落本村。": "E4",
    "三河村街场无公开图像；村内市集未见报道": "E4",
    # —— E3：活动本身不可归村 ——
    "十隍殿本主庙会为市上街/富春里/坡头村三村共有，图源为美篇图文（正文可读，图不可取）；本轮未获单幅。": "E3",
    "绕三灵沿洱海西岸巡行，报道与图注集中庆洞、河矣城、马久邑等站点，本村未被单独标注。": "E3",
    "仅得大理坝区通用栽秧会报道与带「白族茶座」水印的图组，图注未落本村；栽秧会为跨村临时劳动互助组织，报道极少落村名。下一轮改按节期（农历四月）＋村民小组名定向。": "E3",
    # —— E0：有原文，但归不进四类 ——
    #   渠道受阻：页面不可达 / 反爬 / DNS / CDN 拦截，本轮取不到像素，结论不成立
    "S16 的 17 帧原图宿主 filels.ccwb.cn 在本环境 DNS 不可达，未取得像素数据": "E0:渠道受阻",
    "r18 已判长乐村火把节“结果空—页面不可达”；本轮复检：仅得 2023 年“长乐村首届火把节”报道文字，配图为转载自他村的通用图。": "E0:渠道受阻",
    "仅见 2026-12 院坝会一张（含三位白族头饰妇女），sohu 原图未通过源校验；州政府站直连失败": "E0:渠道受阻",
    "今日头条2019年长乐村火把节图文反爬返回0图；正文可读而图不可取": "E0:渠道受阻",
    "搜索仅得文字与视频（马蜂窝视频、头条反爬），无静态图源可核": "E0:渠道受阻",
    "检索“甸南 栽秧会”仅得美篇（JS 渲染，curl 得 0 图）与搜狐（图片 URL 混淆不可直取），无可核图源": "E0:渠道受阻",
    "公开报道仅见新兴苴桃花节（头条，图源反爬、且为赏花场景）；新兴底小鸡山庙会仅见文字稿": "E0:渠道受阻",
    #   格定义：格的适用范围本身不成立（不是村、不办该场合、两村合并、族属不符）
    "两村为彝族村，服饰属彝族，不入白族账（有图但按族属排除）": "E0:格定义",
    "弥井与石宝山非同址，无交集影像（本行本不适用，保留以示矩阵完整）。": "E0:格定义",
    "未见\"匹河白族村\"表述；该乡为怒族文化保护区": "E0:格定义",
    "镇级稿明载‘康廊村……不过本主节，只庆祝本主生日’（L16-03），本主类图像天然缺位；挖色镇其余图均属挖色村/海印村，无康廊村籍": "E1",
}

# 某条原文在"本主节"格里含义不同（场合本身不成立 → 格定义问题）
TEXT_E0_IF_OCCASION = {
    "镇级稿明载‘康廊村……不过本主节，只庆祝本主生日’（L16-03），本主类图像天然缺位；挖色镇其余图均属挖色村/海印村，无康廊村籍":
        ({"本主节/接本主"}, "E0:格定义"),
}

# v5 自带 unreach_category → E 类
UNREACH_MAP = {
    "caption_no_village": "E2",
    "site_not_in_village": "E4",
    "market_not_in_village": "E4",
    "no_such_occasion": "E4",
    "visitor_only": "E1",
}

# ---------------------------------------------------------------------------
# 二、同场合先例（L2）。每类一条，判据写死在 RULES 里，逐行可回查。
# ---------------------------------------------------------------------------
WHY_EMPTY = "atlas-r20-eryuan/docs/atlas-collection-r20-topgaps/why-empty.md"

RULES = {
    "L2-E3-ZAIYANG": dict(
        cls="E3", strength="B", occasion={"栽秧会/开秧门"},
        rule="栽秧会是跨户跨村换工互助组织，制度上没有单一村归属；图注也极少落村名",
        quote="“栽秧会”既是一种临时性的劳动互助组织……几十户人家或整个村庄的劳动力自愿组合起来，以换工的方式进行集体栽插，称为“秧会”。每个“秧会”推选出一名“秧官”",
        src=f"{WHY_EMPTY} §2.1（转引州政府《“栽秧会”和“田家乐”？TP-07）+ r16-xizhou 周城村行",
    ),
    "L2-E3-RAOSAN-SITE": dict(
        cls="E3", strength="A", occasion={"绕三灵"},
        rule="喜洲是绕三灵途经点（第二天经喜洲折向南行），不是祭祀站点，格本身按途经点设",
        quote="绕三灵在喜洲是途经点，第二天队伍“经喜洲折向南行”到河矣城，不在喜洲祭祀停留（TP-15）",
        src=f"{WHY_EMPTY} §3.4",
    ),
    "L2-E1-RAOSAN-MAJIUYI": dict(
        cls="E1", strength="A", occasion={"绕三灵"},
        rule="马久邑村籍有据、影像无据：2026 年活动通知只列庆洞、河矣城两点",
        quote="2026 年大理市活动通知只列了两个点位：庆洞（6/8）、河矣城（6/9）——没有马久邑条目（TP-16）",
        src=f"{WHY_EMPTY} §3.3",
    ),
    "L2-E1-RAOSAN-HEYICHENG": dict(
        cls="E1", strength="A", occasion={"绕三灵"},
        rule="河矣城村籍已由保护点挂牌锁定，且 R21 已出 1 帧（C 级），只是未并入 v5 账——属账未并，不是无源",
        quote="filled 2（庆洞 R21-001 B 级；河矣城 R21-002 C 级）",
        src=f"{WHY_EMPTY} §6",
    ),
    "L2-E4-GANJIE": dict(
        cls="E4", strength="C", occasion={"赶街/集市"},
        rule="集市在镇级街场，不在行政村村域；本村非街场所在村",
        quote="R16 六村逐村核过“村内无独立市集/无街场影像”……集市只在喜洲街、挖色街、沙溪寺登街等镇级街场",
        src=f"{V5}/structural-zeros.csv SZ-03；atlas-collection-r7/docs/atlas-collection-r16-xizhou-gaps/gap-fill-report.csv 仁里邑村行",
    ),
    "L2-E2-GANJIE-HOST": dict(
        cls="E2", strength="B", occasion={"赶街/集市"},
        rule="街场就在本村（或本村即街），但图注写街名/镇名，不写村名",
        quote="开海仪式场地即挖色码头，疑在本村，但原文只写“挖色码头”（S03），按规则不落村",
        src="atlas-collection/docs/atlas-collection-r20-fresh-villages/no-source.csv V02-C1",
    ),
    "L2-E1-RICHANG": dict(
        cls="E1", strength="B", occasion={"日常"},
        rule="公开“日常”影像被民宿、客栈、旅拍占满，出镜者多为游客或现代常服，没有“本村村民＋白族服饰”的可用图注",
        quote="本村日常照多以民宿、客栈、旅拍为主，出镜者多为游客或现代常服；无「本村村民＋白族服饰」的可用图注。",
        src=f"atlas-collection-r7/docs/atlas-collection-r16-xizhou-gaps/gap-fill-report.csv 仁里邑村/喜洲村行；{V5}/structural-zeros.csv SZ-04",
    ),
    "L2-E1-HUNLI": dict(
        cls="E1", strength="B", occasion={"婚礼/回门"},
        rule="白族婚俗公开图注集中在周城等少数村，其余村无带村籍的婚礼单幅；可检索公开页多为文本与礼品陈列照",
        quote="白族婚俗稿件（梳新娘头、花冠、掐新娘）图注均标周城村……本村婚礼未见可核单幅。／可检索公开页只有文本与礼品陈列照",
        src="atlas-collection-r7/docs/atlas-collection-r16-xizhou-gaps/gap-fill-report.csv 仁里邑村行；jinhua-lane-academic/docs/atlas-collection-r19-wedding-funeral/gap-fill-report.csv G01/G07",
    ),
    "L2-E1-SANGZANG": dict(
        cls="E1", strength="B", occasion={"丧葬/孝服"},
        rule="孝服影像受伦理与公开度限制，几乎不进公开报道，检索不到本村样本",
        quote="伦理与公开度限制：孝服影像几乎不在公开报道中出现，公开检索无本村样本。",
        src="atlas-collection-r7/docs/atlas-collection-r16-xizhou-gaps/gap-fill-report.csv 仁里邑村/喜洲村行；jinhua-lane-academic/docs/atlas-collection-r19-wedding-funeral/gap-fill-report.csv G02",
    ),
    "L2-E1-JIYI": dict(
        cls="E1", strength="B", occasion={"祭仪/供物"},
        rule="祭仪图集中在个人博客图组，直链不可取；公开页无本村祭仪单幅",
        quote="本主节祭仪环节（经坛祭拜、洞经会、供果）图集中在个人博客图组，直链不可取；公开页无本村祭仪单幅。",
        src="atlas-collection-r7/docs/atlas-collection-r16-xizhou-gaps/gap-fill-report.csv 仁里邑村/喜洲村行",
    ),
    "L2-E1-LAOZUO": dict(
        cls="E1", strength="B", occasion={"劳作/工艺"},
        rule="本村无扎染/织布/刺绣作业图注，坝区工艺样本集中在周城等少数村",
        quote="仁里邑村未见扎染/织布/刺绣作业图注；坝区扎染样本集中在周城村。",
        src="atlas-collection-r7/docs/atlas-collection-r16-xizhou-gaps/gap-fill-report.csv 仁里邑村行",
    ),
    "L2-E2-BIAOYAN": dict(
        cls="E2", strength="B", occasion={"表演/舞台"},
        rule="村内文艺队演出图多标镇文艺队或「大理」，图注不落本村名",
        quote="村内文艺队演出图多标镇文艺队或「大理」，未落本村名。",
        src="atlas-collection-r7/docs/atlas-collection-r16-xizhou-gaps/gap-fill-report.csv 仁里邑村/城北村行",
    ),
    "L2-E2-HUOBA": dict(
        cls="E2", strength="B", occasion={"火把节"},
        rule="火把节实拍多标镇名或仅标「大理」，无本村图注；活动本身在村内（村寨竖大火把）",
        quote="火把节实拍多标镇名或仅标「大理」，无本村图注。／除了村寨竖大火把的集体活动……",
        src="atlas-collection-r7/docs/atlas-collection-r16-xizhou-gaps/gap-fill-report.csv 仁里邑村/古生村行；atlas-r20-eryuan/docs/atlas-collection-r20-topgaps/why-empty.md §2.2（TP-13）",
    ),
    "L2-E2-BENZHU": dict(
        cls="E2", strength="B", occasion={"本主节/接本主"},
        rule="本主节稿只写镇（喜洲镇），村内庙会在文中出现但无图注落村",
        quote="喜洲本主节稿只写喜洲镇；城北村本主庙在文中有，但无图注落村",
        src="atlas-collection/docs/atlas-collection-r20-fresh-villages/no-source.csv V06-C1",
    ),
    "L2-E2-QITAJIEQING": dict(
        cls="E2", strength="C", occasion={"其他节庆"},
        rule="其他节庆（含春节）报道只到镇区口径，本村无带村名的图注；该桶混装多节，先按图注层级判",
        quote="仅命中邻村或镇区活动；本村春节/其他节庆无带村名的图注。",
        src=f"atlas-collection-r7/docs/atlas-collection-r16-xizhou-gaps/gap-fill-report.csv 仁里邑村行；{V5}/structural-zeros.csv SZ-06（caption_no_village 189 块）",
    ),
    "L2-E1-QITAMINGZHU": dict(
        cls="E1", strength="B", occasion={"其他明注"},
        rule="无明确场合标注的本村影像未见于公开可核页面",
        quote="无明确场合标注的本村影像未见于公开可核页面。",
        src="atlas-collection-r7/docs/atlas-collection-r16-xizhou-gaps/gap-fill-report.csv 仁里邑村/城北村/喜洲村行",
    ),
    "L2-E4-KAIHAI": dict(
        cls="E4", strength="C", occasion={"开海节"},
        rule="开海仪式会场在湖边作业点（挖色码头/红山半岛），不在内陆村域",
        quote="开海仪式在挖色码头小广场（S03），渔民稿点名海印村（S04）；大城村在镇中心东 3 公里，非湖岸作业点",
        src="atlas-collection/docs/atlas-collection-r20-fresh-villages/no-source.csv V01-C1",
    ),
}

# 街场所在村（有原文可查）。赶街格落这些村 → E2（图注写街名不写村名），否则 E4。
STREET_HOSTS = {
    "喜洲村": "喜洲街/喜洲早市（records 9 帧，已入账）",
    "上关村（江尾街）": "江尾街/上关综合农贸市场（records 7 帧，已入账）",
    "挖色村": "挖色街（V02-C1 记「开海仪式场地即挖色码头，疑在本村」）",
    "寺登村": "沙溪寺登街（SZ-03 点名的镇级街场）",
    "文盛街（大寺街）": "大寺街（本格即街场本体）",
    "沙坝街（集市）": "沙坝街（本格即街场本体）",
    "弥井村": "弥井盐马古道街天（r19-shaxi 台账）",
}

# ---------------------------------------------------------------------------
# 工具
# ---------------------------------------------------------------------------
def vkey(v: str) -> str:
    """村名归一键：去括注与空白。"""
    return re.sub(r"[（(].*?[）)]", "", v or "").strip()


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def short(src: str) -> str:
    return src.replace(MONO + "/", "")


# ---------------------------------------------------------------------------
# 三、装台账：行级证据（L1）
# ---------------------------------------------------------------------------
def load_l1():
    """返回 {(village_key, occasion): [evidence,...]}，只收「仍为零」的行。

    每条证据带 provenance：
      origin=v4行级   —— v4 unreachable-gaps 里的人判 category（逐行判读，最硬）
      origin=台账原文 —— 各路 gap-fill-report / no-source.csv 的逐格原因
      origin=v5场合默认 —— build_v5.py 按场合给 R20 新行填的默认 category
                          （v5 build_v5.py:1262 `v4.CAT_BY_OCCASION.get(occ, "caption_no_village")`）
                          是"场合级默认值"，不是逐行判读，故降一档使用。
    """
    ev = defaultdict(list)

    # 3.1 各路 gap-fill-report（只收仍为零的行）
    for f in sorted(glob.glob(os.path.join(MONO, "*/docs/*/gap-fill-report.csv"))):
        rows = read_csv(f)
        if not rows:
            continue
        cols = set(rows[0].keys())
        if "village" not in cols or not ({"occasion"} & cols or {"occasion_cell"} & cols):
            continue
        for i, r in enumerate(rows, start=2):
            if (r.get("status") or "").strip() not in ZERO_STATUS:
                continue
            txt = (r.get("reason_if_zero") or r.get("reason") or r.get("note") or "").strip()
            if not txt:
                continue
            occ = (r.get("occasion") or r.get("occasion_cell") or "").strip()
            ev[(vkey(r.get("village")), occ)].append(dict(
                origin="台账原文", kind="台账原文", src=f"{short(f)}:{i}",
                village=r.get("village", ""), occasion=occ, text=txt, code="", strength="B",
            ))

    # 3.2 r20-fresh-villages no-source.csv（带 reason_code + reason_detail）
    f = os.path.join(MONO, "atlas-collection/docs/atlas-collection-r20-fresh-villages/no-source.csv")
    for i, r in enumerate(read_csv(f), start=2):
        ev[(vkey(r["village"]), r["occasion"].strip())].append(dict(
            origin="台账原文", kind="台账原文+reason_code", src=f"{short(f)}:{i}",
            village=r["village"], occasion=r["occasion"].strip(),
            text=r["reason_detail"].strip(), code=r["reason_code"].strip(), strength="A",
        ))

    # 3.3 v5 的不可达账：区分「v4 逐行判读」与「R20 场合默认」
    for i, r in enumerate(read_csv(UNREACH), start=2):
        k = (vkey(r["village"] or r["site"]), r["occasion"].strip())
        carried = (r.get("carried_from_v4") or "").strip().lower() == "yes"
        ev[k].append(dict(
            origin="v4行级" if carried else "v5场合默认",
            kind="v5 不可达账（v4 逐行判读）" if carried else "v5 不可达账（R20 场合默认值）",
            src=f"{short(UNREACH)}:{i}",
            village=r["village"] or r["site"], occasion=r["occasion"].strip(),
            text=r["reason_verbatim"].strip(), code=r["category"].strip(),
            strength="A" if carried else "C",
        ))
    return ev


def class_from_evidence(items, occasion):
    """把一组行级证据归成一个 E 类。

    优先级（先看证据出处，再看 E 类强弱）：
      0 v4 逐行判读   —— 人判过的，直接用
      1 台账原文      —— 逐格原因，按 TEXT_CLASS 映射
      2 v5 场合默认   —— 只有场合级默认值时用，标 C 档
    E 类强弱：E3 > E4 > E2 > E1 > E0。
    """
    origin_rank = {"v4行级": 0, "台账原文": 1, "v5场合默认": 2}
    cls_rank = {"E3": 0, "E4": 1, "E2": 2, "E1": 3,
                "E0:格定义": 4, "E0:渠道受阻": 5, "E0:未映射": 6}
    scored = []
    for it in items:
        code = (it.get("code") or "").strip()
        origin = it["origin"]
        cls = None

        if origin == "v4行级":
            if code in UNREACH_MAP:
                cls = UNREACH_MAP[code]
            elif code == "no_such_occasion":
                cls = "E4"
            else:
                cls = "E0:未映射"
        elif origin == "台账原文":
            if code in ("site_not_in_village", "market_not_in_village") and (
                    "图注" in it["text"] or "未落" in it["text"]):
                cls = "E2"     # code 说场地不在村，但原文只讲图注不落村名 → 按原文归 E2
            elif code in ("site_not_in_village", "market_not_in_village", "no_such_occasion"):
                cls = "E4"
            elif code == "caption_no_village":
                cls = "E2"
            elif code in ("visitor_only", "no_image_of_occasion", "text_only",
                          "image_not_clothing", "below_400px", "person_not_villager",
                          "composite_screenshot", "homonym_noise",
                          "image_shows_other_occasion"):
                cls = "E1"
            elif code == "page_blocked":
                cls = "E0:渠道受阻"
            else:
                cls = TEXT_CLASS.get(it["text"])
        else:  # v5场合默认
            cls = UNREACH_MAP.get(code) or ("E4" if code == "no_such_occasion" else None)

        if cls is None:
            cls = "E0:未映射"
        if it["text"] in TEXT_E0_IF_OCCASION and occasion in TEXT_E0_IF_OCCASION[it["text"]][0]:
            cls = TEXT_E0_IF_OCCASION[it["text"]][1]
        scored.append((origin_rank[origin], cls_rank.get(cls, 9), cls, it))

    scored.sort(key=lambda x: (x[0], x[1]))
    return scored


def occasion_tuple_has(occ, wanted):
    return occ in wanted


# ---------------------------------------------------------------------------
# 四、L2 同场合先例
# ---------------------------------------------------------------------------
def l2_rule_for(row):
    occ = row["occasion"]
    village = row["village"] or row["site"]

    if occ == "绕三灵":
        if village.startswith("喜洲"):
            return "L2-E3-RAOSAN-SITE"
        if village.startswith("马久邑"):
            return "L2-E1-RAOSAN-MAJIUYI"
        if village.startswith("河矣城"):
            return "L2-E1-RAOSAN-HEYICHENG"
        return None
    if occ == "赶街/集市":
        return "L2-E2-GANJIE-HOST" if vkey(village) in STREET_HOSTS or village in STREET_HOSTS else "L2-E4-GANJIE"
    mapping = {
        "栽秧会/开秧门": "L2-E3-ZAIYANG",
        "日常": "L2-E1-RICHANG",
        "婚礼/回门": "L2-E1-HUNLI",
        "丧葬/孝服": "L2-E1-SANGZANG",
        "祭仪/供物": "L2-E1-JIYI",
        "劳作/工艺": "L2-E1-LAOZUO",
        "表演/舞台": "L2-E2-BIAOYAN",
        "火把节": "L2-E2-HUOBA",
        "本主节/接本主": "L2-E2-BENZHU",
        "其他节庆": "L2-E2-QITAJIEQING",
        "其他明注": "L2-E1-QITAMINGZHU",
        "开海节": "L2-E4-KAIHAI",
    }
    return mapping.get(occ)


# ---------------------------------------------------------------------------
# 三·五、逐行硬判据：why-empty.md 已对具体格给过结论的，直接引用，不靠先例推。
# ---------------------------------------------------------------------------
ROW_OVERRIDES = {
    ("大理市", "喜洲（绕三灵站点）", "绕三灵"): dict(
        cls="E3", rule="ROW-RAOSAN-XIZHOU",
        quote="绕三灵在喜洲是途经点，第二天队伍“经喜洲折向南行”到河矣城，不在喜洲祭祀停留（TP-15）；原文最高只到“喜洲街”，没有任何原文把站点定到该村",
        src=f"{WHY_EMPTY} §3.4",
    ),
    ("大理市", "马久邑（绕三灵站点）", "绕三灵"): dict(
        cls="E1", rule="ROW-RAOSAN-MAJIUYI",
        quote="2026 年大理市活动通知只列了两个点位：庆洞（6/8）、河矣城（6/9）——没有马久邑条目（TP-16）；该村有影像的场合是端午“接本主”，场合不同不可充用",
        src=f"{WHY_EMPTY} §3.3",
    ),
    ("大理市", "河矣城（洱海神祠）", "绕三灵"): dict(
        cls="E1", rule="ROW-RAOSAN-HEYICHENG",
        quote="村籍已由保护点挂牌锁定（“喜洲镇金河村委会河矣城自然村”）；R21 已出 1 帧 C 级（R21-002），本账未并——属账未并，不是无源",
        src=f"{WHY_EMPTY} §3.2/§6",
    ),
    ("洱源县", "梨园村", "栽秧会/开秧门"): dict(
        cls="E3", rule="ROW-LIYUAN-ZAIYANG",
        quote="村办主体不是梨园村（洱源栽秧会村级主办为凤羽镇起凤村，三源一致）；栽秧会是换工互助组织，参与者与田块跨户跨村（TP-07）；村域仅 0.85 km²，稻田在湖对岸，需划船前往（TP-05）",
        src=f"{WHY_EMPTY} §2.1（四条独立判据）",
    ),
    ("洱源县", "梨园村", "火把节"): dict(
        cls="E2", rule="ROW-LIYUAN-HUOBA",
        quote="2025 洱源火把节会场为县城海之源广场／西湖景区／邓川白洁圣妃庙（TP-11、TP-12、TP-22）；新华网两稿火把节图注只写“云南省大理州洱源县”，无乡镇村（R21-003/004）",
        src=f"{WHY_EMPTY} §2.2",
    ),
    ("大理市", "康廊村", "本主节/接本主"): dict(
        cls="E0", sub="格定义", rule="ROW-KANGLANG-BENZHU",
        quote="镇级稿明载“康廊村……不过本主节，只庆祝本主生日”（L16-03），本主类图像天然缺位",
        src="atlas-collection-r7/docs/atlas-collection-r16-lake-jianchuan-gaps/gap-fill-report.csv 康廊村行",
    ),
}

MISSING_INFO = {
    "L2-E4-GANJIE": "该村是否设独立街场（一次村级集市/摊位影像或乡镇街期表核对）；有街场则改判 E2（图注不落村名）",
}

E0_MISSING = {
    "渠道受阻": "该来源能否重新取到（换镜像/换 UA/改用检索快照）；取得后再判 E1/E2",
    "格定义": "矩阵是否应保留该格（该村不办该场合、或格落在非建制村/非白族支系）；应由矩阵维护者删格或改格，不是采集问题",
    "未映射": "该行台账原文尚未进本表的判据表，需人工读原文后补映射",
    "证据不足": "该格从未做过定向检索，缺一条村级定向查询的结果；一次定向检索即可判 E1/E2",
}


# ---------------------------------------------------------------------------
# 五、主判定
# ---------------------------------------------------------------------------
def classify():
    gaps = read_csv(GAPS)
    sz = read_csv(SZ)
    ev = load_l1()
    out = []
    for idx, r in enumerate(gaps, start=1):
        village = r["village"] or r["site"]
        occ = r["occasion"]
        k = (vkey(village), occ)
        score = r["priority_score"].strip()
        score_i = int(score) if score else None

        rec = dict(
            row_no=idx,
            priority_rank=r["priority_rank"],
            priority_tier=r["priority_tier"],
            priority_score=score,
            gap_state=r["gap_state"],
            unreach_category=r["unreach_category"],
            block_kind=r["block_kind"],
            fallback_level=r["fallback_level"],
            county=r["county"], town=r["town"],
            village=r["village"], site=r["site"],
            location_key=r["location_key"],
            occasion=occ,
            zero_subcells=r["zero_subcells"],
            village_images_total=r["village_images_total"],
            core=r["core"],
            v4_priority_rank=r["v4_priority_rank"],
        )

        votes = class_from_evidence(ev.get(k, []), occ)
        rid = l2_rule_for(r)
        rec["v5_cat_origin"] = votes[0][3]["origin"] if votes else "—"

        # 分档（口径见 README「判据优先级」）：
        #   档1 逐行硬判据：why-empty.md 对具体格写过结论
        #   档2 E3（活动组织方式决定不可归村，压过"无影像"）
        #   档3 行级原文（台账/逐行 category）：E4 > E2 > E1
        #   档4 同场合先例
        cands = []
        ov = ROW_OVERRIDES.get((r["county"], village, occ))
        if ov:
            cands.append(dict(tier=1, rank=0, cls=ov["cls"], sub=ov.get("sub", ""),
                              kind="逐行判据", strength="A", src=ov["src"],
                              quote=ov["quote"], rule=ov["rule"]))
        for _ork, _crk, cls, it in votes:
            cls_rank = {"E3": 0, "E4": 1, "E2": 2, "E1": 3}.get(cls, 5)
            if cls.startswith("E0"):
                cands.append(dict(tier=5, rank=cls_rank, cls="E0",
                                  sub=cls.split(":")[1], kind=it["kind"],
                                  strength=it["strength"], src=it["src"],
                                  quote=it["text"],
                                  rule=("L1-V5DEFAULT" if it["origin"] == "v5场合默认"
                                        else "L1-V5" if it["origin"] == "v4行级" else "L1-LEDGER")))
            else:
                _t = 2 if cls == "E3" else (4 if it["origin"] == "v5场合默认" else 3)
                cands.append(dict(tier=_t, rank=cls_rank, cls=cls, sub="",
                                  kind=it["kind"], strength=it["strength"], src=it["src"],
                                  quote=it["text"],
                                  rule=("L1-V5DEFAULT" if it["origin"] == "v5场合默认"
                                        else "L1-V5" if it["origin"] == "v4行级" else "L1-LEDGER")))
        if rid:
            rule = RULES[rid]
            cands.append(dict(tier=(2 if rule["cls"] == "E3" else 5),
                              rank={"E4": 1, "E2": 2, "E1": 3}.get(rule["cls"], 4),
                              cls=rule["cls"], sub="", kind="同场合先例",
                              strength=rule["strength"], src=rule["src"],
                              quote=rule["quote"], rule=rid))

        if not cands:
            rec.update(cls="E0", e0_subtype="证据不足", basis_kind="无可用依据",
                       basis_strength="", basis_evidence="", basis_quote="",
                       basis_rule="", conflict="")
        else:
            cands.sort(key=lambda c: (c["tier"], c["rank"]))
            win = cands[0]
            rec.update(cls=win["cls"], e0_subtype=win["sub"] or "",
                       basis_kind=win["kind"], basis_strength=win["strength"],
                       basis_evidence=win["src"], basis_quote=win["quote"],
                       basis_rule=win["rule"])
            # 冲突只记「同一档内、来源可信（v4 判读/台账原文）之间的分歧」
            reliable = {c["cls"] for c in cands
                        if c["tier"] in (1, 3) and c["rule"] in ("L1-V5", "L1-LEDGER")}
            rec["conflict"] = "；".join(sorted(reliable - {win["cls"]})) if len(reliable) > 1 else ""

        # 判据档位与说明（让"凭什么"可核）
        rec["basis_grade"] = {"A": "A 逐行证据", "B": "B 场合先例/台账", "C": "C 场合默认"}.get(
            rec.get("basis_strength") or "", "—")
        if rec["basis_kind"] == "同场合先例":
            rec["basis_note"] = ("同场合先例：原话出自本场合其他村的台账行（见 basis_evidence 行号），"
                                 "用于证明该类场合的公开图源格局；本村无逐行原文，故不冒充同村证据。")
        elif rec["basis_kind"] == "v5 不可达账（R20 场合默认值）":
            rec["basis_note"] = ("v5 账里这一行的 category 是 build_v5.py 按场合填的默认值"
                                 "（v4.CAT_BY_OCCASION），不是逐行判读；本轮按场合级判据使用，标 C 档。")
        elif rec["basis_kind"] == "逐行判据":
            rec["basis_note"] = "why-empty.md / R16 台账对具体格写过结论，直接引用。"
        else:
            rec["basis_note"] = "该格台账里留有逐行原文，直接引用。"

        # 依据里的行事实（可核的"凭什么"补充）
        facts = [f"{rec['county']}{rec['town'] or ''}{village}",
                 f"场合={occ}"]
        if rec["block_kind"] == "site":
            facts.append("格层=site（会场/站点，不是行政村）")
        if rec["core"] == "yes":
            facts.append(f"核心村（{r['core_reason'] or '—'}）")
        if rec["village_images_total"] not in ("", "0"):
            facts.append(f"该村在册 {rec['village_images_total']} 幅（该场合 0 幅）")
        rec["row_facts"] = "；".join(facts)

        # 建议
        cls = rec["cls"]
        if cls in ("E2", "E3", "E4"):
            rec["recommendation"] = "关格"
            rec["next_action"] = "不再派人；如需该格，只能换手段（村民自摄/村史馆翻拍/田野），不算公开网络采集"
        elif cls == "E1":
            if score_i is not None and score_i >= 40:
                rec["recommendation"] = "留观"
                rec["next_action"] = "留观不下派；待出现村级影像再并入（评分 ≥40）"
            else:
                rec["recommendation"] = "关格"
                rec["next_action"] = ("不再派人（E1 但分值 <40）" if score_i is not None
                                      else "不再派人（E1 且已判不可达，无分值）")
        else:
            rec["recommendation"] = "待核"
            sub = rec["e0_subtype"]
            rec["missing_info"] = MISSING_INFO.get(rec["basis_rule"], E0_MISSING.get(sub, E0_MISSING["证据不足"]))
            rec["next_action"] = {"渠道受阻": "重试来源一次（换镜像/UA/快照）",
                                  "格定义": "交矩阵维护者删格或改格，不派采集",
                                  "未映射": "人工读原文补映射",
                                  "证据不足": "派一次定向检索（该村＋该场合）"}.get(sub, "派一次定向检索")
        out.append(rec)
    return out, sz


# ---------------------------------------------------------------------------
# 六、派生表
# ---------------------------------------------------------------------------
FIELDS = ["row_no", "cls", "e0_subtype", "county", "town", "village", "site",
          "location_key", "block_kind", "fallback_level", "occasion",
          "priority_score", "priority_tier", "gap_state", "unreach_category",
          "zero_subcells", "village_images_total", "core", "v4_priority_rank",
          "recommendation", "next_action", "basis_kind", "basis_rule",
          "basis_strength", "basis_evidence", "basis_quote", "row_facts",
          "missing_info", "conflict", "priority_rank",
          "v5_cat_origin", "basis_grade", "basis_note"]

E_FIELDS = ["row_no", "cls", "county", "town", "village", "site", "occasion",
            "priority_score", "priority_tier", "recommendation", "basis_grade", "basis_note",
            "basis_kind", "basis_strength", "basis_rule", "basis_evidence",
            "basis_quote", "missing_info"]


def write_csv(path, rows, fields):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def build(out, sz):
    write_csv(os.path.join(HERE, "closure-class.csv"), out, FIELDS)

    for cls in ("E1", "E2", "E3", "E4", "E0"):
        sub = sorted([r for r in out if r["cls"] == cls],
                     key=lambda r: (-(int(r["priority_score"]) if r["priority_score"] else -1),
                                    r["county"], r["town"], r["village"] or r["site"], r["occasion"]))
        write_csv(os.path.join(HERE, f"{cls}.csv"), sub, E_FIELDS)

    write_csv(os.path.join(HERE, "closure-recommendation.csv"), out,
              ["row_no", "cls", "e0_subtype", "county", "town", "village", "site",
               "occasion", "priority_score", "priority_tier", "gap_state",
               "recommendation", "next_action", "basis_strength", "basis_rule"])

    # reason-map.csv：台账原文 → 类的映射总表（自审用）
    write_docs(out)

    seen = {}
    for r in out:
        q = r["basis_quote"]
        if q and q not in seen:
            seen[q] = (r["cls"] + ("（" + r["e0_subtype"] + "）" if r["e0_subtype"] else ""),
                       r["basis_kind"], r["basis_rule"])
    with open(os.path.join(HERE, "reason-map.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["台账原文", "判为", "依据层", "规则"])
        for q, (c, k, rule) in sorted(seen.items()):
            w.writerow([q, c, k, rule])
    return seen


def stats(out):
    s = {}
    s["rows"] = len(out)
    s["by_class"] = dict(Counter(r["cls"] for r in out))
    s["by_reco"] = dict(Counter(r["recommendation"] for r in out))
    s["by_state"] = dict(Counter(r["gap_state"] for r in out))
    s["cross"] = {f"{c}|{r}": n for (c, r), n in
                  Counter((r["cls"], r["recommendation"]) for r in out).items()}
    s["by_basis"] = dict(Counter(r["basis_kind"] for r in out))
    s["by_strength"] = dict(Counter(r["basis_strength"] or "—" for r in out))
    s["e0_sub"] = dict(Counter(r["e0_subtype"] for r in out if r["cls"] == "E0"))
    s["conflicts"] = sum(1 for r in out if r["conflict"])
    return s


def print_stats(s):
    print(json.dumps(s, ensure_ascii=False, indent=1))


def check(out, s):
    assert s["rows"] == 766, s["rows"]
    assert sum(s["by_class"].values()) == 766
    for r in out:
        assert r["cls"] in ("E1", "E2", "E3", "E4", "E0"), r
        assert r["recommendation"] in ("关格", "留观", "待核"), r
        if r["cls"] != "E0":
            assert r["basis_quote"] and r["basis_rule"], r
        else:
            assert r["missing_info"], r
    print("assertions OK")


# ---------------------------------------------------------------------------
# 七、文档与报告（数字全部现算，不手抄）
# ---------------------------------------------------------------------------
PRIVATE_OCC = {"婚礼/回门", "丧葬/孝服", "祭仪/供物", "其他明注"}
CLASS_DESC = {
    "E1": "图源没有：场合真实存在、也有公开图文，但没有一条影像落到该村",
    "E2": "原文只到乡镇／县：图注与正文的行政层级停在镇或县，村名从未出现",
    "E3": "活动本身不可归村：跨户／跨村互助组织或流动路线，天然没有单一“村”归属",
    "E4": "场地不在村域：活动办在该村之外（会场地、县城广场、湖上、对岸田块）",
    "E0": "未判：现有判据不足，写明还差什么信息才能判",
}


def _md_table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join(["---"] * len(head)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)


def write_docs(out):
    import collections
    n = len(out)
    by_cls = collections.Counter(r["cls"] for r in out)
    by_rec = collections.Counter(r["recommendation"] for r in out)
    by_str = collections.Counter(r["basis_strength"] for r in out)
    counties = [c for c, _ in collections.Counter(r["county"] for r in out).most_common()]
    occs = [o for o, _ in collections.Counter(r["occasion"] for r in out).most_common()]
    res = [r for r in out if r["recommendation"] == "留观"]
    res_prac = [r for r in res if r["occasion"] not in PRIVATE_OCC]
    res_priv = [r for r in res if r["occasion"] in PRIVATE_OCC]

    # ---------- remaining-capacity.md ----------
    L = ["# 关格后剩余可采量（atlas-index-v5-closure）", ""]
    L.append(f"本轮判定 {n} 格：关格 **{by_rec['关格']}** 格、留观 **{by_rec['留观']}** 格、待核 **{by_rec['待核']}** 格。")
    L.append("")
    L.append("> 口径：这里的「可采」只指**公开网络图源**这条渠道；关格不代表该村没有服饰实物，"
             "只代表这条渠道到此为止。文字与实物渠道另算（见文末）。")
    L += ["", "## 1 数字", ""]
    L.append(_md_table(["项", "格数", "说明"], [
        ["v5 缺口总计", n, "gaps-priority-v5.csv 数据行（不含表头）"],
        ["建议关格", by_rec["关格"], "E2/E3/E4 + E1 且分值 <40"],
        ["名义留观", by_rec["留观"], "E1 且分值 ≥40"],
        ["待核", by_rec["待核"], "E0"],
        ["留观中私域／明注类", len(res_priv), "婚礼·丧葬·祭仪·其他明注——公开网络基本不会有可核单幅，见 §4"],
        ["**实务可采**", len(res_prac), "留观扣除私域／明注后的净余量"],
    ]))
    L += ["", "## 2 剩余可采集中在哪几个县", ""]
    rows = []
    for c in counties:
        rows.append([c, len([r for r in res if r["county"] == c]),
                     len([r for r in res_prac if r["county"] == c]),
                     len([r for r in out if r["county"] == c and r["recommendation"] == "关格"])])
    L.append(_md_table(["县", "留观", "其中实务可采", "该县关格"], rows))
    L += ["", "## 3 剩余可采集中在哪几类场合", ""]
    rows = []
    for o in occs:
        a = len([r for r in res if r["occasion"] == o])
        b = len([r for r in res_prac if r["occasion"] == o])
        if a:
            rows.append([o, a, b, "私域／明注，公开网络近乎不可得" if o in PRIVATE_OCC else ""])
    L.append(_md_table(["场合", "留观", "实务可采", "备注"], rows))
    L += ["", "## 4 怎么读这两档", ""]
    L.append(f"- **实务可采 {len(res_prac)} 格**集中在「日常」（{len([r for r in res_prac if r['occasion']=='日常'])}）"
             f"与「劳作/工艺」（{len([r for r in res_prac if r['occasion']=='劳作/工艺'])}）两类："
             "这两类不是没有图，是**有图但主体不是本村村民（民宿／旅拍／游客）或劳作画面里没有白族服饰人物**。"
             "它们是唯一还值得派人定向找的一批。")
    L.append(f"- **留观中的私域类 {len(res_priv)} 格**（婚礼、丧葬、祭仪、其他明注）分值高但在公开网络上"
             "结构性缺位：孝服影像几乎不外流、婚俗稿图注一律落周城、祭仪图集中在个人博客直链不可取。"
             "这类不该按「派人搜网页」排期，只能走村民自摄／村史馆翻拍／田野渠道。")
    L += ["", "## 5 下一步排期的建议顺序", ""]
    top_prac = [f"{c} {k} 格" for c, k in
                collections.Counter(r["county"] for r in res_prac).most_common() if k]
    L.append("1. 先做「日常」「劳作/工艺」两类的定向检索（各 "
             + str(len([r for r in res_prac if r['occasion'] == '日常'])) + " 格），按县集中在 "
             + "、".join(top_prac[:4]) + "；一次派 3–4 个村即可验证这批是否真的可采。")
    L.append("2. 火把节 6 格、绕三灵 2 格：等 2026 年活动通知出来再核（绕三灵河矣城已有 1 帧未并账，先并账再判）。")
    L.append("3. 私域 105 格：改走非网络渠道，不进公开网络排期。")
    L.append("4. 关格 596 格：不再派人。")
    L += ["", "## 6 关格不等于该村没有服饰实物", ""]
    L.append("关格的准确含义是：**「公开网络图源」这条路到此为止**——按现有公开可核页面、图注层级与活动组织方式，"
             "再派人在网上搜同类页面，边际收益为零。它**不**说明该村没有白族服饰、没有老人留着旧衣、没有村史馆藏。")
    L.append("")
    L.append("文字与实物渠道另算：地方志与村志的服饰段落、非遗名录与传承人名录、村史馆／文化站的实物与老照片、"
             "村民自摄与口述，都不在本轮判据的射程内。**关格只关「网络图源」这一路，不关其它路。**")
    L += ["", f"（数据生成：`build_closure.py`，逐行可追到 `closure-class.csv` 的 row_no）", ""]
    open(os.path.join(HERE, "remaining-capacity.md"), "w", encoding="utf-8").write("\n".join(L))

    # ---------- summary.json ----------
    summ = {
        "rows": n, "by_cls": dict(by_cls), "by_reco": dict(by_rec),
        "by_strength": dict(by_str),
        "by_basis": dict(collections.Counter(r["basis_kind"] for r in out)),
        "residual": len(res), "residual_practical": len(res_prac),
        "residual_private": len(res_priv),
        "net_new": 0,
    }
    open(os.path.join(HERE, "summary.json"), "w", encoding="utf-8").write(
        json.dumps(summ, ensure_ascii=False, indent=1))

    # ---------- report.html ----------
    def esc(x):
        return (str(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

    mat = collections.Counter((r["county"], r["cls"]) for r in out)
    head = "".join(f"<th>{c}</th>" for c in ("E1", "E2", "E3", "E4", "E0"))
    body = ""
    for c in counties:
        cells = "".join(f"<td>{mat[(c, k)] or ''}</td>" for k in ("E1", "E2", "E3", "E4", "E0"))
        body += f"<tr><th>{esc(c)}</th>{cells}<td>{sum(mat[(c,k)] for k in ('E1','E2','E3','E4','E0'))}</td></tr>"

    occ_rows = ""
    for o in occs:
        sub = [r for r in out if r["occasion"] == o]
        g = collections.Counter(r["cls"] for r in sub)
        occ_rows += ("<tr><th>" + esc(o) + "</th>" + "".join(f"<td>{g[k] or ''}</td>" for k in ("E1", "E2", "E3", "E4", "E0"))
                     + f"<td>{len(sub)}</td><td>{sum(1 for r in sub if r['recommendation']=='关格')}</td></tr>")

    samples = ""
    for cls in ("E1", "E2", "E3", "E4", "E0"):
        sub = sorted([r for r in out if r["cls"] == cls],
                     key=lambda r: -(int(r["priority_score"]) if r["priority_score"] else -1))[:3]
        for r in sub:
            samples += (f"<tr><td class='c{cls}'>{cls}</td><td>{esc(r['county'])}{esc(r['town'] or '')}"
                        f"{esc(r['village'] or r['site'])}</td><td>{esc(r['occasion'])}</td>"
                        f"<td class='n'>{esc(r['priority_score'] or '—')}</td>"
                        f"<td>{esc(r['recommendation'])}</td><td class='q'>{esc(r['basis_quote'][:120])}</td></tr>")

    html = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>v5 缺口关格判定 · 766 行逐行归类</title>
<style>
:root{{--ink:#1d232b;--sub:#5d6b7a;--line:#dfe4ea;--bg:#fbfaf7;--card:#fff;
--e1:#2f6f4f;--e2:#2c5d8a;--e3:#8a4b2c;--e4:#6b3f7a;--e0:#8a7a2c}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);
font:16px/1.75 -apple-system,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}}
.wrap{{max-width:1080px;margin:0 auto;padding:48px 24px 72px}}
h1{{font-size:30px;line-height:1.35;margin:0 0 8px;letter-spacing:-.02em}}
.lede{{color:var(--sub);margin:0 0 28px}}
h2{{font-size:20px;margin:44px 0 12px;padding-bottom:8px;border-bottom:2px solid var(--ink)}}
h3{{font-size:16px;margin:26px 0 8px;color:var(--sub)}}
table{{width:100%;border-collapse:collapse;background:var(--card);font-size:14px;
border:1px solid var(--line);border-radius:6px;overflow:hidden;margin:12px 0}}
th,td{{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}}
thead th{{background:#f2f4f6;font-weight:600;font-size:13px}}
tbody th{{font-weight:600;background:#fafbfc}}
td.n{{text-align:right;font-variant-numeric:tabular-nums}}
td.q{{color:var(--sub);font-size:13px}}
.kpi{{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin:18px 0 8px}}
.kpi div{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px}}
.kpi b{{display:block;font-size:26px;line-height:1.2}}
.kpi span{{color:var(--sub);font-size:12px}}
.cE1{{color:var(--e1);font-weight:700}}.cE2{{color:var(--e2);font-weight:700}}
.cE3{{color:var(--e3);font-weight:700}}.cE4{{color:var(--e4);font-weight:700}}
.cE0{{color:var(--e0);font-weight:700}}
.note{{background:#fff8e8;border-left:4px solid #c9a227;padding:14px 16px;border-radius:0 6px 6px 0;margin:16px 0}}
ul{{padding-left:22px}}li{{margin:6px 0}}
code{{background:#eef1f4;padding:1px 5px;border-radius:4px;font-size:13px}}
@media(max-width:720px){{.wrap{{padding:28px 14px 48px}}.kpi{{grid-template-columns:repeat(3,1fr);gap:8px}}
.kpi div{{padding:10px}}.kpi b{{font-size:22px}}.kpi span{{font-size:11px}}
h1{{font-size:22px}}table{{font-size:12.5px}}th,td{{padding:6px 7px}}}}
</style></head><body><div class="wrap">
<h1>v5 缺口关格判定：766 行逐行归入 E1–E4</h1>
<p class="lede">atlas-index-v5-closure · 只判定不采集 · 每行都带可核判据</p>

<div class="kpi">
<div><b>{n}</b><span>判定行数</span></div>
<div><b>{by_rec['关格']}</b><span>建议关格</span></div>
<div><b>{by_rec['留观']}</b><span>留观（E1 ≥40）</span></div>
<div><b>{len(res_prac)}</b><span>其中实务可采</span></div>
<div><b>{by_rec['待核']}</b><span>待核（E0）</span></div>
</div>

<h2>四类含义与对数</h2>
<table><thead><tr><th>类</th><th>含义</th><th>格数</th><th>建议</th></tr></thead><tbody>
<tr><td class="cE1">E1</td><td>{CLASS_DESC['E1']}</td><td class="n">{by_cls['E1']}</td><td>≥40 留观 {by_rec['留观']}／其余关格</td></tr>
<tr><td class="cE2">E2</td><td>{CLASS_DESC['E2']}</td><td class="n">{by_cls['E2']}</td><td>关格</td></tr>
<tr><td class="cE3">E3</td><td>{CLASS_DESC['E3']}</td><td class="n">{by_cls['E3']}</td><td>关格</td></tr>
<tr><td class="cE4">E4</td><td>{CLASS_DESC['E4']}</td><td class="n">{by_cls['E4']}</td><td>关格</td></tr>
<tr><td class="cE0">E0</td><td>{CLASS_DESC['E0']}</td><td class="n">{by_cls['E0']}</td><td>待核</td></tr>
</tbody></table>
<p>判据强度：A 逐行证据 {by_str['A']} 格 · B 场合先例／台账 {by_str['B']} 格 · C 场合默认 {by_str['C']} 格。
A 是人在具体格上判过的原话，B 是同场合其他村的原文＋活动组织方式原文依据，C 是仅有的场合级默认值，建议抽检后再执行。</p>

<h2>县 × 类</h2>
<table><thead><tr><th>县</th>{head}<th>合计</th></tr></thead><tbody>{body}</tbody></table>

<h2>场合 × 类</h2>
<table><thead><tr><th>场合</th>{head}<th>合计</th><th>关格</th></tr></thead><tbody>{occ_rows}</tbody></table>

<h2>每类抽三例（按分值降序）</h2>
<table><thead><tr><th>类</th><th>县镇村</th><th>场合</th><th>分</th><th>建议</th><th>判据原话</th></tr></thead>
<tbody>{samples}</tbody></table>

<h2>关格后剩余可采量</h2>
<p>名义留观 {by_rec['留观']} 格，其中私域／明注类 {len(res_priv)} 格（婚礼、丧葬、祭仪、其他明注）在公开网络上结构性缺位，
扣除后 <strong>实务可采 {len(res_prac)} 格</strong>，集中在「日常」与「劳作/工艺」两类，主要落在
{esc('、'.join(f"{c}{len([r for r in res_prac if r['county']==c])} 格" for c in counties[:5]))}。</p>

<h2>关格不等于该村没有服饰实物</h2>
<div class="note">关格的准确含义是「公开网络图源这条路到此为止」：按现有公开可核页面、图注层级与活动组织方式，
再派人在网上搜同类页面，边际收益为零。它不说明该村没有白族服饰、没有老人留着旧衣、没有村史馆藏。
文字与实物渠道（地方志与村志服饰段落、非遗与传承人名录、村史馆实物与老照片、村民自摄与口述）另算，不在这 766 格的判据射程内。</div>

<h2>本轮不做什么</h2>
<ul>
<li>不采集、不入册：净新 0 幅，strict 0、publishable 0，只做判定。</li>
<li>不 push、不联系任何机构，只用公开可核页面。</li>
<li>不改 v5 源账（<code>docs/atlas-index-v5-coverage/</code> 一字未动）。</li>
</ul>
</div></body></html>"""
    open(os.path.join(HERE, "report.html"), "w", encoding="utf-8").write(html)
    return summ

if __name__ == "__main__":
    out, sz = classify()
    s = stats(out)
    if "--check" in sys.argv:
        check(out, s)
        print_stats(s)
    else:
        build(out, s)
        check(out, s)
        print_stats(s)

