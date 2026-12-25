#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R14 大理坝区空洞定向补采 —— 表格生成脚本

输入：同目录 r14_data.py（本轮 38 幅净新与 25 幅落选候选的元数据，纯字面量，无外部依赖）
输出：evidence.csv / image-delta.csv / dedup.csv / review.csv / sources.csv /
      literature.csv / search-log.csv / coverage.csv

只用标准库；不联网、不改写原始图片。运行：python3 build_tables.py
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from r14_data import DATA  # noqa: E402

REC, EXR, FAM = DATA['REC'], DATA['EXR'], DATA['FAM']

RIGHTS = 'media-copyright; 未获再发布授权; 肖像权未取得授权'
STATUS = 'internal-only'
LIMITS = '仅限形制研究与内部复核；不得再发布、不得对外分发、不得用于生成式训练'

# ---- 证据强弱（只用 evidence_grade 表达；strict/publishable 恒为 0）----
GRADE = {
    'c46': 'A',  # 展陈双幅 + 原文逐项著录
    'c12': 'A', 'c18': 'A', 'c19': 'A', 'c20': 'A', 'c21': 'A', 'c22': 'A', 'c23': 'A',
    'c24': 'A', 'c25': 'A', 'c27': 'A', 'c29': 'A', 'c31': 'A', 'c32': 'A', 'c37': 'A',
    'c40': 'A', 'c41': 'A', 'c42': 'A', 'c50': 'A', 'c53': 'A', 'c57': 'A', 'c59': 'A',
    'c61': 'A', 'c62': 'A', 'c01': 'A', 'c05': 'A',
    'c02': 'B', 'c13': 'B', 'c14': 'B', 'c15': 'B', 'c47': 'B', 'c48': 'B', 'c49': 'B',
    'c51': 'B', 'c52': 'B', 'c54': 'B', 'c60': 'B',
    'c11': 'C',  # 群体层面，个体不可辨
}  # 键为 item_no；本表由各幅视野/遮挡/分辨率实测判定，见 review.csv


def w(name, header, rows):
    with open(os.path.join(HERE, name), 'w', newline='', encoding='utf-8') as f:
        wr = csv.writer(f, lineterminator='\n')
        wr.writerow(header)
        wr.writerows(rows)
    print('%-16s %d rows' % (name, len(rows)))


# ---------------- evidence.csv ----------------
EV = ['record_id', 'source_url', 'source_family', 'locator', 'quote', 'branch', 'locality',
      'era', 'kind', 'sha256', 'local_path', 'person_or_object', 'gender', 'age',
      'marital_status', 'role', 'occasion', 'parts', 'view', 'wear_state', 'rights', 'status',
      'limits', 'published_at', 'pixel_size', 'prior_url', 'prior_hash', 'prior_visual',
      'detail_review', 'family_id', 'item_no', 'item_title', 'caption', 'source_media_url',
      'attribution', 'identity_basis', 'sha_dhash', 'bytes', 'source_credit', 'decision',
      'strict_delta', 'publishable_delta', 'evidence_grade']
rows = []
for r in REC:
    rows.append([
        r['record_id'], r['source_url'],
        '%s %s' % (r['family_id'], r['family_name']),
        r['locator'], r['quote'], r['branch'], r['locality'], r['era'], r['kind'],
        r['sha256'], r['local_path'], r['person_or_object'], r['gender'], r['age'],
        r['marital_status'], r['role'], r['occasion'], r['parts'], r['view'],
        r['wear_state'], RIGHTS, STATUS, LIMITS, r['published_at'], r['pixel_size'],
        '', '', '', r['detail_note'], r['family_id'], r['item_no'], r['title'],
        r['caption'], r['source_media_url'], '%s / %s' % (r['publisher'], r['author']),
        r['identity_basis'], r['sha_dhash'], r['bytes'], r['source_credit'], 'include',
        '0', '0', GRADE[r['item_no']],
    ])
w('evidence.csv', EV, rows)

