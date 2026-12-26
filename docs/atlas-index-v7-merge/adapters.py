#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R21-W1 v7 合并 · 九路源表适配器
把九路增量统一成 records-v7 的行结构（与 records-v6 同列名 + 追加列）。
只读上游表，不改上游。
"""
import csv, os, re, collections

ROOT = '/Users/louis/orca/workspaces/march-dali-costume'
IDX = ROOT + '/atlas-index-r2'


def rd(path, enc='utf-8-sig'):
    with open(path, encoding=enc, newline='') as f:
        return list(csv.DictReader(f))


def norm(s):
    return re.sub(r'[，。、：；（）()「」“”""\s]', '', s or '')


# ---------------------------------------------------------------- 地点映射
LOCS = rd(IDX + '/docs/atlas-index-v6-coverage/locations-v6.csv')
VKEYS = {x['location_key'] for x in LOCS if x['fallback_level'] == 'village'}
TKEYS = {x['location_key'] for x in LOCS if x['fallback_level'] == 'town'}
VKEY = {x['location_key'].split('|')[2]: x['location_key'] for x in LOCS
        if x['fallback_level'] == 'village'}
TKEY = {}
for x in LOCS:
    if x['fallback_level'] == 'town':
        TKEY[x['location_key'].split('|')[1]] = x['location_key']
CKEY = {x['location_key'].split('|')[0]: x['location_key'] for x in LOCS
        if x['fallback_level'] == 'county'}
OUTPREF = {x['location_key']: x['out_of_prefecture'] for x in LOCS}

COUNTY_ALIAS = {
    '鹤庆': '鹤庆县', '剑川': '剑川县', '洱源': '洱源县', '云龙': '云龙县',
    '宾川': '宾川县', '弥渡': '弥渡县', '永平': '永平县', '祥云': '祥云县',
    '漾濞': '漾濞县', '巍山': '巍山县', '南涧': '大理州（县级未落）',
    '大理市': '大理市', '大理州': '大理州（县级未落）', '兰坪': '兰坪县',
    '怒江': '怒江州（州外）', '贵州': '贵州白族（州外）', '桑植': '桑植县（湖南·州外）',
    '昆明': '昆明市（州外）', '海外': '海外馆藏（州外）', '保山': '保山市（州外）',
    '玉龙': '玉龙县（州外）', '楚雄': '楚雄州（州外）', '红河': '红河州（州外）',
}
TOWN_ALIAS = {
    '喜洲': '喜洲镇', '喜洲镇': '喜洲镇', '甸南': '甸南镇', '甸南片区': '甸南镇',
    '云鹤镇': '云鹤镇', '鹤庆县城／城厢': '云鹤镇', '松桂': '松桂镇', '六合乡': '六合乡',
    '沙溪镇': '沙溪镇', '沙溪': '沙溪镇', '金华镇': '金华镇', '剑川古城': '金华镇',
    '右所': '右所镇', '江尾': '上关镇', '下关': '下关街道',
}


def place(county_raw, town_raw, village_raw, site_raw='', out_hint=None):
    """返回 (county, town, village, site, location_key, fallback_level, rule, note)"""
    c = COUNTY_ALIAS.get((county_raw or '').strip(), (county_raw or '').strip())
    t = TOWN_ALIAS.get((town_raw or '').strip(), (town_raw or '').strip())
    v = (village_raw or '').strip()
    s = (site_raw or '').strip()
    note = []
    # 州外/馆藏优先（R8 先于 R3/R4，见 v5 README §3）
    if out_hint == 'yes' or c not in CKEY:
        if c not in CKEY:
            note.append('县名未在 133 地点表登记：%s' % (c or '未注'))
            c = '大理州（县级未落）'
        return c, '', '', '', CKEY[c], 'county', 'R8' if out_hint == 'yes' else 'R6', '；'.join(note)
    key = '%s|%s|%s|%s' % (c, t if v else '', v, s)
    for vv in ([v, v + '村'] if v and not v.endswith('村') else [v]):
        cand = '%s|%s|%s|' % (c, t if vv else '', vv)
        if vv and cand in VKEYS:
            return c, t, vv, '', cand, 'village', 'R1', '；'.join(note)
        if vv and not t:
            k2 = VKEY.get(vv)
            if k2:
                parts = k2.split('|')
                return parts[0], parts[1], parts[2], '', k2, 'village', 'R1', '；'.join(note)
    if v:
        note.append('村名「%s」未在 133 地点表登记，记到上级（不新增地点）' % v)
    if t and '%s|%s||' % (c, t) in TKEYS:
        return c, t, '', '', '%s|%s||' % (c, t), 'town', 'R5', '；'.join(note)
    if t:
        note.append('乡镇「%s」未登记，记到县' % t)
    return c, '', '', '', CKEY[c], 'county', 'R6', '；'.join(note)


# ---------------------------------------------------------------- 族属与场合
OTHER_ETH = ['回族', '苗族', '傈僳', '彝族', '汉族', '傣族', '瑶族', '壮族',
             '纳西', '白依人', '摩梭', '藏族', '拉祜', '哈尼', '布朗', '普米']
ETH_LABEL = {
    'N1': '族属明写（行级）', 'P': '族属未注·地名推定',
    'N3': '原文判非白族', 'U1': '族属未注·仅到县',
    'U2': '族属未注·实物/工艺著录可核', 'U0': '族属未注·无著录',
}
BUCKET = {'N1': '白族可用', 'P': '白族可用（推定）', 'N3': '他族或未注',
          'U1': '他族或未注', 'U0': '他族或未注', 'U2': '工艺参照'}

OCC = ['未注', '日常', '劳作/工艺', '赶街/集市', '婚礼/回门', '丧葬/孝服',
       '本主节/接本主', '火把节', '栽秧会/开秧门', '开海节', '三月街', '绕三灵',
       '祭仪/供物', '表演/舞台', '展览/陈列', '其他节庆', '其他明注']


def occ_from(text, level='', cat=''):
    t = (text or '') + (level or '')
    if any(k in t for k in ['丧', '孝服', '尸衣', '披麻', '孝布', '白帽']):
        return '丧葬/孝服'
    if any(k in t for k in ['新娘', '婚', '嫁', '娶', '迎亲', '盖头', '回门']):
        return '婚礼/回门'
    if any(k in t for k in ['织布', '木机', '土布', '染', '绣', '工匠', '工艺']):
        return '劳作/工艺'
    if any(k in t for k in ['本主', '太子会', '庙会', '迎送']):
        return '本主节/接本主'
    if any(k in t for k in ['绕三灵']):
        return '绕三灵'
    if any(k in t for k in ['火把']):
        return '火把节'
    if any(k in t for k in ['三月街']):
        return '三月街'
    return '未注'


BAI_COUNTY = {'鹤庆县', '剑川县', '洱源县', '大理市', '大理州（县级未落）', '云龙县',
              '宾川县', '弥渡县', '祥云县', '漾濞县', '巍山县', '兰坪县', '永平县'}


def eth_from(text, place_ok=False, bai_county=False, obj=False, ignore_other=False):
    """text: 原句/篇题/著录串。返回 (tier, basis)

    次序：先判「白族／民家」是否明写（主语可以是白族而句中带他族作对照），
    再判他族；ignore_other 用于「他族仅作对照语」的源（如周城村志比价句）。
    """
    if '白族' in text:
        return 'N1', '原文明写「白族」'
    if '民家' in text:
        return 'N1', '原文自称「民家」（白族旧称）'
    if not ignore_other:
        for other in OTHER_ETH:
            if other in text:
                return 'N3', '原文族属字段／原句明写「%s」' % other
    if place_ok:
        return 'P', '无族名；落位落在白族聚居村，按地名推定'
    if bai_county:
        return 'P', '无族名；落位在白族聚居县／片区，按地名推定'
    if obj:
        return 'U2', '族属未注；实物／工艺著录可核'
    return 'U1', '无族名；落位仅到县且县未定为白族聚居，不推定'


# ---------------------------------------------------------------- 九路适配
def a_sp20():
    b = ROOT + '/atlas-r20-film/docs/atlas-collection-r20-village-gazetteer/'
    rows = rd(b + 'sentence-passages.csv')
    out = []
    for x in rows:
        dup = x['dup_of'].strip()
        t = x['quote']
        county, town, vill = x['county'], x['township'], x['village']
        c, tw, v, s, key, lvl, rule, note = place(county, town, vill)
        tier, eb = eth_from(t, True, ignore_other=True)
        gz = x['gz_id']
        out.append(dict(
            src='sp20', rec_id=x['row_id'], lane='r21-sp20-zhoucheng-gazetteer',
            kind='gazetteer-quote', unit_type='text', unit_level='sentence',
            c=c, t=tw, v=v, s=s, key=key, lvl=lvl, rule=rule, pnote=note,
            occ='未注' if x['category'] == '族属' else occ_from(t),
            age='未标', angle='未注', grade='B', gsource='explicit' if x['book_page'] else 'derived',
            tier=tier, ebasis=eb, quote=t,
            url='（离线扫描件）%s p.%s／PDF p.%s' % (gz, x['book_page'], x['pdf_page']),
            counted=1, counted_reason='村志原句、可回原页复核',
            dup_of=dup, dup_reason=('同一原句的数量子句（父句 %s）' % dup) if dup else '',
            group='SP20-%s' % gz, recall='no' if x['category'] != '数量' else 'no',
            recall_note='村志为编志者采录，非回忆体',
        ))
        if dup:
            out[-1]['counted'] = 0
            out[-1]['counted_reason'] = '判重：与 %s 同句（数量子句），不另计' % dup
    return out


def a_ws20():
    b = ROOT + '/atlas-r20-film/docs/atlas-collection-r20-wenshi-ziliao/'
    rows = rd(b + 'passages.csv')
    out = []
    seen = []  # (norm_quote, row_id)
    for x in rows:
        t = x['quote']
        title = x['volume'] + x['title']
        c, tw, v, s, key, lvl, rule, note = place(x['county'], x['level'], x['village'])
        is_bai_county = x['county'] in ('鹤庆', '剑川', '洱源', '大理市', '大理州', '云龙',
                                        '宾川', '弥渡', '祥云', '漾濞', '巍山', '兰坪', '永平')
        tier, eb = eth_from(title + t, lvl == 'village', is_bai_county)
        occ = occ_from(t, x['level'], x['category'])
        q = norm(t)
        dup = ''
        for kq, rid in seen:
            if len(q) >= 15 and len(kq) >= 15 and (q in kq or kq in q):
                dup = rid
                break
        if dup:
            counted, reason = 0, '判重：与 %s 同句（同段原句二次摘录／子句）' % dup
        else:
            counted, reason = 1, '政协文史原句，可回原页复核'
            seen.append((q, x['row_id']))
        out.append(dict(
            src='ws20', rec_id=x['row_id'], lane='r21-ws20-wenshi',
            kind='wenshi-passage', unit_type='text', unit_level='sentence',
            c=c, t=tw, v=v, s=s, key=key, lvl=lvl, rule=rule, pnote=note,
            occ=occ, age='未标', angle='未注', grade=x['evidence_grade'],
            gsource='explicit', tier=tier, ebasis=eb, quote=t,
            url='%s %s p.%s／PDF p.%s' % (x['volume'], x['title'], x['book_page'], x['pdf_page']),
            counted=counted, counted_reason=reason,
            dup_of=dup, dup_reason=('同句二次摘录' if dup else ''),
            group='WS20-%s' % x['ws_id'], recall='yes',
            recall_note='回忆体：%s；尺寸类只作 recall_value，不入尺寸栏' % x['recall_year'],
        ))
    return out


def a_dnsuit():
    b = ROOT + '/atlas-r20-film/docs/atlas-collection-r20-wenshi-ziliao/'
    rows = rd(b + 'dn-suit.csv')
    out = []
    for x in rows:
        c, tw, v, s, key, lvl, rule, note = place('鹤庆', '甸南', '')
        out.append(dict(
            src='dn', rec_id=x['dn_id'], lane='r21-ws20-wenshi',
            kind='wenshi-suit-part', unit_type='text', unit_level='part',
            c=c, t=tw, v=v, s=s, key=key, lvl=lvl, rule=rule, pnote=note,
            occ='婚礼/回门', age='未标', angle='未注', grade='A', gsource='explicit',
            tier='N1', ebasis='原篇题「鹤庆县甸南白族新娘服饰」，族属明写白族',
            quote='%s：%s' % (x['component'], x['measures'] or x['form_elements']),
            url='政协《鹤庆文史资料》第3辑 谢嘉槐篇（件级拆解，源句 %s）' % x['quote_row'],
            counted=1, counted_reason='部件级拆解，原文可核',
            dup_of='', dup_reason='同源成套：与 %s 同句，按 1 个来源组计，不重复计净新' % x['quote_row'],
            group='DN-1994', recall='yes', recall_note='回忆体（1940 年代中期）：量目一律 recall_value',
            net_override=0,
        ))
    return out


def a_objectsizes():
    b = ROOT + '/jinhua-lane-overseas/docs/atlas-collection-r20-object-sizes/'
    rows = rd(b + 'object-sizes.csv')
    by = collections.OrderedDict()
    for x in rows:
        by.setdefault(x['id'], []).append(x)
    out = []
    for oid, rs in by.items():
        r0 = rs[0]
        loc = r0['locality']
        county = '大理州' if loc.startswith('大理') else ('贵州' if loc.startswith('贵州') else '')
        town, vill = '', ''
        if '周城' in loc:
            county, town, vill = '大理市', '喜洲', '周城村'
        elif '喜洲' in loc:
            county, town = '大理市', '喜洲'
        elif '沙坪' in loc:
            county, town, vill = '大理市', '上关镇', '沙坪村'
        elif '下关' in loc:
            county, town = '大理市', '下关'
        out_hint = 'yes' if county == '贵州' else 'no'
        c, tw, v, s, key, lvl, rule, note = place(county, town, vill, '', out_hint)
        tier, eb = 'N1', '馆方藏品页著录「白族」'
        if all(x['net_new'] == 'no' for x in rs):
            counted, reason, dup = 0, '判重：与库内 %s 同件同数' % r0['dedup_of'], r0['dedup_of']
        else:
            counted, reason, dup = 1, '藏品页尺寸字段，可点开复核', ''
        dims = '；'.join('%s=%s' % (x['part_cn'], x['dims_raw'] or x['label_raw']) for x in rs)
        out.append(dict(
            src='os', rec_id=oid, lane='r21-object-sizes',
            kind='object-size', unit_type='object', unit_level='object',
            c=c, t=tw, v=v, s=s, key=key, lvl=lvl, rule=rule, pnote=note,
            occ='展览/陈列', age='未标', angle='未注',
            grade=max(x['evidence_grade'] for x in rs), gsource='explicit',
            tier=tier, ebasis=eb, quote=dims[:400],
            url=r0['source_url'], counted=counted, counted_reason=reason,
            dup_of=dup, dup_reason=('同件重复' if dup else ''),
            group='OS-%s' % r0['holder'], recall='no', recall_note='实物页尺寸，非回忆值',
            n_parts=len(rs),
        ))
    return out


def a_silver():
    b = ROOT + '/atlas-r20-nianhua/docs/atlas-collection-r20-silver-weight/'
    out = []
    for x in rd(b + 'weights.csv'):
        tier, eb = eth_from(x['ethnic_scope'], False)
        pl = x['place']
        cty = '大理' if '大理' in pl else ('洱源' if '洱源' in pl else
              ('鹤庆' if '鹤庆' in pl else ''))
        c, tw, v, s, key, lvl, rule, note = place(cty, '', '')
        if tier == 'N3':
            rule = 'R7'
            note = (note + '；' if note else '') + '对照民族原句（%s），族属明写他族，不进白族矩阵' % x['ethnic_scope']
        out.append(dict(src='sv', rec_id=x['weight_id'], lane='r21-silver-weight',
                        kind='silver-weight', unit_type='text', unit_level='value',
                        c=c, t='', v='', s='', key=key, lvl=lvl, rule=rule, pnote=note or '原句只到县／片区',
                        occ='未注', age='未标', angle='未注', grade=x['evidence_grade'],
                        gsource='explicit', tier=tier, ebasis=eb, quote=x['quote_original'][:400],
                        url='%s %s' % (x['source_id'], x['locator']),
                        counted=1, counted_reason='银饰克重原文', dup_of='', dup_reason='',
                        group='SV-%s' % x['source_id'], recall='no', recall_note='原句直录',
                        net_override=None if tier in ('N1', 'P') else 1))
    for x in rd(b + 'units-silver.csv'):
        out.append(dict(src='sv', rec_id=x['unit_id'], lane='r21-silver-weight',
                        kind='silver-unit', unit_type='text', unit_level='rule',
                        c='大理州（县级未落）', t='', v='', s='',
                        key='大理州（县级未落）|||', lvl='county', rule='R6',
                        pnote='换算制度，不落具体村', occ='未注', age='未标', angle='未注',
                        grade=x['evidence_grade'], gsource='explicit',
                        tier='U2', ebasis='族属未注；旧制换算规则可核（%s）' % x['system_scope'],
                        quote=x['quote_original'][:400], url='%s %s' % (x['source_id'], x['locator']),
                        counted=1, counted_reason='旧制换算原文（工艺参照）', dup_of='', dup_reason='',
                        group='SV-%s' % x['source_id'], recall='no', recall_note='换算规则',
                        net_override=1))
    for x in rd(b + 'objects.csv'):
        tier, eb = eth_from(x['ethnicity'], False)
        place_raw = x['place']
        cty = '鹤庆' if '鹤庆' in place_raw else ('大理' if '大理' in place_raw else ('洱源' if '洱源' in place_raw else ''))
        c, tw, v, s, key, lvl, rule, note = place(cty, '', '', '', 'yes' if tier == 'N3' and not cty else None)
        out.append(dict(src='sv', rec_id=x['object_id'], lane='r21-silver-weight',
                        kind='silver-object', unit_type='object', unit_level='object',
                        c=c, t='', v='', s='', key=key, lvl=lvl, rule=rule, pnote=note,
                        occ='展览/陈列', age='未标', angle='未注', grade=x['evidence_grade'],
                        gsource='explicit', tier=tier, ebasis=eb,
                        quote='%s｜%s｜%s' % (x['name_cn'], x['dimensions'], x['weight_g']),
                        url=x['page_url'], counted=1, counted_reason='实物著录（重量／尺寸）',
                        dup_of='', dup_reason='', group='SV-%s' % x['source_id'],
                        recall='no', recall_note='馆藏实物', net_override=None))
    for x in rd(b + 'craft-yield.csv'):
        out.append(dict(src='sv', rec_id=x['yield_id'] if 'yield_id' in x else x[list(x)[0]],
                        lane='r21-silver-weight', kind='silver-craft', unit_type='text', unit_level='value',
                        c='大理州（县级未落）', t='', v='', s='', key='大理州（县级未落）|||',
                        lvl='county', rule='R6', pnote='工艺耗银，不落村',
                        occ='劳作/工艺', age='未标', angle='未注',
                        grade=x.get('evidence_grade', 'B'), gsource='explicit',
                        tier='U2', ebasis='族属未注；工艺耗银／工时著录可核',
                        quote='｜'.join(v for k, v in x.items() if k in ('piece', 'quote', 'note'))[:400],
                        url=x.get('source_id', ''), counted=1,
                        counted_reason='工艺耗银著录（工艺参照）', dup_of='', dup_reason='',
                        group='SV-craft', recall='no', recall_note='工艺著录', net_override=1))
    return out


def a_mourning():
    b = ROOT + '/jinhua-lane-gov/docs/atlas-collection-r20-mourning-roles/'
    roles = {x['role_id']: x for x in rd(b + 'roles.csv')}
    out = []
    for x in rd(b + 'role-dress.csv'):
        r = roles.get(x['role_id'], {})
        loc = r.get('locality', '')
        cty = '剑川' if '剑川' in loc else ('鹤庆' if '鹤庆' in loc else ('大理' if '大理' in loc else ''))
        c, tw, v, s, key, lvl, rule, note = place(cty, '', '')
        tier, eb = eth_from(x['role_name'] + r.get('role_name', ''), False)
        if '白依' in r.get('role_name', ''):
            tier, eb = 'N3', '原文明写「白依人」（彝族支系），跨族对照，不入白族'
        elif tier == 'N1':
            eb = '原文明写白族角色（%s）' % r.get('role_name', '')
        out.append(dict(src='mr', rec_id=x['rd_id'], lane='r21-mourning-roles',
                        kind='mourning-role-item', unit_type='text', unit_level='item',
                        c=c, t=tw, v=v, s=s, key=key, lvl=lvl, rule=rule, pnote=note,
                        occ='丧葬/孝服', age='未标', angle='未注', grade=x['evidence_grade'],
                        gsource='explicit', tier=tier, ebasis=eb,
                        quote='%s／%s：%s' % (x['role_name'], x['item'], x['form_detail']),
                        url='role %s（%s）' % (x['role_id'], r.get('role_class', '')),
                        counted=1 if r.get('admit') != '否' else 0,
                        counted_reason='角色装束件级原句' if r.get('admit') != '否' else '该角色原文无穿戴件（admit=否）',
                        dup_of='', dup_reason='', group='MR-%s' % x['role_id'],
                        recall='no', recall_note='方志／调查原句',
                        net_override=None))
    for x in rd(b + 'text-passages.csv'):
        tier, eb = eth_from(x['quote'], False)
        out.append(dict(src='mr', rec_id=x['tp_id'], lane='r21-mourning-roles',
                        kind='mourning-passage', unit_type='text', unit_level='sentence',
                        c='大理州（县级未落）', t='', v='', s='',
                        key='大理州（县级未落）|||', lvl='county', rule='R7',
                        pnote='原句无村名／无县名者按未注，记到州级待核',
                        occ='丧葬/孝服', age='未标', angle='未注',
                        grade='B' if x['publish'] else 'C', gsource='explicit',
                        tier='U1' if tier in ('N1', 'P') else tier,
                        ebasis=('族属未注；丧服制度原句可核' if tier in ('N1', 'P') else eb),
                        quote=x['quote'][:400], url=x.get('url', ''),
                        counted=1, counted_reason='丧服制度原句', dup_of='', dup_reason='',
                        group='MR-%s' % x['sid'], recall='no', recall_note='方志原句',
                        net_override=None))
    return out


def a_accessories():
    b = ROOT + '/atlas-archive-r8/docs/atlas-collection-r20-accessories/'
    out = []
    for x in rd(b + 'artifacts.csv'):
        pl = x['places']
        cty = dty = vill = ''
        if '周城' in pl:
            cty, dty, vill = '大理市', '喜洲', '周城村'
        elif '沙溪' in pl:
            cty, dty = '剑川', '沙溪镇'
        elif '鹤庆' in pl:
            cty = '鹤庆'
        elif '剑川' in pl:
            cty = '剑川'
        elif '大理' in pl:
            cty = '大理州'
        c, tw, v, s, key, lvl, rule, note = place(cty, dty, vill)
        if lvl == 'village':
            tier, eb = 'P', '无族名；落位在白族村（%s），按地名推定' % v
        else:
            tier, eb = 'U2', '族属未注；器物形制／工艺著录可核'
        out.append(dict(src='ac', rec_id=x['aid'], lane='r21-accessories',
                        kind='accessory', unit_type='object', unit_level='object',
                        c=c, t=tw, v=v, s=s, key=key, lvl=lvl, rule=rule, pnote=note,
                        occ='劳作/工艺', age='未标', angle='未注', grade=x['evidence_grade'],
                        gsource='explicit', tier=tier, ebasis=eb,
                        quote='%s（%s）：%s' % (x['name'], x['category'], x['form'])[:400],
                        url=x['sources'], counted=1, counted_reason='器物形制与用法原句',
                        dup_of='', dup_reason='', group='AC-%s' % x['aid'],
                        recall='no', recall_note='文本／影像著录', net_override=None))
    return out


def a_benzhu(v6_sha, v6_by_sha):
    b = ROOT + '/atlas-r20-heqing-benzhu/docs/atlas-collection-r20-heqing-jianchuan-benzhu/'
    out = []
    for x in rd(b + 'evidence.csv'):
        c, tw, v, s, key, lvl, rule, note = place(x['county'], x['township'], x['village'], '', 'no')
        tier, eb = eth_from(x['subject'] + x['original_caption'], lvl == 'village')
        if tier == 'U1':
            tier, eb = 'P', '无族名；落位在白族村（%s），按地名推定' % v
        dup = x['sha256'] in v6_sha
        out.append(dict(src='bz', rec_id=x['code'], lane='r21-benzhu-frames',
                        kind='benzhu-frame', unit_type='image', unit_level='frame',
                        c=c, t=tw, v=v, s=s, key=key, lvl=lvl, rule=rule, pnote=note,
                        occ='本主节/接本主', age='未标', angle='未注',
                        grade=x['evidence_grade'], gsource='explicit',
                        tier=tier, ebasis=eb, quote=x['original_caption'][:400],
                        url=x['page_url'], sha256=x['sha256'],
                        counted=1 if not dup else 0,
                        counted_reason='本主／太子会帧' if not dup else '判重：与 v6 库内同 sha256（%s）' % v6_by_sha.get(x['sha256'], ''),
                        dup_of=v6_by_sha.get(x['sha256'], '') if dup else '', dup_reason='sha_equal' if dup else '',
                        group='BZ-%s' % x['source_family'], recall='no', recall_note='公开网页原图',
                        net_override=0 if dup else 1))
    for x in rd(b + 'unknown-location.csv'):
        out.append(dict(src='bz', rec_id=x['code'], lane='r21-benzhu-frames',
                        kind='benzhu-frame-unknown', unit_type='image', unit_level='frame',
                        c='大理州（县级未落）', t='', v='', s='',
                        key='大理州（县级未落）|||', lvl='county', rule='R7',
                        pnote='逐图无村名，村籍无原文依据，单列不进主账',
                        occ='本主节/接本主', age='未标', angle='未注', grade='C',
                        gsource='derived', tier='U0', ebasis='族属与落位均未注',
                        quote=x['visible_subject'][:200], url=x['page_url'], sha256=x['sha256'],
                        counted=0, counted_reason='无村名／无族属原文依据，按口径单列不计',
                        dup_of='', dup_reason='', group='BZ-unknown', recall='no',
                        recall_note='公开网页原图', net_override=0))
    return out


def a_contemporary():
    b = ROOT + '/atlas-form-pilot/docs/atlas-texts-r20-contemporary-parts/'
    out = []
    for x in rd(b + 'contemporary-parts.csv'):
        pr = x['place_raw']
        cty = '大理市' if ('周城' in pr or '大理' in pr) else ('洱源' if '洱源' in pr else '')
        dty = '喜洲' if '周城' in pr else ''
        vill = '周城村' if '周城' in pr else ''
        c, tw, v, s, key, lvl, rule, note = place(cty, dty, vill)
        tier, eb = eth_from(x['branch_cn'] + x['quote'], lvl == 'village')
        if tier == 'U1':
            tier, eb = 'P', '无族名；分支／落位到白族村（%s）' % v
        occ = '婚礼/回门' if any(k in x['part_name'] + x['item_sub'] for k in ['新娘', '嫁', '婚']) else '日常'
        out.append(dict(src='cp', rec_id=x['rid'], lane='r21-contemporary-parts',
                        kind='contemporary-part', unit_type='text', unit_level='part',
                        c=c, t=tw, v=v, s=s, key=key, lvl=lvl, rule=rule, pnote=note,
                        occ=occ, age='未标', angle='未注', grade=x['evidence_grade'],
                        gsource='explicit', tier=tier, ebasis=eb,
                        quote='%s／%s：%s' % (x['part_name'], x['item_sub'], x['quote'])[:400],
                        url=x['src_url'] or x['src_title'], counted=1,
                        counted_reason='当代逐部件原句', dup_of='', dup_reason='',
                        group='CP-%s' % x['src_id'], recall='no', recall_note='当代公开稿',
                        net_override=None))
    return out


def a_baishuyi():
    b = ROOT + '/atlas-overseas-r8/docs/atlas-collection-r20-baishuyi/'
    out = []
    for x in rd(b + 'rites.csv'):
        tier, eb = eth_from(x['scene'] + x['quote'], False)
        if tier in ('U1', 'P'):
            tier, eb = 'N1', '专项主题为白族「白素衣」（源目录题名与本文目标均为白族）'
        c, tw, v, ss, key, lvl, rule, note = place('贵州', '', '', '', 'yes')
        out.append(dict(src='bs', rec_id=x['rid'], lane='r21-baishuyi',
                        kind='baishuyi-rite', unit_type='text', unit_level='sentence',
                        c=c, t='', v='', s=ss, key=key, lvl=lvl, rule=rule, pnote='州外白素衣制度原句',
                        occ='祭仪/供物', age='未标', angle='未注', grade=x['grade'],
                        gsource='explicit', tier=tier, ebasis=eb,
                        quote=('%s：%s' % (x['scene'], x['quote']))[:400],
                        url='%s %s' % (x['src'], x['locator']), counted=1,
                        counted_reason='白素衣制度原句', dup_of='', dup_reason='',
                        group='BSY-%s' % x['src'], recall='no', recall_note='文献原句',
                        net_override=None))
    for x in rd(b + 'catalog-entries.csv'):
        tier, eb = eth_from(x['name'] + x['prov'], False)
        out.append(dict(src='bs', rec_id=x['cid'], lane='r21-baishuyi',
                        kind='baishuyi-catalog', unit_type='object', unit_level='object',
                        c='贵州白族（州外）', t='', v='', s='',
                        key='贵州白族（州外）|||', lvl='county', rule='R8',
                        pnote='州外馆藏著录，只落片区级',
                        occ='展览/陈列', age='未标', angle='未注', grade=x['grade'],
                        gsource='explicit', tier=tier, ebasis=eb,
                        quote=('%s｜%s｜%s｜%s' % (x['institution'], x['name'], x['acc_no'], x['dims']))[:400],
                        url='%s acc %s' % (x['institution'], x['acc_no']),
                        counted=1, counted_reason='馆藏著录（件级）', dup_of='', dup_reason='',
                        group='BSY-%s' % x['institution'], recall='no', recall_note='馆藏著录',
                        net_override=None))
    return out
