#!/usr/bin/env python3
"""Join visual-triage decisions with harvest manifests -> findings CSV."""
import csv
import hashlib
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "findings-manifest.csv"

# ---- load harvest manifests (namespaced file -> sha, image url, page url) ----
WAVES = ("harvest-wave1", "harvest-wave2", "harvest-wave3", "harvest-wave4")
index = {}
for wave in WAVES:
    mp = ROOT / "raw" / wave / "manifest.csv"
    if not mp.exists():
        continue
    short = {"harvest-wave1": "w1", "harvest-wave2": "w2",
             "harvest-wave3": "w3", "harvest-wave4": "w4"}[wave]
    with open(mp, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            fn = Path(r["file"]).name
            index[f"{short}/{fn}"] = {"sha": r["sha256"], "img": r["url"],
                                     "page": r["page"], "wave": wave}

# zhaozhengxiang standalone folder
for p in (ROOT / "raw" / "zhaozhengxiang").glob("*.jpg"):
    index[f"zzx/{p.name}"] = {
        "sha": hashlib.sha256(p.read_bytes()).hexdigest(),
        "img": ("https://www.jianchuan.gov.cn/jcxrmzf/c102087/2123328100617969664/"
                + p.name),
        "page": ("https://www.jianchuan.gov.cn/jcxrmzf/c102087/pc/content/"
                 "2123328100617969664/content_2123328100617969664.html"),
        "wave": "zhaozhengxiang",
    }


def dims(path):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(path)],
                         capture_output=True, text=True).stdout
    w = h = ""
    for line in out.splitlines():
        if "pixelWidth" in line:
            w = line.split(":")[1].strip()
        if "pixelHeight" in line:
            h = line.split(":")[1].strip()
    return f"{w}x{h}"


def locate(key):
    ns, fn = key.split("/", 1)
    if ns == "zzx":
        return ROOT / "raw" / "zhaozhengxiang" / fn
    wave = {"w1": "harvest-wave1", "w2": "harvest-wave2",
            "w3": "harvest-wave3", "w4": "harvest-wave4"}[ns]
    return ROOT / "raw" / wave / fn


