# -*- coding: utf-8 -*-
"""生成第七批 search-log（列结构与正式 search-log.csv 一致）。"""
import csv
import glob
import hashlib
import json
from pathlib import Path

BASE = Path('/Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot/build/jinhua-branch/batch-07-social')
DATE = '2026-12-12'
rows = []

def add(route, query, hits, usable, note, new_sha=0):
    rows.append([DATE, 'jianchuan-jinhua', route, query, hits, usable, note, '7', new_sha])

# 登录态核实
add('ego-browser 登录态核实（抖音）', 'douyin.com 首页 + note/7368421681313942825', 0, 0,
    '用户 profile 下 cookie 无 sessionid/sessionid_ss，顶部登录按钮+扫码弹窗，兔耳帽 note 仍被登录墙拦截；按授权不自行登录，全平台跳过并记录')
add('ego-browser 登录态核实（小红书）', 'xiaohongshu.com/explore', 1, 0,
    '用户 profile 已登录（用户头像、通知角标82、无扫码墙；web_session 为 httpOnly 不可见属正常）；15 词浏览全程无墙无 429')

# 15 个搜索词
all_ids = set()
for fp in sorted(glob.glob(str(BASE / 'search-*.json'))):
    d = json.load(open(fp, encoding='utf-8'))
    n = len(d['cards'])
    all_ids.update(c['id'] for c in d['cards'])
    add('小红书登录态图文搜索', d['keyword'], n, 0,
        f"滚动5轮加载；wall={d['wall']}；卡片按标题锚点分级，精读另计")
add('小红书搜索聚合去重', '15 词全部结果', len(all_ids), 0,
    '386 篇唯一笔记；A 级2、B 级42、C 级90、X 级24、D 级228；村社名标题帖全为花木/风景/游记，无服饰')

# 精读四批
add('小红书笔记精读（队列1）', '18 篇 A/C 级高相关帖', 18, 0,
    '全文/标签/定位/公开评论/图注全读；1 篇产出建议合格帧（太子会），余为旅拍/县级/视频/无关')
add('小红书笔记精读（队列2）', '6 篇火把节/州庆/竖房/婚礼', 6, 0,
    '州庆代表队县级舞台排除、火把节沙溪标签排除、竖房建筑无关、两篇婚礼仅县级')
add('小红书笔记精读（队列3）', '9 篇男装/老人/博物馆/婚礼补查', 9, 0,
    '阿吒力男装为县级候选（评论人名张荣谦待核）；鹤庆/凤羽邻县排除；博物馆馆址在镇但馆藏县级')
add('小红书笔记精读（队列4）', '4 篇街头/年味/赶街/旅拍抽验', 4, 0,
    '腊坪=洱源右所排除；拾月旅拍排除；年味景风阁无服饰；景风阁帖给出金华镇西门外文字佐证')

# 图片下载与视觉审计
img_files = [p for p in (BASE / 'imgs').rglob('*') if p.suffix in ('.webp', '.jpg', '.png') and 'label-' not in p.name]
shas = {hashlib.sha256(p.read_bytes()).hexdigest() for p in img_files}
add('小红书公开图浏览器上下文落地', '12 个笔记图集', len(img_files), 0,
    'page.fetch 仅 GET 页面已公开显示图；全部落 build 本地不 push；含视频帖 0 图', new_sha=len(shas))
add('视觉审计（缩略图墙+逐帧放大）', '12 图集 + 标签放大', len(img_files), 0,
    '仅太子会 01.webp 达建议合格（E-PJ035 待复审，本批 usable 计0不入计数，见 manifest-proposed.csv）；群像/混穿/旅拍/展柜县级/邻县全部定性登记；无 SHA 与正式台账重复')

with (BASE / 'search-log-batch7.csv').open('w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['date', 'branch', 'route', 'query', 'hits', 'usable', 'note', 'round', 'new_sha'])
    w.writerows(rows)
print('search log rows:', len(rows), '| unique images:', len(shas), '| unique notes:', len(all_ids))
