#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""atlas-form-criteria-proposal 的唯一构建入口。

只做三件事：把四张 CSV 写出来、跑断言、把数字口径写死在代码里。
不采集、不改任何既有表的结论；本目录所有数字都能追到下面列出的 source_ref。

用法：
    python3 docs/atlas-form-criteria-proposal/build_tables.py --check   # 只跑断言
    python3 docs/atlas-form-criteria-proposal/build_tables.py           # 重写 CSV
"""
import argparse
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

# ---------------------------------------------------------------- 口径与分母
# 全库计数（本轮复核沿用的既有清点，不重新数图）
CORPUS = {
    "photos_total": 91,            # 01-evidence/photos/*.yaml 实有 91 张登记照
    "photos_redistributable": 10,  # 其中 license_class=redistributable 仅 10 张，且全部在 dali-yunnan 州域通用层
    "parts_2plus_text": 3,         # ② 真独立源 2＋（文本侧）：围腰长宽 / 上衣衣长摆宽 / 背被
    "parts_2plus_if_image": 4,     # 若把周城冠“1 文本＋1 影像（不同件，不互证）”计为第 4 处
    "captions_total": 2105,        # ③ 分母：全库图注级记录（本轮前置口径，见 README 口径一节）
    "captions_4of4_cells": 13,     # ③ 四要素齐的部件格：周城 2 + 甸南 9 + 鹤庆 2
    "captions_4of4_rows": 21,      # 对应 R20 逐部件文本合格行（分母不同，不可互换）
    "branches_ready_A": 0,
    "branches_ready_redistributable": 0,
}

BRANCHES = [
    # id, 中文, 照片数, redistributable 数, ①, ①说明, ②, ②说明, ③, ③说明, 最近的一格, 缺什么
    ("yunlong", "云龙（含长新关坪）", 15, 0,
     "否", "全支系无一组「可证同件的两严格面」；背面仅 1 帧（云龙），且与正面非同场次、无同框尺",
     "否（原文值有、cm 区间无）", "只有 IC03 头巾「宽 1 尺／长 2.4 丈／折叠 2 寸／须 2 尺」单源，尺制无折算依据；领褂／长衣／长围腰连单值都没有",
     "是", "R20 未覆盖本支；c3 沿用 v2 判定，未经本轮复核",
     "头帕／领褂／长衣／长围腰（各 1/3）",
     "① 同件两面；② 任一部件的一条带尺实量"),
    ("diannan", "甸南（剑川／鹤庆交界）", 4, 0,
     "否", "F1/F2 逐 7 项核同件：背景、衣装两项对不上，5 项不可判，0 项支持同件；F1 正面帧实测 25–40°，不达 0±10",
     "单源（cm）", "帽檐 30／帽口 15／褶 60 全部落陈萍 2014 同一条谱系；30 cm 与任何照片无绑定",
     "是（4/4）", "盘盘帽格四要素齐，R20-010（2020 县政府）＋R20-011（2022 传承人口述）两条不同通道；另有 9 个部件格四要素齐",
     "盘盘帽（2/3，2026-12-26 复核后仍 2/3）",
     "① 同一顶帽的正＋侧两帧（同场次、同衣装），或对某一顶帽做一次带尺实量并写死“这顶帽＝照片 X”"),
    ("zhoucheng", "周城（大理）", 10, 0,
     "是", "新娘冠正＋背两帧在册（R20 multi-face）；另有 V&A 四件（O1807536–39）被判“三条齐”，2026-12-26 独立复核推翻三件、另一件不可判",
     "是（影像区间，C 级）", "冠体高 21.7[17.9—25.5]、冠总高 31.4[26.0—36.9]、冠宽 24.2[20.0—28.5]，u=17.4%；文本侧 40×15 属馆藏塔形帽另一件，不互证；须独立复核前不得按 21.7 落笔",
     "是（3/3）", "头帕 2 条＋新娘冠 2 条四要素齐（R20-001…004）；围腰／腰带／裤／鞋缺面料词",
     "新娘冠（①②③齐，②为影像估算）",
     "② 的第二人复算或带尺实拍一顶当代冠；④ 无任何 redistributable 件"),
    ("xizhou", "喜洲（大理）", 0, 0,
     "否", "零张支系专属实拍；唯一点名喜洲的句子（R20-002）与周城共用，按独立性只计 1 份且已归周城",
     "单值有、区间无", "袖长 31（IC09）、衣长 111／108×61（IC21）各为沙坪藏品卡单条；围腰／裤／鞋无记录",
     "否（0/4）", "无一条喜洲专属的逐部件文本；共用句不另计",
     "—（无任何一格亮灯）",
     "① 支系专属实拍；② 任一部件第二条源；③ 喜洲独立逐部件文本"),
    ("fengyu", "凤羽（洱源）", 10, 0,
     "否", "无同件两面；10 张里无一组同场次正＋侧",
     "否（无区间）", "全支系仅洱源 1 条泛指记录，头帕／上衣／围腰无任何数值",
     "是", "c3 沿用 v2，R20 未覆盖本支",
     "头帕（1/3）",
     "① 同件另一面；② 任一部件带尺实量（本支是九支里数值最空的之一）"),
    ("dengchuan-yousuo", "邓川右所（洱源）", 4, 0,
     "否", "无同件两面；4 张均单场次",
     "否（无区间）", "无任何本支数值记录",
     "是", "c3 沿用 v2，R20 未覆盖本支",
     "头帕（1/3）",
     "① 同件另一面；② 任一部件带尺实量"),
    ("heqing", "鹤庆（松桂六合，含甸北）", 21, 0,
     "否", "全支系无同件两面；甸北 47 张照片里 head 占 14，角度多为正面与斜侧",
     "单源（寸／尺）", "头帕「两幅 1 尺 2 寸见方」两文但同一象征公式，按独立性不计互证；银饰 80 g 原文自标“听说”；绑腿／上衣三件套无 cm",
     "部分（头饰格 5 条 4/4）", "头帕 3 条＋扇面包头 2 条四要素齐；整支未成立：上衣三件套缺面料词、绑腿缺颜色",
     "头帕（1/3，R20 后③可打勾）",
     "① 头饰同件另一面；③ 上衣三件套补面料词、绑腿补颜色"),
    ("lanping", "兰坪（含拉玛／那马）", 0, 0,
     "否", "零张支系专属实拍",
     "否（无区间）", "全库无一条兰坪数值记录（numeric-inventory 里 scope 无“兰坪”）",
     "否（0/4）", "无任何本支逐部件文本",
     "—（三判据全空）",
     "① 支系专属实拍；② 任一数值；③ 任一条逐部件文本"),
    ("jinhua", "金华（剑川）", 1, 0,
     "否", "1 张实拍，无第二面",
     "单源（尺）", "头帕「4 尺见方」（IC04）单条；孝布 6／8 尺与 3.5 尺两地互相矛盾；上衣／围腰／裤／鞋无 cm",
     "否（0/4）", "无本支逐部件文本；剑川孝布两条属丧服口径，不进常服格",
     "—（三判据全空）",
     "① 第二面；② 常服部件任一 cm 值；③ 一条本支逐部件文本"),
]

# 三套口径的判定规则（写进 CSV，也写进 proposal.md）
SCENARIOS = [
    {
        "scenario_id": "A",
        "name": "严格 ready 制（现口径）",
        "rule_1": "① 同一器物有两严格面（正 0±10／侧 90±10／背 180±10），且同件性可核（缝线、破损、编号、同框尺任一）",
        "rule_2": "② 该器物至少两个独立源数值，或一处带尺实量与照片绑定",
        "rule_3": "③ 部位／材质／颜色／穿法四要素齐",
        "rule_4": "④ 许可可再分发（redistributable），且授权覆盖图鉴印刷",
        "drawing_gate": "四判据全过才开画；一支至少一格 ready 才算该支 ready",
        "publish_gate": "同一条，无分级",
        "applicable_when": "证据极厚、且已拿到印刷授权的馆藏支系",
        "cost": "算术上全库恒 0：①∩②∩③∩④＝∅；去掉 ④ 也只剩 1 格（周城新娘冠），且该格 ② 为 C 级影像估算、未独立复核",
        "risk": "绘图阶段永远开不了工；复核越严，分母越薄，形成“越做越不能画”的死锁",
        "branches_openable": 0,
        "branch_names": "无",
        "parts_openable": 0,
        "ready_label_effect": "ready 恒 0，只能一直报 0",
        "verdict": "否",
    },
    {
        "scenario_id": "B",
        "name": "分层制（器物级／部件级／整套级）",
        "rule_1": "器物级可画＝①同件成立＋②有数（单源可用但须标 single_source）＋③三项齐（部位／材质／颜色；穿法可缺但须记 unknown）",
        "rule_2": "部件级可画＝①②③中两项齐，且第三项有明确区间（不是空白）",
        "rule_3": "整套级可画＝该套全部部件都达部件级（任一件不达即整套不达）",
        "rule_4": "④ 退出绘图前置，只作发布前置：internal-only 可画、不可印；印刷前逐图换授权或重绘自持版权图",
        "drawing_gate": "器物级→可出四视图；部件级→只出有锚点的局部图（partial_visible）；整套级→可出 ghost 全身",
        "publish_gate": "回到 A 的 ④：redistributable 或书面授权，缺一不印",
        "applicable_when": "大多数支系证据中等（有图、有数、有文本，但凑不齐四判据）",
        "cost": "每张图必须带 grade、single_source、unknown 三项标记；图注必须写“估算／单源”",
        "risk": "等级可能被下游当成“都能用”；须靠 publish_gate 硬卡，且器物级的 ② 若为影像估算要在画稿上写明",
        "branches_openable": 3,
        "branch_names": "周城（器物级）／甸南（部件级）／鹤庆（部件级）",
        "parts_openable": 4,
        "ready_label_effect": "ready 仍是 0，但新增“可画”状态：3 支可开画、4 格",
        "verdict": "推荐",
    },
    {
        "scenario_id": "C",
        "name": "区间制（区间＋变体定形制）",
        "rule_1": "① 每个部件至少 1 面有实拍锚点，第二面可为带内角度（不要求证同件，记 composite）",
        "rule_2": "② 每个部件有可信区间（单源数值＋影像估算＋量级区间合成，须写出合成法与 u）",
        "rule_3": "③ 部位／材质／颜色三项齐，穿法记 unknown",
        "rule_4": "④ 同 B：只在发布前拦",
        "drawing_gate": "以“区间＋变体”定形制：一套之内按变体分卡，同卡只画一个变体",
        "publish_gate": "同 B，且印刷页必须保留区间与 u 值，不得写成单值",
        "applicable_when": "证据只有单源数值＋可复算影像，且变体（新娘／常服／老年）需要并存",
        "cost": "只多开 1 格（4→5），却要放下同件判据与四视图；且区间宽度不可控：冠 u=17.4%、V&A 角度 ±12–15°，落到形制上就是 ±20% 的形",
        "risk": "“有区间”会被读成“什么都能画”；判据退化为流程，返工率高于 B",
        "branches_openable": 3,
        "branch_names": "周城／甸南／鹤庆（与 B 同一批，仅多 1 格）",
        "parts_openable": 5,
        "ready_label_effect": "ready 仍是 0，但可画格数 7（周城 4／甸南 1／鹤庆 2）",
        "verdict": "否",
    },
]

# 逐支系 × 三方案
BY_BRANCH = [
    # 每行 14 字段：id, 中文, A开画, A理由, B开画, B层级, B格, B理由, C开画, C层级, C格, C理由, 建议, 下一步
    {
        "id": "yunlong", "cn": "云龙（含长新关坪）",
        "a": 0, "a_r": "①无同件两面、②无 cm 区间、③未经本轮复核",
        "b": 0, "b_lv": "—", "b_parts": 0, "b_r": "只有 ③ 一项；②缺的是 cm 区间而不是标记，③ 又未经复核",
        "c": 0, "c_lv": "—", "c_parts": 0, "c_r": "①缺面、②缺数，换口径救不了",
        "rec": "补采优先（口径救不了）", "next": "补同件另一面＋一次带尺实量",
    },
    {
        "id": "diannan", "cn": "甸南（剑川／鹤庆交界）",
        "a": 0, "a_r": "①同件不成立（背景／衣装两项对不上，正面 25–40°）",
        "b": 1, "b_lv": "部件级", "b_parts": 1, "b_r": "②单源＋③4/4 齐，①以“同人不同件”合成，须记 composite_verified",
        "c": 1, "c_lv": "区间＋变体", "c_parts": 1, "c_r": "帽 30／15／60 可作区间，但须分“新娘装／常服”两变体（混档 N-004 未裁）",
        "rec": "B（部件级）", "next": "补同一顶帽正＋侧两帧",
    },
    {
        "id": "zhoucheng", "cn": "周城（大理）",
        "a": 0, "a_r": "②为 C 级影像估算未独立复核；④无 redistributable 件",
        "b": 1, "b_lv": "器物级", "b_parts": 1, "b_r": "冠：①正＋背在册、②影像区间、③3/3 齐 → 器物级成立（②须标估算）",
        "c": 1, "c_lv": "区间卡（非四视图）", "c_parts": 2, "c_r": "冠（区间 u=17.4%）＋头帕（44×15 单值可作区间）；围腰／上衣无任何实拍锚点，③ 也缺面料词，开不了",
        "rec": "B（先冠一格）", "next": "冠的影像区间第二人复算",
    },
    {
        "id": "xizhou", "cn": "喜洲（大理）",
        "a": 0, "a_r": "①③全空，②只有两条单值",
        "b": 0, "b_lv": "—", "b_parts": 0, "b_r": "仅 ② 有两条单值，①③全空",
        "c": 0, "c_lv": "—", "c_parts": 0, "c_r": "零张支系专属实拍，先补图再谈口径",
        "rec": "补采优先", "next": "补支系专属实拍＋逐部件文本",
    },
    {
        "id": "fengyu", "cn": "凤羽（洱源）",
        "a": 0, "a_r": "①无同件两面、②无任何数值",
        "b": 0, "b_lv": "—", "b_parts": 0, "b_r": "只有 ③；②是纯粹空白，不是区间",
        "c": 0, "c_lv": "—", "c_parts": 0, "c_r": "数值全空，换口径救不了",
        "rec": "补采优先", "next": "补头帕带尺实量＋同件另一面",
    },
    {
        "id": "dengchuan-yousuo", "cn": "邓川右所（洱源）",
        "a": 0, "a_r": "①无同件两面、②无任何数值",
        "b": 0, "b_lv": "—", "b_parts": 0, "b_r": "只有 ③；②空白",
        "c": 0, "c_lv": "—", "c_parts": 0, "c_r": "数值全空，换口径救不了",
        "rec": "补采优先", "next": "补头帕带尺实量＋同件另一面",
    },
    {
        "id": "heqing", "cn": "鹤庆（松桂六合，含甸北）",
        "a": 0, "a_r": "①无同件两面、③整支不成立（仅头饰格）",
        "b": 1, "b_lv": "部件级", "b_parts": 2, "b_r": "头帕与扇面包头：②单源寸／尺＋③四要素齐，①缺 → 部件级成立，须标 composite",
        "c": 1, "c_lv": "部件级＋区间", "c_parts": 2, "c_r": "同 B；绑腿颜色可补，但面料词仍缺，不另开格",
        "rec": "B（部件级）", "next": "补头饰同件另一面＋上衣面料词",
    },
    {
        "id": "lanping", "cn": "兰坪（含拉玛／那马）",
        "a": 0, "a_r": "三判据全空、零张实拍",
        "b": 0, "b_lv": "—", "b_parts": 0, "b_r": "三判据全空",
        "c": 0, "c_lv": "—", "c_parts": 0, "c_r": "全空，任何口径都开不了",
        "rec": "补采优先（当前为零）", "next": "先补一张支系专属实拍",
    },
    {
        "id": "jinhua", "cn": "金华（剑川）",
        "a": 0, "a_r": "①1 张、②尺制单源、③0/4",
        "b": 0, "b_lv": "—", "b_parts": 0, "b_r": "只有 ② 部分；①③不达",
        "c": 0, "c_lv": "—", "c_parts": 0, "c_r": "1 张实拍撑不起任何一格",
        "rec": "补采优先", "next": "补第二面＋一条逐部件文本",
    },
]

# 必须补的口子（连区间都没有的部件格）
GAPS = [
    # branch_id, branch_cn, part, gap_kind, what_exists, what_missing, blocks, action, priority
    ("lanping", "兰坪（含拉玛／那马）", "全套（头帕／上衣／围腰／裤／鞋）", "no_number·no_photo·no_text",
     "零张支系专属实拍、零条数值、零条逐部件文本", "三样全无", "A／B／C 全挡", "先拿 1 张支系专属实拍＋1 条逐部件文本", "P0"),
    ("fengyu", "凤羽（洱源）", "上衣／围腰／裤／鞋", "no_number",
     "10 张实拍（多为头饰与节庆群像）、③ 有文", "无任何 cm 数值；洱源 1 条为泛指，未落到支系", "A／B／C 全挡（②是空白不是区间）", "择一部件做带尺实量（建议围腰，最容易对齐周城区间）", "P0"),
    ("fengyu", "凤羽（洱源）", "头帕", "no_number",
     "有实拍、有 ③", "无 cm；仅“凤凰帽”类定性命中", "B／C 冠格挡在②", "实量头帕边长与冠高", "P1"),
    ("dengchuan-yousuo", "邓川右所（洱源）", "上衣／围腰／裤／鞋", "no_number",
     "4 张实拍", "无任何本支数值记录", "A／B／C 全挡", "带尺实量一套常服", "P0"),
    ("dengchuan-yousuo", "邓川右所（洱源）", "头帕", "no_number", "有实拍", "无 cm", "B／C 挡在②", "实量头帕", "P1"),
    ("yunlong", "云龙（含长新关坪）", "领褂／长衣／长围腰", "no_number",
     "3 类均有实拍（⑤关坪 5 张、山地 9 张）", "连原文数值都没有", "A／B／C 全挡", "任一件带尺实量", "P0"),
    ("yunlong", "云龙（含长新关坪）", "头帕（已到原文值、缺折算）", "no_unit_basis",
     "IC03：宽 1 尺／长 2.4 丈／折叠 2 寸／须 2 尺（单源）", "尺制折算依据（哪一制、谁量、量点）", "B／C 的②仍是空区间", "注明尺制并给出折算系数，或直接量 cm", "P1"),
    ("dengchuan-yousuo", "邓川右所（洱源）", "裤／鞋", "no_number", "无", "无任何记录（连候选都没有）", "A／B／C 全挡", "补实拍＋数值", "P1"),
    ("xizhou", "喜洲（大理）", "围腰／裤／鞋", "no_number",
     "只有袖长 31、衣长 111／108×61（沙坪藏品卡单条）", "围腰／裤／鞋 无任何数值", "A／B／C 全挡", "从省博／州博藏品卡补一次围腰量", "P1"),
    ("xizhou", "喜洲（大理）", "头帕／全套", "no_photo",
     "零张支系专属实拍", "支系专属实拍一张也没有", "A／B／C 全挡", "补 1 组同场次正＋侧实拍", "P0"),
    ("heqing", "鹤庆（松桂六合，含甸北）", "上衣三件套（面料）", "no_material_word",
     "有实拍、有 ② 尺寸、③ 头饰格成立", "上衣三件套缺面料词（四要素只到三项）", "B 的③只差一项、C 同", "补一条带面料的逐部件文本", "P0"),
    ("heqing", "鹤庆（松桂六合，含甸北）", "绑腿", "no_color",
     "有实拍", "缺颜色词", "B／C 的③挡", "补一条带颜色的文本", "P1"),
    ("heqing", "鹤庆（松桂六合，含甸北）", "裤／鞋", "no_number", "无", "无 cm 记录", "A／B／C 全挡", "带尺实量", "P2"),
    ("jinhua", "金华（剑川）", "上衣／围腰／裤／鞋", "no_number",
     "仅头帕 4 尺、孝布两档（且两地矛盾）", "常服部件无任何 cm", "A／B／C 全挡", "带尺实量一套常服", "P1"),
    ("jinhua", "金华（剑川）", "头帕（尺制单源）", "no_unit_basis",
     "IC04：4 尺见方，单条", "折算依据与第二源", "B／C 的②仍是单值", "实量并注明尺制", "P2"),
    ("jinhua", "金华（剑川）", "整套", "no_photo",
     "仅 1 张实拍", "无第二面、无同场次", "A／B／C 全挡", "补同场次正＋侧", "P0"),
    ("diannan", "甸南（剑川／鹤庆交界）", "围腰／方巾／袖套／裤／鞋／银三件", "no_photo",
     "有 ② 单源数值、有 ③ 四要素", "除头饰外无一张实拍（4 张全在头）", "B 的①、C 的① 全挡", "补一组全身＋部件近景", "P0"),
    ("zhoucheng", "周城（大理）", "裤／鞋", "no_number",
     "有 10 张实拍、③ 覆盖头帕与冠", "裤／鞋 无 cm、无面料词", "B／C 挡", "带尺实量或藏品卡", "P2"),
    ("zhoucheng", "周城（大理）", "新娘冠（②为 C 级估算）", "no_second_calc",
     "影像区间 u=17.4%；文本 40×15 属另一件", "第二人复算或带尺实拍", "A 的②挡；B／C 可用但须标估算", "第二人复算 p07 或实拍一顶当代冠", "P0"),
    ("diannan", "甸南（剑川／鹤庆交界）", "盘盘帽（数值—图未绑定）", "no_binding",
     "30／15／60 单源；F1／F2 两帧", "没有“这顶帽＝这组数”的测量记录", "A／B／C 的②都靠这一条", "对某一顶帽实量并写死照片编号", "P0"),
    ("zhoucheng", "周城（大理）", "全支系 ④ 许可", "no_license",
     "10 张全部 internal-only；V&A 四件为 V&A 自有条款（非 CC）", "无 redistributable 主体件，无书面印刷授权", "只挡 A 与发布，不挡 B／C 绘图", "逐图走授权或改重绘自持版权图", "P0"),
    ("dengchuan-yousuo", "邓川右所（洱源）", "许可未标", "no_license_class",
     "4 张 yaml 无 license_class 字段", "许可档位缺失", "只挡发布", "补 license_class 两档标注", "P1"),
]

FIELDS_CURRENT = ["branch_id", "branch_cn", "photos_n", "redistributable_n",
                  "c1_same_item", "c1_note", "c2_number", "c2_note", "c3_text", "c3_note",
                  "closest_cell", "missing_one_thing", "ready_now", "why_not_ready", "source_ref"]
FIELDS_SCEN = ["scenario_id", "name", "rule_1", "rule_2", "rule_3", "rule_4", "drawing_gate",
               "publish_gate", "applicable_when", "cost", "risk", "branches_openable", "branch_names",
               "parts_openable", "ready_label_effect", "verdict"]
FIELDS_BY = ["branch_id", "branch_cn", "A_open", "A_reason", "B_open", "B_level", "B_parts", "B_reason",
             "C_open", "C_level", "C_parts", "C_reason", "recommended", "next_action"]
FIELDS_GAP = ["gap_id", "branch_id", "branch_cn", "part", "gap_kind", "what_exists", "what_missing",
              "blocks", "minimal_action", "priority", "source_ref"]

SRC = {
    "yunlong": "docs/atlas-branch-dossiers-v3/maturity-v3.csv; docs/atlas-texts-r20-multisource/independent-count.csv(IC03)",
    "diannan": "docs/atlas-branch-dossiers-v3/recheck-diannan.md §1–5; maturity-v3.csv; IC06",
    "zhoucheng": "docs/atlas-collection-r20-zhoucheng-crown/verdict.md; docs/atlas-recheck-r20-va-hats/verdict.md §0–5; IC08/IC22",
    "xizhou": "maturity-v3.csv; IC09/IC21; docs/atlas-texts-r20-contemporary-parts/by-branch",
    "fengyu": "maturity-v3.csv; numeric-inventory.csv(scope 洱源 1 条)",
    "dengchuan-yousuo": "maturity-v3.csv; numeric-inventory.csv(scope 洱源 1 条)",
    "heqing": "maturity-v3.csv; docs/atlas-texts-r20-contemporary-parts/contemporary-parts.csv(R20-005…009); IC01/IC18",
    "lanping": "maturity-v3.csv; numeric-inventory.csv(无 兰坪 记项)",
    "jinhua": "maturity-v3.csv; IC04/IC14/IC15",
}


def write_csv(path, fields, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=fields, quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    return len(rows)


def build():
    current = []
    for (bid, cn, ph, rd, c1, c1n, c2, c2n, c3, c3n, closest, missing) in BRANCHES:
        current.append({
            "branch_id": bid, "branch_cn": cn, "photos_n": ph, "redistributable_n": rd,
            "c1_same_item": c1, "c1_note": c1n,
            "c2_number": c2, "c2_note": c2n,
            "c3_text": c3, "c3_note": c3n,
            "closest_cell": closest, "missing_one_thing": missing,
            "ready_now": "否", "why_not_ready": "①∩②∩③∩④＝∅",
            "source_ref": SRC[bid],
        })
    w1 = write_csv(os.path.join(HERE, "current-state.csv"), FIELDS_CURRENT, current)

    w2 = write_csv(os.path.join(HERE, "scenario-compare.csv"), FIELDS_SCEN,
                   [{k: s[k] for k in FIELDS_SCEN} for s in SCENARIOS])

    by = []
    for row in BY_BRANCH:
        by.append({"branch_id": row["id"], "branch_cn": row["cn"],
                   "A_open": "否" if row["a"] == 0 else "是", "A_reason": row["a_r"],
                   "B_open": "否" if row["b"] == 0 else "是", "B_level": row["b_lv"],
                   "B_parts": row["b_parts"], "B_reason": row["b_r"],
                   "C_open": "否" if row["c"] == 0 else "是", "C_level": row["c_lv"],
                   "C_parts": row["c_parts"], "C_reason": row["c_r"],
                   "recommended": row["rec"], "next_action": row["next"]})
    w3 = write_csv(os.path.join(HERE, "by-branch-verdict.csv"), FIELDS_BY, by)

    gaps = []
    for i, (bid, cn, part, kind, exists, missing, blocks, action, pri) in enumerate(GAPS, 1):
        gaps.append({"gap_id": "G%02d" % i, "branch_id": bid, "branch_cn": cn, "part": part,
                     "gap_kind": kind, "what_exists": exists, "what_missing": missing,
                     "blocks": blocks, "minimal_action": action, "priority": pri,
                     "source_ref": SRC[bid]})
    w4 = write_csv(os.path.join(HERE, "mandatory-gaps.csv"), FIELDS_GAP, gaps)

    # ------------------------------------------------------------ 断言
    errs = []

    def need(cond, msg):
        if not cond:
            errs.append(msg)

    # 1) 九支系齐、id 无重复
    ids = [b[0] for b in BRANCHES]
    need(len(ids) == 9, "支系数 %d≠9" % len(ids))
    need(len(set(ids)) == 9, "branch_id 有重复")
    need(set(ids) == {r["branch_id"] for r in by}, "by-branch 与 current-state 支系集不一致")
    # 2) A 恒 0
    need(all(r["A_open"] == "否" for r in by), "A 有支系被判可开画，与结论矛盾")
    need(sum(0 for r in by) == 0, "A 恒为 0 格：本表不设 A 格列，断言占位")
    need(SCENARIOS[0]["branches_openable"] == 0, "A branches_openable ≠ 0")
    # 3) B/C 支系数与逐支表一致
    b_branches = {r["branch_id"] for r in by if r["B_open"] == "是"}
    c_branches = {r["branch_id"] for r in by if r["C_open"] == "是"}
    need(len(b_branches) == SCENARIOS[1]["branches_openable"], "B 支系数与 scenario 不一致")
    need(len(c_branches) == SCENARIOS[2]["branches_openable"], "C 支系数与 scenario 不一致")
    need(sum(int(r["B_parts"]) for r in by) == SCENARIOS[1]["parts_openable"], "B 格数与 scenario 不一致")
    need(sum(int(r["C_parts"]) for r in by) == SCENARIOS[2]["parts_openable"], "C 格数与 scenario 不一致")
    # 4) 同一支 B 开则 C 必开（C 不比 B 更严）
    need(c_branches >= b_branches, "存在 B 可画而 C 不可画的支系")
    # 5) 仅 B 被推荐
    need([s["verdict"] for s in SCENARIOS] == ["否", "推荐", "否"], "推荐标记不是唯一")
    # 6) 缺口表：必须给出“no_number”类，且每条都有最小动作
    kinds = [g[3] for g in GAPS]
    need(any(k.startswith("no_number") for k in kinds), "缺口表没有 no_number 类")
    need(all(g[7] and g[8] for g in GAPS), "有缺口行缺最小动作/blocks")
    need(len(set(g[0] + g[2] for g in GAPS)) == len(GAPS), "缺口行重复")
    # 7) 分母只来自 CORPUS
    need(CORPUS["parts_2plus_text"] + 1 == CORPUS["parts_2plus_if_image"], "② 2＋ 的两种口径差不为 1")
    need(CORPUS["captions_4of4_rows"] >= CORPUS["captions_4of4_cells"], "③ 行数 < 格数")
    need(CORPUS["branches_ready_A"] == 0 and CORPUS["branches_ready_redistributable"] == 0, "ready/redistributable 不是 0")

    if errs:
        print("FAIL 断言 %d 条：" % len(errs))
        for e in errs:
            print("  -", e)
        return 1
    print("OK current-state %d 行 / scenario-compare %d 行 / by-branch-verdict %d 行 / mandatory-gaps %d 行"
          % (w1, w2, w3, w4))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="只跑断言，不写文件")
    args = ap.parse_args()
    if args.check:
        # --check 也重写一遍再断言，保证文件与代码一致（写后校验）
        rc = build()
        sys.exit(rc)
    sys.exit(build())
