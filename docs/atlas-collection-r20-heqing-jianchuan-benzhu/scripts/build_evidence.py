#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build all CSV ledgers for the 鹤庆/剑川 本主 巡境 round from harvested candidates."""
import csv, hashlib, json, os, shutil
from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAND = os.path.join(BASE, "candidates")
INC = os.path.join(BASE, "included")
os.makedirs(INC, exist_ok=True)

meta = {}
for line in open(os.path.join(BASE, "candidates.jsonl"), encoding="utf-8"):
    r = json.loads(line)
    if r.get("status") == "ok":
        meta[os.path.splitext(r["file"])[0]] = r

hash_rows = {os.path.splitext(r["file"])[0]: r for r in csv.DictReader(open(os.path.join(BASE, "hashes.csv"), encoding="utf-8"))}

R = "public-web-research-only"

# code, file, county, township, village, occasion, subject, view, parts[, grade, note, artifact_tags, role_tags, caption_override]
SEL = [
    # ---------------- 剑川 · 二月八太子会（金华镇古城） ----------------
    ("JC-01", "P08-01", "剑川县", "金华镇", "剑川古城", "二月八太子会·巡游（太子游四门）",
     "巡游队伍沿街行进", "街面平视", "唢呐队、执旗者、盛装群众、沿街店铺、彩旗杆", "B",
     "队伍成列沿石板街行进，队首在画面右侧，队尾没入人群", "彩旗·唢呐·队伍", "唢呐手·执旗者", "“太子”启程"),
    ("JC-02", "P08-02", "剑川县", "金华镇", "剑川古城", "二月八太子会·巡游（太子游四门）",
     "队首唢呐与彩旗", "街面平视近景", "两支长杆唢呐（缠红绸）、黄红条旗、前方队伍", "B",
     "唢呐手吹奏姿态清晰，长杆唢呐缠红绸", "长杆唢呐·缠红绸·黄红条旗", "唢呐手", "“太子”启程"),
    ("JC-03", "P08-03", "剑川县", "金华镇", "剑川古城", "二月八太子会·彩扎仪仗",
     "童男童女扮戏装", "中景", "寿星面具童子、红官服童子、彩扎头饰、后随队伍", "B",
     "角色装束为本轮最完整的一帧：面具与官服同框", "戏装·面具·彩扎", "童男·童女", "“福寿双全”"),
    ("JC-04", "P08-04", "剑川县", "金华镇", "剑川古城", "二月八太子会·彩扎仪仗",
     "纸扎麒麟（兽灯）", "中景", "纸扎兽形灯彩、彩球、执抬者手部", "B",
     "兽灯腹部中空可点灯，前有人执柄", "纸扎兽灯·彩球", "抬灯者", "“福寿双全”"),
    ("JC-05", "P08-05", "剑川县", "金华镇", "剑川古城", "二月八太子会·舞龙",
     "龙队过古楼", "街面平视", "布龙身、龙珠、古楼门洞、观众", "B",
     "龙身九节以上，龙珠在前", "布龙·龙珠", "舞龙队", "双狮腾跃"),
    ("JC-06", "P08-07", "剑川县", "金华镇", "剑川古城", "二月八太子会·念佛会",
     "斋奶击木鱼与钹", "近景", "木鱼、小钹、蓝布斜襟上衣、黑绒绣花围腰", "B",
     "手部动作与法器清楚，可判岗位", "木鱼·钹", "斋奶（念佛会）", "祈福纳祥"),
    ("JC-07", "P08-08", "剑川县", "金华镇", "剑川古城", "二月八太子会·花车",
     "花车上的童女", "中景", "纸扎花车、撑伞、童女戏装、随行成人", "B",
     "花车顶有纸扎花，童女立其中", "花车·纸扎花·伞", "童女", "童颜太子"),
    ("JC-08", "P08-09", "剑川县", "金华镇", "剑川古城", "二月八太子会·花车",
     "花车上的童男", "中景", "纸扎花团、童男戏装、随行成人", "B",
     "与 JC-07 同一列车队，另一辆", "花车·纸扎花", "童男", "童颜太子"),
    ("JC-09", "P08-10", "剑川县", "金华镇", "剑川古城", "二月八太子会·文艺汇演",
     "霸王鞭舞队", "广场全景", "霸王鞭（钱鞭）、白族盛装、队列", "B",
     "鞭身带铜钱串，击节成列", "霸王鞭", "霸王鞭舞队", "文艺汇演"),
    ("JC-10", "P09-02", "剑川县", "金华镇", "剑川古城", "二月八太子会·行像",
     "太子行像（布扎油漆）", "近景", "行像面部、龛内红绸、抬架", "B",
     "行像为布扎油漆制成，坐于龛中", "太子行像·龛", "抬像者", "剑川白族信奉的“太子”"),
    ("JC-11", "P09-04", "剑川县", "金华镇", "剑川古城", "二月八太子会·献供",
     "妇女捧供盘", "近景", "三只红漆木盘，盛面饼、水果、花", "B",
     "供盘形制与内容清楚，可作物料", "供盘·面饼·果品", "献供妇女", "太子会上的祭祀"),
    ("JC-12", "P09-06", "剑川县", "沙溪镇", "沙溪古镇", "二月八太子会·沙溪（太子骑马巡街）",
     "太子骑马巡街", "街面平视", "马、红衣“太子”童子、两侧扶行者、旗幡", "B",
     "沙溪与金华坝分别办会，此为沙溪一场", "旗幡·马", "太子（童子）·扶行者", "沙溪古镇的太子会"),
    ("JC-13", "P09-01", "剑川县", "金华镇", "剑川古城", "二月八太子会·会场",
     "古城门楼下聚集的人群", "广角平视", "城楼、门洞、人群、摊位", "C",
     "只记会场与人群，不作为仪仗证据", "—", "群众", "剑川古城太子会"),
    # ---------------- 鹤庆 · 辛屯天子庙会 ----------------
    ("HQ-01", "P13-57", "鹤庆县", "辛屯镇", "逢密村（天子庙／青玄洞）", "正月十五天子庙会",
     "天子庙洞口崖壁与赶会人群", "仰视中景", "岩壁、庙檐、石阶、人群", "B",
     "洞口在岩壁下，前沿石阶即会场", "—", "赶会群众", "大理鹤庆天子庙洞外景（组图）"),
    ("HQ-02", "P13-58", "鹤庆县", "辛屯镇", "逢密村（天子庙／青玄洞）", "正月十五天子庙会",
     "“天子宫”匾额与殿前敬香", "平视中景", "匾额“天子宫”、殿门、香炉、敬香者", "B",
     "匾额可辨“天子宫”三字，是本轮鹤庆唯一可读的庙名文字", "匾额·香炉", "敬香者", "天子庙会现场"),
    ("HQ-03", "P13-59", "鹤庆县", "辛屯镇", "逢密村（天子庙／青玄洞）", "正月十五天子庙会",
     "殿前人群与供桌", "平视中景", "供桌、香烛、人群、幡帐", "B",
     "供桌陈设可见，人群为赶会者", "供桌·香烛", "敬香者", "天子庙会现场"),
    ("HQ-04", "P13-60", "鹤庆县", "辛屯镇", "逢密村（天子庙／青玄洞）", "正月十五天子庙会·物资交流",
     "庙会集市摊区", "俯视全景", "摊棚、货摊、人流", "C",
     "对应县融媒“已演变为物资交流大会”的表述", "—", "摊贩·赶会群众", "庙会集市"),
    ("HQ-05", "P13-61", "鹤庆县", "辛屯镇", "逢密村（天子庙／青玄洞）", "正月十五天子庙会·物资交流",
     "松林中的摊棚与人群", "中景", "松林、彩条布棚、摊主", "C",
     "会场设在松园内，与旧志“会场在广阔的松园之内”相合", "—", "摊贩·赶会群众", "庙会集市"),
    ("HQ-06", "P02-33", "鹤庆县", "辛屯镇", "逢密村（天子庙／青玄洞）", "正月十五天子庙会·朝山",
     "庙门前的香客与标语", "平视中景", "庙门红柱、横幅“各族人民同呼吸 共命运”、持香老妇、藏族装束香客", "C",
     "题注在 4-2／4-3 之间，图序与题注有一图位移，故只记到章级", "横幅标语·香", "香客", "第四章《庙会》组图（4-2《前去赶天子庙会的人们》／4-3《标语》）"),
    ("HQ-07", "P02-37", "鹤庆县", "金墩乡", "西山村（西山庙）", "正月十八西山庙会",
     "松林中对歌与围观人群", "中景", "松林、盛装男女、坐地听唱者", "C",
     "题注在 4-6／4-7 之间，只记到章级；场合按图注“西山庙会”", "—", "对歌者·听唱者", "第四章《庙会》组图（4-6《对歌的妇女》／4-7《山林情歌》）"),
]