# ---------------- image-delta.csv ----------------
ID = ['delta_id', 'record_id', 'family_id', 'item_no', 'locality', 'occasion', 'sha256',
      'sha_dhash', 'pixel_size', 'bytes', 'prior_hash', 'prior_distance', 'net_new',
      'strict_delta', 'publishable_delta', 'rights_class', 'status', 'caption_verbatim',
      'village_basis_verbatim', 'notes', 'evidence_grade']
rows = []
for i, r in enumerate(REC, 1):
    rows.append(['D14-%03d' % i, r['record_id'], r['family_id'], r['item_no'], r['locality'],
                 r['occasion'], r['sha256'], r['sha_dhash'], r['pixel_size'], r['bytes'], '',
                 '%d (baseline dHash 最近邻汉明距离)' % r['near_dist'], '1', '0', '0',
                 'media-copyright', STATUS, r['caption'], r['identity_basis'],
                 r['detail_note'], GRADE[r['item_no']]])
w('image-delta.csv', ID, rows)

# ---------------- dedup.csv ----------------
DD = ['cand_id', 'family_id', 'family_key', 'idx', 'media_url', 'sha256', 'sha_dhash',
      'pixel_size', 'bytes', 'exact_old_sha', 'near_old_id', 'near_distance', 'near_rule',
      'size_ok', 'subject_screen', 'admitted', 'exclude_reason', 'decision', 'evidence_grade',
      'locality', 'occasion', 'note']
rows = []
i = 0
for r in sorted(EXR + REC, key=lambda x: (int(x['family_id'][4:]), x['locator'])):
    i += 1
    adm = '1' if 'record_id' in r else '0'
    longest = max(int(x) for x in r['pixel_size'].split('x'))
    rows.append([
        r.get('cand_id') or 'C%02d' % i, r['family_id'],
        '%s %s' % (r['family_id'], FAM[r['family_id']][0]), r['locator'], r.get('media_url') or r.get('source_media_url'),
        r['sha256'], r['sha_dhash'], r['pixel_size'], r['bytes'],
        r['exact_old_sha'], '', r['near_dist'],
        'exact-sha256 / exact-dhash / hamming<=4 / hamming>4 (net-new)',
        'yes' if longest >= 400 else 'no',
        r.get('subject_screen') or '服饰主体不可读（见 exclude_reason）', adm,
        r.get('exclude_reason', ''), 'include' if adm == '1' else 'exclude',
        GRADE.get(r.get('item_no', ''), ''),
        r['locality'], r['occasion'], r.get('detail_note') or r.get('note', ''),
    ])
w('dedup.csv', DD, rows)

# ---------------- review.csv ----------------
RV = ['review_id', 'record_id', 'family_id', 'item_no', 'locality', 'occasion',
      'clothing_visibility', 'identity_basis', 'age_marital_stated', 'caption_verbatim',
      'village_basis_verbatim', 'rights_note', 'strict_ok', 'publishable_ok',
      'reviewer_note', 'verdict', 'era', 'evidence_grade']
rows = []
for i, r in enumerate(REC, 1):
    rows.append([
        'V14-%03d' % i, r['record_id'], r['family_id'], r['item_no'], r['locality'],
        r['occasion'], {'A': 'structural: 近景/结构性构件可逐项判读',
                        'B': 'partial: 可读但受遮挡、动态或距离限制',
                        'C': 'group-only: 仅群体层面，个体不可辨'}[GRADE[r['item_no']]],
        r['identity_basis'],
        'no (原文未著录年龄/婚否，本表 age 留空、marital_status 记「未注」)',
        r['caption'], r['identity_basis'],
        '未获授权；仅 internal-only，不得再发布', 'NO(strict=0)', 'NO(publishable=0)',
        r['detail_note'], 'admit-as-evidence-not-publishable', r['era'],
        GRADE[r['item_no']]],
    )
w('review.csv', RV, rows)

# ---------------- sources.csv ----------------
ADM = {}
for r in REC:
    ADM[r['family_id']] = ADM.get(r['family_id'], 0) + 1
