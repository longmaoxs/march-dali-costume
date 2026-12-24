#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""atlas-collection-r13-festival-craft 构建脚本。

用法（仓库根目录下）：
    /usr/bin/python3 docs/atlas-collection-r13-festival-craft/build_report.py

输入：build/atlas-collection-r13-festival-craft/cache/ 下的 candidates/*/meta.json
      与 dedup_raw.json（采集阶段产物，均在 git 忽略目录内）。
输出：同目录 7 个 CSV + material-evidence.csv；build/.../originals 选图副本；
      build/.../report/atlas-r13-festival-craft.html（单文件离线报告，图片 base64 内嵌）。
"""
import csv, json, os, shutil, base64, io, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
PKG = Path(__file__).resolve().parent
CACHE = ROOT / 'build' / 'atlas-collection-r13-festival-craft' / 'cache'
BUILD = CACHE.parent
ORIG = BUILD / 'originals'
DISP = BUILD / 'display'
REPORT = BUILD / 'report'
ACCESS_DATE = '2026-12-24'

# ---------------------------------------------------------------- 选图表
# (fam, idx, 场合, 地点村籍原文, 视角, 部件可见, 年龄段(目视，非定名), 类别, 时代, 备注)
ROWS = [
    # A 路线：节庆场合（白族）
    ('A01-sanyuejie-yunnan', 3, '三月街民族节·民族服饰展演', '图注仅“活动现场”；正文称“大理州各县市民族服饰轮番登场”',
     '正面·四人并排', '头帕/上衣/围腰/飘带/腰饰', '青壮（目视，不作定名）', '服饰整套', '当代',
     '男装长衫与女装同框；原文并列提及剑川兔子帽、云龙大块刺绣、鹤庆火草布衣、永平傈僳族盛装，但未逐图标县'),
    ('A01-sanyuejie-yunnan', 5, '三月街民族节·民族服饰展演', '同上（大理市三月街街场）',
     '正面·双人全身', '头帕/上衣/围腰/飘带', '青壮（目视）', '服饰整套', '当代',
     '男蓝马褂白衫与女白族盛装并行；日光下正面色准'),
    ('A01-sanyuejie-yunnan', 6, '三月街民族节·民族服饰展演', '同上',
     '正面·群像中近景', '头饰/礼服/披带', '青壮（目视）', '服饰整套', '当代',
     '行进中的近景群像，可辨头饰层次与披带'),
    ('A01-sanyuejie-yunnan', 8, '三月街民族节·民族服饰展演', '同上',
     '背面＋侧·队列', '头帕/上衣/百褶裙/飘带', '青壮（目视）', '服饰整套', '当代',
     '★背面视角：一排队列的背身，可读后片与腰带系法'),
    ('A02-sanyuejie-xinhua', 2, '三月街民族节·民族服饰展演', '图注“三月街民族服饰展演”；大理市',
     '正面·双人全身', '头帕/上衣/围腰/披带/鞋', '青壮（目视）', '服饰整套', '当代',
     '本批最高清整套正面像（1020×680）；新华社发'),
    ('A06-raosanling-163', 2, '绕三灵', '正文“白族绕三灵”；喜洲一带（来源“古韵喜洲”）',
     '正面·双人对舞', '头饰（太阳花）/上衣/围腰/彩带/霸王鞭', '青壮（目视）', '服饰整套', '当代',
     '花柳树老人与女舞者同框；图为来源公号原图，拍摄日未注'),
    ('A06-raosanling-163', 3, '绕三灵', '同上',
     '侧·单人全身舞姿', '头饰/上衣/长裙/围腰/鞋', '青壮（目视）', '服饰整套', '当代',
     '单人行进舞姿，可见侧身轮廓与裙摆层次'),
    ('A06-raosanling-163', 4, '绕三灵', '同上',
     '侧背·三人近景', '头帕/上衣/围裙（黑地彩绣）/腰带', '老年（目视）', '服饰整套', '当代',
     '★侧背角度补白：三位老年妇女背身近景，围裙背片与腰带可读'),
    ('A06-raosanling-163', 5, '绕三灵', '同上',
     '正面·半身', '头巾/坎肩/长衫/花束', '老年（目视）', '服饰整套', '当代',
     '男性长者正面半身，头部与肩部形制清楚'),
    ('A06-raosanling-163', 6, '绕三灵', '同上',
     '侧·双人对舞近景', '头饰/上衣/围腰/飘带', '青壮（目视）', '服饰整套', '当代',
     '双人对舞近景，动态下的层次关系'),
    ('A06-raosanling-163', 7, '绕三灵', '同上',
     '正面·队列群像', '头帕/上衣/围腰/挎包', '青壮＋老年（目视）', '服饰整套', '当代',
     '村道行进队列，可作群像穿戴参照'),
    ('A06-raosanling-163', 9, '绕三灵', '同上',
     '正面·坐姿群像', '头帕/上衣/围腰/乐器', '老年（目视）', '服饰整套', '当代',
     '坐姿演奏群像，正面齐整，便于读头帕与围腰成套关系'),
    ('A06-raosanling-163', 10, '绕三灵', '同上',
     '正面·坐姿全身', '草帽/披肩/上衣/围腰', '老年（目视）', '服饰整套', '当代',
     '单人坐姿全身，外套与围腰叠穿关系清楚'),
    ('A06-raosanling-163', 11, '绕三灵', '同上',
     '正面·坐姿群像', '头帕/上衣/围腰/披肩', '老年＋中青年（目视）', '服饰整套', '当代',
     '多年龄并置：前排老年、后排中青年，可比较同龄层差异'),
    ('A06-raosanling-163', 12, '绕三灵', '同上',
     '背面＋侧·围圈群舞', '头帕/上衣/围腰/飘带', '青壮（目视）', '服饰整套', '当代',
     '★围圈舞背影群像，背面信息密度高'),
    ('A07-huobajie-sohu', 9, '火把节', '正文“周城村”；大理市喜洲镇周城村',
     '正面·坐姿全身', '头帕/上衣/围裙/绑腿', '老年（目视）', '服饰整套', '当代',
     '竖火把旁的老年妇女正面全身，为火把节场次中少见的整套穿戴'),
    ('A07-huobajie-sohu', 19, '火把节', '正文“大理市”；具体村未注',
     '正面·队列群像', '头帕/上衣/围腰/飘带', '青壮（目视）', '服饰整套', '当代',
     '竖火把前妇女队列，正面群像'),
    ('A07-huobajie-sohu', 23, '火把节', '正文“大理市”；具体村未注',
     '正面·中景四人', '头帕/上衣/围腰/挎包', '青壮（目视）', '服饰整套', '当代',
     '四人并立正面中景，可读围腰与挎包搭配'),
    ('A10-sanyuejie-dlzrm', 11, '三月街（1982年历史影像）', '图注“1982年，大理三月街现场。（李志华 摄）”',
     '正面·双人骑马全身', '头帕/上衣/围腰/长裙/鞋', '青壮（目视）', '服饰整套', '历史（1982）',
     '★历史对照：两位女性着白族盛装骑马，正面全身；黑白，色彩不可用'),
    ('A10-sanyuejie-dlzrm', 12, '三月街民族节开幕式（2001年历史影像）', '图注“2001年，三月街民族节开幕式文艺表演。（熊树藩摄）”',
     '俯视·群像', '头饰/上衣/裙/飘带', '青壮（目视）', '服饰整套', '历史（2001）',
     '队列群像，可看方阵成套配色；分辨率有限'),
    ('A10-sanyuejie-dlzrm', 8, '三月街（2025年）·扎染摊位', '图注“2025年4月，三月街的扎染制品摊位。（图源：大理融媒）”',
     '正面·坐姿摊主＋布料背景', '头帕/上衣/围裙；蓝白扎染布', '老年（目视）', '服饰整套＋材料', '当代',
     '双用途：摊主穿戴＋整幅蓝白扎染布纹（材料证据另见 material-evidence）'),
    ('A11-benzhu-yunnan', 1, '本主会（接本主）', '正文“大理市双廊镇大建旁村”',
     '正面·队伍前列', '白坎肩/马褂/头帕/围腰', '老年＋青壮（目视）', '服饰整套', '当代',
     '队伍前列正面；男性白坎肩与女性红马甲并置'),
    ('A11-benzhu-yunnan', 2, '本主会（接本主）', '同上',
     '半身·舞龙者', '头帕/上衣/坎肩', '青壮（目视）', '服饰整套', '当代',
     '舞龙者半身，头帕缠法与上衣层次可读'),
    ('A11-benzhu-yunnan', 3, '本主会（接本主）', '同上',
     '背面＋侧·行进队列', '头帕/上衣/围腰/长裤', '青壮（目视）', '服饰整套', '当代',
     '★行进队列背身，补背面视角'),
    ('A11-benzhu-yunnan', 4, '本主会（接本主）', '同上',
     '正面·队伍群像', '头帕/红马甲/白上衣/围腰', '青壮（目视）', '服饰整套', '当代',
     '女性队列正面群像，红白配色成套'),
    ('A11-benzhu-yunnan', 5, '本主会（接本主）', '同上',
     '正面·迎面群像近景', '头帕/上衣/围腰/飘带', '青壮（目视）', '服饰整套', '当代',
     '迎面近景，面部与头饰细节清楚'),
    # B 路线：工艺与材料（白族）
    ('B01-zharan-people', 2, '白族扎染·作坊环境', '图注“大理市喜洲镇周城村‘璞真染坊’”',
     '俯·无人机全景', '—（作坊与晾架环境）', '—', '材料工艺', '当代',
     '作坊与晾晒架整体关系；不含人物穿戴'),
    ('B01-zharan-people', 3, '白族扎染·晾晒', '同上',
     '侧·双人操作', '蓝白扎染成品布（成幅）', '中老年（目视）', '材料工艺', '当代',
     '晾晒工序；可读成幅布面图案分布与色阶（蓝底白花）'),
    ('B01-zharan-people', 4, '白族扎染·扎花', '同上',
     '俯·手部特写', '未染白坯布/缝扎线迹', '中老年（目视）', '材料工艺', '当代',
     '★扎花（核心工序）手部特写：针法与布面褶皱可读'),
    ('B01-zharan-people', 5, '白族扎染·浸染', '同上',
     '侧·染缸操作', '浸染中的布/染缸', '中年（目视）', '材料工艺', '当代',
     '浸染（核心工序）：染液、缸具与布卷关系'),
    ('B04-silver-people', 26, '鹤庆银器·银牌坊', '图注“新华村耗银近2.8吨建设的银牌坊”；鹤庆县新华村',
     '正面·建筑', '—（银饰构件/牌坊）', '—', '器物形制', '当代',
     '银牌坊整体形制与用银量（2.8吨，原图注）'),
    ('B04-silver-people', 27, '鹤庆银器·锤具', '图注“新华村银器加工作坊里的小锤”',
     '平铺·工具阵列', '多种型号小锤（锤头形状差异）', '—', '器物形制', '当代',
     '★锤具形制：同板并置多种锤头，可作工具谱系参考'),
    ('B04-silver-people', 28, '鹤庆银器·作坊街', '图注“游客打卡新华村”',
     '正面·街景', '—（作坊门面）', '—', '器物形制', '当代',
     '作坊街空间关系；与“家家有手艺，户户有工坊”对应'),
    ('B04-silver-people', 29, '鹤庆银器·人物银像', '图注“寸发标制作的关公像”',
     '正面·立像', '银像甲胄/兵器形制', '—', '器物形制', '当代',
     '银质人物立像，可读錾刻层次与甲片分块'),
    ('B04-silver-people', 30, '鹤庆银器·村貌', '图注“密布银器加工作坊的新华村”',
     '俯·村貌', '—', '—', '器物形制', '当代',
     '村落与作坊密度；非穿戴证据'),
    ('B04-silver-people', 31, '鹤庆银器·银壶', '图注“李耀华制作的银壶”',
     '正面·器物', '壶身龙凤錾刻/提梁/壶嘴', '—', '器物形制', '当代',
     '★银壶形制与纹样分区（龙纹主区＋边饰）'),
    ('B04-silver-people', 32, '鹤庆银器·银壶', '图注“李杰加工制作的银壶”',
     '正面·器物', '壶身多层錾刻/木柄?（图注未注材质）', '—', '器物形制', '当代',
     '另一路银壶做法，纹样更密；材质细节以图注为限，不推断'),
    ('B04-silver-people', 33, '鹤庆银器·店内陈列', '图注“新华村一家银器店里的各类银器”',
     '正面·陈列', '壶/杯/碗等器类组合', '—', '器物形制', '当代',
     '器类组合关系，可作形制谱系参考'),
    ('B04-silver-people', 34, '鹤庆银器·店内陈列', '同上',
     '正面·陈列', '壶/罐等器类组合', '—', '器物形制', '当代',
     '第二组陈列，器形比例更清楚'),
    ('B08-hecun-chuanxi', 1, '萂村非遗传习（白族剪纸/刺绣/纸扎）', '正文“宾川县大营镇萂村非遗工坊”',
     '正面·活动现场', '横幅/人群（便装为主）', '混合（目视）', '场合场景', '当代',
     '活动场景记录，穿戴信息弱；作场合锚点保留'),
    ('B08-hecun-chuanxi', 2, '萂村白族剪纸', '同上',
     '俯·作品平面', '红纸剪纸纹样（团花/盘长）', '—', '材料工艺', '当代',
     '★剪纸纹样可读：团花、盘长、锯齿边；作纹样谱系材料'),
    ('B08-hecun-chuanxi', 3, '萂村白族刺绣·绣片与挎包', '同上',
     '俯·陈列平面', '绣片/挎包/绒球流苏/彩色缘边', '—', '材料工艺', '当代',
     '★器物＋材料：挎包形制、绣片缘饰与配色并置'),
    ('B08-hecun-chuanxi', 5, '萂村白族刺绣·传习', '同上',
     '正面·四人围坐', '头帕/蓝上衣/红领褂/白裤/绣绷', '青壮＋老年（目视）', '服饰整套', '当代',
     '★四人围坐正面，萂村蓝上衣＋红领褂＋白裤＋头帕成套可见'),
    ('B08-hecun-chuanxi', 6, '萂村白族刺绣·传习', '同上',
     '侧·单人持绣片', '头帕/黑领褂/浅蓝袖/绣片', '老年（目视）', '服饰整套', '当代',
     '单人侧身持绣片，袖口与领褂边饰清楚'),
    ('B08-hecun-chuanxi', 7, '萂村白族刺绣·传习', '同上',
     '正面·三人并坐', '头帕/领褂/围裙/绣片', '老年＋青年（目视）', '服饰整套', '当代',
     '两老一少并坐，代际并置'),
    ('B08-hecun-chuanxi', 9, '萂村白族剪纸·传习', '同上',
     '侧·双人操作', '头帕/蓝上衣/围裙；红纸', '老年（目视）', '材料工艺', '当代',
     '剪纸台面与红纸、剪刀关系；可读纸张开料'),
    ('B08-hecun-chuanxi', 10, '萂村白族剪纸·展示', '同上',
     '正面·双人展示', '头帕/上衣/领褂；剪纸作品', '老年（目视）', '材料工艺', '当代',
     '两位老艺人正面展示剪纸成品'),
    ('B08-hecun-chuanxi', 11, '萂村竹篾纸扎', '同上',
     '正面·单人操作', '竹篾骨架/裱纸/色绘', '中年（目视）', '材料工艺', '当代',
     '★纸扎工序：竹篾骨架扎制＋裱纸，器物形制清楚'),
    ('B08-hecun-chuanxi', 12, '萂村木雕', '同上',
     '正面·单人操作', '木质门窗饰件/月饼模', '中年（目视）', '材料工艺', '当代',
     '木雕与饼模（器物形制）；与服饰无直接关系，作工艺参照'),
    ('B08-hecun-chuanxi', 14, '萂村非遗传承人合影', '同上',
     '正面·六人合影', '头帕/红马甲/白上衣/白裤/绣片', '青壮（目视）', '服饰整套', '当代',
     '★六人正队列，红白配色成套、头帕形制一致'),
    ('B08-hecun-chuanxi', 15, '萂村非遗传承人合影', '同上',
     '正面·多人合影（含儿童）', '头帕/领褂/围腰/白裤', '儿童＋青壮＋老年（目视）', '服饰整套', '当代',
     '★多年龄群像，含儿童穿戴，是本批唯一的儿童同框'),
    # 参照：非白族（单列，不计白族净新）
    ('A09-lanping-yunnan', 1, '兰坪普米“情人节”（罗古箐）', '正文“兰坪县普米‘情人节’”“罗古箐”',
     '正面·舞台群像', '头饰/长袍/彩带', '青壮（目视）', '服饰整套（非白族）', '当代',
     '原文族属＝普米族；不计入白族净新'),
    ('A09-lanping-yunnan', 2, '同上', '同上', '正面·群舞', '头饰/长袍/腰饰', '青壮（目视）', '服饰整套（非白族）', '当代', ''),
    ('A09-lanping-yunnan', 3, '同上', '同上', '正面·群像含主持', '头饰/长袍/披挂', '青壮（目视）', '服饰整套（非白族）', '当代', ''),
    ('A09-lanping-yunnan', 4, '同上', '同上', '正面·双人', '头饰/上衣/长裙', '青壮（目视）', '服饰整套（非白族）', '当代', ''),
    ('A09-lanping-yunnan', 5, '同上', '同上', '正面·观众群像', '头帕/坎肩（观众便装与盛装混杂）', '老年（目视）', '服饰整套（非白族）', '当代',
     '观众席，盛装与便装混杂，不作族属推断'),
    ('A09-lanping-yunnan', 6, '同上', '同上', '正面·近景', '头饰/银饰/上衣', '儿童＋老年（目视）', '服饰整套（非白族）', '当代', ''),
    ('A09-lanping-yunnan', 7, '同上', '同上', '正面·合影', '便装为主', '青壮（目视）', '场合场景（非白族）', '当代',
     '合影，便装为主，仅作活动记录'),
    ('B07-huocao-dlzrm', 3, '白依人火草布织造（鹤庆六合）', '正文“鹤庆六合彝族乡”“白依人是彝族的独特支系”',
     '正面·织机操作', '腰机/经线/火草布', '—', '材料工艺（非白族）', '当代',
     '原文族属＝彝族白依人；不计入白族净新'),
    ('B07-huocao-dlzrm', 4, '同上', '同上', '正面·工序', '苎麻纤维/纺线', '—', '材料工艺（非白族）', '当代', ''),
    ('B07-huocao-dlzrm', 5, '同上', '同上', '正面·展室', '火草衣成品（素白）', '—', '器物形制（非白族）', '当代', ''),
    ('B07-huocao-dlzrm', 6, '同上', '同上', '正面·展室改款', '火草布＋彩色苎麻绣（金沙江纹样）', '—', '材料工艺（非白族）', '当代',
     '改制款：对襟改短外套，可作“传统—改制”对照'),
]

# 不计入的行（含重复、无关推荐图、低信息场景），全部写入 dedup.csv
EXCLUDED_NOTE = {
    ('A01-sanyuejie-yunnan', 16): ('无关推荐图（深圳航空首航）', 'sha 与既有库一致'),
    ('A01-sanyuejie-yunnan', 18): ('无关推荐图（星空风景）', 'sha 与既有库一致'),
    ('A02-sanyuejie-xinhua', 1): ('秋千比赛，无服饰信息', '低信息'),
    ('A02-sanyuejie-xinhua', 3): ('赛马，无服饰信息', '低信息'),
    ('A03-shibaoshan-people', 1): ('开唱仪式舞台＋观众背面，服饰不可辨', '低信息'),
    ('A04-shibaoshan-people2', 1): ('开唱仪式舞台，服饰不可辨', '低信息'),
    ('A04-shibaoshan-people2', 2): ('航拍村落', '无服饰'),
    ('A04-shibaoshan-people2', 3): ('教小孩弹唱（便装）', '无节庆穿戴'),
    ('A06-raosanling-163', 8): ('六格拼图蒙太奇', '非单帧，不登记'),
    ('A07-huobajie-sohu', 1): ('夜场火把/烟花', '低信息'),
    ('A07-huobajie-sohu', 2): ('夜场火把', '低信息'),
    ('A07-huobajie-sohu', 3): ('夜场竖火把', '低信息'),
    ('A07-huobajie-sohu', 4): ('航拍夜场', '低信息'),
    ('A07-huobajie-sohu', 5): ('夜场火把', '低信息'),
    ('A07-huobajie-sohu', 6): ('夜场人群', '低信息'),
    ('A07-huobajie-sohu', 7): ('夜场古城', '低信息'),
    ('A07-huobajie-sohu', 8): ('夜场人群', '低信息'),
    ('A07-huobajie-sohu', 10): ('夜场人群', '低信息'),
    ('A07-huobajie-sohu', 11): ('夜场火把', '低信息'),
    ('A07-huobajie-sohu', 12): ('夜场全景', '低信息'),
    ('A07-huobajie-sohu', 13): ('篝火特写', '低信息'),
    ('A07-huobajie-sohu', 14): ('黄昏广场人群', '低信息'),
    ('A07-huobajie-sohu', 15): ('湖上渔船', '低信息'),
    ('A07-huobajie-sohu', 16): ('夜场湖面', '低信息'),
    ('A07-huobajie-sohu', 17): ('湖面火把', '低信息'),
    ('A07-huobajie-sohu', 18): ('石桥人群', '低信息'),
    ('A07-huobajie-sohu', 20): ('古城街市人群（便装为主）', '低信息'),
    ('A07-huobajie-sohu', 21): ('湖面夜景', '低信息'),
    ('A07-huobajie-sohu', 22): ('生皮拼盘于蓝白扎染桌布', '无服饰；布料纹理另见 material-evidence（未计入净新）'),
    ('A07-huobajie-sohu', 24): ('人群俯拍', '低信息'),
    ('A08-huobajie-xinhua', 1): ('点燃火把人群', '低信息'),
    ('A08-huobajie-xinhua', 2): ('湖上夜场', '低信息'),
    ('A08-huobajie-xinhua', 3): ('舞台远景', '服饰不可辨'),
    ('A08-huobajie-xinhua', 4): ('城市夜景', '低信息'),
    ('A10-sanyuejie-dlzrm', 9): ('1922年洛克影像：远景人群', '服饰不可辨'),
    ('A10-sanyuejie-dlzrm', 13): ('1982年街场全景', '服饰不可辨'),
    ('A10-sanyuejie-dlzrm', 21): ('1991年奶孙俩（药材市场）', '非服饰重点，族属未注'),
    ('A10-sanyuejie-dlzrm', 17): ('舞狮＋人群', '低信息'),
    ('A10-sanyuejie-dlzrm', 14): ('街景人群（便装）', '低信息'),
    ('B01-zharan-people', 6): ('扎花（段银妹）', '近重复：与既有库 near0'),
    ('B01-zharan-people', 7): ('制版（段袁）', '近重复：与既有库 near0'),
    ('B01-zharan-people', 8): ('浸染（段袁）', 'exact 重复'),
    ('B01-zharan-people', 9): ('拆花（段银妹/段利兰）', '近重复：与既有库 near0'),
    ('B01-zharan-people', 10): ('晾晒体验（游客）', '近重复：与既有库 near0'),
    ('B01-zharan-people', 11): ('绘制图案', '近重复 near2'),
    ('B01-zharan-people', 12): ('印花', 'exact 重复'),
    ('B01-zharan-people', 13): ('漂洗', '近重复 near3'),
    ('B01-zharan-people', 14): ('拆花', '近重复 near2'),
    ('B01-zharan-people', 15): ('扎花双人', '近重复 near2'),
    ('B03-diannan-cnr', 1): ('展厅全景', '近重复：既有库 near0'),
    ('B03-diannan-cnr', 2): ('甸南新娘装全套（人台正面）', '近重复：round6 near0'),
    ('B03-diannan-cnr', 3): ('领部花瓣绣片', '近重复 near0'),
    ('B03-diannan-cnr', 4): ('绣片纹样特写', '近重复 near0'),
    ('B03-diannan-cnr', 5): ('蓝底绣片布纹', '近重复 near0'),
    ('B03-diannan-cnr', 6): ('腰带流苏', '近重复 near0'),
    ('B06-huocao-yndaily', 1): ('织火草布', '近重复：round6 near0'),
    ('B06-huocao-yndaily', 2): ('火草衣成品', 'exact 重复 round6'),
    ('B06-huocao-yndaily', 3): ('山间采火草', '近重复 near0'),
    ('B06-huocao-yndaily', 4): ('剥火草绒搓线', '近重复 near0'),
    ('B06-huocao-yndaily', 5): ('围坐剥火草绒', '近重复 near0'),
    ('B06-huocao-yndaily', 6): ('剥苎麻皮', '近重复 near0'),
    ('B06-huocao-yndaily', 7): ('纺线', '近重复 near0'),
    ('B08-hecun-chuanxi', 4): ('张恩兰与张鸿林双人刺绣', '近重复 near1：round8 zhl-03'),
    ('B08-hecun-chuanxi', 8): ('张恩兰示范回针', '近重复 near1：round8 zhl-05'),
    ('B08-hecun-chuanxi', 13): ('五人合影', '近重复 near0：round8 zhl-07'),
    ('B09-hecun-jianzhi', 1): ('96岁玄金花与女儿', 'exact 重复 round3'),
    ('B09-hecun-jianzhi', 2): ('玄金花与村中老人', 'exact 重复 round5'),
    ('B09-hecun-jianzhi', 3): ('文艺工作者采风', 'exact 重复 round5'),
    ('B09-hecun-jianzhi', 4): ('萂村坝子远眺', 'exact 重复 round5'),
    ('B09-hecun-jianzhi', 5): ('三代展示剪纸', 'exact 重复 round5'),
    ('B09-hecun-jianzhi', 6): ('剪纸作品拼版', 'exact 重复 round5'),
    ('B09-hecun-jianzhi', 7): ('传承人合影', 'exact 重复 round5'),
}

# ---------------------------------------------------------------- 来源表
SOURCES = [
    ('S01', '云南网·大理频道', 'https://dali.yunnan.cn/system/2025/04/13/033448317.shtml', '党媒网站图集', '2025-04-13',
     '否', '取图 6，入册 4', 'A01'),
    ('S02', '新华网云南', 'http://www.yn.news.cn/20250415/7698b52e0fa14cd6aec580f2c3ac0922/c.html', '通讯社图文', '2025-04-15',
     '否', '取图 3，入册 1', 'A02'),
    ('S03', '人民网云南频道', 'http://yn.people.com.cn/n2/2025/0920/c372453-41357982.html', '党媒网站图文', '2025-09-20',
     '否', '取图 1，入册 0（场景）', 'A03'),
    ('S04', '人民网云南频道', 'http://yn.people.com.cn/n2/2025/1009/c372453-41374212.html', '党媒网站图文', '2025-10-09',
     '否', '取图 3，入册 0（场景）', 'A04'),
    ('S05', '新浪新闻（转云南日报/云新闻）', 'https://news.sina.cn/znl/2025-09-21/detail-infrhaup4530216.d.html', '图集（转载）', '2025-09-21',
     '否', '图床 137 字节占位，未取', 'A05（失败）'),
    ('S06', '网易号·古韵喜洲', 'https://www.163.com/dy/article/K07V530P0550AN9P.html', '公号转载图文', '2025-05-23',
     '否', '取图 11，入册 10', 'A06'),
    ('S07', '搜狐号（大理州12县市火把节汇编）', 'https://m.sohu.com/a/915613586_121106902/', '聚合图文', '2025-07-20',
     '否', '取图 24，入册 3（余为夜场低信息）', 'A07'),
    ('S08', '新华网云南', 'http://www.yn.news.cn/20250722/bee146c9848247318a14f072caa31cf7/c.html', '通讯社图文', '2025-07-22',
     '否', '取图 4，入册 0（夜场/远景）', 'A08'),
    ('S09', '云南网（兰坪县融媒体中心稿）', 'https://m.yunnan.cn/system/2025/06/30/033529831.shtml', '县级融媒稿', '2025-06-30',
     '否', '取图 7，入册 7（非白族参照）', 'A09'),
    ('S10', '风花雪月网（大理州融媒体中心）', 'https://www.dlzrm.cn/daliwenl/2025/0418/45797.html', '地方党媒图文汇编', '2025-04-18',
     '否', '取图 8，入册 3', 'A10'),
    ('S11', '云南网（双廊接本主）', 'https://m.yunnan.cn/system/2025/02/02/033382336.shtml', '党媒网站图文', '2025-02-02',
     '否', '取图 5，入册 5', 'A11'),
    ('S12', '人民网图片频道（转新华社）', 'http://pic.people.com.cn/n1/2025/1123/c1016-40609674-2.html', '通讯社组图', '2025-11-23',
     '否', '取图 14，入册 4（其余重复）', 'B01'),
    ('S13', '央广网云南', 'http://www.cnr.cn/yn/dsq/20250604/t20250604_527195192.shtml', '广播网图文', '2025-06-04',
     '否', '取图 6，入册 0（全部重复）', 'B03'),
    ('S14', '人民网云南频道', 'http://yn.people.cn/n2/2025/0609/c378439-41253368.html', '党媒网站图文', '2025-06-09',
     '否', '取图 9，入册 9', 'B04'),
    ('S15', '人民日报（版面图）', 'http://paper.people.com.cn/rmrb/pc/content/202506/05/content_30077281.html', '报纸版面', '2025-06-05',
     '否', '版面扫描 1 张（400px 配图低于阈值）', 'B05（未取正文图）'),
    ('S16', '云南日报·云新闻', 'http://www.yndaily.com/html/2026/yunxinwen_1104/146071.html', '党报图文', '2026-11-04',
     '否', '取图 7，入册 0（全部重复）', 'B06'),
    ('S17', '风花雪月网（大理州融媒体中心）', 'https://www.dlzrm.cn/daliwenl/2025/0714/51170.html', '地方党媒图文', '2025-07-14',
     '否', '取图 4，入册 4（非白族参照）', 'B07'),
    ('S18', '风花雪月网（大理州融媒体中心）', 'https://www.dlzrm.cn/daliwenl/2025/0422/45987.html', '地方党媒图文', '2025-04-22',
     '否', '取图 15，入册 12（3 张重复）', 'B08'),
    ('S19', '大理日报（数字报）', 'https://dalidaily.dlzrm.cn/pad/202506/03/content_70462.html', '报纸数字版', '2025-06-03',
     '否', '取图 7，入册 0（全部重复）', 'B09'),
    ('S20', '腾讯新闻（客户端渲染页，未取）', 'http://news.qq.com/rain/a/20250416A07NFK00', '客户端页', '2025-04-16',
     '否', 'JS 渲染，无静态度图直链', '未取'),
    ('S21', '腾讯新闻（客户端渲染页，未取）', 'http://news.qq.com/rain/a/20250201A05OLK00', '客户端页', '2025-02-01',
     '否', 'JS 渲染，无静态度图直链', '未取'),
    ('S22', '中新网（客户端渲染页，未取）', 'http://m.chinanews.com/wap/detail/chs/zw/10398586.shtml', '客户端页', '2025-04-12',
     '否', '仅模板/脚本，无静态度图直链', '未取'),
    ('S23', '人民网移动端（模板页，未取）', 'http://m2.people.cn/news/default.html', '移动端模板', '2025-04',
     '否', '仅返回模板，无正文图', '未取'),
    ('S24', '云南网民族频道（配图 404）', 'https://minzu.yunnan.cn/system/2025/06/16/033514626.shtml', '党媒网站图文', '2025-06-16',
     '否', '配图直链 404，未取', 'B02（失败）'),
]

LITERATURE = [
    ('L01', '扎染·工序名', '白族扎染工序含绘图、制版、印花、扎花、染色、漂洗、拆花、晾晒，扎花与浸染为核心步骤',
     '「白族扎染以板蓝根为主要染料，工序包含绘图、制版、印花、扎花、染色、漂洗、拆花、晾晒等。其中，扎花、浸染为核心步骤」',
     '人民网图片频道（转新华社）', 'http://pic.people.com.cn/n1/2025/1123/c1016-40609674-2.html', '2025-11-23', '正文', '工序谱系'),
    ('L02', '扎染·色名', '蓝底白花；植物染料染出“生灵百态”',
     '「再用植物染料染出蓝底白花、生灵百态」；染料主料为板蓝根',
     '同上', 'http://pic.people.com.cn/n1/2025/1123/c1016-40609674-2.html', '2025-11-23', '正文', '颜色证据'),
    ('L03', '扎染·产地与规模', '周城村为“白族扎染之乡”，经营户 200 多家、从业 4000 余人；2006 年列入国家级非遗',
     '「全村现有扎染经营户200多家，从业人员4000余人……2006年，白族扎染被列入第一批国家级非物质文化遗产名录」',
     '同上', 'http://pic.people.com.cn/n1/2025/1123/c1016-40609674-2.html', '2025-11-23', '正文', '产地依据'),
    ('L04', '甸南刺绣·配色演变', '早期黑底白线、白底黑线、白底蓝线；明后期起五颜六色绣线',
     '「早期多为黑底白线、白底黑线、白底蓝线等简单配色，明朝后期开始有了五颜六色的绣线配色」',
     '央广网云南', 'http://www.cnr.cn/yn/dsq/20250604/t20250604_527195192.shtml', '2025-06-04', '正文', '颜色证据'),
    ('L05', '甸南刺绣·器物形制', '十二生肖童帽（首创）、太子帽、牌坊巾、紫金冠、八卦帽、童子采莲帽；甸南新娘装',
     '「首创十二生肖童帽，还抢救还原了太子帽、牌坊巾、紫金冠、八卦帽、童子采莲帽等精品工艺」',
     '同上', 'http://www.cnr.cn/yn/dsq/20250604/t20250604_527195192.shtml', '2025-06-04', '正文', '器物谱系'),
    ('L06', '甸南刺绣·传习结构', '“协会+合作社+传习所”带动 200 余人；70 多岁老绣娘与 20 多岁青年并存',
     '「通过‘协会+合作社+传习所’模式，带动200余人参与非遗传承……既有70多岁的老绣娘坚守传统针法，也有20多岁的年轻人」',
     '同上', 'http://www.cnr.cn/yn/dsq/20250604/t20250604_527195192.shtml', '2025-06-04', '正文', '传承谱系'),
    ('L07', '鹤庆银器·锤具与工序', '工匠使用多种型号小锤，分工含打型、錾刻；村内 3000 多户银器加工作坊',
     '「工匠们一个个低头拿着各种型号的小锤，在加工银壶、银手镯等银器，有的在打型，有的在錾刻」',
     '人民网云南频道', 'http://yn.people.cn/n2/2025/0609/c378439-41253368.html', '2025-06-09', '正文', '器物/工序'),
    ('L08', '鹤庆银器·用银量与非遗', '银牌坊耗银近 2.8 吨；2014 年鹤庆银器锻制技艺入国家级非遗扩展项目',
     '「新华村耗银近2.8吨建设的银牌坊」；「2014年11月……鹤庆银器锻制技艺，入选国家级非物质文化遗产代表性项目名录扩展项目名录」',
     '同上', 'http://yn.people.cn/n2/2025/0609/c378439-41253368.html', '2025-06-09', '正文＋图注', '形制/体量'),
    ('L09', '火草布·材料与工序（非白族）', '火草为经、苎麻为纬；春采火草、夏剥苎麻、秋染植物染料、冬织经纬，20 余道工序',
     '「火草为经，苎麻为纬……春采火草，夏剥苎麻，秋染植物染料（以野花、树叶调色），冬织经纬——从采料、绩麻、纺线到染织、缝制，20余道工序全靠手工」',
     '风花雪月网（大理州融媒体中心）', 'https://www.dlzrm.cn/daliwenl/2025/0714/51170.html', '2025-07-14', '正文', '材料证据（彝族白依人）'),
    ('L10', '火草布·改制纹样（非白族）', '展室见彩色苎麻线在火草布上绣金沙江纹样；传统对襟衣改短外套',
     '「有人用彩色苎麻线在火草布上绣了金沙江纹样，有人把传统对襟衣改成了短款外套」',
     '同上', 'https://www.dlzrm.cn/daliwenl/2025/0714/51170.html', '2025-07-14', '正文', '材料证据（彝族白依人）'),
    ('L11', '萂村刺绣·绣法术语', '“回针”用于补足花瓣饱满度；白族挎包为常见绣件载体',
     '「这里要是再加一针回针，花瓣就更饱满了」；「绣白族挎包上的装饰」',
     '风花雪月网（大理州融媒体中心）', 'https://www.dlzrm.cn/daliwenl/2025/0422/45987.html', '2025-04-22', '正文', '绣法名'),
    ('L12', '萂村刺绣·代际', '70 岁县级传承人张恩兰与 00 后张鸿林（县级传承人）同场传习',
     '「70岁的白族刺绣县级非遗传承人张恩兰正在教孙子张鸿林绣白族挎包上的装饰」',
     '同上', 'https://www.dlzrm.cn/daliwenl/2025/0422/45987.html', '2025-04-22', '正文', '人龄依据（原文）'),
    ('L13', '三月街·服饰展演构成', '各县市民族服饰轮番登场，并设创意白族服饰展演：张翰敏“蓝续”扎染、独立设计师参与',
     '「剑川‘兔子帽’灵动传情，云龙大块刺绣跃然衣间，鹤庆火草布衣诉说远古记忆，永平傈僳族盛装惊艳全场」',
     '云南网·大理频道', 'https://dali.yunnan.cn/system/2025/04/13/033448317.shtml', '2025-04-13', '正文', '场合/县籍清单'),
    ('L14', '本主会·程序', '接本主队伍：锣鼓唢呐开道、舞龙舞狮前阵、抬本主居中、文艺队随后；神像水路上岸转花车巡游',
     '「‘接本主’队伍以锣鼓唢呐开道，舞龙舞狮队伍为前阵，抬‘本主’队伍居中，文艺队紧随其后」',
     '云南网（双廊接本主）', 'https://m.yunnan.cn/system/2025/02/02/033382336.shtml', '2025-02-02', '正文', '场合程序'),
    ('L15', '绕三灵·性质', '白族绕三灵被视为“活着的白族民众群体的历史记忆”',
     '「传承千年的白族绕三灵是活着的白族民众群体的历史记忆，是白族人的乡愁」',
     '网易号·古韵喜洲', 'https://www.163.com/dy/article/K07V530P0550AN9P.html', '2025-05-23', '正文', '族属依据'),
    ('L16', '兰坪“情人节”名实', '官方稿明确为普米族“情人节”，在兰坪罗古箐举办，参与者含各族群众',
     '「2025年兰坪县普米‘情人节’系列活动」「普米情人节起初是普米青年男女表情达意、互诉衷情的良辰吉日」',
     '云南网（兰坪县融媒体中心）', 'https://m.yunnan.cn/system/2025/06/30/033529831.shtml', '2025-06-30', '正文', '名实核对：非白族节庆'),
]

MATERIAL = [
    ('M01', '扎染', '染料', '板蓝根（主料）', '「以板蓝根为主要染料」', 'L01', 'B01-004/B01-005', '植物染料；未记配比，缺'),
    ('M02', '扎染', '色名', '蓝底白花', '「染出蓝底白花、生灵百态」', 'L02', 'B01-003/B01-002', '色相描述为原文用语，非色卡'),
    ('M03', '扎染', '工序名', '绘图/制版/印花/扎花/染色/漂洗/拆花/晾晒', '同 L01', 'L01', 'B01-002/003/004/005', '仅 4 道有图证（晾晒、扎花、浸染、作坊），余缺'),
    ('M04', '扎染', '布面纹样', '团花/蝴蝶/几何点阵（目视，未定名）', '图注未名纹样；本批图见成幅蓝白图案', '目视登记', 'A10-008/B01-003', '纹样名缺原文，仅记“目视可辨”'),
    ('M05', '甸南刺绣', '配色序列', '黑底白线→白底黑线→白底蓝线→五颜六色', '同 L04', 'L04', '（图已重复，未入册）', '色序为原文，可用于年代分层'),
    ('M06', '甸南刺绣', '器物名', '十二生肖童帽/太子帽/牌坊巾/紫金冠/八卦帽/童子采莲帽', '同 L05', 'L05', '（图已重复，未入册）', '仅名称，无本批新图对应'),
    ('M07', '甸南刺绣', '部位名', '云肩式领部绣片（花瓣形分片）/流苏腰带', '图注未名；按图目视记部位', '目视登记', '（重复图 B03-003/006）', '部位名待文献补'),
    ('M08', '鹤庆银器', '工具形制', '多型号小锤（锤头形状各异）；工序分工“打型/錾刻”', '同 L07', 'L07', 'B04-027', '锤名未注，不臆造“斜剖錾”等名称'),
    ('M09', '鹤庆银器', '器物形制', '银牌坊（耗银 2.8 吨）/银壶（提梁、壶嘴、龙凤錾刻）/人物立像（甲胄分片）', '同 L08＋图注', 'L08', 'B04-026/029/031/032', '体量与纹样分区可读'),
    ('M10', '萂村刺绣', '绣法名', '回针（补花）', '同 L11', 'L11', '（对应图重复）', '仅一法有原文'),
    ('M11', '萂村剪纸', '纹样类型', '团花/盘长/锯齿边（目视）', '图注未名；图见红纸团花与盘长', '目视登记', 'B08-002', '纹样名缺原文'),
    ('M12', '萂村刺绣', '载体形制', '白族挎包（绣片＋绒球流苏＋彩色缘边）', '「绣白族挎包上的装饰」', 'L11', 'B08-003', '挎包尺寸缺'),
    ('M13', '萂村纸扎', '工序/形制', '竹篾骨架扎制→裱纸→打底色→描绘', '同 B08-011 图注', '图注', 'B08-011', '器物为纸扎，非服饰'),
    ('M14', '火草布（非白族）', '纤维/织法', '火草为经、苎麻为纬；煮线增白、植物染蓝', '同 L09；「煮线增白」「植物染蓝」', 'L09', 'B07-003/004', '族属＝彝族白依人，不得计入白族'),
    ('M15', '火草布（非白族）', '改制纹样', '金沙江纹样（彩色苎麻线绣）', '同 L10', 'L10', 'B07-006', '改制款，非传统形制'),
]

SEARCH_LOG = [
    (1, '2026-12-24 16:41', 'general_search', '大理 白族 三月街民族节 盛装 图集 现场', '—', 10, 0, '定位云南网/中新网/新华网/人民网四家三月街图集', '中新网与人民网移动端为 JS 模板页，未取'),
    (2, '2026-12-24 16:42', 'general_search', '大理 白族 火把节 2025 图集 现场 竖火把', '—', 10, 0, '定位新华网大理火把节、搜狐12县市汇编', '多为夜场，服饰价值低'),
    (3, '2026-12-24 16:43', 'general_search', '剑川 石宝山歌会 2025 白族 盛装 对歌 图', '—', 10, 0, '定位人民网云南、新浪（云南日报）图集', '新浪图床防盗链'),
    (4, '2026-12-24 16:44', 'general_search', '大理 绕三灵 白族 2025 队伍 盛装 图片', '—', 10, 0, '定位腾讯/网易（古韵喜洲）', '腾讯为 JS 页'),
    (5, '2026-12-24 16:45', 'general_search', '白族 赛装节 大理 鹤庆 剑川 服装 比赛 图 2025', '—', 10, 0, '查名实：白族无独立“赛装节”实名节庆', '功能由三月街服饰展演承担，记入缺项说明'),
    (6, '2026-12-24 16:46', 'general_search', '兰坪 白族 情人节 罗古箐 普米 情人节 盛装 图 2025', '—', 10, 0, '定位云南网兰坪稿', '名实核对为普米族节庆'),
    (7, '2026-12-24 16:48', 'general_search', '大理 周城 白族扎染 非遗 工坊 扎花 染布 图集 2025', '—', 10, 0, '定位人民网图片频道 16 帧组图', '需逐页取图（1 页 1 帧）'),
    (8, '2026-12-24 16:49', 'general_search', '白族刺绣 非遗 传承人 传习所 大理 绣法 图集 2025', '—', 10, 0, '定位央广网甸南、云南网民族频道、腾讯萂村', '云南网配图 404'),
    (9, '2026-12-24 16:50', 'general_search', '鹤庆 新华村 银器 银饰 白族 锻制 非遗 图集 2025 錾刻', '—', 10, 0, '定位人民网云南、人民日报版面', '版面配图 400px 低于阈值'),
    (10, '2026-12-24 16:51', 'general_search', '鹤庆 白族 火草布 织布 火草衣 制作 非遗 图 2025', '—', 10, 0, '定位云南日报、风花雪月网', '族属为彝族白依人'),
    (11, '2026-12-24 17:00', 'general_search', 'site:dlzrm.cn 三月街 白族 服饰 图', '—', 6, 0, '定位风花雪月网老照片汇编与2025图文', '老照片可作历史对照'),
    (12, '2026-12-24 17:01', 'general_search', '大理 本主节 接本主 白族 村 巡游 图 163.com 网易', '—', 5, 0, '定位云南网双廊稿（可用）、网易周城（JS 图链失效）', '腾讯/头条为客户端页'),
    (13, '2026-12-24 17:03', 'general_search', '萂村 白族 刺绣 传习所 张恩兰 布扎 剪纸 图 云南网', '—', 6, 0, '定位风花雪月网萂村传习、大理日报剪纸', '大理日报 7 帧全为既有库重复'),
]

# ---------------------------------------------------------------- 工具
def dh_dist(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count('1')


def load():
    meta, dedup = {}, {}
    for p in sorted((CACHE / 'candidates').glob('*/meta.json')):
        for r in json.loads(p.read_text()):
            fp = Path(r['file'])
            if not fp.is_absolute():
                fp = (CACHE / fp)
            r['file'] = str(fp.resolve())
            meta[(r['family'], r['idx'])] = r
    for r in json.loads((CACHE / 'dedup_raw.json').read_text()):
        dedup[(r['family'], r['idx'])] = r
    return meta, dedup


