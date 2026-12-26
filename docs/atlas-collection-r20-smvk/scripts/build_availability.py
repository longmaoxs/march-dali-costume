#!/usr/bin/env python3
"""Stage 6: institutions.csv and blocked.csv.

Every row here comes from a request actually made in this run; nothing is
filled in from memory. Hit counts are read back from the cached search
responses, and the two tables answer one question - does the public catalogue
hand out an inventory number, or not.
"""
import csv
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache")

TERMS = ["Bai", "Pai", "Min-chia", "Minchia", "Minjia", "民家", "Tali", "Dali",
         "Yunnan", "Baifolket"]


def counts(tag):
    d = json.load(open(os.path.join(CACHE, f"search-{tag}.json")))
    return {t: len(d.get(t, [])) for t in TERMS}


def stamp(tag):
    f = os.path.join(CACHE, f"search-{tag}.json")
    if not os.path.exists(f):
        return ""
    import time
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(os.path.getmtime(f)))


def main():
    em, vkm, mm = counts("EM"), counts("VKM"), counts("MM")
    probe = json.load(open(os.path.join(CACHE, "probe-log.json")))
    nm = json.load(open(os.path.join(CACHE, "nmvw.json")))
    import collections
    per = collections.Counter(
        r["institution_code"] for r in csv.DictReader(open(os.path.join(ROOT, "objects.csv"),
                                                         encoding="utf-8")))

    inst = [
        dict(institution_id="SMVK-EM",
             name="Statens museer för världskultur – Etnografiska museet (SMVK-EM), Stockholm",
             name_zh="瑞典世界文化博物馆群·民族志博物馆（斯德哥尔摩）",
             country="SE",
             catalogue_url="https://samlingar.etnografiskamuseet.se/en",
             endpoint="GET /api/objects?search=…&page=&pageSize=; GET /api/object/<masidn>?language=sv",
             terms=" ".join(f"{t}={em[t]}" for t in TERMS),
             collection_no="yes", caption="yes", material_dims="yes (Material, Teknik, Höjd/Bredd/Diameter)",
             license="yes (per image: licenseName/licenseUri)",
             license_seen="CC BY 4.0 (Erkännande)", objects=per.get("EM", 0),
             status="open", code=200, at=stamp("EM"),
             note="Yunnan 相关藏品多，但族属多为 Miao／Naxi 等；回族属 Bai 者本轮为 0"),
        dict(institution_id="SMVK-VKM",
             name="Statens museer för världskultur – Världskulturmuseet (SMVK-VKM), Göteborg",
             name_zh="瑞典世界文化博物馆群·世界文化博物馆（哥德堡）",
             country="SE",
             catalogue_url="https://samlingar.varldskulturmuseet.se/en",
             endpoint="same API shape as SMVK-EM",
             terms=" ".join(f"{t}={vkm[t]}" for t in TERMS),
             collection_no="yes", caption="yes", material_dims="partial (该批两件无材质/尺寸字段)",
             license="yes (per image)", license_seen="CC BY 4.0 (Erkännande)",
             objects=per.get("VKM", 0), status="open", code=200, at=stamp("VKM"),
             note="唯一标注 Baifolket 的两件扎染方巾在此；上一路误记为斯德哥尔摩民族志博物馆，且误记 CC0"),
        dict(institution_id="SMVK-MM",
             name="Statens museer för världskultur – Medelhavsmuseet (SMVK-MM), Stockholm",
             name_zh="瑞典世界文化博物馆群·地中海博物馆（斯德哥尔摩）",
             country="SE",
             catalogue_url="https://samlingar.medelhavsmuseet.se/en",
             endpoint="same API shape as SMVK-EM",
             terms=" ".join(f"{t}={mm[t]}" for t in TERMS),
             collection_no="yes", caption="yes", material_dims="yes",
             license="yes (per image)", license_seen="—", objects=per.get("MM", 0),
             status="open", code=200, at=stamp("MM"),
             note="Yunnan 命中 0；本馆为地中海考古收藏，与白族无关"),
        dict(institution_id="NMWC",
             name="Wereldmuseum / Nationaal Museum van Wereldculturen (incl. Museum Volkenkunde Leiden)",
             name_zh="世界博物馆／荷兰世界文化国家博物馆（含莱顿民族学博物馆）",
             country="NL",
             catalogue_url="https://collectie.wereldmuseum.nl/en",
             endpoint="GET /en/search?c.place.equals=Yunnan ; GET /en/records/obj_<id>（HTML，含 Object number）",
             terms=f"place=Yunnan → 12 条；q=Dali → 55 条（32 唯一）；c.culture.equals=Bai → 0",
             collection_no="yes", caption="partial (多数照片无描述)", material_dims="yes (Medium, Dimensions, Date)",
             license="partial (Rights 字段仅部分记录有)", license_seen="Public Domain Anonymous 70 EU（少数）",
             objects=per.get("NMWC", 0), status="open", code=200, at=probe["NMWC"]["at"],
             note="无 Bai 族属字段值（culture=Bai 检索为 0）；Yunnan 命中多为清末民初照片，服饰实物仅 2 件银镯"),
        dict(institution_id="WMW",
             name="Weltmuseum Wien",
             name_zh="维也纳世界博物馆",
             country="AT",
             catalogue_url="https://www.weltmuseumwien.at/en/objects/search",
             endpoint="GET /en/objects/search?type=686&q=<term>（列表可用；记录页仅内部 ID）",
             terms="Bai=129 Dali=20 Yunnan=106 Min-chia=547",
             collection_no="no", caption="no (记录字段由 htmx 客户端渲染)",
             material_dims="no", license="unknown", license_seen="—", objects=0,
             status="open-but-no-inventory-number", code=200, at=probe["WELTMUSEUM"]["at"],
             note="记录页标题即「Objekt 761241」，页面无 Inventarnummer／Material／Maße 等字段；取馆藏号需逐条人工看展签"),
        dict(institution_id="HORNIMAN", name="Horniman Museum and Gardens", name_zh="霍尼曼博物馆",
             country="UK", catalogue_url="https://www.horniman.ac.uk/collections/", endpoint="—",
             terms="未取得（页面 500）", collection_no="unknown", caption="unknown",
             material_dims="unknown", license="unknown", license_seen="—", objects=0,
             status="blocked", code=500, at=probe["HORNIMAN"]["at"],
             note="/collections/ 返回 500；/collections-online 404"),
        dict(institution_id="RJM", name="Rautenstrauch-Joest-Museum, Köln", name_zh="劳滕施特劳赫-约斯特博物馆（科隆）",
             country="DE", catalogue_url="https://rjm-digital.de/", endpoint="—",
             terms="未取得（域名不存在）", collection_no="unknown", caption="unknown",
             material_dims="unknown", license="unknown", license_seen="—", objects=0,
             status="blocked", code=0, at=probe["RJM"]["at"],
             note="rjm-digital.de 与 rjm.koeln 均 NXDOMAIN／无响应，未找到其公开对象库入口"),
        dict(institution_id="PRM", name="Pitt Rivers Museum, University of Oxford", name_zh="皮特里弗斯博物馆（牛津）",
             country="UK", catalogue_url="https://www.prm.ox.ac.uk/collections-online", endpoint="仅站点检索（Drupal POST），无对象库",
             terms="未取得", collection_no="no", caption="no", material_dims="no",
             license="unknown", license_seen="—", objects=0,
             status="blocked", code=200, at=probe["PITTRIVERS"]["at"],
             note="站点 200，但 collections-online 页只有站内搜索表单；database.prm.ox.ac.uk 与 collections.prm.ox.ac.uk 均 NXDOMAIN"),
        dict(institution_id="SI-NMNH", name="Smithsonian NMNH (Department of Anthropology)", name_zh="史密森尼国家自然史博物馆人类学部",
             country="US", catalogue_url="https://collections.si.edu/search/", endpoint="—",
             terms="未取得（403）", collection_no="unknown", caption="unknown",
             material_dims="unknown", license="unknown", license_seen="—", objects=0,
             status="blocked", code=403, at=probe["SI_NMNH"]["at"], note="WAF 403，未绕"),
        dict(institution_id="PEABODY", name="Peabody Museum, Harvard University", name_zh="皮博迪博物馆（哈佛）",
             country="US", catalogue_url="https://peabody.harvard.edu/collections", endpoint="—",
             terms="未取得（403）", collection_no="unknown", caption="unknown",
             material_dims="unknown", license="unknown", license_seen="—", objects=0,
             status="blocked", code=403, at=probe["PEABODY"]["at"], note="403，未绕"),
        dict(institution_id="BROOKLYN", name="Brooklyn Museum", name_zh="布鲁克林博物馆",
             country="US", catalogue_url="https://www.brooklynmuseum.org/opencollection", endpoint="—",
             terms="未取得（429）", collection_no="unknown", caption="unknown",
             material_dims="unknown", license="unknown", license_seen="—", objects=0,
             status="blocked", code=429, at=probe["BROOKLYN"]["at"], note="触发限流 429，未重试绕过"),
        dict(institution_id="AUCKLAND", name="Auckland War Memorial Museum", name_zh="奥克兰战争纪念博物馆",
             country="NZ", catalogue_url="https://www.aucklandmuseum.com/collections-research/collections",
             endpoint="—", terms="未取得（403）", collection_no="unknown", caption="unknown",
             material_dims="unknown", license="unknown", license_seen="—", objects=0,
             status="blocked", code=403, at=probe["AUCKLAND"]["at"], note="403，未绕"),
        dict(institution_id="TEPAPA", name="Museum of New Zealand Te Papa Tongarewa", name_zh="新西兰国家博物馆（蒂帕帕）",
             country="NZ", catalogue_url="https://collections.tepapa.govt.nz/", endpoint="客户端渲染；api.tepapa.govt.nz 需密钥",
             terms="未取得", collection_no="no", caption="no", material_dims="no",
             license="unknown", license_seen="—", objects=0, status="blocked", code=200,
             at=probe["TEPAPA"]["at"], note="页面 200 但搜索结果数为 0 个链接，纯 JS 渲染；API 需密钥，未申请"),
    ]

    cols = ["institution_id", "name", "name_zh", "country", "catalogue_url", "endpoint",
            "terms", "collection_no", "caption", "material_dims", "license",
            "license_seen", "objects", "status", "code", "at", "note"]
    with open(os.path.join(ROOT, "institutions.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(inst)
    print("institutions.csv", len(inst), "rows")

    blocked = [
        dict(institution="Horniman Museum and Gardens", url="https://www.horniman.ac.uk/collections/",
             code=500, at=probe["HORNIMAN"]["at"], tried="GET /collections/；GET /collections-online",
             reason="服务端 500（其 CMS 把 /collections/ 重定向到 project 页）", next_step="改走集合级 API 或馆方 Digital 团队提供的导出"),
        dict(institution="Rautenstrauch-Joest-Museum", url="https://rjm-digital.de/",
             code=0, at=probe["RJM"]["at"], tried="rjm-digital.de；rjm.koeln",
             reason="域名 NXDOMAIN／无响应", next_step="先确认其对象库实际域名，再重试"),
        dict(institution="Smithsonian NMNH", url="https://collections.si.edu/search/",
             code=403, at=probe["SI_NMNH"]["at"], tried="GET /search/",
             reason="WAF 403", next_step="需人工浏览器会话或开放数据导出，未绕过"),
        dict(institution="Peabody Museum (Harvard)", url="https://peabody.harvard.edu/collections",
             code=403, at=probe["PEABODY"]["at"], tried="GET /collections",
             reason="403", next_step="其线上目录在 iDigBio／Harvard HOLLIS 另有入口，未试"),
        dict(institution="Brooklyn Museum", url="https://www.brooklynmuseum.org/opencollection",
             code=429, at=probe["BROOKLYN"]["at"], tried="GET /opencollection",
             reason="限流 429", next_step="放慢后重试；其 OpenCollection API 需申请 key"),
        dict(institution="Auckland War Memorial Museum", url="https://www.aucklandmuseum.com/collections-research/collections",
             code=403, at=probe["AUCKLAND"]["at"], tried="GET 集合页",
             reason="403", next_step="其 API 需 key"),
        dict(institution="Museum of New Zealand Te Papa Tongarewa", url="https://collections.tepapa.govt.nz/",
             code=200, at=probe["TEPAPA"]["at"], tried="GET /；GET /search?text=Yunnan",
             reason="页面可开但结果为纯 JS 渲染，静态 HTML 中 0 条记录", next_step="需 api.tepapa.govt.nz 密钥"),
        dict(institution="Pitt Rivers Museum", url="https://www.prm.ox.ac.uk/collections-online",
             code=200, at=probe["PITTRIVERS"]["at"], tried="GET /collections-online；database.prm.ox.ac.uk；collections.prm.ox.ac.uk",
             reason="无公开对象库接口，仅站内全文检索表单；两个库域名 NXDOMAIN", next_step="待馆方恢复在线目录后重试"),
    ]
    cols2 = ["institution", "url", "code", "at", "tried", "reason", "next_step"]
    with open(os.path.join(ROOT, "blocked.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols2)
        w.writeheader()
        w.writerows(blocked)
    print("blocked.csv", len(blocked), "rows")


if __name__ == "__main__":
    main()