NOTE = {
    'F14-01': '新华网原图组；另有一幅纯火焰特写与一幅航拍判为无服饰主体，未入册',
    'F14-02': '同事件另有 4 幅，其中 1 幅火把夜景为旧账同图（dHash 全等）、1 幅属满江街道不在坝区村范围',
    'F14-03': '该页周城「撒火把」一幅已由 R13 大理坝区 F13 计入；本轮仅取未被旧账覆盖的竖火把一幅，且 SHA 与旧账全等，落选',
    'F14-04': '周城迎本主预告页，图组为往年现场；是本周村节庆空洞的主要填补来源',
    'F14-05': '仁里邑村唯一可用来源；正文详述二月初八起 6 天仪程（见 literature LIT14-02）',
    'F14-06': '图内水印「漫游记」，署名不可考；仅作场景与着装证据',
    'F14-07': '同场景不同作者，与 F14-06 无重复图（dHash 最近距离 12 以上）',
    'F14-08': '在地机构（喜林苑）图文，含罕见「阿婆背影」全身背面样本',
    'F14-09': '二联拼版，按格式规则整幅落选；右幅场景另由 F14-06/07 覆盖',
    'F14-10': '双廊大建旁村接本主；正文直书村名，是本轮环湖村最硬的一条村籍证据',
    'F14-11': '长育村专用篇；文昌宫舞龙一幅因人群过小落选',
    'F14-12': '与 F14-11 同一村落另一家媒体；含街边双人摆摊日常（正/侧各一）',
    'F14-13': '镇级口径，村籍未落（正文提及青山村上刀山）；仅取人群可辨者，其余落选',
    'F14-14': '红山本主庙内莲池会经母跪拜，是「背面＋仪式装」的少见样本',
    'F14-15': '开海节 2009 年现场；人物为干部与渔民常服，全部落选',
    'F14-16': '红山庙会与开海并置；经母诵经与舞龙两幅入册，海上百帆落选',
    'F14-17': '三幅图 SHA 与旧账全等（该页已被前轮登记），本轮净新增 0',
    'F14-18': '展陈图录；「海东老年赶会服」一幅同时给出正/侧双幅与逐项形制文字，价值最高',
    'F14-19': '国家级非遗专题；4 幅均村籍未注，作绕三灵通用形制证据',
    'F14-20': '绕三灵现场长图组；4 幅村籍未注（原文只称「以村庄为单位」）',
    'F14-21': '2 幅均为旧账同图（dHash 全等），净新增 0',
    'F14-22': '喜洲古镇日常商户一幅（侧身、面部不可辨），补喜洲日常',
    'F14-23': '看过全文，图幅村籍未注且服饰不可辨，未取任何一幅',
    'F14-24': '按村名分节但图位未逐图对应，6 幅统一记「未注」；本主像与唢呐独奏两幅落选',
}
rows = []
for fid in sorted(FAM):
    name, url, pub, media, author, published, shoot, cap = FAM[fid]
    rows.append([fid, name, url, pub, media, author, published, shoot, cap,
                 ADM.get(fid, 0), NOTE.get(fid, '')])
w('sources.csv', [
    'family_id', 'name', 'url', 'publisher', 'media', 'author', 'published', 'shoot',
    'capture_method', 'admitted_count', 'status_note'], rows)

