# -*- coding: utf-8 -*-
"""r20-mourning 台账生成器。

读 evidence/cache 里的候选图，复制入册、计 sha256/dHash、出五表。
所有字段均为逐图人工记档；不推断年龄、族属、村籍，缺原文依据一律记「未注」。
"""
import csv, hashlib, os, shutil, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = '/tmp/mourn'
EV = os.path.join(HERE, 'evidence')
THUMB = os.path.join(HERE, 'report', 'thumbs')
os.makedirs(EV, exist_ok=True)
os.makedirs(THUMB, exist_ok=True)

sys.path.insert(0, CACHE)
from dedup import sha256_of, dhash64, load_base, ham  # noqa


def thumb(src, dst, box=520):
    im = Image.open(src).convert('RGB')
    im.thumbnail((box, box), Image.LANCZOS)
    im.save(dst, 'JPEG', quality=82, optimize=True)


# ---------------------------------------------------------------- 帧记录
# name, 源文件, 目标文件名, 记录字段
FRAMES = [
    dict(
        rid='R20M-01', src='xc_22.jpg', fn='ev-mourn-dali-xizhou-chengbei-2001-01.jpg',
        sid='S07', family='新浪博客·亦诺野生视界',
        url='http://blog.sina.com.cn/s/blog_5937924b0100fz28.html',
        media='http://s9.sinaimg.cn/orignal/5937924bh7a8ffd9c7b98',
        locator='第 22 幅（共 23 幅）',
        quote='',
        branch='大理', locality='大理市', town='喜洲镇', village='城北村',
        era='2001', kind='照片', person='灵前男子（白布包头）',
        gender='男', age='未注', marital='未注', role='孝子（未注具体服制）',
        occasion='丧礼·灵前', parts='孝布包头', view='正面·半身',
        wear='头白布缠绕，结于侧后；浅色外衣', rights='博客公开图，个人摄影，未标授权',
        status='已记档', limits='单人半身，未见孝衣与腰绳；作者未注服制细节',
        pub='未注', pixels='550x404',
        prior_url='—', prior_hash='—', prior_visual='—',
        detail='布条自额前绕至脑后，右侧收结，末端垂于耳后；缠法与「包头」式一致',
        item='孝布·包头', item_no='1', title='白布包头（灵前）',
        caption='大理市喜洲镇城北村，灵前男子以白布包头。',
        credit='亦诺野生视界', basis='图注写明「白族出殡」，正文记 2001 年喜洲城北村丧事',
        grade='B', grade_basis='孝布包头形制可见（缠绕方向、收结位置），村籍有原文；无尺寸',
        route='博客图集', tpref='T04'),

    dict(
        rid='R20M-02', src='mp1/xg_05.jpg', fn='ev-mourn-dali-xiaguan-cemetery-01.jpg',
        sid='S06', family='美篇·观远《下关人的葬礼》',
        url='https://www.meipian.cn/55qtuns8',
        media='https://ss2.meipian.me/users/109177136/ec0b9cc0-50c8-11ef-b58e-69c101a6d20e.jpg',
        locator='正文第 41 幅',
        quote='',
        branch='大理', locality='大理市', town='下关（原文「下关人」）', village='未注',
        era='2024', kind='照片（黑白）', person='墓地人群（多人白色头布）',
        gender='男（多数）', age='未注', marital='未注', role='孝子孝孙及送葬亲族',
        occasion='丧礼·下葬', parts='孝布包头', view='全身·群像',
        wear='多人头顶缠白布，白衣或深衣混穿', rights='美篇公开图文，作者「观远」，未标授权',
        status='已记档', limits='黑白群像，个体服制细节被遮挡；无尺寸',
        pub='2024-08-05', pixels='2000x1409',
        prior_url='—', prior_hash='—', prior_visual='—',
        detail='至少七人头顶白布，缠法为绕头一圈后压住额前；未见长孝布披背',
        item='孝布·包头', item_no='2', title='墓地送葬白布包头群像',
        caption='大理市下关，墓地送葬人群多头缠白布。',
        credit='观远（美篇）', basis='原文标题「下关人的葬礼」，作者自述下关人、当过总管',
        grade='C', grade_basis='白布包头可辨，但黑白群像、无尺寸、无角色对应',
        route='美篇图集', tpref='T08'),

    dict(
        rid='R20M-03', src='mp1/xg_04.jpg', fn='ev-mourn-dali-xiaguan-burn-01.jpg',
        sid='S06', family='美篇·观远《下关人的葬礼》',
        url='https://www.meipian.cn/55qtuns8',
        media='https://ss2.meipian.me/users/109177136/31eb4940-52bb-11ef-ad3f-3f113ff5babf.jpg',
        locator='正文第 40 幅',
        quote='',
        branch='大理', locality='大理市', town='下关', village='未注',
        era='2024', kind='照片（黑白）', person='焚化纸扎现场人群',
        gender='混合', age='未注', marital='未注', role='孝属与帮忙乡邻',
        occasion='丧礼·焚化送丧物', parts='孝布包头·白衣', view='全身·群像',
        wear='白衣者与头缠白布者混杂于人群', rights='美篇公开图文，作者「观远」，未标授权',
        status='已记档', limits='水印「GUAN YUAN SHE YING」压于画面下方；人物多为侧背',
        pub='2024-08-05', pixels='1100x733',
        prior_url='—', prior_hash='—', prior_visual='—',
        detail='前景两人头缠白布、身着浅色衣；中景多人为常服，可见戴孝范围并不覆盖全体',
        item='孝布·包头', item_no='3', title='焚化现场的白布包头',
        caption='大理市下关，焚化送丧物时头缠白布的孝属。',
        credit='观远（美篇）', basis='同 S06 正文语境（下关丧礼流程：焚化、辞客）',
        grade='C', grade_basis='白布包头可见、可辨「谁戴谁不戴」，但无尺寸与角色标注',
        route='美篇图集', tpref='T08'),

    dict(
        rid='R20M-04', src='ABUIABACGAAglovI5gUo96TrmwQw2AQ4pAM.jpg',
        fn='ev-mourn-yunnanlib-xiaomao-01.jpg',
        sid='S04', family='云南省图书馆·农文网校《丧葬习俗》',
        url='http://ynscsp.cn/nd.jsp?fromColId=160&id=3479',
        media='https://17355238.s21i.faiusr.com/2/ABUIABACGAAglovI5gUo96TrmwQw2AQ4pAM.jpg',
        locator='文末配图 3（图注「身着丧服出殡」）',
        quote='',
        branch='未注', locality='未注', town='未注', village='未注',
        era='未注', kind='照片', person='两名孝帽儿童（另一成人右臂白布）',
        gender='男（两童）', age='未注', marital='未注', role='孙辈／子侄辈（未注）',
        occasion='丧礼·出殡', parts='孝帽·腰带·白布带', view='正面·半身',
        wear='白布筒状孝帽、白衣、蓝布腰带并系红布条、胸前白布带交叉', rights='站方标注「图片均来源于网络」，未标授权',
        status='已记档', limits='无县籍、无作者、无日期；童装外罩常服，孝衣本体被遮',
        pub='2019-06-17', pixels='600x420',
        prior_url='—', prior_hash='—', prior_visual='—',
        detail='孝帽为白布筒形，顶端收口、接缝缝线外露；帽下露出黑发；两童手持细竹棒；右侧成人前臂以白布缠裹',
        item='孝帽', item_no='4', title='白布孝帽（两名儿童）',
        caption='白族出殡：两名儿童戴白布孝帽（县籍未注）。',
        credit='云南省图书馆数字支撑平台', basis='图注「身着丧服出殡」，无村籍原文，故记未注',
        grade='B', grade_basis='孝帽形制可见（筒形、收口、缝线），对位两名儿童；缺尺寸与村籍',
        route='省级公共文化平台', tpref='T06'),

    dict(
        rid='R20M-05', src='ABUIABACGAAglovI5gUon9Ku_wcwgAU44AM.jpg',
        fn='ev-mourn-yunnanlib-lingqian-01.jpg',
        sid='S04', family='云南省图书馆·农文网校《丧葬习俗》',
        url='http://ynscsp.cn/nd.jsp?fromColId=160&id=3479',
        media='https://17355238.s21i.faiusr.com/2/ABUIABACGAAglovI5gUon9Ku_wcwgAU44AM.jpg',
        locator='文末配图 2（图注「白族葬礼」）',
        quote='',
        branch='未注', locality='未注', town='未注', village='未注',
        era='未注', kind='照片', person='灵前男子（白布裹头）与唢呐乐师',
        gender='混合', age='未注', marital='未注', role='孝属（未注）·吹打乐师',
        occasion='丧礼·灵前', parts='孝布裹头·乐师常服', view='全身·中景',
        wear='左立男子白布裹头（近回帽状）；侧坐妇女肩搭白布长巾；右立乐师戴白帽、唢呐挂红绸',
        rights='站方标注「图片均来源于网络」，未标授权',
        status='已记档', limits='白布裹头与「孝帽」两可，未敢定名；无县籍',
        pub='2019-06-17', pixels='640x480',
        prior_url='—', prior_hash='—', prior_visual='—',
        detail='白布自额前压至枕后，顶部平塌无硬胎，更像布条裹缠而非缝制帽；乐师白帽另属吹打班穿戴',
        item='孝布·裹头', item_no='5', title='灵前白布裹头与吹打乐师',
        caption='白族灵前：男子白布裹头，旁为唢呐乐师（县籍未注）。',
        credit='云南省图书馆数字支撑平台', basis='图注「白族葬礼」，无村籍原文',
        grade='B', grade_basis='裹缠方式与乐师对位清楚；但「包头／孝帽」归属存疑，且无尺寸',
        route='省级公共文化平台', tpref='T06'),

    dict(
        rid='R20M-06', src='jc/jc_27.jpg', fn='ev-mourn-jianchuan-door-couplet-01.jpg',
        sid='S08', family='搜狐·剑川集市见闻',
        url='https://www.sohu.com/a/414710360_115118',
        media='http://p0.itc.cn/images01/20200824/ada1c2068ef64f9c9aa0ebabed84f0be.jpeg',
        locator='正文第 27 幅',
        quote='如果有人故去当年贴白对联，次年贴绿对联，第三年贴黄对联，第四年再回复红对联，也是守孝结束。',
        branch='剑川', locality='剑川县', town='金华镇（古城）', village='未注',
        era='2020', kind='照片', person='民宅门（白纸挽联）',
        gender='—', age='—', marital='—', role='—（孝期标识，非服饰）',
        occasion='丧礼·守孝期', parts='门联色', view='正面·建筑局部',
        wear='门框贴白纸黑字挽联，门心贴「大事」「勉当」白纸', rights='搜狐号公开图文，未标授权',
        status='已记档（关联旁证）', limits='非服饰件；只证孝期色序，不证孝服形制',
        pub='2020-08-24', pixels='640x415',
        prior_url='—', prior_hash='—', prior_visual='—',
        detail='白联纸色偏灰白，字为墨书；与「守孝三年白→绿→黄」之说互为印证',
        item='孝期色序（门联）', item_no='6', title='剑川守孝白联',
        caption='剑川古城民宅白纸挽联：守孝第一年用白。',
        credit='搜狐号「剑川集市见闻」', basis='图注与正文同述剑川白/绿/黄三年守孝',
        grade='C', grade_basis='色序有图文互证；但非服饰件，只作形制外围旁证',
        route='搜狐图文', tpref='T14'),
]