# ---- triage spec: (local file, suggested id, subject_type, angle, gender,
#                    age, occasion, parts, verdict, reason/anchor note) ----
T = [
    # === A. 赵正祥（县政府 2026-11-18；金华镇由 2023 第四批县级名单 xlsx 锚定）===
    ("zzx/2ZGjFpbz.jpg", "G7-01", "person", "斜侧", "女", "混合", "布扎公益培训",
     "head,vest,shirt,apron", "候选-事件锚定",
     "多名妇女着白族盛装围坐做活；名单锚“赵正祥 女 1967.11 白族 白族布扎 金华镇”，正文锚“白族布扎县级代表性传承人赵正祥的祥和布扎工作室”；多主体无逐人题注，兔耳帽与X01同族需终审；横幅未入镜"),
    ("zzx/jSHgnmBT.jpg", "G7-02", "person", "斜侧", "女", "混合", "布扎公益培训",
     "head,vest,shirt,apron", "候选-事件锚定",
     "两主体近景，粉马甲蓝兔耳帽者疑为赵正祥但无逐帧题注；同G7-01锚点；中座现代格纹外套者不入；多主体"),
    ("zzx/2fklA6Ng.jpg", "G7-03", "person", "斜侧", "女", "混合", "布扎公益培训",
     "head,vest,shirt", "候选-事件锚定",
     "蓝马甲坐姿者与粉马甲立姿指导者同框；指导场景侧面；同G7-01锚点；多主体、现代便服者入镜"),
    ("zzx/UGHaRElp.jpg", "G7-04", "person", "正面", "女", "混合", "布扎公益培训",
     "head,vest,shirt,apron", "候选-事件锚定",
     "粉马甲蓝帽者正面立像（同G7-02疑同人），右侧现代格纹者不入；同G7-01锚点；多主体"),
    ("zzx/wXIXp0os.jpg", "G7-05", "person", "斜侧", "女", "混合", "布扎公益培训",
     "head,vest,shirt,apron,sash", "候选-事件锚定",
     "粉/蓝马甲两盛装主体全身斜侧，腰带飘带可见；同G7-01锚点；多主体"),
    # === B. 2023 太子会（正文逐字锚剑川古城=金华镇）===
    ("w2/h011.jpg", "G7-06", "person", "正面", "混合", "混合", "二月八太子会",
     "", "候选-事件锚定",
     "剑阳楼广场人潮远景，舞台建筑可辨；正文锚“2月27日农历二月初八，剑川古城举办‘太子’游四门节庆活动，来自各地群众欢聚古城”；个人不可辨、现代冬装为主"),
    ("w2/h012.jpg", "G7-07", "person", "正面", "男", "混合", "二月八太子会巡游",
     "vest,shirt,head", "候选-事件锚定",
     "画面左侧建筑挂“剑川古城历史文化…”街牌（地点入镜）；中景男队员蓝马甲白头巾；正文逐字锚剑川古城；参与者含各地群众、个体镇籍不可逐人核"),
    ("w2/h014.jpg", "G7-08", "person", "正面", "女", "老年", "二月八太子会巡游",
     "head,vest,shirt", "候选-事件锚定",
     "紫金凤冠妇女表演队列近景，背景另有红白蓝传统装队员；同G7-06正文锚点；队列表演服、无具名主体"),
    ("w2/h015.jpg", "G7-09", "person", "正面", "男", "青年", "二月八太子会八抬大轿",
     "vest,shirt,head,trousers", "候选-事件锚定",
     "男青年白裤蓝缎金绣领褂+白头巾抬太子轿；2021官方稿明写“刚结过婚的小伙子们，穿上民族盛装…用八抬大轿将太子…扛出来”且“剑川古城太子坐八抬大轿，沙溪太子骑马”，八抬大轿即金华坝判别特征；队列多主体"),
    ("w2/h017.jpg", "G7-10", "person", "正面", "女", "老年", "二月八太子会",
     "head,vest,shirt,apron", "候选-事件锚定",
     "老年妇女黑包头蓝领褂白围腰持打击乐器列队；日常传统穿戴而非舞台装；同G7-06正文锚点；多主体"),
    ("w2/h013.jpg", "G7-11", "person", "斜侧", "女", "老年", "二月八太子会",
     "head,vest,shirt", "候选-事件锚定",
     "老街老年妇女群，红蓝领褂与条纹包头；同G7-06正文锚点；多主体、部分现代帽混入"),
    # === C. 2019 剑川图片专栏（无正文，仅栏目+标题，县域锚点）===
    ("w2/h000.jpg", "G7-12", "person", "斜侧", "男", "混合", "二月八太子会（2019图集）",
     "vest,shirt,head", "县域候选",
     "男队员蓝缎领褂金绣+白彩条包头迎太子行像，背景粉花帽妇女；页面无正文、仅标题“二月八太子会”，规则4只能县域锚点；需与G7-09同事件不同年比对，坝属待终审"),
    ("w2/h004.jpg", "G7-13", "part", "斜侧", "", "", "绣花鞋产品陈列",
     "shoes", "县域候选",
     "7双绣花布凉鞋黄底平铺；页面仅标题“绣花鞋”无正文无产地，县域锚点；现代凉鞋款式、非九类部件中的传统童鞋实证，待核"),
    ("w2/h007.jpg", "G7-14", "person", "严格侧面", "男", "儿童", "二月八太子会童男仪仗",
     "head", "县域候选",
     "童男红金仪仗冠+黄红流苏肩帔严格侧面，内搭现代卫衣；出自2021稿（同篇兼述金华坝与沙溪坝），单帧无坝属题注，县域候选不可直接入金华；补儿童+严格侧空白但锚点不足"),
    # === D. 杨银梅县政府原稿（2024-10-10，聚艺轩；新仁村锚点见同源融媒稿E08/E09）===
    ("w3/h021.jpg", "G7-15", "person", "正面", "女", "未标", "聚艺轩工作室",
     "vest,shirt", "候选-具名",
     "杨银梅着蓝白族风格领褂持布扎挂件正面坐像；正文锚“走进聚艺轩的店面，杨银梅和几位绣娘正在穿针引线”；村籍依E09逐字“剑川县金华镇新仁村的杨银梅”；出生年未公开年龄留空；需与E-PJ033比SHA去重"),
    ("w3/h020.jpg", "G7-16", "person", "斜侧", "女", "未标", "聚艺轩工作室",
     "vest,shirt,trousers", "候选-具名",
     "同人蓝领褂裤装斜侧坐姿做活，另有3名现代装绣娘；同G7-15锚点；多主体；需与E-PJ033比SHA去重"),
    ("w3/h019.jpg", "G7-17", "garment", "正面", "", "", "聚艺轩门店",
     "", "候选-具名",
     "聚艺轩木雕门面外景（招牌入镜），无人物；作杨银梅工作室地点佐证，不补年龄视角"),
    ("w3/h026.jpg", "G7-18", "person", "正面", "女", "未标", "聚艺轩采访",
     "", "排除",
     "P1现代黑色卫衣采访镜头，非传统服饰；人物-非传统服饰"),
    # === E. 赵怀珠县政府原稿（2024-09-18）===
    ("w3/h008.jpg", "G7-19", "part", "斜侧", "", "", "赵怀珠家童鞋陈列",
     "shoes", "候选-具名",
     "绿红绣花儿童布鞋一排（1280px）；正文锚“今年78岁的赵怀珠是云南省非物质文化遗产剑川布扎代表性传承人”，赵怀珠金华归属由B03a等多源交叉；需与E-PJ034（聚艺轩童鞋）比SHA/款型去重"),
    ("w3/h009.jpg", "G7-20", "garment", "正面", "", "", "布扎人偶四件",
     "vest,head", "排除",
     "P7布扎微缩人偶着仿制白族男女装，非真人穿着也非可穿戴成衣，不补九类部件；作文旅工艺记录"),
    # === F. 代表性排除（每类给依据，完整清单见 route-report）===
    ("w1/h000.jpg", "G7-21", "person", "斜侧", "女", "混合", "西门社区就业培训",
     "", "排除",
     "wave1 h000：蓝色培训T恤群像+横幅“金华镇西门社区民族手工艺品制作培训”，全员现代培训服；现代便服不入；锚点强但无传统服饰"),
    ("w1/h016.jpg", "G7-22", "part", "", "", "", "赵全妹家布扎挂件",
     "", "排除",
     "布扎香包/八卦挂件为悬挂工艺品，不能对号头饰/领褂等九类可穿戴部件；赵全妹本人现代黑衣；人名入传承人名录线索"),
    ("w2/h064.jpg", "G7-23", "person", "正面", "混合", "儿童", "金华镇中心学校艺术节",
     "", "排除",
     "儿童啦啦操/合唱现代演出服，非白族传统服饰；校园活动现代装结构性再现"),
    ("w2/h021.jpg", "G7-24", "person", "正面", "女", "青年", "火把节夜场",
     "", "排除",
     "wave2 h021：夜间火把舞专业演出服+强光差，地点不可辨；原文为县域泛述“剑川坝子各个村落”无金华镇锚点"),
    ("w2/h120.jpg", "G7-25", "person", "正面", "混合", "青年", "中央民族歌舞团舞台",
     "", "排除",
     "国家级院团多民族专业演出服，非本地穿戴者、不可逐人归村；舞台图"),
    ("w2/h137.jpg", "G7-26", "person", "", "混合", "混合", "非遗大理行集市",
     "", "排除",
     "展会帐篷全景，人员现代装；与既有E07同源展会家族，文旅混合不凑数"),
    # === G. 张瑞珍 2018 书影旅行人物稿（搜狐115118，同账号已产 E-PJ026~031 合格链）===
    ("w4/h000.jpg", "G7-27", "person", "斜侧", "女", "中年", "匠人庭院展示",
     "head,vest,shirt,sash,shoes", "县域候选",
     "张瑞珍着全套白族传统装（黑底金凤包头、紫蓝红领褂、绣花腰带、白裤绣花口、白绣花鞋）持八卦座像；正文逐字“她叫张瑞珍，云南省大理州剑川县人…剑川县名匠人…布扎艺人领军人物之一”；本篇仅县级锚点，金华镇籍由2026县政府西门社区培训稿交叉、未见直接镇/村句，按规则4列县域候选；640px低于800优选线"),
    ("w4/h002.jpg", "G7-28", "person", "斜侧", "女", "中年", "匠人庭院缝制",
     "head,vest,shirt,shoes", "县域候选",
     "同人传统装坐姿缝红绣肚兜，绣花布鞋入镜，旁座现代装年轻女性；同G7-27锚点与分辨率限制；多主体"),
    ("w4/h005.jpg", "G7-29", "part", "特写", "", "", "婴儿鞋制作展示",
     "shoes", "县域候选",
     "张瑞珍双手持粉绣童鞋，竹簸陈列猪头鞋/虎头鞋等多双；正文逐字“十二生肖婴儿鞋，完全是手工绣制…一个星期做一双…剑川孩子都要经历的人生之履”；儿童鞋部件、县级锚点；与E-PJ034不同制作者"),
    ("w4/h006.jpg", "G7-30", "part", "正面", "", "", "镶宝婴儿帽",
     "head", "县域候选",
     "黑缎镶玉石彩珠婴儿帽（人偶模特）；正文逐字“做婴儿帽是最拿手最受欢迎…一个好的帽子要用四五十天…镶嵌各种宝石”；头饰部件、县级锚点；人偶展示非真人穿着"),
    ("w4/h007.jpg", "G7-31", "part", "斜侧", "", "", "公鸡童鞋",
     "shoes", "县域候选",
     "青缎公鸡形童鞋手持特写；正文婴儿鞋段落佐证；部件县级候选"),
    ("w4/h008.jpg", "G7-32", "part", "正面", "", "", "绣花红肚兜",
     "shirt", "县域候选",
     "红缎彩绣儿童肚兜挂于花窗；正文逐字“孩子穿的漂亮的各种肚兜，也是剑川孩子的必备”；九类部件中归上衣/内衣类、县级锚点"),
    ("w4/h010.jpg", "G7-33", "person", "正面", "女", "青年", "布扎挂件展示",
     "", "排除",
     "现代米色外套年轻女性持公鸡挂件，人物-非传统服饰；挂件本身属工艺品"),
    ("w4/h012.jpg", "G7-34", "person", "斜侧", "女", "混合", "阳台集体缝制",
     "", "排除",
     "四名妇女现代夹克便服做针线，无传统服饰；场景非单人可锚"),
]