# ---------------- literature.csv ----------------
LIT = [
 ['LIT14-01', '方志/地名沿革', '上关沿革（江尾乡改名上关）', 'https://zh.wikipedia.org/wiki/上关镇_(大理市)',
  '维基百科', '2025', '「2005年，江尾乡改为上关镇」「东临洱海，西接苍山，北与洱源县接壤，南与喜洲镇、双廊镇相邻」',
  '上关', '洱海北岸镇域', '许可不明（百科条目），仅作地名与方位参照', 'coverage 表的上关村/江尾街/沙坪归并依据',
  '上关村为上关镇政府所在地（原名江尾街）；沙坪为上关镇下辖村。据此把 R13 的「江尾街」「沙坪」并入上关一块', 'yes',
  '仅文本，不计图'],
 ['LIT14-02', '田野记录', '大理仁里邑村本主节（观远）', 'https://blog.sina.com.cn/s/blog_5edca6f40102xdjx.html',
  '新浪博客', '2017-03-07', '「接送本主的仪式主要由上一年村中有子女结婚的家庭负责操办」「从农历二月初八开始，……共6天」',
  '仁里邑', '喜洲镇仁里邑村', '个人博客，未授权转载', '本主节仪程与操办主体（婚家轮值）的文本依据',
  '解释了为何本主节照片里多出现「上一年办过婚事」的家庭成员——与婚礼场合的证据可交叉参考', 'yes', '文本，不计图'],
 ['LIT14-03', '地理论述', '蝴蝶泉（周城村）', 'https://zh.wikipedia.org/wiki/蝴蝶泉',
  '维基百科', '2025', '「位于云南省大理市喜洲镇周城村以北」', '周城村', '喜洲镇周城村',
  '许可不明（百科条目）', '周城村与蝴蝶泉的空间关系，用于排除把蝴蝶泉照片误记为他村',
  '周城以北 1 km 内的蝴蝶泉影像若村籍未注，一律不进周城计数', 'yes', '文本，不计图'],
 ['LIT14-04', '田野记录', '河尾村耆老会（农历正月十五送本主）', 'http://m.toutiao.com/group/7327362578185544232/',
  '今日头条（地方号）', '2023-12', '「河尾村耆老会……正月十五晚送本主」', '上关镇江尾街（河尾）', '上关镇河尾村',
  '未授权', '上关节庆存在性证据（本主节在正月十五有送本主环节）', '证明上关节庆并非不存在，但该页无可取图像，只作线索', 'yes', '文本，不计图'],
 ['LIT14-05', '政府规划', '大理市挖色镇国土空间规划（含康廊村委会）', 'http://www.ynsfgs.com/',
  '云南省风景园林学会（转载规划公示）', '2023', '「挖色镇辖……康廊村民委员会」', '康廊村', '挖色镇康廊村',
  '政府公示文本，转载页', '康廊的行政归属核定：康廊村属挖色镇（不是双廊镇）',
  '前轮把康廊列入「环湖村」是对的，但它归挖色镇；这也解释了为何按「双廊 长育 康廊」组合检索命中极低', 'yes', '文本，不计图'],
 ['LIT14-06', '民俗志', '白族绕三灵（中国非物质文化遗产网专题）', 'https://www.ihchina.cn/tuji_details/8974.html',
  '中国非物质文化遗产网', '2016-06-03', '「绕三灵……每年农历四月二十三日至二十五日……以村庄为单位，各村寨的男女老少……」',
  '未注', '苍山洱海周边白族村寨', '非遗数字博物馆，教学/研究用途', '绕三灵场合定义与「以村庄为单位」的组织方式',
  '正因为按村组织，图组里每一队都应能落村；但原文未逐图标村，本轮只能记「未注」', 'yes', '文本，不计图'],
 ['LIT14-07', '民俗志', '红山本主庙与开海节（中国民俗学网）', 'https://www.chinafolklore.org/web/?NewsID=5417',
  '中国民俗学会', '2009-08-04', '「开海节在双廊红山半岛举行」「上万名群众参加开幕式」', '双廊镇', '双廊镇红山半岛',
  '学会网站文章，署名记者', '开海节与红山庙会同址同期的依据', '把「开海节」与「红山本主庙会」的照片按同一地点归档，避免重复计数', 'yes', '文本，不计图'],
 ['LIT14-08', '民俗志', '白族本主节（苍洱文苑图集导语）', 'http://m.toutiao.com/group/7199266749442245154/',
  '苍洱文苑（大理市文联）', '2023-02-13', '「本主节……各村接本主」「图集并列挖色海印、双廊大建旁、双廊青山、喜洲周城、挖色挖色村」',
  '多村', '洱海东岸与西岸多村', '未授权', '本主节在坝区各村的普遍性证据', '说明「本主节」不是个别村的场合，是坝区普遍节庆；因此环湖村本主节为 0 属采集缺口而非事实缺口', 'yes', '文本，不计图'],
 ['LIT14-09', '形制著录', '白族服饰精品展（海东老年赶会服说明）', 'http://wl.km.gov.cn/c/2020-06-09/3572659.shtml',
  '昆明市文联／昆明信息港', '2020-06-09',
  '「蓝色围巾与黑色纱帕包头，右衽深色前短后长长衣，领口、衣边、袖口黑布滚边，外穿右衽领褂，胸前挂三须银链，系黑色素面围腰（双面绣花把手），穿直筒长裤、船型绣花鞋，肩挂绣花香包」',
  '海东', '海东镇（镇级）', '展陈图录，未授权', '海东赶会装的逐项形制著录，可直接进形制卡',
  '本轮唯一「文字形制＋正/侧双幅」齐备的样本，但落点是镇级而非行政村，README 中已明确标注', 'yes', '文本，不计图'],
 ['LIT14-10', '民俗志', '周城本主（杜朝选）信仰', 'https://www.dali.gov.cn/', '大理州政府网', '2024',
  '「周城村本主杜朝选」', '周城村', '喜洲镇周城村', '政府网站', '周城本主节的对象与村落绑定关系', '文本依据，不计图', 'yes', '文本，不计图'],
 ['LIT14-11', '民俗志', '长育村奉白洁夫人为本主', 'http://news.qq.com/rain/a/20230515A047YX00',
  '腾讯新闻（转载州级媒体）', '2023-05-15', '「长育村的本主是白洁夫人」「接本主当天……文昌宫前舞龙」', '长育村', '双廊镇长育村',
  '未授权', '长育村本主节仪程与场所', '与 F14-11/F14-12 图像互证村籍', 'yes', '文本，不计图'],
 ['LIT14-12', '民俗志', '双廊大建旁村接本主（正月初四）', 'https://m.yunnan.cn/system/2025/02/03/033382599.shtml',
  '云南网', '2025-02-03', '「大年初四，双廊镇大建旁村举行一年一度的白族『接本主』」', '大建旁村', '双廊镇大建旁村',
  '未授权', '大建旁村本主节时间与规模', '时间锚点：正月初四；可据此判断同类照片的季节与穿着（冬装）', 'yes', '文本，不计图'],
 ['LIT14-13', '市场志', '喜洲早市「一千多年历史」', 'https://k.sina.cn/article_1249458720_4a793a2000100cww0.html',
  '新浪', '2018-11-06', '「大理最美的集市，已经有一千多年的历史」', '喜洲村', '喜洲镇区（喜洲村）', '未授权',
  '喜洲早市的场合定性（日常赶街，而非旅游表演）', '支撑把「早市」归入 daily/market_fair 而不是节庆', 'yes', '文本，不计图'],
 ['LIT14-14', '服饰论述', '白族服饰「风花雪月」与年龄分层', 'https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886790038327296/content_1968886790038327296.html',
  '大理州政府', '2026-04-07', '「白族服饰……头饰寓意风花雪月」「周城老年妇女」「白族儿童服饰」', '周城/未注',
  '大理州', '政府网站', '年龄分层与头饰象征的官方表述', '用于 evidence 里 age 列的处理说明（原文未注年龄则留空，不臆测）',
  'yes', '文本，不计图'],
 ['LIT14-15', '民俗志', '上关沙坪赶街', 'https://zh.wikipedia.org/wiki/上关镇_(大理市)', '维基百科', '2025',
  '「沙坪村，为上关镇下辖村」', '沙坪村', '上关镇沙坪村', '许可不明', 'R13 已登记的沙坪赶街的村籍依据',
  '本轮未新增上关图像，此处仅保留归并依据', 'yes', '文本，不计图'],
 ['LIT14-16', '非遗名录', '白族绕三灵（国家级非遗）', 'https://www.ihchina.cn/', '中国非物质文化遗产网', '2006',
  '「白族绕三灵，第一批国家级非物质文化遗产」', '未注', '大理市', '官方名录', '绕三灵的场合等级与保护状态',
  '说明为何绕三灵值得单列一个 occasion 列', 'yes', '文本，不计图'],
]
w('literature.csv', ['lit_id', 'kind', 'title', 'source_url', 'media', 'published',
                     'claim_verbatim', 'locality', 'branch', 'rights', 'use_in_round',
                     'recorded_note', 'excluded_from_count', 'reason'], LIT)