def main():
    base_sha, base_dh = load_base()
    rows, ded, rv, thumbs = [], [], [], []
    for f in FRAMES:
        src = os.path.join(CACHE, f['src'])
        dst = os.path.join(EV, f['fn'])
        shutil.copyfile(src, dst)
        s = sha256_of(dst)
        d = dhash64(dst)
        w, h = Image.open(dst).size
        f['sha'] = s
        f['dh'] = d
        f['wh'] = '%dx%d' % (w, h)
        f['bytes'] = os.path.getsize(dst)
        thumb(dst, os.path.join(THUMB, f['rid'] + '.jpg'))
        thumbs.append(f['rid'])

        # 去重比对
        verdict = 'net-new'
        near, nd = '—', 99
        if s in base_sha:
            verdict = 'dup-sha'
        else:
            for k in base_dh:
                dd = ham(d, k)
                if dd < nd:
                    nd, near = dd, k
            if nd <= 4:
                verdict = 'dup-dhash'
        ded.append(dict(candidate=f['rid'], family=f['family'], sha_dhash=d, sha256_16=s[:16],
                        nearest_prior_hash=near, ham_distance=nd if verdict == 'net-new' else nd,
                        verdict=verdict, todo=''))
        rv.append(dict(record_id=f['rid'], grade=f['grade'], grade_basis=f['grade_basis'],
                       checks='sha256/dHash/最小边≥400/授权/村籍原文依据/未推断族属年龄',
                       decision='admit' if min(w, h) >= 400 else 'reject-small',
                       limits=f['limits'], dedup_verdict=verdict))
        rows.append(f)

    EV_COLS = ['record_id', 'source_url', 'source_family', 'locator', 'quote', 'branch',
               'locality', 'town', 'era', 'kind', 'sha256', 'local_path',
               'person_or_object', 'gender', 'age', 'marital_status', 'role', 'occasion',
               'parts', 'view', 'wear_state', 'rights', 'status', 'limits', 'published_at',
               'pixel_size', 'prior_url', 'prior_hash', 'prior_visual', 'detail_review',
               'family_id', 'item_no', 'item_title', 'caption', 'source_media_url',
               'attribution', 'identity_basis', 'sha_dhash', 'bytes', 'source_credit',
               'decision', 'strict_delta', 'publishable_delta', 'evidence_grade',
               'grade_basis', 'route', 'village', 'age_basis', 'age_band', 'heibupa_flag',
               'text_ref']

    with open(os.path.join(HERE, 'evidence.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(EV_COLS)
        for f in rows:
            w.writerow([
                f['rid'], f['url'], f['family'], f['locator'], f['quote'], f['branch'],
                f['locality'], f['town'], f['era'], f['kind'], f['sha'],
                'docs/atlas-collection-r20-mourning/evidence/' + f['fn'],
                f['person'], f['gender'], f['age'], f['marital'], f['role'],
                f['occasion'], f['parts'], f['view'], f['wear'], f['rights'],
                f['status'], f['limits'], f['pub'], f['pixels'], f['prior_url'],
                f['prior_hash'], f['prior_visual'], f['detail'], f['sid'],
                f['item_no'], f['title'], f['caption'], f['media'], f['credit'],
                f['basis'], f['dh'], f['bytes'], f['credit'], 'admit', 0, 0,
                f['grade'], f['grade_basis'], f['route'], f['village'],
                '未注', '未注', 'no', f['tpref']])

    for name, cols, data in [
        ('dedup.csv', ['candidate', 'family', 'sha_dhash', 'sha256_16',
                       'nearest_prior_hash', 'ham_distance', 'verdict', 'todo'], ded),
        ('review.csv', ['record_id', 'grade', 'grade_basis', 'checks', 'decision',
                        'limits', 'dedup_verdict'], rv),
    ]:
        with open(os.path.join(HERE, name), 'w', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(data)

    print('evidence/review/dedup written; frames=%d' % len(rows))
    for f in rows:
        print(' ', f['rid'], f['wh'], f['sha'][:12], f['grade'])

    # 因最小边 <400 剔除的候选，如实记入 review.csv 与 dedup.csv
    rej = [
        dict(record_id='R20M-R1', grade='—',
             grade_basis='最小边 382px < 400，按硬门槛剔除',
             checks='sha256/dHash 均为 net-new；仅尺寸不达',
             decision='reject-small',
             limits='云南省图书馆《丧葬习俗》配图 640x382：孝子覆白布匍匐、棺自身上抬过（背棺）；'
                    '为本次唯一「背棺」实景，因分辨率不入册，仅记档备查',
             dedup_verdict='net-new'),
    ]
    with open(os.path.join(HERE, 'review.csv'), 'a', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['record_id', 'grade', 'grade_basis', 'checks',
                                           'decision', 'limits', 'dedup_verdict'])
        w.writerows(rej)
    print('  + rejected-small: 1 (640x382 背棺实景)')


if __name__ == '__main__':
    main()