def route_of(fam):
    return 'A' if fam.startswith('A') else 'B'


def main():
    meta, dedup = load()
    missing = [k for k in [r[:2] for r in ROWS] if k not in meta]
    if missing:
        sys.exit(f'缺候选文件：{missing}')
    ORIG.mkdir(parents=True, exist_ok=True)
    DISP.mkdir(parents=True, exist_ok=True)
    REPORT.mkdir(parents=True, exist_ok=True)

    counters = {'A': 0, 'B': 0, 'X': 0}
    recs = []
    for fam, idx, occ, place, view, parts, age, cls, era, note in ROWS:
        r = meta[(fam, idx)]
        adj = '非白族' in cls
        pre = 'X' if adj else route_of(fam)
        counters[pre] += 1
        cid = f'{pre}{counters[pre]:03d}'
        ext = Path(r['file']).suffix
        dst = ORIG / f'{cid}{ext}'
        if not dst.exists():
            shutil.copy2(r['file'], dst)
        d = dedup.get((fam, idx), {})
        stat = '重复' if (d.get('exact') or (d.get('nearest') and d['nearest'][0] <= 4)) else '净新'
        recs.append(dict(cid=cid, route=route_of(fam), fam=fam, idx=idx, occ=occ, place=place,
                         view=view, parts=parts, age=age, cls=cls, era=era, note=note,
                         meta=r, dedup=d, status=stat, adj=adj))

    def w(name, header, rows):
        with open(PKG / name, 'w', newline='', encoding='utf-8') as f:
            cw = csv.writer(f)
            cw.writerow(header)
            cw.writerows(rows)

    # evidence.csv
    w('evidence.csv',
      ['cid', 'route', 'occasion', 'place_basis', 'shot_date', 'author', 'media', 'title',
       'page_url', 'image_url', 'original_caption', 'ethnicity_asserted', 'class', 'era',
       'rights_status', 'publishable', 'file_rel', 'sha256', 'dhash', 'w', 'h', 'bytes'],
      [[r['cid'], r['route'], r['occ'], r['place'],
        DATES.get(r['fam'], '未注'),
        AUTHORS.get(r['fam'], '未注'), MEDIA.get(r['fam'], '未注'), TITLES.get(r['fam'], '未注'),
        r['meta']['page'], r['meta']['url'], r['meta']['caption'].replace('\n', ' '),
        ('彝族白依人' if '白依' in r['cls'] + r['occ'] else ('普米族' if '普米' in r['occ'] else '白族')),
        r['cls'], r['era'], '未授权：公开媒体图文，仅内部证据留档', '否',
        str(Path('build/atlas-collection-r13-festival-craft/originals') / (r['cid'] + Path(r['meta']['file']).suffix)),
        r['meta']['sha256'], r['meta']['dhash'], r['meta']['w'], r['meta']['h'], r['meta']['bytes']]
       for r in recs])

    # image-delta.csv
    delta = []
    for r in recs:
        d = r['dedup']
        if d.get('exact'):
            mt, nd, nref = 'exact_sha256', 0, d['exact']
        elif d.get('nearest') and d['nearest'][0] <= 4:
            mt, nd, nref = 'dhash_le4', d['nearest'][0], d['nearest'][1]
        else:
            mt, nd, nref = 'none', (d.get('nearest') or [99, ''])[0], ''
        delta.append([r['cid'], r['meta']['sha256'][:12], r['meta']['dhash'], r['meta']['w'],
                      r['meta']['h'], r['meta']['bytes'], ('净新（参照）' if r['adj'] else '净新'),
                      mt, nd, nref, r['fam']])
    w('image-delta.csv', ['cid', 'sha256_12', 'dhash', 'w', 'h', 'bytes', 'status',
                          'match_type', 'nearest_distance', 'nearest_ref', 'family'], delta)

    # dedup.csv（全部候选：入册/排除/重复）
    drows = []
    for r in recs:
        d = r['dedup']
        basis = 'exact_sha256 命中既有库' if d.get('exact') else (
            f'dhash 汉明 {d["nearest"][0]} ≤4，判为同场景异编码' if d.get('nearest') and d['nearest'][0] <= 4 else '无命中')
        drows.append([r['cid'], r['fam'], r['idx'], r['meta']['sha256'][:12], r['meta']['dhash'],
                      r['status'], basis, '是' if r['status'] == '净新' else '否',
                      (d.get('exact') or (d.get('nearest') or ['', ''])[1]), r['note']])
    for (fam, idx), (reason, kind) in EXCLUDED_NOTE.items():
        d = dedup.get((fam, idx), {})
        m = meta.get((fam, idx))
        if not m:
            continue
        basis = ('exact_sha256 命中既有库' if d.get('exact') else
                 (f'dhash 汉明 {d["nearest"][0]}' if d.get('nearest') and d['nearest'][0] <= 4 else kind))
        drows.append(['—', fam, idx, m['sha256'][:12], m['dhash'], '未计入', basis, '否',
                      (d.get('exact') or (d.get('nearest') or ['', ''])[1]), reason])
    w('dedup.csv', ['cid', 'family', 'idx', 'sha256_12', 'dhash', 'status', 'basis',
                    'counted_as_new', 'matched_ref', 'note'], drows)

    # review.csv
    w('review.csv', ['cid', 'view', 'age_visual', 'parts_visible', 'quality_grade',
                     'issue_boundary', 'counted', 'conclusion'],
      [[r['cid'], r['view'], r['age'], r['parts'], grade(r), r['note'],
        '是' if r['status'] == '净新' else '否',
        '入册：可作' + ('材料' if '材料' in r['cls'] else ('器物' if '器物' in r['cls'] else '穿戴')) + '证据'
        + ('（非白族参照）' if r['adj'] else '')] for r in recs])

    # sources.csv
    w('sources.csv', ['sid', 'name', 'url', 'type', 'publish_time', 'login_required',
                      'result', 'families'],
      [list(s) + [ACCESS_DATE] for s in SOURCES])

    # literature.csv
    w('literature.csv', ['lid', 'theme', 'claim', 'quote', 'source_name', 'url',
                         'publish_time', 'evidence_type', 'use'], [list(x) for x in LITERATURE])

    # material-evidence.csv
    lit_url = {l[0]: l[5] for l in LITERATURE}
    w('material-evidence.csv', ['mid', 'theme', 'aspect', 'term', 'quote_basis', 'lit_ref',
                                'url', 'linked_cids', 'gap_note'],
      [[m[0], m[1], m[2], m[3], m[4], m[5], lit_url.get(m[5], ''), m[6], m[7]] for m in MATERIAL])

    # search-log.csv
    w('search-log.csv', ['seq', 'time', 'platform', 'query', 'filters', 'results_seen',
                         'images_sampled', 'hits', 'notes'], [list(s) for s in SEARCH_LOG])

    build_html(recs)
    print(f'入册 {len(recs)}：A {counters["A"]} / B {counters["B"]} / X {counters["X"]}')
    print('净新（白族）', sum(1 for r in recs if not r['adj']), '其中',
          'A', sum(1 for r in recs if not r['adj'] and r['route'] == 'A'),
          'B', sum(1 for r in recs if not r['adj'] and r['route'] == 'B'))
    print('非白族参照', sum(1 for r in recs if r['adj']))
    print('材料证据', len(MATERIAL), '文献条目', len(LITERATURE))


