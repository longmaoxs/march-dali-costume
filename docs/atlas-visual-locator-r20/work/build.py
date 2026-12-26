# -*- coding: utf-8 -*-
import csv, os, json, hashlib
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = '/Users/louis/orca/workspaces/march-dali-costume/atlas-r20-eryuan/docs/atlas-collection-r20-closure-exec/no-source.csv'

rows = [x for x in csv.DictReader(open(SRC, encoding='utf-8-sig')) if x['no_source_kind'] == 'image_no_caption']
assert len(rows) == 57, len(rows)

SETS = {
 'S1': dict(name='河矣城·蓝色龙/群像（《历史与社会》PDF 内页）', file='（PDF 内页，未落盘）', px='884x566', state='U',
            text='—', cls='未取得', proof='不能证明', why='原图仅见于《历史与社会》PDF 内页，无独立直链，本轮无法重开；不做任何景观推断',
            src='《历史与社会》PDF（杨琼记绕山林）'),
 'S2': dict(name='马久邑·绕三灵群像（大理发布，1080x1365）', file='raw/heyi163/i10.jpg（同题 660x881 转载版）', px='660x881', state='O-sub',
            text='无', cls='无文字', proof='不能证明', why='重开同题转载版群像，画面为人群与柳枝，四边无牌无匾无字；原 1080x1365 版头条页反爬未取',
            src='大理发布《绕!三!灵!啦!》'),
 'S3': dict(name='西城尾·小红书图文截屏（1080x1920）', file='raw/xichengyi/i04.jpg', px='1080x1441', state='O',
            text='「我在大理银桥西城尾村住了两个月」（截图界面文字）', cls='截图叠加文字', proof='不能证明', why='字在 App 界面文本框里，不在被摄场景中；截图文字属于转述，不是村名牌、门牌或任何现场标识',
            src='新京报《故乡里的中国⑮》'),
 'S4': dict(name='诺邓·执牌列队（641x427）', file='raw/nuodeng/i03.jpg', px='641x427', state='O',
            text='「回避」「肃静」', cls='仪仗牌', proof='不能证明', why='两牌为通行的仪仗牌用语，任何庙会队列都可用，不含村名；画面无村名牌、门牌、匾额落村',
            src='腾讯/云南文旅厅《诺邓村白族传统文化保护区》'),
 'S5': dict(name='天池·白族服饰（州政府，720x1204）', file='raw/zhoufu/i00.jpg（360x240 压缩版）', px='360x240', state='O-part',
            text='无', cls='无文字', proof='不能证明', why='服饰图无任何场景文字；且可取回的官网页图仅 360x240，短边不足 400',
            src='州政府/大理市政府《白族服饰》'),
 'S6': dict(name='挖色·火把节（大理融媒，960x540）', file='raw/wase/i16.jpg', px='960x540', state='O',
            text='「欢度2026年火把节」「挖色法治主题」「大理市挖色镇 志愿者」', cls='横幅+旗帜+背心', proof='间接证明', why='横幅只写节名；旗帜写「挖色法治主题（公园）」、背心写「大理市挖色镇」——均为镇级，村不确定，且「挖色」镇/村同形',
            src='大理融媒《挖色火把节也太热闹了！》'),
 'S7': dict(name='城北·婚礼（九派，1080x1080）', file='（头条页反爬未取）', px='1080x1080', state='U',
            text='—', cls='未取得', proof='不能证明', why='原页反爬，1080x1080 原图未能重开；搜索缩略仅见门联红纸，不构成村名标识', src='今日头条/九派'),
 'S8': dict(name='古生·火把节截屏（660x256）', file='raw/gusheng/i00.jpg（同题 520x721）', px='660x256', state='O-part',
            text='无（村口牌匾「万古生春」为同题他图，非本截屏）', cls='无文字', proof='不能证明', why='本格截屏短边 256，不足 400 门槛；同题可取的村口牌坊图写的是四字吉语「万古生春」，不是村名', src='腾讯/网易《大理古村落·古生村》'),
 'S9': dict(name='桃源·（无图，采风展用周城图）', file='raw/taoyuan/i02.jpg（周城展板）', px='1080x1559', state='O-sub',
            text='「周城村」「村寨见闻」', cls='展板文字', proof='不能证明', why='该图展板明写「周城村」，与桃源村无关，属反向证据：画面证明的是周城，不是桃源', src='浙理工采风展'),
 'S10': dict(name='大城·古村落/最美乡村（750x500、660x495）', file='raw/dacheng163/i07.jpg', px='660x495', state='O',
            text='「崇福禅寺」', cls='庙额', proof='间接证明', why='匾额逐字可读为崇福禅寺，但「崇福寺在大城村」要靠文献对应，画面本身不写村名；且该图为古建，非日常/劳作/婚礼场景',
            src='大理融媒《最美乡村》《大理古村落·大城村》'),
 'S11': dict(name='文兴社区·二月会阅庙（553x312）', file='raw/wenxing/i00.jpg', px='553x312', state='O',
            text='无', cls='无文字', proof='不能证明', why='画面为列队与庙门，未见可读村名；且 553x312 短边不足 400，门槛不放宽', src='兰坪县政府《二月会阅庙仪式》'),
 'S12': dict(name='黄梅·年猪饭（1400x933/900x511）', file='（搜狐页反爬，新华网未取）', px='1400x933', state='U',
            text='—', cls='未取得', proof='不能证明', why='搜狐页未返回图，新华网原图未落盘；仅搜索缩略可见棚下人群，无村名标识', src='搜狐/新华网《年猪饭民俗展演》'),
 'S13': dict(name='江尾街·集市（960x719/1080x719）', file='raw/jiangwei/i05.jpg', px='960x719', state='O',
            text='「上关综合农贸市场」「冰糖葫芦」「火惠尔乳业有限公司」', cls='市场牌坊+店铺招', proof='间接证明',
            why='牌坊四字冠首为「上关综合农贸市场」——上关为镇名/行政村名同形，市场是上关镇市场，不能确证上关村；其余为商品与公司名', src='腾讯/搜狐《江尾街能买些啥》'),
 'S14': dict(name='七宣·寨门（1080x1620）', file='raw/qixuan/crop_gate2.png', px='1080x1620', state='O',
            text='（木刻符号，非汉字）', cls='符号纹样', proof='不能证明', why='寨门横枋刻的是彝族类纹样/符号，不是汉字村名；抄不出字，按规则写不能证明', src='关注森林《祥云县七宣村》'),
 'S15': dict(name='大建旁·接本主（550x733）', file='raw/yunnan-dajianpang/i01.jpg', px='580x773', state='O',
            text='「李家银器」', cls='店铺招牌', proof='不能证明', why='店招写的是商户字号，不是村名；庙门与人群同框但无匾额落村', src='云南网《大年初四接“本主”》'),
 'S16': dict(name='海印·火把节（960x540/960x721，小普陀广场）', file='raw/haiyin2024/i17.jpg', px='960x721', state='O',
            text='「以火之名 齐聚海印」', cls='活动背景板', proof='直接证明', why='背景板现场同框，逐字写「海印」，可直接证明拍摄地为海印村；但场景是火把节，与本格日常/劳作/其他明注不对格',
            src='大理融媒《火把节，海映万焰星火》'),
 'S17': dict(name='新华·制银（州政府，1000x1502）', file='raw/zhoufu/i01.jpg（360x240 压缩版）', px='360x240', state='O-part',
            text='无', cls='无文字', proof='不能证明', why='制银工序图无场景文字；可取回网页图仅 360x240', src='州政府《白族服饰》'),
 'S18': dict(name='萂村·三视图与群像（823x586/567x456）', file='raw/nci/i08.jpg', px='823x586', state='O',
            text='无（旁证页横幅「大营镇…刺绣技艺培训」）', cls='无文字（旁证镇名）', proof='间接证明', why='本格图为白底三视图与群像，无任何牌匾；同村另一页横幅只写「大营镇」，为上级镇名，不能落到萂村', src='腾讯《非遗宾川·萂村拾韵》'),
 'S19': dict(name='三河·出殡（640x382）', file='（期刊网内页，未取得）', px='640x382', state='U',
            text='—', cls='未取得', proof='不能证明', why='原图出自期刊内页，未落盘；且 640x382 短边不足 400', src='期刊网《剑川民间传统丧葬习俗探析》'),
}

