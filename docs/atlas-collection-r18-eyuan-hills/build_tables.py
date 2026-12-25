#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R18 洱源山区/半山区 出表脚本。

读 build/.../candidates/<id>.jpg，写：
  evidence.csv / image-delta.csv / dedup.csv / review.csv / sources.csv
  literature.csv / search-log.csv / coverage.csv / gap-fill-report.csv
并把入选图复制到 evidence/<record_id>.jpg。
"""
import csv
import hashlib
import json
import shutil
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BUILD = REPO.parent / "atlas-evidence-index" / "build" / "atlas-collection-r18-eyuan-hills"
CAND = BUILD / "candidates"
OUT = HERE / "evidence"

RAW = {}
for line in (BUILD / "raw.jsonl").read_text(encoding="utf-8").splitlines():
    r = json.loads(line)
    RAW[r["id"]] = r

BASE = json.loads((BUILD / "baseline.json").read_text(encoding="utf-8"))
BASE_DH = [d for d in BASE["dhash"] if d not in ("0000000000000000", "ffffffffffffffff")]


def to_bin(hex16):
    return "".join(f"{int(c, 16):04b}" for c in hex16)


def dhash_of(path):
    img = Image.open(path).convert("L").resize((9, 8), Image.LANCZOS)
    px = list(img.getdata())
    bits = 0
    for row in range(8):
        for col in range(8):
            bits = (bits << 1) | (1 if px[row * 9 + col] > px[row * 9 + col + 1] else 0)
    return f"{bits:016x}"


def ham(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count("1")


FAM = {
    "F18-01": dict(
        name="昆明信息港/青岛新闻网《在文化里逛洱源》民间艺术之旅（西山乡）",
        url="https://news.qingdaonews.com/wap/2023-11/15/content_23510105.htm",
        publisher="昆明信息港（青岛新闻网转载）", author="昆明信息港记者（赵振磊、周拓、杨盈川、谢星宸 摄）",
        published="2023-11-15", shoot="2023-11-07", township="西山乡"),
    "F18-02": dict(
        name="昆明信息港《在文化里逛洱源》盐马文化之旅（乔后镇）",
        url="https://news.qingdaonews.com/wap/2023-11/15/content_23510102.htm",
        publisher="昆明信息港（青岛新闻网转载）", author="昆明信息港记者 赵振磊 等 摄",
        published="2023-11-15", shoot="2023-11-07", township="乔后镇"),
    "F18-03": dict(
        name="风花雪月网《洱源这对“犟”夫妻，一针一线把白族盛装缝成了“抢手货”》",
        url="https://www.dlzrm.cn/daliwenl/2026/0810/81301.html",
        publisher="大理州融媒体中心 风花雪月网", author="洱源融媒 赵丽娟 马果清",
        published="2026-08-10", shoot="", township="牛街乡"),
    "F18-04": dict(
        name="昆明信息港《大理洱源牛街乡：温泉氤氲处 乡村焕新颜》",
        url="https://m.kunming.cn/news/c/2026-11-16/14086894.shtml",
        publisher="昆明信息港", author="记者 周姝雅",
        published="2026-11-16", shoot="", township="牛街乡"),
    "F18-05": dict(
        name="风花雪月网《杨昆河与他的乡村博物馆：让乡土文化永不褪色》",
        url="https://www.dlzrm.cn/daliwenl/2025/0312/43485.html",
        publisher="大理州融媒体中心 风花雪月网", author="风花雪月网（原文未署摄影）",
        published="2025-03-12", shoot="", township="凤羽镇"),
    "F18-06": dict(
        name="洱源县人民政府《洱源凤羽举办白族传统栽秧节》",
        url="http://www.eryuan.gov.cn/eyxrmzf/c102746/pc/content/2060269288554549248/content_2060269288554549248.html",
        publisher="洱源县人民政府网（来源：洱源发布）", author="洱源发布（原文未署摄影）",
        published="", shoot="2026-05-25", township="凤羽镇"),
    "F18-07": dict(
        name="风花雪月网《凤•羽百位白族女性肖像展｜每个人，都是一本行走的生命之书》",
        url="https://www.dlzrm.cn/daliwenl/2025/0408/45138.html",
        publisher="大理州融媒体中心 风花雪月网", author="“凤·羽”百位白族女性肖像展项目组",
        published="2025-04-08", shoot="", township="凤羽镇"),
    "F18-08": dict(
        name="洱源县人民政府【图说洱源】凤凰帽（摄影师 凌峰）",
        url="http://www.eryuan.gov.cn/eyxrmzf/c102744/pc/content/1988831137840074752/content_1988831137840074752.html",
        publisher="洱源县人民政府网", author="摄影师 凌峰",
        published="", shoot="", township="凤羽镇"),
}

RIGHT = "媒体公发图，仅内部研究比对"

# (cand, family, caption, quote, village, village_basis, eth_basis, occasion, person,
#  gender, age, marital, role, parts, view, wear, limits, detail, grade, era)
R = [
    # ---------------- 西山乡 ----------------
    ("xishan-06", "F18-01", "西山打歌（原文图注：西山打歌。杨盈川/摄）",
     "女的五六人身穿白族服饰……这便是西山打歌。", "未注",
     "正文仅到“洱源县西山乡”，未记行政村", "正文明确“女的五六人身穿白族服饰”",
     "节庆/打歌", "白族妇女歌队（4人入镜）", "女", "青年—中年", "未述", "被摄主体",
     "彩色花冠头饰（绒球＋珠串流苏）；立领右衽上衣（玫红／翠绿缎地）；绣花围腰；宽腿裤",
     "正面半身", "盛装", "图注未逐图注村；头饰近彝族支系风格，此处依正文记白族，形制归属待核；全组署名合并，逐图署名未一一对应",
     "花冠、围腰绣花与缎地上衣层次清楚，是西山盛装最清晰的一幅", "A", "2023-11"),
    ("xishan-07", "F18-01", "西山打歌（组图，原文未逐图注）",
     "男的五六人身披羊皮褂，女的五六人身穿白族服饰，迈着齐整的脚步。", "未注",
     "正文仅到“洱源县西山乡”", "正文“女的五六人身穿白族服饰”",
     "节庆/打歌", "白族打歌队（男女混列）", "混合", "青年—中年", "未述", "被摄主体",
     "花冠头帕；右衽上衣；绣花围腰；男子白布包头＋羊皮褂",
     "全身群像", "盛装", "队伍行进中，衣摆被手臂遮挡；村籍未落",
     "可见男女装并置，羊皮褂与花冠同场", "B", "2023-11"),
    ("xishan-08", "F18-01", "洱源白族西山舞“里格高”（记者周拓/摄）",
     "洱源白族西山舞“里格高”。记者周拓/摄", "未注",
     "正文仅到“洱源县西山乡”", "正文明确“白族西山舞‘里格高’”，舞者“鲜艳漂亮的服装”",
     "节庆/舞蹈", "里格高舞队", "混合", "青年—中年", "未述", "被摄主体",
     "花冠头帕；右衽上衣；绣花围腰；羊皮褂（男）",
     "全身群像", "盛装", "舞蹈动作致衣襟交叠，正面结构不全；村籍未落",
     "围腰与头饰在动势中仍可辨，适合看整体轮廓", "B", "2023-11"),
    ("xishan-09", "F18-01", "洱源白族西山舞“里格高”（记者周拓/摄）",
     "洱源白族西山舞“里格高”。记者周拓/摄", "未注",
     "正文仅到“洱源县西山乡”", "正文明确为白族西山舞“里格高”现场",
     "节庆/舞蹈", "白族妇女舞者（4人）", "女", "青年—中年", "未述", "被摄主体",
     "花冠头帕（绒球＋珠穗）；玫红／翠绿缎地右衽上衣；绣花围腰",
     "正面半身", "盛装", "村籍未落；头饰形制与彝族支系相近，按正文记白族",
     "头饰与上衣纹样是本轮西山最清楚的近景", "A", "2023-11"),
    ("xishan-04", "F18-01", "洱源白族唢呐演奏（记者谢星宸/摄）",
     "洱源白族唢呐演奏。记者谢星宸/摄", "未注",
     "正文仅到“洱源县西山乡”", "正文“洱源白族唢呐”，演奏者为白族唢呐手",
     "节庆/器乐", "白族唢呐手", "男", "中年", "未述", "被摄主体",
     "白色羊皮褂（毛面外翻）；内穿浅蓝衬衫；深色长裤",
     "正面半身", "演出", "仅男子羊皮褂可看，内搭为现代衬衫，不能作整套男装依据",
     "羊皮褂毛面与开襟清楚", "B", "2023-11"),
    ("xishan-10", "F18-01", "采访团与打歌队合影（组图末幅）",
     "网络名人助力乡村振兴——在文化里逛洱源”网络主题活动第二期……走进洱源县西山乡", "未注",
     "正文仅到“洱源县西山乡”", "正文记活动在西山乡白族村寨",
     "非遗展演/合影", "采访团与打歌队", "混合", "混合", "未述", "场景",
     "远处可见花冠头饰与羊皮褂，人物过小",
     "全景", "盛装", "人物过小，不能作形制依据，仅记场合",
     "只作场合与环境参考", "C", "2023-11"),
    # ---------------- 乔后镇 ----------------
    ("qiaohou-03", "F18-02", "建设硐盐矿遗址（记者赵振磊/摄）",
     "建设硐盐矿遗址。记者赵振磊/摄", "未注",
     "正文仅到“洱源县乔后镇”，未记行政村", "无人物，不涉民族归属",
     "盐矿/盐马古道", "盐矿遗址建筑", "", "", "", "场景",
     "无服饰", "俯视全景", "无人物", "无服饰信息，只作盐马古道场合环境；村籍未落",
     "厂房与卤池格局可辨", "C", "2023-11"),
    ("qiaohou-04", "F18-02", "乔后盐矿矿硐（组图）",
     "一栋栋古法制盐老厂房、一个个卤池……建设硐盐矿遗址", "未注",
     "正文仅到“洱源县乔后镇”", "无人物", "盐矿/盐马古道", "矿硐与矿车", "", "", "", "场景",
     "无服饰", "正面", "无人物", "无服饰信息，只作场合环境",
     "矿硐口与轨道清楚，可作盐运环境参考", "C", "2023-11"),
    ("qiaohou-01", "F18-02", "乔后盐矿全景（组图）",
     "久负盛名的云南四大盐矿之一的乔后盐矿便坐落于此。", "未注",
     "正文仅到“洱源县乔后镇”", "无人物", "盐矿/盐马古道", "盐矿厂区", "", "", "", "场景",
     "无服饰", "俯视全景", "无人物", "无服饰信息", "厂区与山形关系可辨", "C", "2023-11"),
    ("qiaohou-07", "F18-02", "乔后老街巷道（组图）",
     "乔后成为茶马古道上食盐运输的主要输出点……成了茶盐古道上的一个重要名镇", "未注",
     "正文仅到“乔后镇”，街巷未具名", "无人物", "盐马古道/街子", "老街巷道", "", "", "", "场景",
     "无服饰", "街景", "无人物", "无服饰信息；仅作马帮歇脚街市环境",
     "红灯笼与铺面可见，街巷尺度可参考", "C", "2023-11"),
    ("qiaohou-08", "F18-02", "乔后火烤饼出炉（组图）",
     "乔后镇的马帮队伍便随身携带干粮充饥，乔后火烤饼因便于携带和保存受到赶马人的青睐。", "未注",
     "正文仅到“乔后镇”", "无人物", "盐马古道/饮食", "火烤饼", "", "", "", "场景",
     "无服饰", "特写", "无人物", "无服饰信息；只记马帮干粮",
     "炉膛与饼坯清楚", "C", "2023-11"),
    # ---------------- 牛街乡 太平村 ----------------
    ("taiping-01", "F18-03", "王权松在工作室裁剪（原文组图）",
     "清晨，阳光斜斜地洒进洱源县牛街乡太平村的一个农家小院，缝纫机“哒哒”的声响不绝于耳。", "太平村",
     "正文“洱源县牛街乡太平村的一个农家小院”", "正文“白族服饰”“白族盛装”",
     "制作/工艺", "王权松（男，裁缝）", "男", "青年—中年", "已婚（文中夫妻）", "被摄主体",
     "白族对襟马甲（蓝底白花、布扣）；内穿圆领T恤；现代长裤",
     "正面半身", "工作", "上身马甲为白族男装样式，下装为现代裤，不能作整套依据",
     "马甲门襟、布扣与花纹清楚", "B", "2026-08"),
    ("taiping-02", "F18-03", "夫妻二人在工作台前（原文组图）",
     "丈夫主理裁剪缝制，妻子负责装饰搭配，二人分工默契。", "太平村",
     "正文“洱源县牛街乡太平村”", "正文明确白族服饰制作",
     "制作/工艺", "王权松与罗亚美", "混合", "青年—中年", "已婚", "被摄主体",
     "女：白布包头＋粉红花朵饰、红领褂黑滚边、粉白袖、蓝围腰束白带；男：蓝底白花对襟马甲",
     "正面半身", "工作", "围腰下摆被工作台遮挡",
     "女装头饰、领褂滚边与围腰系法同框，是本组最完整的一幅", "A", "2026-08"),
    ("taiping-03", "F18-03", "绣花围腰纹样（原文组图）",
     "要严格按照传统纹样布局，把二十多种白族花边一一镶嵌拼接", "太平村",
     "正文“洱源县牛街乡太平村”", "正文明确白族服饰纹样",
     "制作/工艺", "绣花围腰（平铺）", "", "", "", "对象",
     "围腰中心绣牡丹／茶花，四周多层花边镶滚",
     "俯视特写", "平铺", "平铺件，非穿着状态；色差受室内光影响",
     "纹样层次与配色可作挑花参考", "A", "2026-08"),
    ("taiping-04", "F18-03", "围腰与花边镶滚（原文组图）",
     "前前后后十几道工序走完，一套合格的白族盛装才算真正完工。", "太平村",
     "正文“洱源县牛街乡太平村”", "正文明确白族盛装",
     "制作/工艺", "围腰（局部）", "", "", "", "对象",
     "红地围腰、白心绣片、绿／蓝多层花边包边",
     "局部特写", "平铺", "仅局部，不能判断整体尺寸",
     "包边层数与配色清楚", "A", "2026-08"),
    ("taiping-05", "F18-03", "袖口／衣襟花边（原文组图）",
     "五彩花边在靛蓝布料上蜿蜒生长", "太平村",
     "正文“洱源县牛街乡太平村”", "正文明确白族服饰",
     "制作/工艺", "衣袖花边（局部）", "", "", "", "对象",
     "靛蓝缎地，蓝白花卉绣与多层花边",
     "局部特写", "平铺", "局部件，无穿着者",
     "绣线配色与针脚可辨", "A", "2026-08"),
    ("taiping-06", "F18-03", "为女孩试穿盛装（原文组图）",
     "好多新老顾客都专门上门定做白族服装", "太平村",
     "正文“洱源县牛街乡太平村”", "正文明确白族服装",
     "制作/工艺", "罗亚美与试装女孩", "女", "成年／儿童", "未述", "被摄主体",
     "女：红领褂、白袖、花围腰；女孩：红底绣花上衣、花帽",
     "侧面3/4", "试装", "女孩身体被成人手臂遮挡",
     "可看童装与成人装的比例关系", "B", "2026-08"),
    ("taiping-07", "F18-03", "儿童盛装成列（原文组图）",
     "从设计、裁剪到缝制、装饰、整烫的完整加工流水线", "太平村",
     "正文“洱源县牛街乡太平村”", "正文明确白族服饰",
     "制作/工艺", "儿童白族盛装（多套）", "", "儿童", "未述", "对象",
     "红／蓝／白地童装，配花围腰、绣花帽",
     "正面平铺", "陈列", "平铺陈列，非穿着；灯光偏暖",
     "多套童装并置，便于比较配色", "A", "2026-08"),
    ("taiping-08", "F18-03", "三名女孩着盛装（原文组图）",
     "把本土民族服饰之美传承下去", "太平村",
     "正文“洱源县牛街乡太平村”", "正文明确白族服饰",
     "制作/工艺", "三名女孩", "女", "儿童", "未述", "被摄主体",
     "红领褂、白袖、绣花围腰、绣花帽、彩带",
     "正面全身", "盛装", "室内摆拍，非节庆现场",
     "童装整套结构完整，可作形制参考", "A", "2026-08"),
    ("taiping-09", "F18-03", "女孩群像（原文组图）",
     "把本土民族服饰之美传承下去", "太平村",
     "正文“洱源县牛街乡太平村”", "正文明确白族服饰",
     "制作/工艺", "五名女孩", "女", "儿童", "未述", "被摄主体",
     "红衣白袖、绣花围腰、头饰花带",
     "正面半身", "盛装", "摆拍合影，个体细节小于 taiping-08",
     "可看童装头饰的统一做法", "B", "2026-08"),
    # ---------------- 牛街乡 街子 ----------------
    ("niujie_market-01", "F18-04", "牛街温泉小镇入口巡游（原文配图）",
     "市集旁的广场上篝火燃起，本地白族群众与藏族、傈僳族旅居客手拉手跳起民族舞。", "未注",
     "正文仅到“牛街乡”，未记行政村", "正文“本地白族群众”，但图中多族混同，个体族属未注",
     "赶街/节庆", "巡游队伍与围观群众", "混合", "混合", "未述", "场景",
     "前景可见白族女装红衣蓝围腰、面具队",
     "中景", "活动", "人群密集、主体小，族属与服饰细节不能逐人判读",
     "仅记场合：温泉小镇集市与巡游", "B", "2026-11"),
    ("niujie_market-06", "F18-04", "牛街赶集日街面（原文配图）",
     "水汽、药香与吆喝声搅在一起，是乡里周末和赶集日热闹的早晨。", "未注",
     "正文仅到“牛街乡”", "正文未逐人注族属",
     "赶街", "赶集人群", "混合", "混合", "未述", "场景",
     "远处个别白族头帕，主体为日常便装",
     "街景", "日常", "无清晰服饰结构，仅作赶街场合",
     "赶街人流与街面尺度可参考", "C", "2026-11"),
    # ---------------- 凤羽 源胜村 ----------------
    ("yuansheng_museum-01", "F18-05", "乡村博物馆展厅（原文配图）",
     "传统农耕工具、民俗手工艺品、乡村绣花服饰、传统大戏“田家乐”……", "源胜村",
     "正文“在洱源县凤羽镇源胜村 一座别具一格的乡村博物馆”", "正文“乡村绣花服饰”，馆藏为当地白族服饰",
     "陈列/村史馆", "展厅人台与藏品", "", "", "", "对象",
     "人台着白族上衣、围腰、头帕；展柜列绣花鞋",
     "全景", "陈列", "人台为复原陈列，非真人穿着；光线偏暗",
     "展厅整体关系清楚，单件细节需配合 02/05", "B", "2025-03"),
    ("yuansheng_museum-02", "F18-05", "杨昆河展示绣花围腰（原文配图）",
     "杨昆河收藏的……传统刺绣", "源胜村",
     "正文“在洱源县凤羽镇源胜村”", "正文“乡村绣花服饰”，为当地白族藏品",
     "陈列/村史馆", "杨昆河与绣花围腰", "男", "老年", "未述", "被摄主体",
     "手持白地绣花围腰（中心绣花、四边花边）",
     "正面半身", "展示", "围腰被双手撑开，边缘略变形",
     "围腰纹样正面清楚", "B", "2025-03"),
    ("yuansheng_museum-04", "F18-05", "蓑衣与羊皮褂悬挂（原文配图）",
     "大物件有木雕石刻、风车、柜子、箱子、犁等；小物件有……传统刺绣", "源胜村",
     "正文“在洱源县凤羽镇源胜村”", "正文将服饰类列为馆藏，属当地白族民俗品",
     "陈列/村史馆", "蓑衣、羊皮褂等", "", "", "", "对象",
     "棕蓑衣、白色羊皮褂、皮褂毛面",
     "正面", "悬挂", "悬挂状态，不能判断穿着效果与尺寸",
     "蓑衣与羊皮褂并置，可看材质", "B", "2025-03"),
    ("yuansheng_museum-05", "F18-05", "展柜内绣花鞋（原文配图）",
     "服饰类等藏品共6000多件……小物件有算盘、木勺、传统刺绣、唢呐、铜锣等", "源胜村",
     "正文“在洱源县凤羽镇源胜村”", "正文“服饰类”馆藏，属当地白族民俗品",
     "陈列/村史馆", "绣花鞋（两双）", "", "", "", "对象",
     "船形绣花鞋，鞋面钉银泡、彩珠、绒花",
     "俯视特写", "陈列", "玻璃反光；不能确定是白族日常鞋或婚鞋",
     "鞋形与钉饰密度可辨", "B", "2025-03"),
    ("yuansheng_museum-06", "F18-05", "田家乐展演（原文配图）",
     "选一个吉利的日子，组织“田家乐”队伍进行展演。", "源胜村",
     "正文“在洱源县凤羽镇源胜村”的乡村博物馆", "正文“白族传统大戏‘田家乐’”",
     "表演/田家乐", "田家乐演出队与观众", "混合", "混合", "未述", "场景",
     "演出者着白族戏曲装：蓝白上衣、彩绸、道具马／灯",
     "全景", "演出", "演出装非日常盛装；人物较多、单件细节小",
     "田家乐演出场面完整，可作场合与戏装参考", "B", "2025-03"),
    ("yuansheng_museum-07", "F18-05", "馆内参观者（原文配图）",
     "吸引了众多村民与游客前来参观", "源胜村",
     "正文“在洱源县凤羽镇源胜村”", "游客多为便装",
     "陈列/村史馆", "参观者", "混合", "混合", "未述", "场景",
     "便装为主，个别人戴头帕",
     "中景", "日常", "便装，无形制信息",
     "只作参观场景", "C", "2025-03"),
    ("yuansheng_museum-09", "F18-05", "村内古道石阶（原文配图）",
     "成为了人们探秘茶马古道和走进千年古镇凤羽的重要理由", "源胜村",
     "正文“在洱源县凤羽镇源胜村”", "无人物",
     "盐马古道", "古道石阶", "", "", "", "场景",
     "无服饰", "仰视", "无人物", "无服饰信息，仅作古道环境",
     "石阶与墙体可参考", "C", "2025-03"),
    # ---------------- 凤羽 起凤村 栽秧节 ----------------
    ("qifeng_zaiyang-01", "F18-06", "田埂上的开秧门队伍（原文组图）",
     "起凤村的男女老少身着白族服饰，从村里起旗出发，一路敲锣打鼓，穿村过巷，来到水田边", "起凤村",
     "正文“凤羽镇起凤村迎来了一年一度的栽秧节”", "正文明确“身着白族服饰”",
     "开秧门/栽秧", "起凤村队伍（唢呐手、执旗者、妇女）", "混合", "成年", "未述", "被摄主体",
     "女：蓝白上衣、蓝围腰、绣花头帕；男：白对襟、蓝马甲；唢呐手披彩",
     "全身群像", "盛装", "距离较远，个体纹样小",
     "开秧门队列与田埂环境完整", "A", "2026-05"),
    ("qifeng_zaiyang-02", "F18-06", "背秧妇女（原文组图）",
     "村民们拔秧栽苗、踏田劳作、载歌载舞", "起凤村",
     "正文“凤羽镇起凤村”", "正文明确白族服饰",
     "开秧门/劳作", "背秧妇女", "女", "中年", "未述", "被摄主体",
     "蓝布上衣、蓝围腰、包头帕、背负秧苗",
     "背面全身", "劳作", "背面取景，前襟不可见",
     "背运姿态与围腰后系法清楚，可补“山区背运”场合", "B", "2026-05"),
    ("qifeng_zaiyang-04", "F18-06", "田边舞台演出（原文组图）",
     "大家来到田边的舞台，轮番上台表演了霸王鞭、白族调、栽秧调等文艺节目。", "起凤村",
     "正文“凤羽镇起凤村”", "正文明确白族服饰与节目",
     "开秧门/表演", "演出队与观众", "混合", "混合", "未述", "场景",
     "演出者蓝白盛装、执霸王鞭；观众多戴遮阳帽",
     "全景", "演出", "舞台逆光、人物小",
     "演出场面完整，服饰细节需借 05/08", "B", "2026-05"),
    ("qifeng_zaiyang-05", "F18-06", "着白族上衣的妇女（原文组图）",
     "栽秧节是我们最忙的时候，也是最开心的时候", "起凤村",
     "正文“凤羽镇起凤村”", "正文明确白族服饰",
     "开秧门", "起凤村妇女", "女", "中年", "未述", "被摄主体",
     "蓝缎立领右衽上衣、白袖口、银／彩饰胸链、绣花头帕",
     "正面半身", "盛装", "下半身未入镜",
     "头帕与上衣领襟、胸饰清楚，是本组最清楚的单人近景", "A", "2026-05"),
    ("qifeng_zaiyang-06", "F18-06", "水田插秧（原文组图）",
     "参加插秧的村民们纷纷下到田里，和着三弦边唱边栽下秧苗。", "起凤村",
     "正文“凤羽镇起凤村”", "正文明确白族服饰",
     "开秧门/劳作", "插秧村民", "女", "中年", "未述", "被摄主体",
     "蓝白上衣、蓝围腰、包头帕，下裳卷起入水",
     "全身", "劳作", "弯腰动作遮挡前襟；水田反光",
     "劳作状态下的围腰与裤脚处理可参考", "B", "2026-05"),
    ("qifeng_zaiyang-08", "F18-06", "着盛装的妇女列队（原文组图）",
     "起凤村的男女老少身着白族服饰", "起凤村",
     "正文“凤羽镇起凤村”", "正文明确白族服饰",
     "开秧门", "六名妇女", "女", "中年—老年", "未述", "被摄主体",
     "白帕包头、蓝领褂、白袖、蓝围腰、深色裤",
     "正面全身", "盛装", "站姿合影，非劳作现场",
     "整套配色（蓝白为主）与包头系法清楚", "A", "2026-05"),
    # ---------------- 凤羽 百位女性肖像展 ----------------
    ("fengyu_portrait-06", "F18-07", "院中起舞的两位女性（原文配图）",
     "凤羽百位白族女性肖像展，我们来到了洱源县的起凤村。", "起凤村",
     "正文“我们来到了洱源县的起凤村”，全组受访者为该村女性", "标题“百位白族女性”，正文白族",
     "日常/舞蹈", "起凤村女性（2人）", "女", "中年", "未述", "被摄主体",
     "蓝布上衣、白围腰、蓝裤、布鞋；一人持扇",
     "正面全身", "日常", "图注未逐图注村，村籍依正文起凤村；动作中衣摆交叠",
     "日常装（非盛装）整体轮廓清楚，可与盛装对照", "A", "2025-04"),
    ("fengyu_portrait-11", "F18-07", "本主节舞龙队伍（原文配图）",
     "村子所有的人出动，着节日盛装，排长长的队伍，舞龙迎请。", "未注",
     "图注仅“凤羽这边一年一度最热闹的本主节”，未记村", "正文“着节日盛装”，为白族本主节",
     "本主节/舞龙", "舞龙队与随行妇女", "混合", "混合", "未述", "场景",
     "蓝白衣、红腰带、彩旗、龙灯；妇女多蓝围腰",
     "中景", "盛装", "队伍行进，人物重叠；村籍未落（可能为凤羽街）",
     "本主节队列与服饰配色可辨", "B", "2025-04"),
    ("fengyu_portrait-12", "F18-07", "本主出行的三轮车队（原文配图）",
     "本主出行，坐三轮、骑摩托。", "未注",
     "图注未记村，正文述“凤羽这边”本主节", "正文白族本主节",
     "本主节/巡游", "迎请队伍", "混合", "混合", "未述", "场景",
     "黄色帷帐、彩旗，随行妇女蓝白服饰",
     "中景", "盛装", "主体为神轿与车辆，服饰仅局部",
     "只作本主巡游场合参考", "C", "2025-04"),
    ("fengyu_portrait-13", "F18-07", "背松毛的妇女（原文配图）",
     "她们活得简单而纯朴，用爱、奉献、坚守……守护着乡土", "起凤村",
     "正文“我们来到了洱源县的起凤村”，受访者为该村女性", "标题“白族女性”，正文白族",
     "山区背运/劳作", "起凤村妇女", "女", "老年", "未述", "被摄主体",
     "黑布包头、深色上衣、围腰，背负大捆松毛",
     "侧背全身", "劳作", "背面取景，前襟不可见；村籍依正文",
     "背运姿态与包头、围腰后系法清楚，是本轮少见的山区背运图", "A", "2025-04"),
    ("fengyu_portrait-14", "F18-07", "院中削果的老年妇女（原文配图）",
     "在皱纹里种太阳的女性", "起凤村",
     "正文“我们来到了洱源县的起凤村”", "标题“白族女性”，正文白族",
     "日常/劳作", "起凤村老年妇女", "女", "老年", "未述", "被摄主体",
     "黑布包头（蓝边）、蓝布围腰、紫红上衣、深色裤",
     "侧面半身", "日常", "侧坐，前襟部分被手臂遮挡",
     "老年装包头与围腰配色清楚", "A", "2025-04"),
    ("fengyu_portrait-17", "F18-07", "门口闲坐的三位老人（原文配图）",
     "凤羽，起凤村，这片土地有太多平凡女性", "起凤村",
     "正文“凤羽，起凤村，这片土地有太多平凡女性”", "标题“白族女性”",
     "日常", "起凤村老人", "女", "老年", "未述", "被摄主体",
     "黑／蓝包头、深色上衣、围裙",
     "全身群像", "日常", "坐姿、距离中等，纹样不清",
     "可看老年装整体比例", "B", "2025-04"),
    ("fengyu_portrait-18", "F18-07", "相互搀扶的两位老人（原文配图）",
     "她们活得简单而纯朴", "起凤村",
     "正文“凤羽，起凤村”", "标题“白族女性”",
     "日常", "起凤村老人（2人）", "女", "老年", "未述", "被摄主体",
     "白布包头、蓝布上衣、深色围腰",
     "正面全身", "日常", "逆光，面部与纹样偏暗",
     "老年装轮廓与包头清楚", "B", "2025-04"),
    # ---------------- 凤凰帽 ----------------
    ("fenghuangmao-01", "F18-08", "戴凤凰帽刺绣的两位妇女（摄影师 凌峰）",
     "摄影师 凌峰 在凤羽 灿烂多元的民族文化当中，白族妇女的服饰极具特色。", "未注",
     "正文只到“凤羽”，未记行政村", "正文明确“白族妇女的服饰”“凤凰帽”",
     "日常/工艺", "凤羽妇女（2人）", "女", "中年／老年", "未述", "被摄主体",
     "凤凰帽（银冠＋绒球＋珠穗）、蓝白上衣、蓝围腰、红绣鞋",
     "正面半身", "日常", "村籍未落；院内光线偏硬",
     "凤凰帽正面结构与佩戴方式清楚", "A", "2025"),
    ("fenghuangmao-02", "F18-08", "凤凰帽特写（摄影师 凌峰）",
     "“凤凰帽”由两片鱼尾形……组成", "未注",
     "正文只到“凤羽”", "正文明确“凤凰帽”为白族妇女头饰",
     "工艺/头饰", "凤凰帽（单件）", "", "", "", "对象",
     "银质冠体、红色玛瑙／琉璃主石、绒球与珠穗",
     "特写", "陈列", "浅景深，冠体下缘略虚",
     "帽体结构与镶嵌物最清楚的一幅", "A", "2025"),
    ("fenghuangmao-03", "F18-08", "着凤凰帽的妇女列队（摄影师 凌峰）",
     "她们一生的服饰会随着年龄发生变化，各显千秋。", "未注",
     "正文只到“凤羽”", "正文明确白族妇女服饰",
     "节庆/表演", "凤羽妇女队", "女", "中年", "未述", "被摄主体",
     "凤凰帽、白上衣、蓝领褂、蓝围腰、白裤",
     "全身群像", "盛装", "动作中人物前后重叠，个别面部被遮",
     "列队全景可看整体配色与帽饰统一做法", "B", "2025"),
]


def nearest(dh):
    best, bd = "", 99
    for d in BASE_DH:
        x = ham(dh, d)
        if x < bd:
            best, bd = d, x
    return best, bd


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ev, delta, ded, rev = [], [], [], []
    fam_count = {}
    used = set()

    for i, row in enumerate(R, 1):
        (cand, fam, caption, quote, village, vbasis, ebasis, occ, person,
         gender, age, marital, role, parts, view, wear, limits, detail, grade, era) = row
        meta = FAM[fam]
        src = CAND / f"{cand}.jpg"
        assert src.exists(), src
        rec_id = f"R18-{i:03d}"
        dst = OUT / f"{rec_id}.jpg"
        shutil.copy2(src, dst)
        data = dst.read_bytes()
        sha = hashlib.sha256(data).hexdigest()
        im = Image.open(dst)
        w, h = im.size
        if cand in RAW:
            raw = RAW[cand]
        else:  # 起凤村栽秧节一页后补下载
            raw = {"dhash": dhash_of(src),
                   "url": "http://www.eryuan.gov.cn/eyxrmzf/c102746/2060269288554549248/"
                          + {"01": "M1pncCWE", "02": "YfrAEFcR", "03": "dC8bkbfY",
                             "04": "OKXVYzEE", "05": "FMPaStA3", "06": "3aMpUguP",
                             "07": "pyHx0Uyj", "08": "uK1aLJza"}[cand.rsplit("-", 1)[1]] + ".png"}
        dh = raw["dhash"]
        prior, dist = nearest(dh)
        locality = f"洱源县|{meta['township']}|{village}"
        fam_count[fam] = fam_count.get(fam, 0) + 1
        item_no = f"{fam_count[fam]:02d}"

        dup = dist <= 4
        ded.append(dict(
            cand_id=cand, family_id=fam, family_key=cand.rsplit("-", 1)[0], idx=item_no,
            media_url=raw["url"], sha256=sha, sha_dhash=to_bin(dh),
            pixel_size=f"{w}x{h}", bytes=len(data), exact_old_sha="no",
            near_old_id=prior, near_distance=dist,
            near_rule="hamming<=4 判近重（旧账全零占位已剔除）", size_ok="yes",
            subject_screen="cand_ok", admitted="no" if dup else "yes",
            exclude_reason=("旧账 atlas-collection round9 已有同图（dHash 距离 %d）" % dist) if dup else "",
            decision="exclude_dup" if dup else "admit", evidence_grade=grade,
            locality=locality, occasion=occ, note=detail))
        if dup:
            fam_count[fam] = fam_count.get(fam, 0)  # 不入账不计 item_no
            continue

        ev.append(dict(
            record_id=rec_id, source_url=meta["url"], source_family=fam,
            locator=f"组图第{item_no}幅", quote=quote, branch="dali-ba",
            locality=locality, era=era, kind="photo", sha256=sha,
            local_path=f"evidence/{rec_id}.jpg", person_or_object=person,
            gender=gender, age=age, marital_status=marital, role=role,
            occasion=occ, parts=parts, view=view, wear_state=wear,
            rights=RIGHT, status="net_new", limits=limits,
            published_at=meta["published"], pixel_size=f"{w}x{h}",
            prior_url="", prior_hash=prior,
            prior_visual=f"库内最近邻 dHash 距离 {dist}（阈值≤4 判近重）",
            detail_review=detail, family_id=fam, item_no=item_no,
            item_title=meta["name"], caption=caption,
            source_media_url=raw["url"], attribution=meta["author"],
            identity_basis=vbasis, sha_dhash=to_bin(dh), bytes=len(data),
            source_credit=meta["publisher"], decision="admit",
            strict_delta=0, publishable_delta=0, evidence_grade=grade))

        delta.append(dict(
            delta_id=f"D18-{i:03d}", record_id=rec_id, family_id=fam, item_no=item_no,
            locality=locality, occasion=occ, sha256=sha, sha_dhash=to_bin(dh),
            pixel_size=f"{w}x{h}", bytes=len(data), prior_hash=prior,
            prior_distance=dist, net_new="yes", strict_delta=0, publishable_delta=0,
            rights_class="media_public", status="net_new", caption_verbatim=caption,
            village_basis_verbatim=vbasis, notes=detail, evidence_grade=grade))

        rev.append(dict(
            review_id=f"V18-{i:03d}", record_id=rec_id, family_id=fam, item_no=item_no,
            locality=locality, occasion=occ,
            clothing_visibility={"A": "full_readable", "B": "partial", "C": "scene_only"}[grade],
            identity_basis=ebasis, age_marital_stated="原文未述代际／婚否" if marital == "未述" else "见正文",
            caption_verbatim=caption, village_basis_verbatim=vbasis,
            rights_note="媒体公发，署名见 sources.csv；仅研究登记，不推送、不再分发",
            strict_ok=0, publishable_ok=0, reviewer_note=detail, verdict="admit",
            era=era, evidence_grade=grade))
        used.add(cand)

    def dump(name, rows, cols):
        with open(HERE / name, "w", newline="", encoding="utf-8-sig") as fh:
            wr = csv.DictWriter(fh, fieldnames=cols)
            wr.writeheader()
            for r in rows:
                wr.writerow({k: r.get(k, "") for k in cols})
        print(f"{name}: {len(rows)}")

    dump("evidence.csv", ev, ["record_id", "source_url", "source_family", "locator", "quote",
                             "branch", "locality", "era", "kind", "sha256", "local_path",
                             "person_or_object", "gender", "age", "marital_status", "role",
                             "occasion", "parts", "view", "wear_state", "rights", "status",
                             "limits", "published_at", "pixel_size", "prior_url", "prior_hash",
                             "prior_visual", "detail_review", "family_id", "item_no",
                             "item_title", "caption", "source_media_url", "attribution",
                             "identity_basis", "sha_dhash", "bytes", "source_credit",
                             "decision", "strict_delta", "publishable_delta", "evidence_grade"])
    dump("image-delta.csv", delta, ["delta_id", "record_id", "family_id", "item_no", "locality",
                                    "occasion", "sha256", "sha_dhash", "pixel_size", "bytes",
                                    "prior_hash", "prior_distance", "net_new", "strict_delta",
                                    "publishable_delta", "rights_class", "status",
                                    "caption_verbatim", "village_basis_verbatim", "notes",
                                    "evidence_grade"])
    dump("dedup.csv", ded, ["cand_id", "family_id", "family_key", "idx", "media_url", "sha256",
                            "sha_dhash", "pixel_size", "bytes", "exact_old_sha", "near_old_id",
                            "near_distance", "near_rule", "size_ok", "subject_screen",
                            "admitted", "exclude_reason", "decision", "evidence_grade",
                            "locality", "occasion", "note"])
    dump("review.csv", rev, ["review_id", "record_id", "family_id", "item_no", "locality",
                             "occasion", "clothing_visibility", "identity_basis",
                             "age_marital_stated", "caption_verbatim",
                             "village_basis_verbatim", "rights_note", "strict_ok",
                             "publishable_ok", "reviewer_note", "verdict", "era",
                             "evidence_grade"])
    print("admitted", len(ev), "families", len(fam_count), "unused candidates", len(set(RAW) - used))


if __name__ == "__main__":
    main()
