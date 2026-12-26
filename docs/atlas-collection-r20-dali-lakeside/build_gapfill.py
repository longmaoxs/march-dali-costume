#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Write gap-fill-report.csv and harden dedup.csv with admit/reject reasons."""
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__))

GAPS = [
    ('G20L-01', 'C-LS-01', '挖色镇康廊村 · 日常（村内铺子）', 'daily', 0, 2, 'yes', 'filled', ''),
    ('G20L-02', 'C-LS-02', '挖色镇康廊村 · 赶街（村内集市／街子）', 'daily', 0, 0, 'no', 'no_source',
     '康廊的集市图只有《挖色糕点》里那张自设摊位的远景（红棚、无白族装可读），且原文只写“摆到附近的集市上去售卖”，未点集市所在；挖色镇级街子的图不能充村格，故留空'),
    ('G20L-03', 'C-LS-03', '大理镇才村 · 日常（村口／铺子／公交）', 'daily', 0, 0, 'no', 'no_source',
     '才村完小门口的接送画面人物全为便装、且属未成年人场景，不入册；菜市场那张已计入赶街格，不重复计日常'),
    ('G20L-04', 'C-LS-04', '大理镇才村 · 赶街（小邑庄菜市场）', 'daily', 0, 1, 'yes', 'filled', ''),
    ('G20L-05', 'C-LS-05', '喜洲镇桃源村 · 日常（村内劳作／村口）', 'daily', 0, 1, 'yes', 'filled', ''),
    ('G20L-06', 'C-LS-06', '喜洲镇桃源村 · 赶街（村内集市）', 'daily', 0, 0, 'no', 'no_source',
     '桃源村公开图文以码头、客栈、洱海景为主；喜洲早市与周城街子的图属镇级／邻村，按纪律不充村格'),
    ('G20L-07', 'C-LS-07', '大理镇龙龛村 · 日常（客事／田间）', 'daily', 0, 2, 'yes', 'filled', ''),
    ('G20L-08', 'C-LS-08', '大理镇龙龛村 · 赶街（村内集市）', 'daily', 0, 0, 'no', 'no_source',
     '龙龛是旅游码头＋日出打卡点，公开图文几乎全是日出、海鸥、S 弯；村内无成规模街子，公开页亦无集市画面'),
    ('G20L-09', 'C-LS-09', '银桥镇西城尾村 · 其他节庆（春节盛装年照）', 'festival', 11, 0, 'no', 'no_source',
     '本轮从腾讯抓到 11 幅西城尾春节年照项目图，SHA/dHash 全部命中基线（r13 已收，如 D13-034 同图 1080x1441 版），净新 0；同时说明西城尾 prior 远不止 1 幅'),
    ('G20L-10', 'C-LS-10', '银桥镇西城尾村 · 表演／舞台', 'performance', 0, 0, 'no', 'no_source',
     '银桥镇“喽秋香”绕三灵文艺队的报道未点名到村；把镇级演出记成西城尾属推断，不做'),
    ('G20L-11', 'C-LS-11', '湾桥镇古生村 · 其他节庆（戏台前舞狮）', 'festival', 0, 1, 'yes', 'filled', ''),
    ('G20L-12', 'C-LS-12', '湾桥镇古生村 · 表演／舞台（文艺队扇舞）', 'performance', 0, 1, 'yes', 'filled', ''),
    ('G20L-13', 'C-LS-13', '挖色镇康廊村 · 盛装出镜（单列）', 'staged_portrait', 0, 1, 'yes', 'filled', ''),
    ('G20L-14', 'C-LS-14', '湾桥镇古生村 · 日常（客事吃席）', 'daily', 0, 1, 'yes', 'filled', ''),
    ('G20L-15', 'C-LS-15', '喜洲镇城北村 · 祭仪／供物（供桌、供品、执事）', 'ritual', 0, 0, 'no', 'no_source',
     '城北村的公开图文只有栽秧会田间插秧、重阳敬老两类；供桌／供品／执事着装的近景图在人民网、云南网、州政府、搜狐四条线上均未取到（州政府《白族建房习俗》只有器物清单文字）'),
    ('G20L-16', 'C-LS-16', '喜洲镇城北村 · 表演／舞台（重阳文艺队）', 'performance', 0, 1, 'yes', 'filled', ''),
]

BUCKET = {
    'toutiao-kanglang-sanJinhua': '同页洱海风景／海鸥／室内客房，无人物着装',
    'qq-xichengwei-elders': '同页年照项目组图，已并入基线判重',
    'toutiao-caicun': '同页建筑与风物，人物便装或无着装可读',
    'toutiao-longkan': '同页街景与菜色，人物便装或无着装可读',
    'toutiao-gusheng-cun': '同页建筑与食物，人物便装或无着装可读',
    'thepaper-gusheng': '同页建筑与风物，人物便装或无着装可读',
    'qq-taoyuan-cunzhishu': '同页会场与劳作远景，无着装可读',
    'toutiao-chengbei-chongyang': '同页会议、体检、蛋糕、合影，无白族装可读',
    'qq-kanglang-tiejiang': '同页人物为围裙工装，无白族装可读',
    'qq-kanglang-gaodian': '同页为揉面、陈列、街边摊位，无白族装可读',
    'dailydaily-longkan-harvest': '同页仅 1 幅',
}


def main():
    with open(os.path.join(HERE, 'gap-fill-report.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(['gap_id', 'cell_id', 'place', 'category', 'prior_count',
                    'images_added', 'filled', 'status', 'reason_if_zero'])
        for r in GAPS:
            w.writerow(r)
    print('gap-fill-report.csv', len(GAPS))

    adm = {}
    for r in csv.DictReader(open(os.path.join(HERE, 'image-delta.csv'), encoding='utf-8')):
        adm[r['sha256']] = r['record_id']
    rows = list(csv.DictReader(open(os.path.join(HERE, 'dedup.csv'), encoding='utf-8')))
    out = []
    for r in rows:
        rid = adm.get(r['sha256'], '')
        if rid:
            use, why = 'admitted', rid
        elif r['verdict'].startswith('dup'):
            use, why = 'excluded', r['note']
        else:
            use, why = 'excluded', BUCKET.get(r['slug'], '无着装可读或与本格无关')
        r['use'] = use
        r['record_id'] = rid
        r['reason'] = why
        out.append(r)
    with open(os.path.join(HERE, 'dedup.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    n = sum(1 for r in out if r['use'] == 'admitted')
    print('dedup.csv', len(out), 'admitted', n)


if __name__ == '__main__':
    main()
