# -*- coding: utf-8 -*-
"""第八批候选、来源、图注、审计、矩阵与检索轮次落账。不改正式照片计数。"""
import csv
import hashlib
import re
import subprocess
from datetime import date
from pathlib import Path

BASE = Path('/Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot')
B = BASE / '01-evidence/jianchuan-jinhua-branch'
RAW = BASE / 'build/jinhua-branch/batch-08/raw'
PAGES = 'https://www.jianchuan.gov.cn/jcxrmzf/c102087/pc/content/'
U = {
    'douyin': 'http://www.douyin.com/note/7337132650106326309',
    'chunjie': PAGES + '2020756624711389184/content_2020756624711389184.html',
    'liuyi': PAGES + '2062078902812069888/content_2062078902812069888.html',
    'museum': PAGES + '2064606064328888320/content_2064606064328888320.html',
    'heqing': 'https://society.yunnan.cn/system/2024/04/20/033020920.shtml',
    'exhibit2017': 'https://www.sohu.com/a/194093410_99955861',
    'embroidery': 'https://dy.163.com/article/DJJSC7T50524DLT3.html',
    'shaxi': 'https://www.sohu.com/a/222608228_99901123',
    'hat': 'https://baijiahao.baidu.com/s?id=1680540166660929440',
    'highzou': 'https://www.highzou.com/postdetail-18583.html',
}