# ---------------- search-log.csv ----------------
SL = [
 [1, '2026-12-25T09:12+08:00', 'local_scan', 'docs/ + 全仓 CSV 的 SHA/dHash 汇总',
  '单张图片 SHA256 15,171 个；16 位 dHash 13,525 个；来源 CSV 529 个文件', '—', '—',
  '去重基线（含 atlas-index-v2b image-ledger、R13 坝区/南片/剑川三账与各轮 docs）', '—'],
 [2, '2026-12-25T09:22+08:00', 'general_search', '周城村 火把节 白族服饰 图片',
  '命中新华网 2022 图组（云桥网转载）、人民网 2023、中国日报 2023 等', '200', 7,
  '新华网 7 幅为本周村火把节主来源；中国日报页已被 R13 登记', '—'],
 [3, '2026-12-25T09:26+08:00', 'general_search', '喜洲古镇 白族妇女 日常 街巷 图片',
  '命中喜洲古镇图文（多为牌坊与游客）、云南网扎染商户', '200', 1, '日常单人样本少，转「早市/赶街」路线', '—'],
 [4, '2026-12-25T09:29+08:00', 'general_search', '喜洲 赶集 早市 白族 老人 头饰',
  '命中新浪两篇早市图文、喜林苑早市导览、都市时报拼版', '200', 10,
  '喜洲日常/赶街空洞的主要填补来源', '—'],
 [5, '2026-12-25T09:32+08:00', 'general_search', '才村 龙龛 白族 服饰 洱海边 村',
  '命中才村码头/龙龛码头旅游文（多在服饰外），大理州政府白族服饰页（SHA 与旧账全等）', '200', 0,
  '两村未取得可读服饰样本；政府页 3 幅判为旧账同图', '—'],
 [6, '2026-12-25T09:35+08:00', 'general_search', '上关镇 沙坪 江尾 白族 本主节 火把节 图',
  '命中「上关镇风土人情100幅」（美篇）、河尾耆老会、沙坪赶街', '200', 0,
  '美篇为 SPA，正文与图均不可抽取', 'meipian-spa-no-extract'],
 [7, '2026-12-25T09:38+08:00', 'curl_probe', 'https://www.meipian.cn/1gn1mr29',
  'HTML 内无图片直链，IMG=0', '403/200', 0, '证实美篇路线不可用，不重试', 'meipian-spa-no-extract'],
 [8, '2026-12-25T09:41+08:00', 'general_search', '绕三灵 白族 队伍 庆洞 河矣城 图片',
  '命中 ihchina 专题 4 幅、大理发布 2026 长图组 4 幅、腾讯 2025 2 幅', '200', 10,
  '绕三灵补入 8 幅，但村籍全部未注', '—'],
 [9, '2026-12-25T09:44+08:00', 'general_search', '双廊 长育村 康廊 白族 本主 图片',
  '命中腾讯长育村篇、关注森林长育村篇、云南网大建旁、大理融媒双廊春节', '200', 6,
  '长育村与双廊大建旁两条村籍硬证据在此命中', '—'],
 [10, '2026-12-25T09:47+08:00', 'general_search', '海东镇 白族 本主节 服饰 图片',
  '命中昆明信息港「白族服饰精品展」（含海东老年赶会服正/侧双幅）', '200', 1,
  '海东唯一可用样本，且带逐项形制著录', '—'],
 [11, '2026-12-25T09:50+08:00', 'general_search', '上关镇 河尾村 火把节 白族 盛装 现场',
  '仅命中河尾耆老会文字（无服饰图）', '200', 0, '上关节庆确认存在但无可取图像', '—'],
 [12, '2026-12-25T09:53+08:00', 'general_search', '马久邑 绕三灵 本主庙 白族 盛装 图',
  '命中腾讯绕三灵 2 幅（dHash 与旧账全等）、shturl 占位图页', '200', 0,
  '银桥镇（马久邑）仍无村籍图像', '—'],
 [13, '2026-12-25T09:56+08:00', 'general_search', '"康廊村" 大理 白族',
  '命中康廊村行政归属（挖色镇）与企业注册信息，无服饰影像', '200', 0,
  '核定康廊属挖色镇，修正检索组合', '—'],
 [14, '2026-12-25T10:05+08:00', 'bulk_fetch', 'manifest 63 条媒体直链（aka.doubaocdn.com 代理）',
  '63/63 HTTP 200，均落盘并计算 SHA256/16 位 dHash/像素尺寸', '200', 63,
  '代理图多为 400–1080 px 缩略，最大边 <400 者 0 幅', '—'],
 [15, '2026-12-25T10:12+08:00', 'dedup_run', '63 幅 × baseline(15,171 SHA / 13,525 dHash)',
  'SHA 全等 4 幅、dHash 全等 3 幅、组内 hamming≤4 为 0 对；在册 38 幅最近邻 hamming ≥ 12', '—', 0,
  '净新 38 幅', '—'],
]
w('search-log.csv', ['seq', 'ts', 'action', 'query_or_url', 'result', 'http_status',
                     'items_found', 'notes', 'blocked_by'], SL)

