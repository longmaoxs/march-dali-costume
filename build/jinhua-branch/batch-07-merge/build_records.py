# -*- coding: utf-8 -*-
"""第七批五路合并：生成 E-PJ035–E-PJ040 正式 yaml（正式台账与 stage 各一份）。

规则依据：quota-gates.md 规则 79（2026-12-12 主人批准的事件锚定群像代表帧准入）。
所有许可 internal-only / publishable=false。
"""
import hashlib
import json
from pathlib import Path

BASE = Path('/Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot')
IMG = BASE / 'build/jinhua-branch/batch-07-merge/imgs'
FORMAL = BASE / '01-evidence/jianchuan-jinhua-branch/quota-records'
STAGE = BASE / 'build/jinhua-branch/batch-07-merge/stage'
STAGE.mkdir(parents=True, exist_ok=True)

RULE79 = '规则79（2026-12-12 主人批准事件锚定群像代表帧准入，三条件同时满足；见 quota-gates.md）'
RIGHTS = '摄影再版及可识别人物肖像同意未核，内部阅览。'

records = [
    {
        'id': 'E-PJ035', 'type': 'photo', 'branch': 'jianchuan-jinhua',
        'title': '2026 剑川古城二月八太子会盛装女童严格侧面头饰特写',
        'source': 'https://www.xiaohongshu.com/explore/69c87d4c0000000023016461',
        'source_family': 'E12', 'source_group': 'E12', 'author': 'YuYu',
        'grade': 'B', 'license': 'unknown', 'license_class': 'internal-only',
        'publishable': False, 'reference_only': False, 'portrait_rights': 'unknown',
        'subject_type': 'person', 'photo_type': 'web', 'wear_state': 'worn',
        'angle': '严格侧面', 'age_group': '儿童', 'gender': 'women',
        'age_basis': '按规则5只接受发布者文字：笔记正文逐字「孩童执灯，街巷焚香」，据此占儿童档；无出生年/具体年龄，不做外观推测',
        'parts': ['head', 'shirt'], 'width_px': 1080, 'height_px': 1620,
        'sha256': 'd767f1bc3169872f463328b153d2e40726ee029d04ad4fc5a03995f3e0b18cfa',
        'independent_capture': True, 'recorded_by': 'Claude', 'observed_at': '2026-12-12',
        'capture_date': '2026-03（2026 年二月八太子会，页面显示编辑于03-29）',
        'occasion': 'ritual', 'staged': 'unconfirmed', 'distance': '头肩特写',
        'multi_subject': False,
        'admission_rule': RULE79,
        'branch_basis': '事件锚定（规则79条件1）：正文逐字「2026年，二月八太子会如期而至」「太子游四门，是祈福，也是重逢」「白族儿女盛装而来」，标签 #剑川太子会 #剑川古城 #白族民俗；太子游四门为金华古城专属仪式（B03b/B05/L04 文献链），无沙溪元素。条件2：单人主体可辨、着完整节庆传统装，无混穿/旅拍/舞台队情形。条件3：同帖13图仅取此1张代表帧，余为群像/仪仗/街景',
        'angle_basis': '完整侧脸轮廓、仅露单耳、鼻唇侧面线与头饰侧垂银铃排可见，无正面透视，判严格侧面；头肩特写',
        'dimension': ['form_components', 'customs_use'],
        'locator': 'YuYu 笔记 13 图组第 2 张（本地 01.webp）；银坠绒球绣花帽与橘绣上衣；同帖其余帧不计数',
        'license_note': RIGHTS,
    },
    {
        'id': 'E-PJ036', 'type': 'photo', 'branch': 'jianchuan-jinhua',
        'title': '2026 剑川古城二月八太子街三名持纸花杖妇女（斜侧代表帧）',
        'source': 'https://weibo.com/1672345224/QykPcrKyx',
        'source_family': 'E16', 'source_group': 'E16', 'author': '旅游科长（uid 1672345224）',
        'grade': 'B', 'license': 'unknown', 'license_class': 'internal-only',
        'publishable': False, 'reference_only': False, 'portrait_rights': 'unknown',
        'subject_type': 'person', 'photo_type': 'web', 'wear_state': 'worn',
        'angle': '斜侧', 'gender': 'women',
        'age_basis': '无公开出生年/年龄，规则5禁止外观推测；留空，门禁计未标，不占年龄档',
        'parts': ['head', 'vest', 'shirt', 'apron', 'trousers'],
        'width_px': 2268, 'height_px': 4032,
        'sha256': 'c467a443475ca56e5c52667a34ef673e1030b6769817526daf0a42d269a4cd43',
        'independent_capture': True, 'recorded_by': 'Claude', 'observed_at': '2026-12-12',
        'capture_date': '2026-03-29 发布（2026 年二月八太子会现场）',
        'occasion': 'ritual', 'staged': 'unconfirmed', 'distance': '站姿全身',
        'multi_subject': True,
        'admission_rule': RULE79,
        'branch_basis': '事件锚定（规则79条件1）：正文逐字「刚好赶上白族太子街，这是当地很有特色的民俗活动」+话题 #剑川古城#；同帖 wz-lvkz-06/09 帧内可读剑阳楼匾额「劍陽樓」「文献名邦」及「国家方志馆南方丝绸之路分馆」硬地标。条件2：三主体可辨，黑包头、深蓝右衽领褂、浅蓝长袖、蓝围腰白织带、黑裤为完整坝区节庆常服，无现代外套混穿（运动鞋/挎包为配件，沿预裁定不影响服装完整性）。条件3：每事件每视角1张，整帧计1条记录，不逐人赋村籍',
        'dimension': ['form_components', 'customs_use'],
        'locator': '微博 9 图组第 8 张（wz-lvkz-08）；右者近严格侧面但整图按斜侧代表帧计1张；作者时间线登录墙，不登录约束下未做作者他帖交叉验证',
        'license_note': RIGHTS,
    },
    {
        'id': 'E-PJ037', 'type': 'photo', 'branch': 'jianchuan-jinhua',
        'title': '2023 剑川古城二月八太子会男性抬八抬大轿（男性传统装首帧）',
        'source': 'https://www.jianchuan.gov.cn/jcxrmzf/c102087/pc/content/1984299880703692800/content_1984299880703692800.html',
        'source_family': 'E17', 'source_group': 'E17',
        'publisher': '剑川县人民政府门户网站（2023-02-27《二月八跟着“太子”游四门》）',
        'grade': 'B', 'license': 'unknown', 'license_class': 'internal-only',
        'publishable': False, 'reference_only': False, 'portrait_rights': 'unknown',
        'subject_type': 'person', 'photo_type': 'web', 'wear_state': 'worn',
        'angle': '正面', 'gender': 'men',
        'age_basis': '无2023年本帧发布者年龄文字，抬轿者亦无具名；2021稿的「刚结过婚的小伙子们」是另一报道对礼俗角色的泛指，不能确证2023年这些个体的年龄，故按规则5留空计未标，不占青年或中年档',
        'parts': ['head', 'vest', 'shirt', 'trousers'],
        'width_px': 1024, 'height_px': 682,
        'sha256': 'ab6aedaea64a6cd30e942acdb33ca544ad5621b0be233e7317e2f39a6a6453d9',
        'independent_capture': True, 'recorded_by': 'Claude', 'observed_at': '2026-12-12',
        'capture_date': '2023-02-27（农历二月初八）',
        'occasion': 'ritual', 'staged': 'unconfirmed', 'distance': '站姿全身',
        'multi_subject': True,
        'admission_rule': RULE79,
        'branch_basis': '事件锚定（规则79条件1）：2023 政务稿逐字「2月27日农历二月初八，剑川古城举办『太子』游四门节庆活动，来自各地群众欢聚古城」；2021 政务稿（E18）坝属判别句逐字「剑川古城的『太子』坐八抬大轿，改为沙溪的『太子』骑马」，帧内八抬大轿与蓝缎金绣领褂白头巾男性抬轿队员即金华坝礼俗硬特征，避开 E04 混坝排除案。条件2：主体可辨、全套男性传统盛装，非舞台演出队。条件3：该2023事件正面视角只取本张；G7-10（原拟 E-PJ038）经原图复核同为正面，留研究候选，不另计；G7-07 同正面步行男队员亦不另计',
        'dimension': ['form_components', 'customs_use'],
        'locator': '政务稿配图 aZ0IX6Wr.jpg（lane G7-09，本地 h015.jpg）；在册第一张男性传统装记录；同事件 G7-07 步行男队员同视角不另计',
        'license_note': RIGHTS,
    },
    {
        'id': 'E-PJ038', 'type': 'photo', 'branch': 'jianchuan-jinhua',
        'title': '2023 剑川古城二月八太子会黑包头妇女器乐队列（研究候选，不占配额）',
        'source': 'https://www.jianchuan.gov.cn/jcxrmzf/c102087/pc/content/1984299880703692800/content_1984299880703692800.html',
        'source_family': 'E17', 'source_group': 'E17',
        'publisher': '剑川县人民政府门户网站（2023-02-27《二月八跟着“太子”游四门》）',
        'grade': 'B', 'license': 'unknown', 'license_class': 'internal-only',
        'publishable': False, 'reference_only': False, 'portrait_rights': 'unknown',
        'subject_type': 'person', 'photo_type': 'web', 'wear_state': 'worn',
        'angle': '正面', 'gender': 'women',
        'age_basis': '无发布者年龄文字，规则5禁止外观推测；虽外观呈老年，留空计未标，不占老年档',
        'parts': ['head', 'vest', 'shirt', 'apron'],
        'width_px': 1024, 'height_px': 682,
        'sha256': 'd2d50c83493beb99a2cc06bedc79c33686d3ecb834c394b52e918fa5f4d2d8e1',
        'independent_capture': True, 'recorded_by': 'Claude', 'observed_at': '2026-12-12',
        'capture_date': '2023-02-27（农历二月初八）',
        'occasion': 'ritual', 'staged': 'unconfirmed', 'distance': '站姿半身群像',
        'multi_subject': True,
        'admission_rule': RULE79,
        'branch_basis': '事件锚定（规则79条件1）：同 E-PJ037 的 2023 政务稿逐字古城锚点，木楼街景为古城老街。条件2：前排主体黑包头、蓝领褂、浅蓝长袖、蓝围腰为完整日常传统穿戴，非舞台队；最左现代印花挎包与后排一只口罩属配件/背景，不构成服装混穿（比照 E-PJ036 配件口径）。条件3：与 E-PJ037 为同事件不同主体群、不同机位视角，各计1张；同事件 G7-11 因多顶现代帽与紫红外套混穿排除，不补',
        'dimension': ['form_components', 'customs_use'],
        'locator': '政务稿配图 06o0FVgo.jpg（lane G7-10，本地 h017.jpg）；持打击乐器列队；整帧计1条不逐人赋村籍',
        'license_note': RIGHTS,
    },
    {
        'id': 'E-PJ039', 'type': 'photo', 'branch': 'jianchuan-jinhua',
        'title': '杨银梅蓝领褂持布扎正面近景（政府记者走基层稿）',
        'source': 'https://www.jianchuan.gov.cn/jcxrmzf/c102087/pc/content/1984344724432064512/content_1984344724432064512.html',
        'source_family': 'E22', 'source_group': 'E22',
        'publisher': '剑川县人民政府门户网站（2024-10-10 记者走基层）',
        'grade': 'B', 'license': 'unknown', 'license_class': 'internal-only',
        'publishable': False, 'reference_only': False, 'portrait_rights': 'unknown',
        'subject_type': 'person', 'photo_type': 'web', 'wear_state': 'worn',
        'angle': '正面', 'gender': 'women',
        'age_basis': '公开报道未给出生年份或年龄，规则5禁止按外观推断；留空，门禁计未标，不占年龄档',
        'parts': ['vest', 'shirt'],
        'width_px': 1155, 'height_px': 676,
        'sha256': 'a372dd10ed1484db9ff641f9db3787c3aa8645984ad3b06bfa97d2f9603bb854',
        'independent_capture': True, 'recorded_by': 'Claude', 'observed_at': '2026-12-12',
        'capture_date': '2024-10（记者走基层采访期）',
        'occasion': 'craft', 'staged': 'unconfirmed', 'distance': '坐姿近景',
        'multi_subject': False,
        'branch_basis': '具名人物帧沿用原规则（具名主体+镇村锚点+传统装）：主体杨银梅镇籍由在册 E-PJ032/E-PJ033 确立（身份延续，非地理推断）；政府稿正文逐字「走进聚艺轩的店面，杨银梅和几位绣娘正在穿针引线」，镇村锚点借 E09 逐字「剑川县金华镇新仁村的杨银梅」',
        'dedupe_basis': '与 E-PJ033 视觉比对：同为蓝领褂同店，但 E-PJ033 为斜侧半身做活（搜狐 2024-11 稿），本帧为正面近景持件、不同发布链（政府 2024-10 稿）、不同机位与景别，按规则33独立计数；同稿 G7-16（h020）蓝领褂斜侧坐姿做活与 E-PJ033 语义重复，排除',
        'dimension': ['form_components'],
        'locator': '政务稿配图 DfSJa7rS.png（lane G7-15，本地 h021.jpg）；玻璃展柜与菱形挂件背景同聚艺轩店内',
        'license_note': RIGHTS,
    },
    {
        'id': 'E-PJ040', 'type': 'photo', 'branch': 'jianchuan-jinhua',
        'title': '赵怀珠家绿缎红缘绣花儿童布鞋一排',
        'source': 'https://www.jianchuan.gov.cn/jcxrmzf/c102087/pc/content/1984343530338881536/content_1984343530338881536.html',
        'source_family': 'E23', 'source_group': 'E23',
        'publisher': '剑川县人民政府门户网站（2024-09-18《赵怀珠：50多年坚守布扎指尖技艺》）',
        'grade': 'B', 'license': 'unknown', 'license_class': 'internal-only',
        'publishable': False, 'reference_only': False, 'portrait_rights': 'not-applicable',
        'subject_type': 'part', 'photo_type': 'object', 'wear_state': 'flat',
        'angle': '斜侧', 'parts': ['shoes'],
        'width_px': 1280, 'height_px': 853,
        'sha256': 'bcd40b5185c823bad72b3a39610a3e31956eae42e0fea9f496f92af072099fa6',
        'independent_capture': True, 'recorded_by': 'Claude', 'observed_at': '2026-12-12',
        'capture_date': '2024-09（政府采访期）',
        'branch_basis': '具名制作者帧沿用原规则：正文逐字「今年78岁的赵怀珠是云南省非物质文化遗产剑川布扎代表性传承人」，赵怀珠金华古城工作室归属由 B03a、E01/E02 多源交叉确立',
        'dedupe_basis': '与 E-PJ034 视觉比对：E-PJ034 为杨银梅聚艺轩托盘上绿花绊带鞋+黄猪头鞋两双（1080×460），本帧为赵怀珠家木凳上绿缎红缘绣花鞋一排、浅景深（1280×853），制作者、构图、来源均不同，按 part 独立入册',
        'dimension': ['form_components'],
        'locator': '政务稿配图 w5R6w8vQ.jpg（lane G7-19，本地 h008.jpg）；无人物，肖像权不适用',
        'license_note': '摄影再版授权未核，内部阅览。',
    },
]

for rec in records:
    if rec['id'] == 'E-PJ038':
        # 2026-12-16 复核：与 E-PJ037 同事件且同为正面，按规则79每事件每视角1张不转正。
        continue
    # 自校验本地图片 SHA
    img = IMG / (rec['id'] + ('.webp' if rec['id'] == 'E-PJ035' else '.jpg'))
    h = hashlib.sha256(img.read_bytes()).hexdigest()
    assert h == rec['sha256'], (rec['id'], h)
    blob = json.dumps(rec, ensure_ascii=False, indent=2) + '\n'
    (FORMAL / f"{rec['id']}.yaml").write_text(blob, encoding='utf-8')
    (STAGE / f"{rec['id']}.yaml").write_text(blob, encoding='utf-8')
print('wrote', len(records), 'records to formal + stage')
