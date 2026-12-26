# -*- coding: utf-8 -*-
import csv, os
ROOT = os.path.dirname(os.path.abspath(__file__))


def append(name, header, rows):
    p = os.path.join(ROOT, name)
    with open(p, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=header)
        for r in rows:
            w.writerow(r)


TP = [
 ("TP-33", "S21", "宾川县融媒体中心《火舞映古村 文脉润乡愁——萂村白族火把节》", "“扎制大火把颇有讲究”段",
  "扎制大火把颇有讲究，成型后需精心点缀。纸篾扎成的三层升斗寓意“连升三级”，五彩斑斓的火把梨、山楂、",
  "三层升斗（连升三级）", "节庆·火把节·器物", "宾川县大营镇萂村", "B",
  "“三层升斗／连升三级”是本轮唯一的层数寓意表述；原文此处被截断，引用按截断处标注，不补句"),
 ("TP-34", "S21", "同上", "“点燃火把前”与“狂欢正式开启”两段",
  "母亲们将孩子端午节系在手上的五彩线缠在火把上烧尽，背着襁褓中的婴儿绕火把三圈，再将滚过孩子身体的面团丢入火中，寓意祛邪避灾、保佑孩子健康成长",
  "抱婴绕火把三圈／五彩线／面团（儿童祛邪仪式）", "节庆·火把节·角色（抱小孩绕火把者）", "宾川县大营镇萂村", "B",
  "本轮唯一明确写出“抱小孩绕火把”动作与次数的文本，直接补 3 号缺口的第四类角色；同段还给出“木香粉—敬上一把—照穗”的完整链条"),
 ("TP-35", "S23", "人民网云南《云南大理：燃情八月 火把节点燃夏夜》", "图集【5】【7】图注与正文",
  "8月6日至7日，一年一度的火把节如约而至，云南省大理白族自治州大理市、云龙县、永平县等12个县市的各族群众共同欢度火把节",
  "云龙县的参与（族属未注）", "节庆·火把节（总）", "云龙县团结乡", "C",
  "只证明“云龙办了”，不证明“白族怎么穿”；团结乡为彝族乡，正文只称“各族群众”，不能倒推族属"),
]
append("text-passages.csv", ["tp_id", "family_id", "source", "locator", "quote", "topic", "cell",
                            "locality", "grade", "note"],
       [dict(zip(["tp_id", "family_id", "source", "locator", "quote", "topic", "cell",
                  "locality", "grade", "note"], t)) for t in TP])

SRC = [
 ("S21", "宾川县融媒体中心《火舞映古村 文脉润乡愁——萂村白族火把节》（腾讯新闻号）",
  "http://news.qq.com/rain/a/20260518A07RK500", "县级融媒", "县级", "媒体版权（内部研究用）", "2026-05-18",
  13, 6, "宾川唯一完整文本：白语“立灰锥”、三层升斗、木香粉、抱婴绕火把三圈；影像含木香实物"),
 ("S23", "人民网云南《云南大理：燃情八月 火把节点燃夏夜》（图集）",
  "http://yn.people.com.cn/n2/2026/0808/c372453-41662757-5.html", "中央级媒体", "中央",
  "媒体版权（内部研究用）", "2026-08-08", 9, 2, "12 县市联报；云龙团结乡两帧为夜间广角，仅作覆盖登记"),
]
append("sources.csv", ["family_id", "name", "url", "type", "level", "license", "published_at",
                       "images_found", "images_used", "note"],
       [dict(zip(["family_id", "name", "url", "type", "level", "license", "published_at",
                  "images_found", "images_used", "note"], s)) for s in SRC])

LIT = [
 ("L11", "宾川县融媒体中心", "火舞映古村 文脉润乡愁——萂村白族火把节", "腾讯新闻（宾川融媒号）", "2026",
  "http://news.qq.com/rain/a/20260518A07RK500", "县级融媒专题", "2 段（TP-33／TP-34）",
  "白语称“立灰锥”（意为立起一束火）、喜得贵子人家享有竖火把专属权利、新婚家庭全员参与、孩童备小火把与木香面、姑娘装饰火把、老爷爷奏洞经古乐、老奶奶念诵经文、母亲以五彩线缠火把烧尽并背婴绕三圈——本轮角色链条最完整的一段"),
 ("L12", "人民网云南（符皓）", "云南大理：燃情八月 火把节点燃夏夜", "人民网", "2026",
  "http://yn.people.com.cn/n2/2026/0808/c372453-41662757-5.html", "图集", "1 段（TP-35）",
  "12 县市同日联报的规模证据；云龙团结乡两帧说明“有活动”但无服饰信息"),
]
append("literature.csv", ["lit_id", "author", "title", "venue", "year", "url", "type", "passages", "relevance"],
       [dict(zip(["lit_id", "author", "title", "venue", "year", "url", "type", "passages", "relevance"], l))
        for l in LIT])
print("appended")