# ---- article metadata by content id ----
ART = {
    "2123328100617969664": ("我县布扎传承人赵正祥走出基层传承新路子", "2026-11-18", "剑川要闻"),
    "1984299880703692800": ("二月八跟着“太子”游四门", "2023-02-27", "剑川要闻"),
    "1984051920736718848": ("二月八太子会（剑川图片图集）", "2019-12-04", "剑川图片"),
    "1984052063032676352": ("绣花鞋（剑川图片图集）", "2019-12-04", "剑川图片"),
    "1984050969061724160": ("“二月八”太子会", "2021-06-10", "文化旅游/游在剑川"),
    "1984344724432064512": ("【大兴调查研究 记者走基层】杨银梅：匠心传承指尖技艺 白族布扎焕发新生", "2024-10-10", "剑川要闻"),
    "1984343530338881536": ("【大兴调查研究 记者走基层】赵怀珠：50多年坚守布扎指尖技艺", "2024-09-18", "剑川要闻"),
    "2090345880387375104": ("我县开展2026年职业技能培训金华镇西门社区民族手工艺品制作培训", "2026-08-20", "剑川要闻"),
    "1984313489949298688": ("赵全妹传承指尖上的技艺", "2023-07-03", "剑川要闻"),
    "2058748991468785664": ("歌润童心 舞美剑川｜金华镇中心学校举行第六届校园文化艺术节", "2026-05-23", "剑川要闻"),
    "1984339301696114688": ("相约剑川火把节", "2024-07-30", "剑川要闻"),
    "2127316620378398720": ("歌舞传情心连心 同心筑梦庆华诞——中央民族歌舞团慰问演出走进剑川", "2026-11-24", "剑川要闻"),
    "2099765361874354176": ("跨省联展州县荟萃 多彩非遗触手可及", "2026-09-06", "剑川要闻"),
    "250364618": ("匠人张瑞珍：三十年出千件作品，从实用到收藏，一直被剑川人守候", "2018-08-27", "搜狐号·书影旅行（115118）"),
}


