# -*- coding: utf-8 -*-
"""从库内 raw 快照逐字抽取原文，生成 quotes-raw.md（避免手抄失真）"""
import os, re, json

ROOT = "/Users/louis/orca/workspaces/march-dali-costume/jinhua-lane-overseas"
OUT = os.path.join(ROOT, "docs/atlas-collection-r20-diannan-layering-conflict")

def read(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return f.read()

s004 = read("01-evidence/raw/S004/text.md")
s026 = read("01-evidence/raw/S026/minwang-costume.txt")
s035 = read("01-evidence/raw/S018/km-art-exhibition.txt")
s018 = read("01-evidence/raw/S018/163-diannan.txt")
sina = read("docs/atlas-collection-r20-diannan-layering-conflict/raw/S-R20LC-01/sina-finance.txt")

def grab(text, start, end):
    i = text.find(start)
    assert i >= 0, start
    j = text.find(end, i)
    assert j >= 0, end
    return text[i:j + len(end)]

# ---------- 抽取 ----------
q = {}

# S004 2.2 甸南新娘装
q["S004_head"] = grab(s004, "甸南新娘装做工精细", "十多个部分组成。")
q["S004_upper"] = grab(s004, "甸南新娘装服饰的上衣由", "给人以端庄典雅之感。")
# S004 2.1 甸南青年女子上衣（对照：日常只有两件）
q["S004_daily"] = grab(s004, "她们的衣服由衬衣、坎肩和围腰构成", "衣领为方型。")

# S026 甸南新娘
q["S026_head"] = grab(s026, "还有饰繁多彩的鹤庆甸南新娘服", "首饰等部分构成。")
q["S026_upper"] = grab(s026, "新娘的上衣由衬衣、长衣、坎肩三部分所组成。", "钮扣是空心圆形用银制做而成。")

# S035 展签（昆明信息港转录）
q["S035_intro"] = grab(s035, "白族服饰饰种类繁多", "洋溢着灵动之美。")
q["S035_expo"] = grab(s035, "为进一步感受白族服饰之美", "充满了浓郁的生活气息，洋溢着灵动之美。"[:0] or "六个部分")
q["S035_label"] = grab(s035, "头戴黑色金绒盘盘帽", "脚着红色缎面绣花尖绑鞋。")

# S018N 媒体（网易号·大理文旅融媒）
q["S018_10"] = grab(s018, "传统的甸南新娘装形制繁复", "还有着防寒保暖的作用。")
q["S018_3part"] = grab(s018, "如今的新娘装主要由帽子", "分为衬衣、长衣、坎肩三大部分。")
q["S018_shirt"] = grab(s018, "衬衣款式与一般白族服饰相似", "形成鲜明的层次感；")
q["S018_color"] = grab(s018, "甸南新娘装在色彩搭配上较为讲究", "打破单色坎肩的沉闷感。")
q["S018_sleeve"] = grab(s018, "值得一提的是新娘装的袖子", "上绣金色、粉色、桃红等颜色的纹样。")

# 新增增援源（新浪财经转载大理发布 2026-07-21）
q["SINA_upper"] = grab(sina, "洱源、鹤庆一带白族服饰色彩以冷色调为主", "侧胸骨链等。")

for k, v in q.items():
    print(k, len(v), v[:60].replace("\n", " "))

with open(os.path.join(OUT, "_quotes_extracted.json"), "w", encoding="utf-8") as f:
    json.dump(q, f, ensure_ascii=False, indent=1)
print("ok")