DATES = {
    'A01-sanyuejie-yunnan': '2025-04-13（发布日；拍摄日未注）',
    'A02-sanyuejie-xinhua': '2025-04-13（图注“4月13日拍摄”）',
    'A06-raosanling-163': '2025-05-23（发布日；拍摄日未注）',
    'A07-huobajie-sohu': '2025-07-20（发布日；各县市场次，拍摄日未注）',
    'A10-sanyuejie-dlzrm': '图注分注：1922/1982/2001/2025-04',
    'A11-benzhu-yunnan': '2025-02-01（正文“2月1日，农历正月初四”）',
    'A09-lanping-yunnan': '2025-06-30（发布日）',
    'B01-zharan-people': '2025-11-21（图注“11月21日摄”）',
    'B04-silver-people': '2025-06-09（发布日）',
    'B08-hecun-chuanxi': '2025-04-02（正文“4月2日”）',
    'B07-huocao-dlzrm': '2025-07-14（发布日）',
}
AUTHORS = {
    'A01-sanyuejie-yunnan': '云南网记者 杨吉娟 陈卓 段孝钊 陈思蒙 王小羽 许卓皓 实习生 白舒瑜',
    'A02-sanyuejie-xinhua': '新华社（图注未署名）',
    'A06-raosanling-163': '未署名（来源“古韵喜洲”）',
    'A07-huobajie-sohu': '未署名（搜狐号汇编，各县市融媒供图）',
    'A10-sanyuejie-dlzrm': '李志华/熊树藩/大理融媒（逐图注）',
    'A11-benzhu-yunnan': '未署名（云南网）',
    'A09-lanping-yunnan': '未署名（兰坪县融媒体中心）',
    'B01-zharan-people': '新华社记者 胡超',
    'B04-silver-people': '人民网记者 符皓',
    'B08-hecun-chuanxi': '未署名（大理州融媒体中心）',
    'B07-huocao-dlzrm': '未署名（大理州融媒体中心）',
}
MEDIA = {
    'A01-sanyuejie-yunnan': '云南网·大理频道',
    'A02-sanyuejie-xinhua': '新华网云南',
    'A06-raosanling-163': '网易号·古韵喜洲',
    'A07-huobajie-sohu': '搜狐号（大理州12县市汇编）',
    'A10-sanyuejie-dlzrm': '风花雪月网（大理州融媒体中心）',
    'A11-benzhu-yunnan': '云南网',
    'A09-lanping-yunnan': '云南网（兰坪县融媒体中心稿）',
    'B01-zharan-people': '人民网图片频道（转新华社）',
    'B04-silver-people': '人民网云南频道',
    'B08-hecun-chuanxi': '风花雪月网（大理州融媒体中心）',
    'B07-huocao-dlzrm': '风花雪月网（大理州融媒体中心）',
}
TITLES = {
    'A01-sanyuejie-yunnan': '2025年大理三月街民族节民族服饰展演（组图）',
    'A02-sanyuejie-xinhua': '云南大理：三月街民族节举行民族服饰展演',
    'A06-raosanling-163': '白族绕三灵——穿越千年的民俗盛宴',
    'A07-huobajie-sohu': '大理州12县市火把节（汇编）',
    'A10-sanyuejie-dlzrm': '月亮的儿女，一定要赶满月的街',
    'A11-benzhu-yunnan': '大年初四接“本主”，大理乡村游人气满满',
    'A09-lanping-yunnan': '罗古箐“情人节”圆满闭幕 浪漫普米风情获好评',
    'B01-zharan-people': '白族扎染：指尖流转蓝白韵',
    'B04-silver-people': '遇见“大理范儿”丨小锤敲千年 银艺天下闻',
    'B08-hecun-chuanxi': '巧手织就千年韵 赴一场指尖上的非遗“接力”',
    'B07-huocao-dlzrm': '非遗｜火草衣上的针脚密码',
}


