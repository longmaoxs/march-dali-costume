# -*- coding: utf-8 -*-
"""第七批：matrix.csv 增列并升级 M11/M13，补 M04/M10/M15 图组。"""
import csv
from pathlib import Path

P = Path('/Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot/01-evidence/jianchuan-jinhua-branch/matrix.csv')
rows = list(csv.reader(P.open(encoding='utf-8')))
header, data = rows[0], rows[1:]
# 列：格,人群,场合,部件或视角,基线,首轮,定向轮,档案再查,第五批收尾,图组或文献,判读边界
ins = header.index('图组或文献')
header.insert(ins, '第七批五路合并')

upgrades = {
    'M11': ('实见', 'E-PJ035、E12、E18',
            '规则79事件锚定代表帧 E-PJ035（发布者文字「孩童执灯」定儿童档、严格侧面）首次实见儿童节庆传统装；2016刊图仍作背景'),
    'M13': ('实见', 'E-PJ037、E17、E18',
            'E-PJ037 男青年八抬大轿帧实见；青年档依据2021政务稿「刚结过婚的小伙子们」发布者文字，非外观推测；个体无具名'),
}
appends = {
    'M04': ('E-PJ039', '政府记者走基层稿正面近景为同人物独立机位，与 E-PJ033 斜侧做活场景区分'),
    'M10': ('E-PJ040', '赵怀珠家绿缎童鞋一排为新制作者新来源，与 E-PJ034 杨银梅托盘件区分'),
    'M15': ('E-PJ035、E-PJ036、E-PJ037、E-PJ038',
            '规则79首批事件帧：2026社媒/微博与2023政务两事件四帧；每事件每视角1张，不逐人赋村籍，无具名者年龄留空'),
}
for r in data:
    gid = r[0]
    prev = r[ins - 1]  # 第五批收尾列值
    if gid in upgrades:
        val, refs, note = upgrades[gid]
        r.insert(ins, val)
        r[ins + 1] = (r[ins + 1] + '与' + refs) if r[ins + 1] else refs
        r[ins + 2] = note
    elif gid in appends:
        r.insert(ins, prev)  # 维持实见/线索
        refs, note = appends[gid]
        r[ins + 1] = (r[ins + 1] + '与' + refs) if r[ins + 1] else refs
        r[ins + 2] = r[ins + 2] + '；' + note
    else:
        r.insert(ins, prev)

with P.open('w', encoding='utf-8', newline='') as fh:
    csv.writer(fh, lineterminator='\n').writerows([header] + data)
print('matrix updated, rows:', len(data))