UB = [
    ("JC-13", "只记会场，不作仪仗证据"),
]

fields = ["code", "page_id", "file", "local_path", "county", "township", "village", "occasion",
          "subject", "view", "parts_visible", "original_caption", "artifact_tags", "role_tags",
          "evidence_grade", "page_title", "channel", "author", "publish_date", "page_url",
          "media_url", "sha256", "dhash", "pixels", "strict", "publishable", "rights",
          "rights_note", "source_family", "note"]

AUTHOR = {
    "P08": ("云南省纪委省监委网站【纪检人·镜头】", "云南省纪委省监委", "2017-03-18"),
    "P09": ("新浪旅游（云南旅游）", "新浪旅游", "2016-03-16"),
    "P13": ("昆明信息港《初一到十五，天天都有戏》", "昆明信息港／大理广播电视台", "2023-01-20"),
    "P02": ("图虫《乡恋乡愁》（木公平 by HUAWEI mate 9）", "图虫", "2025-02-17"),
}

out = []
for s in SEL:
    code, f, county, tw, vil, occ, subj, view, parts, grade, note, atags, rtags, cap = s
    m = meta[f]
    src = os.path.join(CAND, f + ".jpg")
    dst = os.path.join(INC, code + ".jpg")
    shutil.copyfile(src, dst)
    h = hashlib.sha256(open(src, "rb").read()).hexdigest()
    with Image.open(src) as im:
        w, ht = im.size
    title, channel, adate = AUTHOR[m["page_id"]]
    out.append({
        "code": code, "page_id": m["page_id"], "file": f, "local_path": f"included/{code}.jpg",
        "county": county, "township": tw, "village": vil, "occasion": occ, "subject": subj,
        "view": view, "parts_visible": parts, "original_caption": cap,
        "artifact_tags": atags, "role_tags": rtags, "evidence_grade": grade,
        "page_title": title, "channel": channel, "author": "", "publish_date": adate,
        "page_url": m["url"], "media_url": m["media_url"], "sha256": h,
        "dhash": hash_rows.get(f, {}).get("dhash64", ""), "pixels": f"{w}×{ht}",
        "strict": 0, "publishable": 0, "rights": R,
        "rights_note": "公开网页可见图像，未获授权，仅限离线研究与图录索引，不转载、不商用",
        "source_family": m["page_id"], "note": note,
    })

with open(os.path.join(BASE, "evidence.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fields)
    w.writeheader()
    for r in out:
        w.writerow(r)
print("evidence", len(out))
