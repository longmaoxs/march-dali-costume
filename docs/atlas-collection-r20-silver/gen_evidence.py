#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""r20 银饰专项：影像台账 + 去重 + 净新增 + 复核清单。

影像存放于 evidence/cache/atlas-collection-r20-silver/images/（.gitignore 已忽略
evidence/cache），仓库只提交元数据与哈希。
基线两套：
  B1 = atlas-index-v2b/docs/atlas-index-v2b/image-ledger.csv（1256 条，含 sha256_recomputed / dhash64_recomputed）
  B2 = atlas-texts-r8/docs/atlas-collection-r20-textile-objects/evidence.csv（6 条，含 sha256 / dhash64）
判定：sha256 相同 → 重复；dhash64 汉明距离 ≤6 → 重复候选，需人工看。
"""
import csv, hashlib, os, sys
from PIL import Image

ROOT = "/Users/louis/orca/workspaces/march-dali-costume"
OUT = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(ROOT, "atlas-r20-nianhua/evidence/cache/atlas-collection-r20-silver/images")
B1 = os.path.join(ROOT, "atlas-index-r2/docs/atlas-index-v2b/image-ledger.csv")
B2 = os.path.join(ROOT, "atlas-texts-r8/docs/atlas-collection-r20-textile-objects/evidence.csv")

def dhash64(p):
    im = Image.open(p).convert('L').resize((9, 8), Image.LANCZOS)
    px = list(im.getdata()); bits = 0; k = 0
    for r in range(8):
        for c in range(8):
            if px[r*9+c] > px[r*9+c+1]:
                bits |= 1 << k
            k += 1
    return format(bits, '016x')

def ham(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count('1')

# ---- 影像元数据（全部字段来自对应来源页著录或本轮自摄/自存说明）
EV = [
 # file, title, subject, ethnicity, place, holder, date, dims, material, rights, license, theme, grade, note
 ("M01_qilin_baijiasuo.png","麒麟送子百家锁","百家锁（儿童颈饰）","汉族","云南大理","云南民族博物馆",
  "清代（馆藏页未标年代）","长38厘米 宽7厘米 重78克","银质","云南民族博物馆藏品页","馆藏页/未授权",
  "项饰·长命锁","B","同城汉族件，只作大理儿童银锁旁证，不得标为白族"),
 ("M02_jinyu_baijiasuo.png","金玉满堂百家锁","百家锁（金鱼形）","汉族","云南大理","云南民族博物馆",
  "清代（馆藏页未标年代）","长30厘米 重69克","银质","云南民族博物馆藏品页","馆藏页/未授权",
  "项饰·长命锁","B","与 M01 同馆同地，两件构成大理百家锁的形制序列"),
 ("M03_yinzhenxiantong_gualian.png","银针线筒挂链","针线筒挂链（针筒＋挖耳＋牙签＋锥子）","彝族","云南楚雄",
  "云南民族博物馆","清代（馆藏页未标年代）","长52厘米 重135克","银质","云南民族博物馆藏品页","馆藏页/未授权",
  "须链·银三件","B","与白族三须同构，是“针筒+挖耳+牙签”最完整的实物对照"),
 ("M04_hulu_sizhong_gualian.png","葫芦纹四重银挂链","四重银花挂链（坠挖耳、牙签、锥子）","蒙古族","云南通海",
  "云南民族博物馆","清代（馆藏页未标年代）","长60厘米 宽10厘米 重328克","银质","云南民族博物馆藏品页","馆藏页/未授权",
  "银花/须链","B","“银花”唯一馆藏著录；四重银花＋三件实用坠，可作白族挂链的形制对照"),
 ("M05_zhutong_yinxiangquan.png","坠刻纹竹筒银项圈","项圈（垂料珠、竹筒）","傈僳族","云南腾冲",
  "云南民族博物馆","清代（馆藏页未标年代）","直径16厘米 全长43厘米 重261克","竹、银质","云南民族博物馆藏品页","馆藏页/未授权",
  "项饰","B","白族项圈无实物，仅作项圈形制对照"),
 ("M06_yintoucha.png","银头插","头插（成对）","怒族","云南贡山","云南民族博物馆","清代（馆藏页未标年代）",
  "全长83厘米 重174克","银质","云南民族博物馆藏品页","馆藏页/未授权","发饰","B",
  "长簪类唯一的馆藏实物；“成对使用、缨穗垂于另一侧”可作白族冠针／银簪的形制参照"),
 ("M07_hudie_falang_gualian.png","蝴蝶形珐琅彩银挂链","蝴蝶形挂链（暗八仙链身）","彝族","云南武定",
  "云南民族博物馆","清代（馆藏页未标年代）","长47厘米 宽8厘米 重145克","银质（珐琅彩）",
  "云南民族博物馆藏品页","馆藏页/未授权","服饰银件·八仙","B",
  "暗八仙链身的唯一实物；白族“八仙”“蝴蝶”只有名目，无实物"),
 ("M08_taiyangwen_gualian.png","太阳纹银挂链","太阳纹银牌挂链（坠鱼铃）","哈尼族","云南红河",
  "云南民族博物馆","清代（馆藏页未标年代）","长45厘米 直径12厘米 重267克","银质",
  "云南民族博物馆藏品页","馆藏页/未授权","须链","B","银币入饰的唯一著录，可与白族银泡工艺对照"),
 ("M10_xinhua_yinhu.jpg","银壶与银杯（原图无说明）","银壶、银杯","白族（新华村匠作，推断）","云南鹤庆",
  "云南民族文化音像出版社","2021-06-07","本图未著录","银质","云南民族文化音像出版社网页","媒体图/未授权",
  "工艺成品","B","原图无说明文字，“新华村匠作”为据文章来源推断，不标作者、不标器名"),
 ("C02_diannan_sanxu.jpeg","甸南白族妇女（三人）","三须银链、耳饰、手镯的佩戴实况","白族","云南鹤庆·金墩乡甸南",
  "文旅头条（原载大理文旅）","2022-05-28","800×800","—","文旅头条网页","媒体图/未授权",
  "佩戴实况","B","可见胸前并排银链、耳饰与腕饰；不标人物姓名"),
 ("C04_diannan_sanxu2.jpeg","甸南白族妇女与新娘","三须、帽花、耳饰的佩戴实况","白族","云南鹤庆·金墩乡甸南",
  "文旅头条（原载大理文旅）","2022-05-28","800×1205","—","文旅头条网页","媒体图/未授权",
  "佩戴实况","B","右后侧为新娘装（盘盘帽＋帽花），可见帽花位于左侧；不标人物姓名"),
]

# 约定：馆藏著的代（未标者记“馆藏页未标年代”，不猜）
def load_baseline():
    base = []
    with open(B1, encoding='utf-8') as f:
        for r in csv.DictReader(f):
            dh = r.get('dhash64_recomputed') or ''
            if dh:
                base.append((r.get('record_id',''), 'v2b', r.get('sha256_recomputed',''), dh))
    with open(B2, encoding='utf-8') as f:
        for r in csv.DictReader(f):
            dh = r.get('dhash64') or ''
            if dh:
                base.append((r.get('ev_id',''), 'r20-textile', r.get('sha256',''), dh))
    return base

def w(name, header, rows):
    with open(os.path.join(OUT, name), 'w', newline='', encoding='utf-8') as f:
        wr = csv.writer(f, lineterminator='\n')
        wr.writerow(header); wr.writerows(rows)
    print(f"{name}: {len(rows)} rows")

base = load_baseline()
print("baseline rows:", len(base))

EV_H = ["ev_id","file","title","subject","ethnicity","place","holder","date","dimensions",
        "material","rights","license_class","sha256","dhash64","bytes","width","height",
        "theme_tag","evidence_grade","note"]
DD_H = ["row_id","ev_id","sha_hit_baseline","dhash_min_baseline","dhash_nearest_id",
        "dhash_nearest_set","verdict","counted"]
DL_H = ["ev_id","file","bytes","sha256","dhash64","width","height","in_v2b","in_textile",
        "min_dhash_to_baseline","net_new","counted_net"]

ev_rows, dd_rows, dl_rows = [], [], []
net = 0
for i, e in enumerate(EV, 1):
    f, title, subj, eth, place, holder, date, dims, mat, rights, lic, theme, grade, note = e
    path = os.path.join(IMG, f)
    raw = open(path, 'rb').read()
    sha = hashlib.sha256(raw).hexdigest()
    dh = dhash64(path)
    im = Image.open(path)
    ev_id = f"SV{i:02d}"
    sha_hit = [b for b in base if b[2] and b[2] == sha]
    best = min(base, key=lambda b: ham(dh, b[3]))
    dmin = ham(dh, best[3])
    verdict = "duplicate" if (sha_hit or dmin <= 6) else "net_new"
    counted = 1 if verdict == "net_new" else 0
    net += counted
    ev_rows.append([ev_id, f, title, subj, eth, place, holder, date, dims, mat, rights,
                    lic, sha, dh, len(raw), im.width, im.height, theme, grade, note])
    dd_rows.append([f"DD{i:02d}", ev_id, "；".join(b[0] for b in sha_hit) or "none",
                    dmin, best[0], best[1], verdict, counted])
    in_v2b = "yes" if any(b[1] == 'v2b' and b[2] == sha for b in base) else "no"
    in_tex = "yes" if any(b[1] == 'r20-textile' and b[2] == sha for b in base) else "no"
    dl_rows.append([ev_id, f, len(raw), sha, dh, im.width, im.height, in_v2b, in_tex,
                    dmin, "yes" if verdict == "net_new" else "no", counted])

w("evidence.csv", EV_H, ev_rows)
w("dedup.csv", DD_H, dd_rows)
w("image-delta.csv", DL_H, dl_rows)
print("NET NEW:", net)