def set_of(cid):
    n = int(cid.split('-')[1])
    if n == 2: return 'S1'
    if n in (3,10,13,27,28,65): return 'S2'
    if n in (7,154): return 'S3'
    if n in (14,30,31,50,91,254): return 'S4'
    if n in (21,44,100,263): return 'S5'
    if n in (23,46,58,102,265): return 'S6'
    if n == 26: return 'S7'
    if n in (29,66,240): return 'S8'
    if n in (35,94,257): return 'S9'
    if n in (40,55,97,260): return 'S10'
    if n in (128,224): return 'S11'
    if n in (131,157,225): return 'S12'
    if n in (137,161,229): return 'S13'
    if n in (138,162,230): return 'S14'
    if n in (144,165,233): return 'S15'
    if n in (146,166,234): return 'S16'
    if n in (148,235): return 'S17'
    if n in (169,238): return 'S18'
    if n == 199: return 'S19'
    raise KeyError(cid)

# 场合是否与本格对格（对格=画面场景可用于该 occasion）
MATCH = {'CE-023': 'yes'}   # 挖色火把节图 → 火把节格
MATCH_PARTIAL = {'CE-040':'partial','CE-046':'partial','CE-137':'partial','CE-161':'partial','CE-229':'partial','CE-238':'partial'}
# 短边是否 >=400
SHORT_OK = {'S1':1,'S2':1,'S3':1,'S4':1,'S5':0,'S6':1,'S7':1,'S8':0,'S9':1,'S10':1,'S11':0,'S12':1,'S13':1,'S14':1,'S15':1,'S16':1,'S17':0,'S18':1,'S19':0}