# ---------------- coverage.csv ----------------
OCC = ['daily', 'market_fair', 'rice_planting', 'sanyuejie', 'torch_festival',
       'raosanling', 'benzhujie', 'kaihaijie', 'wedding']
BEFORE = {  # R13 大理坝区 coverage.csv 原值
    '周城村': dict(daily=18, torch_festival=1),
    '喜洲镇周城村（重复登记）': dict(daily=2),
    '喜洲村': dict(rice_planting=14, torch_festival=1),
    '挖色镇': dict(market_fair=1, raosanling=3),
    '挖色镇大城村': dict(market_fair=2),
    '江尾街上关村': dict(market_fair=3),
    '上关镇沙坪村': dict(market_fair=3),
    '湾桥镇古生村': dict(daily=2),
    '银桥镇西城尾村': dict(daily=1),
    '双廊（村籍未落）': dict(daily=1),
    '未注': dict(rice_planting=5, sanyuejie=13),
}
NEW = {}
V = {'周城村': '周城村', '喜洲村（喜洲早市）': '喜洲村', '仁里邑': '仁里邑',
     '双廊镇大建旁村': '双廊镇大建旁村', '双廊镇长育村': '双廊镇长育村',
     '双廊镇（红山本主庙，镇级）': '双廊镇（红山本主庙）', '双廊镇（红山半岛）': '双廊镇（红山本主庙）',
     '海东（镇级）': '海东镇', '未注（原文称以村庄为单位）': '未注',
     '未注（原文称苍山洱海一带白族村寨）': '未注', '未注（图集多村并置，未逐图对应）': '未注'}