def image_meta(rel):
    if not rel:
        return '', '', ''
    p = BASE / rel
    if not p.exists():
        return '', '', ''
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    info = subprocess.check_output(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', str(p)], text=True)
    w = re.search(r'pixelWidth: (\d+)', info).group(1)
    h = re.search(r'pixelHeight: (\d+)', info).group(1)
    return f'{w}×{h}', sha, str(rel)


candidates = []


def add(lid, verdict, subject, angle, gender, age, url, title, rel, anchor, reason):
    pixels, sha, local = image_meta(rel)
    candidates.append({
        '路线': '第八批', 'lane_id': lid, '处置': verdict, '入册映射': '',
        '主体类型': subject, '视角': angle, '性别': gender, '年龄档': age,
        '来源URL': url, '标题/件名': title, '本地文件/图号': local,
        '像素': pixels, 'SHA256': sha, '锚定级别': anchor, '定性与理由': reason,
    })


add('B8-A01', '候选-县域婚礼', 'person', '正面多格', '女', '新娘（婚礼角色，县级）', U['douyin'],
    '你见过这样的白族婚礼吗·剑川婚礼新娘四格', 'build/jinhua-branch/batch-08/raw/path-a/douyin-733713-cover.jpg',
    '县级标题，无镇村锚', '360图检发现并下载800×1422封面；公开页仅JS壳，正文/作者/定位未核。红衣新娘与囍字可证婚礼角色，但不能锚金华镇村；帽式需与X01兔耳帽分核，不占配额。')
add('B8-A02', '线索-原页不可读', '图文组', '未知', '', '', U['highzou'],
    '云南剑川，生活着最崇尚汉文化的白族', '', '县级', '360结果给出2020年旅行摄影组图；highzou HTTP/HTTPS均503，未取得正文与完整原图。只留下批追原作者/转载页，不据搜索标题猜地点。')
add('B8-A03', '跨支系排除', 'person', '多视角', '混合', '', U['shaxi'],
    '剑川这个地方有满满的白族年味', '', '沙溪镇石龙村', '正文逐字锚“剑川县沙溪镇石龙村”，属沙溪片区而非金华；即使有歌舞和传统服也不进本支系。')
add('B8-C01', '候选-舞台/展演', 'person', '正面', '女', '', U['chunjie'],
    '2026春节剑阳楼活动 h008 少女盛装', 'build/jinhua-branch/batch-08/raw/harvest-chunjie/h008.jpg',
    '剑川古城剑阳楼事件硬锚', '608×608；背景为舞台和节庆装置，人物处于展演语境。按规则79条件2舞台演出队降级；无具名及年龄文字，不填少女档。')
add('B8-C02', '候选-X01同族帽式', 'person', '正面', '女', '', U['chunjie'],
    '2026春节非遗市集 h014 红衣妇女', 'build/jinhua-branch/batch-08/raw/harvest-chunjie/h014.jpg',
    '剑阳楼事件硬锚', '红白衣袖与绣花背心完整，但高帽/长珠串与X01兔耳帽同族，且为展演市集人物；沿G7-01~05保守口径留候选，不赋村籍、不猜年龄。')
add('B8-C03', '候选-X01同族帽式', 'person', '正面', '女', '', U['chunjie'],
    '2026春节非遗市集 h015 绿背心妇女', 'build/jinhua-branch/batch-08/raw/harvest-chunjie/h015.jpg',
    '剑阳楼事件硬锚', '绿背心、黑衣和高帽；帽式与X01同族，挂工作证件，属活动工作人员/展演语境。无年龄文字，留候选。')
add('B8-C04', '候选-现代改良/混穿', 'person', '正面', '男', '', U['chunjie'],
    '2026春节 h005 男青年蓝白花背心', 'build/jinhua-branch/batch-08/raw/harvest-chunjie/h005.jpg',
    '剑阳楼事件硬锚', '格纹衬衫外搭现代蓝印花背心，非完整传统男装；只作当代改良与男性服饰线索。')
add('B8-C05', '候选-日常装不完整', 'person', '斜侧', '男', '', U['chunjie'],
    '2026春节 h002 书法现场年长男性', 'build/jinhua-branch/batch-08/raw/harvest-chunjie/h002.jpg',
    '剑阳楼事件硬锚', '蓝白背心与白袖可作线索，但戴现代便帽、处于书法服务现场，是否完整传统装及年龄均无发布者文字；不计数。')
add('B8-C06', '候选-非鞋头饰物件', 'part', '正面', '', '', U['chunjie'],
    '2026春节非遗摊位 h011 两顶绣花帽', 'build/jinhua-branch/batch-08/raw/harvest-chunjie/h011.jpg',
    '事件地点可锚，物件制作/征集地未核', '两顶华丽帽饰同框，无逐件标签、制作者或尺寸；不能因摊位在剑阳楼就赋金华镇本地制作，留头饰线索。')
add('B8-L01', '候选-校园舞台主持', 'person', '正面', '男女', '', U['liuyi'],
    '金华二小六一 h019 男女主持人盛装', 'build/jinhua-branch/batch-08/raw/harvest-liuyi/h019.jpg',
    '金华镇金华二小，校牌/正文锚', '3840×2160；男女主持人着传统风格服装，但位于舞台、持主持稿，按舞台角色降级；正文未给二人姓名/年龄，不填少年、青年或新娘档。')
add('B8-L02', '候选-人群混穿', 'person', '斜侧', '混合', '', U['liuyi'],
    '新仁完小 h031 演出后人群', 'build/jinhua-branch/batch-08/raw/harvest-liuyi/h031.jpg',
    '正文锚金华镇新仁完小', '传统装、白衬衫、红领巾、现代便帽与X01同族彩帽混在；多主体且无逐人年龄/身份文字，整帧不计数。')
add('B8-L03', '候选-校园舞台', 'person', '正面', '男', '', U['liuyi'],
    '金华二小 h032 两名男生舞台展示', 'build/jinhua-branch/batch-08/raw/harvest-liuyi/h032.jpg',
    '金华镇校园锚', '白上衣、红背心与深色裤，舞台展示且红领巾/现代服饰元素混入；不作合格少年传统装。')
add('B8-L04', '候选-校园舞台', 'person', '正面', '男', '', U['liuyi'],
    '新仁完小 h038 男生红色纹样背心', 'build/jinhua-branch/batch-08/raw/harvest-liuyi/h038.jpg',
    '背景逐字“剑川县金华镇新仁完小”', '舞台朗诵/讲解角色，背心与红领巾同框，非完整传统装证据；留候选。')
add('B8-M01', '排除-无服饰图版', '场馆组图', '多视角', '', '', U['museum'],
    '剑川县民族博物馆与历史文化博物馆新稿14图', '', '馆址锚金华镇', '正文提供2025服饰展与馆址强线索，但实际14张全为历史文化博物馆、书画、陶器、石窟及受访者，没有服饰展厅或单件标签；E-LJ017只作文献。')
add('B8-B01', '县域候选-改良服装', 'garment/person', '多视角', '混合', '', U['exhibit2017'],
    '2017剑川白族服装改良第一阶段成果展', '', '县级；阿鹏文化广场', '15套公务/演出/常服/礼服/校服样品，中央美院设计、旭日刺绣厂制作；属改良设计且只锚剑川县，不能当金华传统成衣或本地村社原服。')
add('B8-B02', '排除-非可穿戴部件', '刺绣挂件', '正面', '', '', U['embroidery'],
    '云南剑川古老刺绣/杨树钧收藏', '', '县城北街杨家，未给金华镇村级服饰来源', '正文为百年中堂、凤凰图、侧联等装裱刺绣，不是头饰/领褂/围腰等可穿戴部件；只作工艺史线索。')
add('B8-B03', '县域对照-无征集地', 'part', '多视角', '', '', U['hat'],
    '大理白族婴幼儿帽', '', '大理州泛称', '介绍虎头帽、牌坊帽、鱼尾帽等一般形制，无剑川/金华征集地、件号或尺寸；不占头饰配额。')
add('B8-H01', '跨支系对照-鹤庆甸南', 'person', '斜侧', '女', '', U['heqing'],
    '鹤庆甸南新娘装报道 h008 穿衣场景', 'build/jinhua-branch/batch-08/raw/heqing-bride/h008.jpg',
    '鹤庆县金墩乡（非金华）', '正文逐字“鹤庆坝子最南端——甸南地区的金墩乡”，杨文焕为省级非遗传承人；只作跨支系婚服对照，禁止填入 jianchuan-jinhua 或新娘档。')
add('B8-H02', '跨支系对照-鹤庆甸南', 'person', '正面', '女', '', U['heqing'],
    '鹤庆甸南新娘装报道 h009 青年女性', 'build/jinhua-branch/batch-08/raw/heqing-bride/h009.jpg',
    '鹤庆县金墩乡（非金华）', '黑包头、彩绣袖和围腰；与金华候选分库分表，保留来源和 SHA，不参与本支系计数。')
add('B8-H03', '跨支系对照-童鞋童帽', 'part', '俯拍', '', '', U['heqing'],
    '鹤庆甸南 h006 虎头帽/童鞋/围腰一组', 'build/jinhua-branch/batch-08/raw/heqing-bride/h006.jpg',
    '鹤庆县金墩乡（非金华）', '可作非鞋部件和儿童服饰的跨支系图版线索，不是金华实物；不占 Q04 任何一项。')

path = B / 'batch-08-candidates.csv'
with path.open('w', encoding='utf-8', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(candidates[0]), lineterminator='\n')
    w.writeheader(); w.writerows(candidates)

# 来源登记
source_rows = [
    ['E33', '8政务', '博物馆与服饰展机构线索', '剑川古城金华镇景风公园/南门社区', '2026-06-09 剑川县政府《文脉双璧映名城》', '逐字锚馆址与2025服饰展主题；无单件征集地，图片无服饰，E-LJ017', U['museum']],
    ['E34', '8政务', '春节事件候选来源', '2026-02-08 剑阳楼广场', '2026-02-09 剑川县政府春节活动稿', 'h005/h008/h011/h014/h015逐帧登记；舞台、X01帽式或物件产地未核，0入册；E-LJ018', U['chunjie']],
    ['E35', '8政务', '校园少年候选来源', '金华一小/二小/新仁完小', '2026-06-01 金华镇各小学六一活动', '41张新图全验；舞台主持/演出、混穿和无年龄文字，0入册', U['liuyi']],
    ['E36', '8跨支系', '鹤庆甸南婚服对照', '鹤庆县金墩乡', '2024-04-20 云南网《邂逅古老的白族新娘装》', '新娘装/回门装与童帽童鞋有明确甸南锚，仅跨支系候选，永不占金华配额', U['heqing']],
    ['E37', '8社交', '县域婚礼候选', '剑川县（镇村未核）', '抖音 note 7337132650106326309', '360图检得800×1422四格新娘图；公开页JS壳无正文，县级，候选', U['douyin']],
    ['E38', '8旧书刊/展览', '县级改良服来源', '剑川县阿鹏文化广场', '2017-09-23 大理日报指尖大理', '15套中央美院改良、旭日刺绣厂制作；非传统村社成衣证据', U['exhibit2017']],
    ['E39', '8旧绣品', '工艺史排除来源', '剑川县城北街杨家', '2018-06-06 书影《云南剑川古老刺绣》', '百年中堂/凤凰图等装裱绣品，非可穿戴九类部件', U['embroidery']],
    ['E40', '8泛称童帽', '无镇籍对照', '大理白族地区泛称', '2020-11 大理白族婴幼儿帽介绍', '无剑川金华征集地、件号、尺寸，不进配额', U['hat']],
]
with (B / 'sources.csv').open('a', encoding='utf-8', newline='') as fh:
    csv.writer(fh, lineterminator='\n').writerows(source_rows)

# 图注与逐图资格（F99 起）
fig_rows, audit_rows = [], []
for i, c in enumerate(candidates, 99):
    fid = f'F{i}'
    fig_rows.append([fid, c['来源URL'].split('/')[2], c['标题/件名'], c['定性与理由'],
                     '许可 unknown，内部研究；跨支系材料不占金华配额。', c['来源URL'],
                     c['本地文件/图号'] or '未取得本地原图（仅正文/线索）', c['像素'], c['SHA256']])
    audit_rows.append([fid, '第八批', '人物-传统服饰' if c['主体类型'].startswith('person') else '只有部件/其他',
                       c['视角'], c['处置'], c['主体类型'], c['锚定级别'], c['处置'],
                       f"{fid} / {c['lane_id']}；{c['定性与理由']}", '否'])
with (B / 'quota-figures.csv').open('a', encoding='utf-8', newline='') as fh:
    csv.writer(fh, lineterminator='\n').writerows(fig_rows)
with (B / 'quota-audit.csv').open('a', encoding='utf-8', newline='') as fh:
    csv.writer(fh, lineterminator='\n').writerows(audit_rows)

# 矩阵增加第八批列，不升级空格
mp = B / 'matrix.csv'
with mp.open(encoding='utf-8', newline='') as fh:
    rows = list(csv.reader(fh))
header, data = rows[0], rows[1:]
idx = header.index('图组或文献')
header.insert(idx, '第八批 bounded')
notes = {
    'M10': '第八批见春节摊位帽饰与鹤庆童帽对照，但产地/支系不合，本格不升级。',
    'M11': '2026春节与六一新见少年/儿童均为舞台或混穿，未新增合格传统童装；严格侧面仍只有 E-PJ035。',
    'M12': '村社婚礼与青少年两轮未获可确证少女/未婚身份，仍空。',
    'M13': '未见可确证青年或新婚男性；E-PJ037 年龄仍未标，维持线索。',
    'M15': '春节剑阳楼新组有 h008/h014/h015 等候选，因舞台/X01帽式不计数；合格事件帧仍为 E-PJ035–037。',
    'M17': '新见抖音县级新娘与鹤庆甸南跨支系婚服，均不能填金华婚礼双方，仍空。',
}
for row in data:
    row.insert(idx, row[idx - 1])
    if row[0] in notes:
        row[-1] = row[-1] + '；' + notes[row[0]]
with mp.open('w', encoding='utf-8', newline='') as fh:
    csv.writer(fh, lineterminator='\n').writerows([header] + data)

# 检索日志：第11–15轮，保留原字段和原始阶段名
sp = B / 'search-log.csv'
with sp.open(encoding='utf-8-sig', newline='') as fh:
    reader = csv.DictReader(fh)
    sfields = reader.fieldnames
    srows = list(reader)
assert int(srows[-1]['round']) == 10 and srows[-1]['route'] == '轮次结束'
logs = [
    (11, 'A1', '360', '【第八批A1】20个金华村社/社区×白族婚礼，另加金华镇婚礼与古城纪实（22词）', 985, 1, 1,
     '985行/约204聚合页；唯一新下载为抖音县级婚礼封面；strict入册0、候选1；其余多为大理/周城/鹤庆或旧闻。'),
    (12, 'A2', '360', '【第八批A2】20村社×服饰少女＋已婚妇女＋青年背面（22词）', 703, 0, 0,
     '703行；无新的金华镇村婚礼/少女/婚后合格组；命中美虹婚纱旅拍、石宝山、既有段昆云等，严格新增0，按约定停止该查询矩阵。'),
    (13, 'B1', '360', '【第八批B1】非鞋实物/馆藏/童帽/领褂/围腰/嫁衣（12词）', 431, 2, 0,
     '431行；核2017改良服展与2018古刺绣两源，均非合格传统成衣/可穿戴部件；strict入册0。'),
    (14, 'B2', '360', '【第八批B2】老照片/旧书刊/村社围腰/背被/尺寸征集（12词）', 500, 1, 20,
     '500行；唯一完整新收图组为鹤庆甸南新娘装跨支系对照20图（其中正文实图约8帧，其余推荐图无关）；金华strict入册0。360doc原页502/超时。'),
    (15, 'Cgov', '县融媒', '【第八批C】20村社地名政务站内查询＋春节/六一/博物馆4篇全文收图', 1045, 12, 71,
     '1045条返回多为泛匹配；精读4篇、验春节16/六一41/博物馆14图。新增E-LJ017/018两条正式文献，候选10组，strict照片0；博物馆无服饰图。'),
]
for number, phase, route, query, hits, usable, sha, note in logs:
    base = {'date': '2026-12-16', 'branch': 'jianchuan-jinhua', 'route': route, 'query': query,
            'hits': hits, 'usable': usable, 'note': note, 'round': number, 'new_sha': sha,
            'route_detail': query.split('】')[0].replace('【', '') if '】' in query else phase,
            'source_round': phase, 'usable_raw': str(usable)}
    srows.append(base)
    end = dict(base)
    end.update({'route': '轮次结束', 'query': f'第八批 {phase} 轮次结束', 'hits': 0, 'usable': 0,
                'new_sha': 0, 'note': '轮次边界；结束行零增量不抵消该轮实际下载，也不单独证明饱和。',
                'route_detail': '轮次结束', 'usable_raw': '0'})
    srows.append(end)
with sp.open('w', encoding='utf-8', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=sfields, lineterminator='\n')
    w.writeheader(); w.writerows(srows)

print('candidates', len(candidates), 'audit/figure rows F99-F'+str(98+len(candidates)))
print('sources +8, search rounds 11-15, matrix column added')