def sha8(path):
    return hashlib.sha256(open(path,'rb').read()).hexdigest()[:16] if os.path.exists(path) else 'NA'

audit=[]; proofs=[]; quotes=[]
for r in rows:
    sid=set_of(r['cell_id']); s=SETS[sid]
    fpath = os.path.join(BASE, s['file'].split('（')[0]) if s['file'].startswith('raw/') else ''
    audit.append(dict(
        cell_id=r['cell_id'], county=r['county'], town=r['town'], village=r['village'], occasion=r['occasion'],
        image_px_recorded=r['image_px'], image_set=s['name'], reopened_file=s['file'], reopened_state=s['state'],
        readable_text=s['text'], sign_class=s['cls'], proof_level=s['proof'], proof_reason=s['why'],
        occasion_match=MATCH.get(r['cell_id'], MATCH_PARTIAL.get(r['cell_id'],'no')),
        px_gate_ok=('yes' if SHORT_OK[sid] else 'no'), sha256_16=sha8(fpath) if fpath else 'NA',
        booked='no', evidence_grade=('A' if s['proof']=='直接证明' else 'B' if s['proof']=='间接证明' else 'C'),
        source=s['src'], note=r['note']))
    if s['proof'] in ('直接证明','间接证明'):
        proofs.append(dict(cell_id=r['cell_id'], village=r['village'], occasion=r['occasion'], image_set=s['name'],
            reopened_file=s['file'], readable_text=s['text'], sign_class=s['cls'], proof_level=s['proof'],
            proof_reason=s['why'], occasion_match=MATCH.get(r['cell_id'], MATCH_PARTIAL.get(r['cell_id'],'no')),
            px_gate_ok=('yes' if SHORT_OK[sid] else 'no'), booked='no', evidence_grade='A' if s['proof']=='直接证明' else 'B'))