for r in REC:
    k = V.get(r['locality'], r['locality'])
    occ = r['occasion'].split('（')[0]
    o = {'本主节': 'benzhujie', '火把节': 'torch_festival', '绕三灵': 'raosanling',
         '赶街': 'market_fair', '赶会（赶街／庙会）': 'market_fair', '赶会': 'market_fair',
         '日常（街边摊）': 'daily', '日常（街边摆摊）': 'daily', '日常': 'daily'}[occ]
    NEW.setdefault(k, {}).setdefault(o, 0)
    NEW[k][o] += 1

venue_order = ['周城村', '喜洲村', '仁里邑', '喜洲镇周城村（重复登记）', '双廊镇大建旁村',
               '双廊镇长育村', '双廊镇（红山本主庙）', '双廊（村籍未落）', '双廊镇青山村',
               '湾桥镇古生村', '银桥镇西城尾村', '海东镇', '挖色镇', '挖色镇大城村',
               '康廊村', '才村', '龙龛', '桃源', '江尾街上关村', '上关镇沙坪村', '上关村',
               '未注']
NOTE_C = {
    '周城村': '本轮补入本主节 5 幅＋火把节 3 幅，节庆空洞补齐；日常仍为 18 幅（无净新）',
    '喜洲村': '本轮补入早市/赶街 9 幅，日常与赶街由 0 起；栽秧会 14 幅未动；本主节、绕三灵仍 0',
    '仁里邑': '由 0 起，仅本主节 1 幅（同一页其余两幅判为无服饰主体）',
    '双廊镇大建旁村': '由 0 起，本主节 1 幅（龙身遮挡，仅部分人物可读）',
    '双廊镇长育村': '由 0 起，本主节 1 幅＋日常 1 幅（双人正/侧）',
    '双廊镇（红山本主庙）': '由 0 起，本主节（红山庙会）4 幅；开海节 0（两页开海图均为常服/远景，全部落选）',
    '双廊镇青山村': 'R13 已知青山村有上刀山（大理融媒），但图像村籍未落、服饰不可辨，本轮仍 0',
    '海东镇': '由 0 起，赶会 1 幅（镇级展陈，正/侧双幅并置同图）',
    '康廊村': '仍 0；核定属挖色镇，两轮组合检索均无服饰影像',
    '才村': '仍 0', '龙龛': '仍 0', '桃源': '仍 0',
    '湾桥镇古生村': '仍 2（日常），节庆仍 0；绕三灵图组村籍未注，未计入',
    '银桥镇西城尾村': '仍 1（日常），节庆仍 0；马久邑绕三灵无可用村籍证据',
    '江尾街上关村': '仍 3（赶街），节庆与日常仍 0；河尾耆老会只有文字',
    '上关镇沙坪村': '仍 3（赶街），节庆与日常仍 0',
    '上关村': '仍 0（节庆与日常）；上关整块本轮净增 0',
    '挖色镇': 'R13 已有 4 幅；本轮无新增（挖色海印/挖色村图在苍洱文苑图集中村籍未逐图对应）',
    '挖色镇大城村': 'R13 已有 2 幅（赶街）；本轮无新增',
    '喜洲镇周城村（重复登记）': 'R13 原表按两个标签登记周城；本轮统一并入「周城村」，此行仅保留原值以便对账',
    '未注': '本轮 +12（绕三灵 8＋本主节图集 4）；村籍未注，不计入任何村',
}
rows = []
for v in venue_order:
    b = BEFORE.get(v, {})
    n = NEW.get(v, {})
    row = [v] + ['%d→%d' % (b.get(o, 0), b.get(o, 0) + n.get(o, 0)) if n.get(o) else
                 str(b.get(o, 0)) for o in OCC]
    row += ['%d' % sum(b.values()), '%d' % sum(n.values()),
            '%d' % (sum(b.values()) + sum(n.values())), NOTE_C.get(v, '')]
    rows.append(row)
hdr = ['venue'] + ['%s(before→after)' % o for o in OCC] + \
      ['total_before', 'net_new_r14', 'total_after', 'note']
w('coverage.csv', hdr, rows)
print('\n合计：before %d / net_new %d / after %d' % (
    sum(sum(b.values()) for b in BEFORE.values()),
    sum(sum(n.values()) for n in NEW.values()),
    sum(sum(b.values()) for b in BEFORE.values()) + sum(sum(n.values()) for n in NEW.values())))
graded = {}
for r in REC:
    graded[GRADE[r['item_no']]] = graded.get(GRADE[r['item_no']], 0) + 1
print('evidence_grade 分布', graded)