def art_meta(page_url):
    for cid, (title, date, col) in ART.items():
        if cid in page_url:
            return title, date, col
    return "", "", ""


def main():
    cols = ["suggested_id", "source_page_url", "title", "publisher", "pub_date",
            "column", "image_url", "local_file", "sha256", "pixels",
            "anchor_quote_or_basis", "subject_type", "angle", "gender",
            "age_group", "occasion", "parts", "verdict", "reason",
            "license_class", "publishable"]
    rows = []
    for fn, sid, st, ang, g, age, occ, parts, verdict, note in T:
        meta = index.get(fn)
        if not meta:
            print(f"MISSING {fn}")
            continue
        p = locate(fn)
        title, date, col = art_meta(meta["page"])
        rows.append({
            "suggested_id": sid,
            "source_page_url": meta["page"],
            "title": title,
            "publisher": "剑川县人民政府门户网站",
            "pub_date": date,
            "column": col,
            "image_url": meta["img"],
            "local_file": str(p.relative_to(ROOT)),
            "sha256": meta["sha"],
            "pixels": dims(p),
            "anchor_quote_or_basis": note,
            "subject_type": st,
            "angle": ang,
            "gender": g,
            "age_group": age,
            "occasion": occ,
            "parts": parts,
            "verdict": verdict,
            "reason": note,
            "license_class": "internal-only",
            "publishable": "false",
        })
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print(f"wrote {len(rows)} rows -> {OUT}")
    print(Counter(r["verdict"] for r in rows))


if __name__ == "__main__":
    main()