Q = [
 dict(qid='Q01', cell_id='CE-137,CE-161,CE-229', img='raw/jiangwei/i05.jpg', px='960x719', bbox='370,283,300,55',
      text='上关综合农贸市场', how='肉眼判读+放大 4x 复核（Vision 未识别，因牌匾为绿色行楷）', cls='市场牌坊', proof='间接证明',
      note='牌坊正脊四字冠首「上关」，即上关镇综合农贸市场'),
 dict(qid='Q02', cell_id='CE-023,CE-046,CE-058,CE-102,CE-265', img='raw/wase/i16.jpg', px='960x540', bbox='175,85,345,62',
      text='欢度2026年火把节', how='Vision OCR + 肉眼复核', cls='活动横幅', proof='不能证明', note='只写节名，无村名'),
 dict(qid='Q03', cell_id='CE-023,CE-046,CE-058,CE-102,CE-265', img='raw/wase/i16.jpg', px='960x540', bbox='55,240,80,140',
      text='挖色法治主题', how='放大 6x 判读（下截被遮挡）', cls='立牌/旗', proof='间接证明', note='「挖色」镇/村同形，实指镇级法治主题公园'),
 dict(qid='Q04', cell_id='CE-023,CE-058,CE-102,CE-265', img='raw/wase/i19.jpg', px='960x540', bbox='250,363,150,50',
      text='大理市挖色镇', how='Vision OCR', cls='志愿者背心', proof='间接证明', note='明确写「镇」，佐证前述旗帜为镇级'),
 dict(qid='Q05', cell_id='CE-146,CE-166,CE-234', img='raw/haiyin2024/i17.jpg', px='960x721', bbox='215,363,165,55',
      text='以火之名 齐聚海印', how='Vision OCR + 放大 4x 复核', cls='活动背景板', proof='直接证明', note='现场同框，逐字写海印村'),
 dict(qid='Q06', cell_id='CE-040,CE-055,CE-097,CE-260', img='raw/dacheng163/i07.jpg', px='660x495', bbox='265,221,105,32',
      text='崇福禅寺', how='放大 4x 判读（右起横书）', cls='庙额', proof='间接证明', note='寺在大城村须靠文献对应，画面不写村名'),
 dict(qid='Q07', cell_id='CE-144,CE-165,CE-233', img='raw/yunnan-dajianpang/i01.jpg', px='580x773', bbox='305,337,196,47',
      text='李家银器', how='Vision OCR（置信 0.30）+ 肉眼复核', cls='店铺招牌', proof='不能证明', note='商户字号，非村名'),
 dict(qid='Q08', cell_id='CE-137,CE-161,CE-229', img='raw/jiangwei/i10.jpg', px='960x719', bbox='0,301,116,58',
      text='冰糖葫芦', how='Vision OCR', cls='摊招', proof='不能证明', note='商品名'),
 dict(qid='Q09', cell_id='CE-014,CE-030,CE-031,CE-050,CE-091,CE-254', img='raw/nuodeng/i03.jpg', px='641x427', bbox='170,118,55,95|310,112,55,95',
      text='回避|肃静', how='肉眼判读', cls='仪仗牌', proof='不能证明', note='仪仗套语，任何庙会通用'),
 dict(qid='Q10', cell_id='CE-007,CE-154', img='raw/xichengyi/i04.jpg', px='1080x1441', bbox='13,908,348,25',
      text='我在大理银桥西城尾村住了两个月', how='Vision OCR（置信 1.00）', cls='截图界面文字', proof='不能证明', note='App 文本框，非现场标识'),
 dict(qid='Q11', cell_id='CE-035,CE-094,CE-257', img='raw/taoyuan/i02.jpg', px='1080x1559', bbox='140,189,119,41',
      text='周城村', how='Vision OCR（置信 1.00）', cls='展板标题', proof='不能证明', note='反向证据：画面指向周城，不是桃源'),
 dict(qid='Q12', cell_id='CE-169,CE-238', img='raw/nci/i08.jpg', px='823x586', bbox='-',
      text='（无）', how='全图 OCR 无文字', cls='无文字', proof='不能证明', note='白底三视图/群像，无匾无牌'),
]
for q in Q: quotes.append(q)

# sha 去重：与现有 3886 张记录比对（此处只记录本次 sha；若入账才比对）
booked=[]
with open(os.path.join(BASE,'locator-audit.csv'),'w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(audit[0].keys())); w.writeheader(); w.writerows(audit)
with open(os.path.join(BASE,'ocr-quotes.csv'),'w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(quotes[0].keys())); w.writeheader(); w.writerows(quotes)
with open(os.path.join(BASE,'direct-proof.csv'),'w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(proofs[0].keys())); w.writeheader(); w.writerows(proofs)
with open(os.path.join(BASE,'booked.csv'),'w',newline='',encoding='utf-8') as f:
    f.write('cell_id,village,occasion,image_file,sha256_16,px_gate,evidence_grade,reason\n')
    f.write('# 本轮入账 0 幅：无任何一格同时满足「直接证明+场合对格+短边>=400+sha 未见」\n')

from collections import Counter
cnt=Counter()
for a in audit:
    cnt[a['proof_level']]+=1
    cnt['m_'+a['occasion_match']]+=1
print('cells',len(audit),'direct',cnt['直接证明'],'indirect',cnt['间接证明'],'cannot',cnt['不能证明'])
print('occasion yes',cnt['m_yes'],'partial',cnt['m_partial'],'no',cnt['m_no'])
print('booked',len(booked))
