#!/usr/bin/env python3
"""Stage 6: write lesing-itinerary.csv.

Only what is documented is listed. The museum states that the members'
whereabouts at each date are recorded in the Hedin file in its own archive, so
no day-by-day route can be reconstructed from public sources; the table gives
the documented collection points and says so.
"""
import csv
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MUSEUM = "https://samlingar.etnografiskamuseet.se/objects/"

ROWS = [
    dict(seq=1, period="1930-1933",
         place_original="Chinesisch-Schwedische Expedition (Sven Hedin)",
         place_zh="中瑞西北科学考察团",
         evidence="Lessing 以汉学/藏学顾问身份随团在中国",
         source_type="传记",
         source_quote="in 1930–33 participated in Sven Hedin’s Chinese-Swedish expedition",
         source_url="https://whowaswho-indology.info/3767/lessing-ferdinand-dietrich/",
         confidence="A", note="人物背景；不含采集点"),
    dict(seq=2, period="1933",
         place_original="Yunnan och Indochina",
         place_zh="云南与印度支那",
         evidence="H.3714–3847 全批的采集年份与地域总注（采集人自写目录卡）",
         source_type="馆方原始著录",
         source_quote="H 3714 — 3847 insamlade av prof. F. Lessing 1933 i Yunnan och Indochina",
         source_url=MUSEUM + "2647353",
         confidence="B", note="只到省/国级，无县以下地名"),
    dict(seq=3, period="1933",
         place_original="Da-ming-an (Damian)",
         place_zh="元江 大明庵（今澧江街道那整社区大明庵小组）",
         evidence="第 3729–3736、3738 号目录卡逐件写此村名；元江县城南 3 km 有同名村，旧称“大明安”",
         source_type="馆方原始著录＋地方政府公开页",
         source_quote="“Da-ming-an (Damian)”（卡）；“位于元江县城南3公里处大明庵村背后……山下村寨亦随之定名‘大明庵村’”（元江县政府）",
         source_url=MUSEUM + "2647428",
         confidence="B",
         note="同名推定，非原文直证；村籍原文或采集人日记可定案。另一出处：https://www.yjx.gov.cn/yjxzfxxgk/yjxwhlygehtyjwlgz/20250516/1602069.html"),
    dict(seq=4, period="1933",
         place_original="Yüan-djiang",
         place_zh="元江（今玉溪市元江哈尼族彝族傣族自治县）",
         evidence="第 3739、3740、3742–3750、3763、3764、3771 号目录卡写 “Tai la. Yuan-djiang”",
         source_type="馆方原始著录",
         source_quote="Tai la. Yuan-djiang",
         source_url=MUSEUM + "1166001",
         confidence="B", note="傣（Tai la）采集点；距大理约 200 km"),
    dict(seq=5, period="1933",
         place_original="Indochina",
         place_zh="印度支那（今越南北部／老挝北部）",
         evidence="第 3795–3804（Muong）、3829–3842（安南农妇整套）卡上写 Indochina，并附越南语／芒语名",
         source_type="馆方原始著录",
         source_quote="Muong. (That lung muong) Indochina ／ Nrs 3829-3842 utgöra en annamitisk … dräkt",
         source_url=MUSEUM + "1014896",
         confidence="B", note="国别可辨（越南），县以下地名无"),
    dict(seq=6, period="1933",
         place_original="(no locality on card)",
         place_zh="未记",
         evidence="第 3714–3726 号 “Hsi-o Lo-lo” 组，卡上只有族名，无地名",
         source_type="馆方原始著录",
         source_quote="Hsi-o Lo-lo.",
         source_url=MUSEUM + "1021559",
         confidence="C", note="本批最需要补村籍的一组"),
    dict(seq=7, period="1933-1935",
         place_original="Stockholm, Statens etnografiska museum",
         place_zh="斯德哥尔摩 国立民族学博物馆",
         evidence="编入 Hedin-Bendix-samlingen，藏品号段 1935.50；同批另有 Lessing 印度支那／云南第二组 3923–3929（7 件）",
         source_type="馆方馆藏记录",
         source_quote="Ferdinand Lessings samling omfattar nr. 3714-3847 ／ Ferdinand Lessings samling insamlad i Indokina och Yunnan omfattar föremål märkta 3923-3929",
         source_url=MUSEUM + "1008325",
         confidence="A", note="入藏 1935；第二组 3923–3929 不在本轮 70 件之内"),
    dict(seq=8, period="1933",
         place_original="(not public)",
         place_zh="未公开",
         evidence="逐日行程不在公开资料内：馆方明言各时点所在位置只记于馆内档案 Hedinpärmen",
         source_type="馆方馆藏记录",
         source_quote="Uppgifter om var expeditionens medlemmar befann sig vid olika tidpunkter under den stora expeditionen finns i Hedinpärmen för dokumentation i arkivet. (AA)",
         source_url=MUSEUM + "1008325",
         confidence="A", note="故本表只列可核采集点，不重建逐日路线；Hedinpärmen 需到馆或函询"),
]

COLS = ["seq", "period", "place_original", "place_zh", "evidence", "source_type",
        "source_quote", "source_url", "confidence", "note"]


def main():
    with open(os.path.join(ROOT, "lesing-itinerary.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        for r in ROWS:
            w.writerow(r)
    print("rows", len(ROWS))


if __name__ == "__main__":
    main()
