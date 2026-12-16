# -*- coding: utf-8 -*-
"""按 2026-12-16 协调方复核修正同事件同正面与年龄依据；可重复执行。"""
import csv
import json
import shutil
from pathlib import Path

BASE = Path('/Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot')
LEDGER = BASE / '01-evidence/jianchuan-jinhua-branch'
BATCH = BASE / 'build/jinhua-branch/batch-07-merge'


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as fh:
        reader = csv.DictReader(fh)
        return reader.fieldnames, list(reader)


def write_csv(path, fields, rows):
    with path.open('w', encoding='utf-8', newline='') as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def update_row(path, key_field, key, changes):
    fields, rows = read_csv(path)
    matched = 0
    for row in rows:
        if row.get(key_field) == key:
            row.update(changes)
            matched += 1
    assert matched == 1, (path, key, matched)
    write_csv(path, fields, rows)


# 保留原拟 E-PJ038 的完整溯源，但从正式配额和 stage 移除；编号不再复用。
formal038 = LEDGER / 'quota-records/E-PJ038.yaml'
if formal038.exists():
    data = json.loads(formal038.read_text(encoding='utf-8'))
    data['status'] = 'not_admitted_research_candidate'
    data['candidate_only'] = True
    data['not_counted_reason'] = '与 E-PJ037 为同一2023-02-27太子会事件且同为正面；规则79每事件每视角最多1张，保留 E-PJ037，本帧不占配额。'
    out = BATCH / 'research-candidates/G7-10.proposed-E-PJ038.yaml'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    formal038.unlink()
stage038 = BATCH / 'stage/E-PJ038.yaml'
if stage038.exists():
    stage038.unlink()

update_row(LEDGER / 'quota-audit.csv', 'id', 'F72', {
    '身份及年龄依据': '无2023年本帧发布者年龄文字；2021稿「刚结过婚的小伙子们」是另一报道的礼俗角色泛指，不能确证本帧个体年龄，按规则5留空计未标',
    '名称或原图联系': 'E-PJ037；规则79；在册第一张男性传统装；同事件正面视角唯一代表，G7-07/G7-10不另计',
})
update_row(LEDGER / 'quota-audit.csv', 'id', 'F73', {
    'issue': '同事件同正面/每视角1张',
    '身份及年龄依据': '黑包头妇女群像无具名，无发布者年龄文字；不称老年、不占年龄档',
    '判定': '研究候选-不占配额',
    '名称或原图联系': '原拟 E-PJ038；与 F72/E-PJ037 同属2023-02-27太子会且同为正面，撤销入册并保留研究候选；G7-11混现代帽/外套亦不补',
})

update_row(LEDGER / 'quota-figures.csv', '图版', 'F72', {
    '题名': '2023 太子会男性抬八抬大轿',
    '观察和适用范围': '政务2023稿 h015；蓝缎金绣领褂、白头巾、白裤；八抬大轿为金华坝礼俗硬特征（2021稿「古城坐轿/沙溪骑马」判别句）；在册第一张男性传统装；多主体整帧1张；年龄无本帧发布者文字，留空不计青年',
})
update_row(LEDGER / 'quota-figures.csv', '图版', 'F73', {
    '观察和适用范围': '政务2023稿 h017；黑包头蓝领褂白围腰持打击乐器；原图复核与 F72 同事件且同为正面，按规则79每事件每视角1张不另计，原拟 E-PJ038 仅保留研究候选；不使用未经发布者文字证实的老年标题',
})

candidates = LEDGER / 'batch-07-candidates.csv'
update_row(candidates, 'lane_id', 'G7-09', {
    '年龄档': '',
    '定性与理由': '男性白裤蓝缎金绣领褂+白头巾抬太子轿；2023正文逐字锚定剑川古城，2021官方稿「古城太子坐八抬大轿、沙溪太子骑马」作坝属礼俗判别；八抬大轿为金华硬特征；多主体整帧1张。2021「刚结过婚的小伙子们」不能确证2023无名个体年龄，年龄档留空',
})
update_row(candidates, 'lane_id', 'G7-10', {
    '处置': '研究候选-同事件同正面不计数',
    '入册映射': '',
    '年龄档': '',
    '定性与理由': '原拟 E-PJ038，编号撤册后不复用；黑包头蓝领褂白围腰持打击乐器。原图复核与 G7-09/E-PJ037 同属2023-02-27太子会且同为正面，按规则79每事件每视角最多1张，保留更能补男性空缺的 E-PJ037；本帧只作研究候选，标题不称老年',
})

sources = LEDGER / 'sources.csv'
update_row(sources, '图组或来源', 'E17', {
    '归属状态': '金华古城礼仪穿戴（E-PJ037 出处；G7-10 研究候选）',
    '归属依据及用途': '逐字「2月27日农历二月初八，剑川古城举办『太子』游四门节庆活动，来自各地群众欢聚古城」；G7-09 抬轿正面帧入册 E-PJ037；G7-10 经原图复核同事件同正面，留研究候选不另计，余帧候选/排除',
})
update_row(sources, '图组或来源', 'E18', {
    '归属依据及用途': '逐字「剑川古城的『太子』坐八抬大轿，改为沙溪的『太子』骑马」与「刚结过婚的小伙子们，穿上民族盛装……用八抬大轿将太子……扛出来」；前段作 E-PJ037 坝属礼俗判别，后段仅是2021年角色泛指，不能给2023年无名抬轿者定年龄；G7-14 童男帧仅县域锚点留候选',
})

matrix_path = LEDGER / 'matrix.csv'
fields, rows = read_csv(matrix_path)
for row in rows:
    if row['格'] == 'M13':
        row['第七批五路合并'] = '线索'
        row['图组或文献'] = 'L01 L04与B03b与E-LJ016与E-PJ037、E17、E18'
        row['判读边界'] = 'E-PJ037 实见男性八抬大轿与礼仪盛装，但本帧无具名及年龄文字，2021稿新婚角色泛指不能确证2023个体为青年/新婚；故 M13「青年男性、新婚已婚」仍为线索，男性传统装视觉证据改由 M15 与 E-PJ037 索引'
    elif row['格'] == 'M15':
        row['图组或文献'] = 'B03b与B05与D01 D02与E-PJ035、E-PJ036、E-PJ037'
        row['判读边界'] = '记录活动穿戴及僧服外观；同场表演另有外村，逐人归属未完。F35–F37已逐图复核，归属和分会场仍待核；规则79首批入册3帧：2026社媒严格侧面、2026微博斜侧、2023政务正面各1张；G7-10/E-PJ038与E-PJ037同事件同正面，留研究候选不计数；不逐人赋村籍，无具名者年龄留空'
write_csv(matrix_path, fields, rows)

# 机器审计只列正式照片 ID；撤下 E-PJ038。
audit = BATCH / 'batch07m.audit.csv'
fields, rows = read_csv(audit)
rows = [row for row in rows if row['id'] != 'E-PJ038']
write_csv(audit, fields, rows)

print('corrected E-PJ037 age; E-PJ038 moved to research candidates; ledgers and matrix synced')