def grade(r):
    m = r['meta']
    if m['w'] >= 1000:
        return 'A（≥1000px）'
    if m['w'] >= 768:
        return 'B（768–999px）'
    return 'C（<768px）'


def build_html(recs):
    """单文件离线报告：图片 base64 内嵌，零外链。"""
    import html as H
    items = []
    for r in recs:
        src = DISP / (r['cid'] + '.jpg')
        im = Image.open(r['meta']['file'])
        im.thumbnail((760, 760))
        im.convert('RGB').save(src, quality=80, optimize=True)
        b64 = base64.b64encode(src.read_bytes()).decode()
        items.append(f"""<article class="card {'adj' if r['adj'] else ''}" data-route="{r['route']}" data-cls="{H.escape(r['cls'])}">
<header><span class="cid">{r['cid']}</span><span class="tag">{H.escape(r['cls'])}</span></header>
<img src="data:image/jpeg;base64,{b64}" alt="{H.escape(r['meta']['caption'][:60])}" loading="lazy">
<div class="meta">
<p class="cap">{H.escape(r['meta']['caption'])}</p>
<p><b>场合</b>{H.escape(r['occ'])} · <b>地点依据</b>{H.escape(r['place'])}</p>
<p><b>视角</b>{H.escape(r['view'])} · <b>年龄段(目视)</b>{H.escape(r['age'])}</p>
<p><b>部件</b>{H.escape(r['parts'])}</p>
<p><b>作者/媒体</b>{H.escape(AUTHORS.get(r['fam'],'未注'))} / {H.escape(MEDIA.get(r['fam'],'未注'))}</p>
<p><b>日期</b>{H.escape(DATES.get(r['fam'],'未注'))} · <b>时代</b>{H.escape(r['era'])}</p>
<p><b>授权</b>未授权（内部留档，不发布） · <b>净新</b>{r['status']}</p>
<p class="note">{H.escape(r['note'])}</p>
</div></article>""")

    n_a = sum(1 for r in recs if not r['adj'] and r['route'] == 'A')
    n_b = sum(1 for r in recs if not r['adj'] and r['route'] == 'B')
    n_x = sum(1 for r in recs if r['adj'])
    mat_rows = '\n'.join(
        f'<tr><td>{m[0]}</td><td>{H.escape(m[1])}</td><td>{H.escape(m[2])}</td>'
        f'<td>{H.escape(m[3])}</td><td>{H.escape(m[6])}</td><td>{H.escape(m[7])}</td></tr>'
        for m in MATERIAL)
    lit_rows = '\n'.join(
        f'<tr><td>{l[0]}</td><td>{H.escape(l[1])}</td><td>{H.escape(l[2])}</td>'
        f'<td class="q">{H.escape(l[4])}</td><td>{H.escape(l[5])}</td></tr>' for l in LITERATURE)
    src_rows = '\n'.join(
        f'<tr><td>{s[0]}</td><td>{H.escape(s[1])}</td><td class="q">{H.escape(s[2])}</td>'
        f'<td>{H.escape(s[4])}</td><td>{H.escape(s[6])}</td></tr>' for s in SOURCES)

    doc = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>大理白族服饰图鉴 · r13 节庆与工艺采集</title>
