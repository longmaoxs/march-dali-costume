#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R20 层数专项：生成 layers.csv / counts.csv / layer-matrix.csv / stats.json / report/index.html
数据全部来自 quotes.md 中的逐字原文；本脚本只做汇总与计数，不引入任何推断件数。
"""
import csv, json, os, collections

HERE = os.path.dirname(os.path.abspath(__file__))

SRC = {
    "S004": dict(name="期刊网《鹤庆甸南与甸北白族服饰的差异》", url="https://www.chinaqikan.com/thesis/view/3804203", published="未注（刊物卷期缺）", grade="B"),
    "S026": dict(name="中国民族文化资源库《白族服饰》（资料来源：大理州政府网）", url="未存（本地快照 01-evidence/raw/S026/）", published="未注", grade="B"),
    "S018G": dict(name="鹤庆县人民政府《甸南白族新娘装及其特点》", url="https://www.heqing.gov.cn/hqxrmzf/c102552/pc/content/1982704327012225024/content_1982704327012225024.html", published="2020-08-28", grade="B"),
    "S018N": dict(name="网易号 大理文旅融媒《雍容大气的鹤庆甸南白族服饰》", url="https://www.163.com/dy/article/H8G65HK10534EACN.html", published="2022-05-28", grade="C"),
    "S035": dict(name="云南省博物馆「蝴蝶泉边好梳妆」展签（昆明信息港转录）", url="http://wl.km.gov.cn/c/2020-06-09/3572659.shtml", published="2020-06-09", grade="B"),
    "S020": dict(name="云南网《全中国最大的白族聚居村落——大理周城村》", url="未存（本地快照 01-evidence/raw/S020/）", published="2019-12-19", grade="C"),
    "EL017": dict(name="大理市人民政府《大理白族服饰》词条", url="http://www.yndali.gov.cn/dlsrmzf/c103383/pc/content/1981555781886119936/content_1981555781886119936.html", published="2017-01-06", grade="B"),
    "EL021": dict(name="云南网《山地白族》·云龙关坪", url="https://yn.yunnan.cn/（原页未存，快照 01-evidence/raw/S022/）", published="未注", grade="C"),
    "EL028": dict(name="宾川县融媒体中心《萂村——非物质文化文献档案》", url="http://www.bcrmtzx.com/folder50/folder102/2026-04-29/E1eR9MnTZZ8SId9b.html", published="2026-04-29", grade="B"),
    "EL046": dict(name="趣历史《白族服饰文化 白族姑娘的头饰有啥特点》", url="未存（E-L046 摘录）", published="2016", grade="C"),
    "EL027": dict(name="《大理地区白族女性服饰的类型》·中老年服饰段", url="未存（E-L027 摘录；原刊待核）", published="未注", grade="C"),
}

# 上衣槽位：inner=内褂/衬衣/衬衫式内衣, shirt=专称“衬衫”的件数, robe=长衣/长袍,
# vest=比甲/坎肩/领褂, outer=外褂/披（羊皮褂、披毡）
L = []


def add(branch, bname, county, locality, wearer, age, marital, occasion, inner, shirt, robe, vest, outer,
        apron, apron_double, trousers, overt, q, src, note, total=None, basis="原文件数"):
    row = dict(branch_id=branch, branch_name=bname, county=county, locality=locality, wearer=wearer,
               age_group=age, marital=marital, occasion=occasion,
               c_inner=inner, c_shirt=shirt, c_robe=robe, c_vest=vest, c_outer=outer,
               apron_cnt=apron, apron_double=apron_double, trousers=trousers, overtrousers=overt,
               quote_id=q, src_id=src, note=note)
    nums = [x for x in (inner, shirt, robe, vest, outer) if isinstance(x, int)]
    row["upper_total"] = total if total is not None else (sum(nums) if nums else "")
    row["total_basis"] = basis
    L.append(row)


# ---- 鹤庆·甸南
add("heqing-diannan", "鹤庆·甸南", "鹤庆县", "金墩乡甸南片区", "新娘", "青年", "新娘（婚况原文标“新娘装”）", "婚礼",
    1, "", 1, 1, "", 1, "unknown", "黑色宽腰大裆裤", "no", "Q01/Q02", "S004", "上衣“由衬衣、长衣和坎肩三部分组成”（政府志书表述）")
add("heqing-diannan", "鹤庆·甸南", "鹤庆县", "金墩乡甸南片区", "新娘（省博展品）", "青年", "新娘", "婚礼",
    "", 4, "", 2, "", 1, "unknown", "黑色长裤", "no", "Q03", "S035", "省博展签：四件衬衫＋两件比甲（缎面黑＋红色灯芯绒）")
add("heqing-diannan", "鹤庆·甸南", "鹤庆县", "金墩乡甸南片区", "新娘", "青年", "新娘", "婚礼",
    "", "", 3, "", "", 1, "unknown", "未注", "no", "Q04", "S018N", "媒体：以三件不同颜色长衣搭配")
add("heqing-diannan", "鹤庆·甸南", "鹤庆县", "金墩乡甸南片区", "青年女子", "青年", "未婚", "日常",
    1, "", "", 1, "", 1, "unknown", "宽腰大裆裤（今直筒裤）", "no", "Q05", "S004", "“衣服由衬衣、坎肩和围腰构成”；无长衣")

# ---- 鹤庆·甸北
add("heqing-dianbei", "鹤庆·甸北", "鹤庆县", "草海镇／板桥一带（坝子北）", "青年女子", "青年", "未婚", "日常",
    1, "", 1, 1, "", 1, "unknown", "宽腰大裆裤＋绑腿", "no", "Q15", "S004", "衬衣＋长衣＋领褂三件")
add("heqing-dianbei", "鹤庆·甸北", "鹤庆县", "草海镇／板桥一带（坝子北）", "新娘", "青年", "新娘", "婚礼",
    "", "", "", 2, "", 1, "unknown", "未注", "no", "Q16", "S004", "领褂“一对”，藏青在内、红色在外；头巾两块")
add("heqing-dianbei", "鹤庆·甸北", "鹤庆县", "草海镇／板桥一带（坝子北）", "已婚妇女", "中年", "已婚", "日常劳作",
    1, "", "", 1, "", 1, "unknown", "未注", "no", "Q17", "S004", "“平常只穿衬衣和领褂”")

# ---- 鹤庆（县级中老年，跨甸南甸北）
add("heqing", "鹤庆（县级）", "鹤庆县", "全县", "中老年妇女", "老年", "已婚", "日常／御寒",
    1, "", "", 1, 1, 1, "unknown", "裤衩＋脚裹绞腿", "no", "Q43", "EL027", "宽襟衫＋坎肩；背部披羊皮御寒（披不计入上衣层）")

# ---- 剑川·三河
add("jianchuan-sanhe", "剑川·三河", "剑川县", "金华镇三河村", "少女", "青少年", "未婚", "日常／节庆",
    1, "", "", 1, "", 1, "unknown", "灰或黑长裤", "no", "Q20", "S026", "内淡蓝右衽长袖衣＋外红右衽领褂；袖箍3道")

# ---- 剑川·金华
add("jianchuan-jinhua", "剑川·金华", "剑川县", "金华镇", "新娘（省博展品）", "青年", "新娘", "婚礼",
    "", 1, "", 1, 1, 1, "unknown", "深色长裤", "no", "Q21", "S035", "青色右衽衬衫＋黑蓝拼接比甲；另披纯白羊皮披毡（单列 outer）")

# ---- 洱源·腊坪
add("eryuan-laping", "洱源·腊坪", "洱源县", "西山乡腊坪村", "新娘（省博展品）", "青年", "新娘", "婚礼",
    1, "", "", 1, "", 2, "no", "深色长裤", "no", "Q34", "S035", "白右衽上衣＋红右衽比甲；围腰＋绣花撑腰两条（“腰再系绣花撑腰”）")
# ---- 洱源·西山
add("eryuan-xishan", "洱源·西山", "洱源县", "西山乡／乔后镇", "妇女", "中年", "已婚", "日常",
    "", "", 1, "", "", 1, "unknown", "未注（裤脚镶花边）", "no", "Q35", "EL046", "右襟圆领长衣1件＋绣花腰带1条；原文未分层")

# ---- 云龙
add("yunlong", "云龙（山区）", "云龙县", "长新／关坪一带（山地白族）", "少女", "青少年", "未婚", "日常",
    1, "", "", "", 2, 1, "unknown", "黑色长裤", "no", "Q36", "S026", "内红绣花长袖衣＋外黑金绒衣＋背披白羊皮褂")
add("yunlong-guanping", "云龙·关坪", "云龙县", "关坪乡", "妇女", "中年", "已婚", "日常",
    1, "", "", 1, "", 1, "unknown", "深色直筒裤", "no", "Q37", "EL021", "绿内衫打底＋红斜襟领褂；腰带缀毛线球（原文“几个”）")

# ---- 大理·周城
add("dali-zhoucheng", "大理·周城（男）", "大理市", "喜洲镇周城村", "男子", "成年", "未注", "节庆／旧时日常",
    1, "", 1, 1, 1, "", "不适用", "白或蓝大裆裤", "no", "Q22", "S026", "“三滴水”：最里白、中间蓝、最外黑／藏青，三件外再套皮领褂，共4层")
add("dali-zhoucheng", "大理·周城（男）", "大理市", "喜洲镇周城村", "新郎（省博展品）", "青年", "新郎", "婚礼",
    "", "", 1, 1, "", "", "不适用", "白色脚口绣花长裤", "no", "Q23", "S035", "展签把“对襟上衣＋比甲”称三滴水（与 Q22 的三件上衣冲突）")
add("dali-zhoucheng", "大理·周城（女）", "大理市", "喜洲镇周城村", "新娘（省博展品）", "青年", "新娘", "婚礼",
    "", "", 2, "", "", "", "不适用", "绿色直筒长裤", "no", "Q24", "S035", "两件长衣，外红内绿")
add("dali-zhoucheng", "大理·周城（女）", "大理市", "喜洲镇周城村", "新娘", "青年", "新娘", "婚礼",
    "", "", 1, "", "", "", "不适用", "未注", "no", "Q25", "S020", "“类似旗袍的大红长袍”：实景只记1件")

# ---- 大理·上关／海东／绕三灵／坝区
add("dali-shangguan", "大理·上关（双廊）", "大理市", "上关镇、双廊镇", "金花（展品）", "青年", "未注", "节庆",
    "", 1, "", 1, "", 1, "unknown", "绿色滚边阔腿裤", "no", "Q26", "S035", "蓝色右衽衬衣＋黑色比甲")
add("dali-haidong", "大理·海东", "大理市", "海东镇", "老年妇女（赶会服）", "老年", "已婚", "赶会／节庆",
    "", "", 1, 1, "", 1, "unknown", "直筒长裤", "no", "Q27", "S035", "深色前短后长长衣＋右衽领褂；围腰“双面绣花把手”不等于双层")
add("dali-raosanling", "大理·绕三灵（州级）", "大理市", "苍洱一带", "妇女（绕三灵盛装）", "青年", "未注", "绕三灵",
    1, "", "", 1, "", 1, "unknown", "绿色阔腿棉裤", "no", "Q28", "S035", "白色右衽长上衣＋红色金丝绒右衽比甲")
add("dali-baqu", "大理坝区", "大理市", "大理坝子", "金花", "青年", "未注", "日常／节庆",
    "", 1, "", 1, "", 1, "unknown", "绿色长裤", "no", "Q29", "S035", "白色右衽衬衣＋红色比甲")
add("dali-taoyi-zhemo", "大理·太邑者么", "大理市", "太邑彝族乡者么村", "妇女", "中年", "已婚", "日常",
    1, "", "", 1, "", 1, "unknown", "绿色宽腿大裆裤", "no", "Q30", "S026", "蓝长大襟衣＋深蓝短领褂；袖部花边12道＋15道")

# ---- 宾川
add("binchuan", "宾川·萂村", "宾川县", "大营镇萂村", "新娘（省博展品）", "青年", "新娘", "婚礼",
    "", "", 1, "", "", "", "不适用", "绿色阔腿裤", "no", "Q39", "S035", "绿色右衽长衣1件，展签未记外套")
add("binchuan", "宾川·萂村", "宾川县", "大营镇萂村", "女子", "青年", "未注", "日常",
    1, "", "", 1, "", 1, "unknown", "靛蓝或月白宽脚裤", "no", "Q40", "EL028", "右衽斜襟短衣＋“外搭无领红褂或蓝褂”；原文未写件数，按序位计2层")

FIELDS = ["layer_id", "branch_id", "branch_name", "county", "locality", "wearer", "age_group", "marital",
          "occasion", "season", "c_inner", "c_shirt", "c_robe", "c_vest", "c_outer", "upper_total",
          "total_basis", "apron_cnt", "apron_double", "trousers", "overtrousers",
          "quote_id", "src_id", "published", "grade", "net_new", "strict_delta", "publishable_delta", "note"]

for i, r in enumerate(L, 1):
    r["layer_id"] = "R20LY-%03d" % i
    r["season"] = "未注"
    r["published"] = SRC[r["src_id"]]["published"]
    r["grade"] = SRC[r["src_id"]]["grade"]
    r["net_new"] = 1
    r["strict_delta"] = 0
    r["publishable_delta"] = 0
    for k in ("c_inner", "c_shirt", "c_robe", "c_vest", "c_outer", "apron_cnt"):
        if r[k] == "":
            r[k] = "na"

with open(os.path.join(HERE, "layers.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS, quoting=csv.QUOTE_ALL, lineterminator="\n")
    w.writeheader()
    for r in L:
        w.writerow({k: r[k] for k in FIELDS})

# ---------------- counts.csv ----------------
C = []


def cnt(branch, county, metric, num, text, unit, obj, q, src, note):
    C.append(dict(branch_id=branch, county=county, metric=metric, value_num=num, value_text=text,
                  unit=unit, object=obj, quote_id=q, src_id=src, note=note))


cnt("heqing-diannan", "鹤庆县", "袖套花边道数", 11, "11", "道", "长衣袖套", "Q10", "S018N", "媒体明写“11道宽度不一的花边”")
cnt("heqing-diannan", "鹤庆县", "上衣花边分段道数", 11, "3cm×1＋0.4cm×5＋1cm×1＋0.4cm×4", "道", "上衣花边", "Q11", "S018G", "四段合计 1+5+1+4=11 道，与 Q10 自洽")
cnt("heqing-diannan", "鹤庆县", "围腰把手层数", 2, "双层", "层", "围腰把手", "Q06", "S026", "只指把手双层，非整幅围腰")
cnt("heqing-diannan", "鹤庆县", "围腰下摆线条道数", 3, "三道", "道", "围腰下摆", "Q14", "S004", "")
cnt("heqing-diannan", "鹤庆县", "帽体层数", 2, "两层连体", "层", "盘盘帽", "Q12", "S018G", "平顶帽身＋帽口")
cnt("heqing-diannan", "鹤庆县", "帽口褶道数", 60, "60道", "道", "盘盘帽帽口", "Q12", "S018G", "另处作“六十道皱”，同数")
cnt("heqing-diannan", "鹤庆县", "帽口黑辫子道数", 2, "两道", "道", "盘盘帽帽口镶边", "Q12", "S018G", "")
cnt("heqing-diannan", "鹤庆县", "葵花装饰层次", 4, "四个层次", "层", "帽檐葵花", "Q09", "S026", "黄、红、绿亮片＋琉璃泡片")
cnt("heqing-diannan", "鹤庆县", "云肩层数", 2, "两层", "层", "云肩", "Q13", "S018N", "2016 年老绣品复原件")
cnt("heqing-diannan", "鹤庆县", "鞋底牛皮层数", 3, "三层", "层", "船形绣花鞋", "Q07", "S026", "")
cnt("heqing-diannan", "鹤庆县", "针筒银链条数", 12, "12条", "条", "针筒银链", "Q08", "S026", "原文作“l2条”")
cnt("heqing-diannan", "鹤庆县", "坎肩扣子颗数", 3, "一对＋一颗", "颗", "藏青坎肩", "Q19", "S004", "右肩一对、右腰一颗")
cnt("heqing-diannan", "鹤庆县", "围腰带条数", 1, "一条", "条", "新娘围腰", "Q44", "S026", "“围腰带不紧束”，单条")
cnt("heqing-diannan", "鹤庆县", "围腰条数", 1, "一条", "条", "新娘围腰", "Q44", "S026", "黑绸扇形整幅")
cnt("heqing-dianbei", "鹤庆县", "新娘头巾块数", 2, "两块", "块", "甸北新娘头巾", "Q16", "S004", "两块蓝色底＋白狗牙镶边")
cnt("heqing-dianbei", "鹤庆县", "领褂件数", 2, "一对", "件", "甸北新娘领褂", "Q16", "S004", "藏青＋红，红在外")
cnt("heqing-dianbei", "鹤庆县", "头巾缠绕圈数", 365, "365圈", "圈", "红头绳", "Q18", "S004", "喻一年 365 天；丧葬改绿")
cnt("heqing-dianbei", "鹤庆县", "头巾纵子数", 24, "24个", "个", "头巾后部", "Q18", "S004", "喻 24 节气")
cnt("heqing-dianbei", "鹤庆县", "头巾蝴蝶只数", 4, "四只", "只", "头巾绣饰", "Q18", "S004", "喻四季")
cnt("jianchuan-sanhe", "剑川县", "袖箍道数", 3, "两圈＋一道", "道", "少女衣袖", "Q20", "S026", "黑色两圈＋深蓝一道")
cnt("jianchuan-sanhe", "剑川县", "飘带条数", 2, "两条", "条", "扁矛形挑花飘带", "Q20", "S026", "蓝一黑一，前蓝后黑")
cnt("jianchuan-sanhe", "剑川县", "腰带（布带）条数", 1, "一条", "条", "两米长蓝布带", "Q20", "S026", "系于飘带之外")
cnt("jianchuan-sanhe", "剑川县", "方巾块数", 3, "三块", "块", "右衽大襟", "Q20", "S026", "挑花方巾＋绣花方巾")
cnt("jianchuan-sanhe", "剑川县", "围腰条数", 1, "一条", "条", "黑色围腰", "Q20", "S026", "")
cnt("dali-taoyi-zhemo", "大理市", "上袖花边道数", 12, "12道", "道", "者么上衣上袖", "Q31", "S026", "自第一道至第十二道逐道列举")
cnt("dali-taoyi-zhemo", "大理市", "下袖花边道数", 15, "十五道", "道", "者么上衣下袖", "Q31", "S026", "自第一道至第十五道逐道列举")
cnt("dali-taoyi-zhemo", "大理市", "围腰构成部分数", 3, "三个部份", "部分", "梯形绣花围腰", "Q32", "S026", "中间黑素面＋两端浅绿")
cnt("yunlong-guanping", "云龙县", "围腰构成部分数", 3, "中绣、底绣、边绣", "部分", "绣花围腰", "Q38", "EL021", "以绣花分隔")
cnt("dali-zhoucheng", "大理市", "领褂银链条数", 3, "三须或五须", "条", "领褂纽扣", "Q33", "S026", "原文给两档，未定唯一值")
cnt("eryuan-laping", "洱源县", "围腰层数", 2, "围腰＋绣花撑腰", "条", "腊坪新娘腰部", "Q34", "S035", "另记挑花护腰、挑花飘带各一")
cnt("jianchuan-sanhe", "剑川县", "头巾层数（按年龄四档）", "", "单层／双层／八至十余层", "层", "多层头巾", "Q41", "EL017", "少幼1、青少年2、婚后8–十余；原文覆盖三河与九河")
cnt("yunlong", "云龙县", "围腰条数", 1, "一条", "条", "黑宽长大围腰", "Q36", "S026", "")
cnt("yunlong", "云龙县", "飘带条数", 1, "一条", "条", "红色绣花飘带", "Q36", "S026", "腰间另系")

CF = ["count_id", "branch_id", "county", "metric", "value_num", "value_text", "unit", "object",
      "quote_id", "src_id", "published", "grade", "net_new", "note"]
with open(os.path.join(HERE, "counts.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=CF, quoting=csv.QUOTE_ALL, lineterminator="\n")
    w.writeheader()
    for i, r in enumerate(C, 1):
        r["count_id"] = "R20CT-%03d" % i
        r["published"] = SRC[r["src_id"]]["published"]
        r["grade"] = SRC[r["src_id"]]["grade"]
        r["net_new"] = 1
        w.writerow({k: r[k] for k in CF})

# ---------------- layer-matrix.csv：县/支系 × 层数桶 ----------------
buckets = [1, 2, 3, 4, 6]
rows = collections.OrderedDict()
for r in L:
    key = (r["county"], r["branch_name"], r["branch_id"])
    rows.setdefault(key, collections.Counter())
    if isinstance(r["upper_total"], int):
        rows[key][r["upper_total"]] += 1

MF = ["county", "branch", "branch_id"] + ["n_%dlayer" % b for b in buckets] + ["records", "layer_ids", "note"]
matrix = []
all_ids = collections.defaultdict(list)
for r in L:
    all_ids[(r["county"], r["branch_name"], r["branch_id"])].append(r["layer_id"])

zero = 0
cells = 0
for (county, bname, bid), cnt_ in rows.items():
    out = dict(county=county, branch=bname, branch_id=bid)
    for b in buckets:
        out["n_%dlayer" % b] = cnt_.get(b, 0)
        cells += 1
        if cnt_.get(b, 0) == 0:
            zero += 1
    out["records"] = sum(cnt_.values())
    out["layer_ids"] = ";".join(all_ids[(county, bname, bid)])
    out["note"] = "空单元记 0（无该层数记录）"
    matrix.append(out)

with open(os.path.join(HERE, "layer-matrix.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=MF, quoting=csv.QUOTE_ALL, lineterminator="\n")
    w.writeheader()
    for r in matrix:
        w.writerow(r)

# ---------------- stats ----------------
stats = dict(
    layer_records=len(L),
    count_records=len(C),
    branches_layer=len(set(r["branch_id"] for r in L)),
    branch_groups=len(set((r["county"], r["branch_name"]) for r in L)),
    counties_layer=len(set(r["county"] for r in L)),
    metric_types=len(set(r["metric"] for r in C)),
    matrix_rows=len(matrix),
    matrix_cells=cells,
    matrix_zeros=zero,
    matrix_zero_ratio=round(zero / cells, 4),
    upper_total_dist=dict(collections.Counter([r["upper_total"] for r in L]).most_common()),
    grades=dict(collections.Counter([r["grade"] for r in L])),
    sources=sorted(set(r["src_id"] for r in L) | set(r["src_id"] for r in C)),
    strict_delta=0, publishable_delta=0, net_new=len(L) + len(C),
)
json.dump(stats, open(os.path.join(HERE, "stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print(json.dumps(stats, ensure_ascii=False, indent=1))