<style>
:root{{--ink:#1b1b1f;--mute:#666;--line:#dcdcd8;--bg:#faf9f6;--card:#fff;--accent:#2f6f6a}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);overflow-x:hidden;
font:16px/1.62 -apple-system,"PingFang SC","Songti SC",serif}}
.wrap{{max-width:1280px;margin:0 auto;padding:28px 24px 64px}}
h1{{font-size:30px;line-height:1.25;margin:0 0 6px}}
.sub{{color:var(--mute);font-size:14px;margin-bottom:22px}}
.stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:18px 0 26px}}
.stat{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px}}
.stat b{{display:block;font-size:24px;line-height:1.1}}
.stat span{{font-size:12px;color:var(--mute)}}
h2{{font-size:20px;margin:34px 0 12px;padding-bottom:6px;border-bottom:2px solid var(--ink)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,minmax(0,1fr)));gap:16px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden;
display:flex;flex-direction:column}}
.card.adj{{border-style:dashed;background:#f6f4ef}}
.card header{{display:flex;justify-content:space-between;gap:8px;padding:8px 10px;
font-size:12px;border-bottom:1px solid var(--line)}}
.cid{{font-weight:700;font-variant-numeric:tabular-nums}}
.tag{{color:var(--accent)}}
.card img{{width:100%;height:auto;display:block;background:#eee}}
.meta{{padding:10px 12px;font-size:12.5px;color:#333}}
.meta p{{margin:0 0 6px}}
.meta b{{color:var(--mute);font-weight:600;margin-right:4px}}
.cap{{color:#111;font-size:12.5px;border-left:3px solid var(--accent);padding-left:8px}}
.note{{color:#7a5a2a}}
.tw{{overflow-x:auto;max-width:100%;margin-top:8px}}
.tw td:first-child,.tw th:first-child{{white-space:nowrap;overflow-wrap:normal;word-break:keep-all}}
table{{width:100%;min-width:520px;border-collapse:collapse;font-size:12.5px;background:var(--card)}}
th,td{{border:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top;
word-break:break-word;overflow-wrap:anywhere}}
th{{background:#efeee9;font-weight:600;white-space:nowrap}}
td.q{{color:#555;font-size:12px}}
.foot{{margin-top:36px;color:var(--mute);font-size:12px;border-top:1px solid var(--line);padding-top:14px}}
@media (max-width:520px){{
  .wrap{{padding:18px 14px 48px}} h1{{font-size:22px}} h2{{font-size:17px}}
  .stats{{grid-template-columns:repeat(2,1fr);gap:8px}}
  .stat b{{font-size:18px}} .grid{{grid-template-columns:minmax(0,1fr);gap:12px}}
  .meta{{font-size:12px}}
  .tw::before{{content:"表格可左右滑动查看完整列";display:block;font-size:11px;color:#8a8578;margin:2px 0 4px}}
}}
</style></head><body><div class="wrap">
<h1>大理白族服饰图鉴 · r13 节庆与工艺采集</h1>
<div class="sub">两条互不重叠路线：A 节庆场合 · B 工艺与材料。逐图登记作者/媒体/日期/原图注/村籍原文依据/授权状态；缺写缺。</div>
<div class="stats">
<div class="stat"><b>{n_a}</b><span>A 节庆（白族净新）</span></div>
<div class="stat"><b>{n_b}</b><span>B 工艺与材料（白族净新）</span></div>
<div class="stat"><b>{n_x}</b><span>非白族参照（单列）</span></div>
<div class="stat"><b>0</b><span>可发布（全部未授权）</span></div>
</div>
<div class="sub">本报告为单文件离线版：零外链、图片 base64 内嵌，断网可直接打开。所有图片仅存于 git 忽略目录，不推送、不联系机构。</div>

<h2>A · 节庆场合</h2>
<div class="grid">{''.join(items[:n_a])}</div>
<h2>B · 工艺与材料</h2>
<div class="grid">{''.join(items[n_a:n_a+n_b])}</div>
<h2>X · 非白族参照（单列，不计入白族净新）</h2>
<div class="grid">{''.join(items[n_a+n_b:])}</div>

<h2>材料证据（单列）</h2>
<div class="tw"><table><tr><th>ID</th><th>主题</th><th>层面</th><th>名目/色名/形制</th><th>对应图</th><th>缺项</th></tr>
{mat_rows}</table></div>

<h2>文献与报道依据</h2>
<div class="tw"><table><tr><th>ID</th><th>主题</th><th>要点</th><th>原文</th><th>来源</th></tr>
{lit_rows}</table></div>

<h2>来源与取样结果</h2>
<div class="tw"><table><tr><th>ID</th><th>来源</th><th>URL</th><th>发布</th><th>结果</th></tr>
{src_rows}</table></div>

<div class="foot">验收：1280px 与 390px 双视口离线打开；本文件不含任何 http(s) 外链。
采集日 {ACCESS_DATE}。图片授权状态均为「未授权·仅内部证据留档」。</div>
</div></body></html>"""
    (REPORT / 'atlas-r13-festival-craft.html').write_text(doc, encoding='utf-8')
    print('html', len(doc) // 1024, 'KB', REPORT / 'atlas-r13-festival-craft.html')


if __name__ == '__main__':
    main()
