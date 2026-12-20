# -*- coding: utf-8 -*-
"""结构与离线约束校验；写出 verification.json。失败即非零退出。"""
import csv, json, re, sys, hashlib
from pathlib import Path
from html.parser import HTMLParser

HERE = Path(__file__).resolve().parent
BASE = HERE.parent

VCOLS = ['check_id','place_name','place_type','claimed_branch','admin_township','admin_village','admin_county','admin_prefecture',
         'admin_affiliation','admin_evidence','branch_appellation','branch_evidence','resolution','source_ids','quote_excerpt',
         'old_ledger_claim','ambiguity','notes']
SCOLS = ['source_id','title','publisher','author','published_at','accessed_at','url','page_type','access_status','reliability',
         'quote_excerpt','used_for','notes']
RCOLS = ['review_id','check_id','place_name','question','finding','evidence_level','resolution','confirmed',
         'ambiguous_or_unresolved','recommended_action','source_ids','notes']

EV = {'明确记载','间接推断','存疑'}
RES = {'确认','部分确认','更正','存疑','未找到'}

errors = []
checks = []

def ok(name, cond, detail=''):
    checks.append({'check': name, 'pass': bool(cond), 'detail': detail})
    if not cond:
        errors.append(f'{name}: {detail}')

def read_csv(name, delim=','):
    with (BASE/name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter=delim))

v = read_csv('village-branch.tsv', '\t')
s = read_csv('sources.csv')
r = read_csv('review.csv')

ok('village-branch.tsv 表头18列', list(v[0].keys()) == VCOLS, str(list(v[0].keys())))
ok('sources.csv 表头', list(s[0].keys()) == SCOLS, str(list(s[0].keys())))
ok('review.csv 表头', list(r[0].keys()) == RCOLS, str(list(r[0].keys())))
ok('village-branch 50行', len(v) == 50, str(len(v)))
ok('sources 73行', len(s) == 73, str(len(s)))
ok('review 50行', len(r) == 50, str(len(r)))

ids = [x['check_id'] for x in v]
ok('check_id 唯一', len(ids) == len(set(ids)), f'{len(ids)} vs {len(set(ids))}')
sids = [x['source_id'] for x in s]
ok('source_id 唯一', len(sids) == len(set(sids)), f'{len(sids)} vs {len(set(sids))}')
ok('review_id 与 check_id 一一对应', [x['review_id'] for x in r] == ['RV-'+i.split('-')[1] for i in ids], 'order/id')

used = set()
missing = []
for row in v:
    refs = [x.strip() for x in row['source_ids'].split(';') if x.strip()]
    if not refs:
        missing.append((row['check_id'], '(empty)'))
    for x in refs:
        used.add(x)
        if x not in set(sids):
            missing.append((row['check_id'], x))
    if row['admin_evidence'] not in EV:
        errors.append(f"bad admin_evidence {row['check_id']} {row['admin_evidence']}")
    if row['branch_evidence'] not in EV:
        errors.append(f"bad branch_evidence {row['check_id']} {row['branch_evidence']}")
    if row['resolution'] not in RES:
        errors.append(f"bad resolution {row['check_id']} {row['resolution']}")
    for k in ['place_name','admin_affiliation','branch_appellation','quote_excerpt','old_ledger_claim','ambiguity']:
        if not row[k].strip():
            errors.append(f"empty {k} in {row['check_id']}")
ok('所有来源引用存在', not missing, str(missing[:5]))
ok('所有来源均被引用（无孤儿）', set(sids) - used == set(), str(sorted(set(sids)-used)))
ok('枚举值合法（行政/支系/结论）', not any('bad ' in x for x in errors), 'admin/branch/resolution')
ok('必填字段非空', not any(x.startswith('empty ') for x in errors), 'fields')

for row in r:
    if row['evidence_level'] not in EV:
        errors.append(f"bad review evidence {row['review_id']} {row['evidence_level']}")
    if row['check_id'] not in set(ids):
        errors.append(f"review check_id missing {row['check_id']}")
ok('review 证据层级合法且关联存在', not any(x.startswith('bad review') or x.startswith('review check_id') for x in errors), 'review')

# sources URL / nonempty
badurl = [x['source_id'] for x in s if not re.match(r'^https?://', x['url'].strip())]
ok('sources URL 均为 http(s)', not badurl, str(badurl))
badquote = [x['source_id'] for x in s if not x['quote_excerpt'].strip()]
ok('sources 均有原文摘录', not badquote, str(badquote))

# no binary/image files in deliverable dir (except none)
allowed_ext = {'.tsv','.csv','.md','.html','.py','.js','.sh','.json'}
bad_files = []
for p in BASE.rglob('*'):
    if p.is_file() and p.suffix.lower() not in allowed_ext:
        bad_files.append(str(p.relative_to(BASE)))
ok('交付目录仅安全文本（无图片/二进制）', not bad_files, str(bad_files))

# HTML offline structure
rp = BASE/'offline-report.html'
ok('offline-report.html 存在', rp.exists(), str(rp))
html_text = rp.read_text(encoding='utf-8') if rp.exists() else ''
class P(HTMLParser):
    def __init__(self):
        super().__init__(); self.hrefs=[]; self.srcs=[]; self.tags=[]; self.imgs=0; self.links=0; self.iframes=0
    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        d = dict(attrs)
        if 'href' in d: self.hrefs.append(d['href'])
        if 'src' in d: self.srcs.append(d['src'])
        if tag == 'img': self.imgs += 1
        if tag == 'link': self.links += 1
        if tag == 'iframe': self.iframes += 1
p = P(); p.feed(html_text)
ext_hrefs = [h for h in p.hrefs if not h.startswith('#')]
ok('报告无外部 href', not ext_hrefs, str(ext_hrefs[:3]))
ok('报告无 src 属性', not p.srcs, str(p.srcs[:3]))
ok('报告无 img/link/iframe', p.imgs == 0 and p.links == 0 and p.iframes == 0, f'img={p.imgs},link={p.links},iframe={p.iframes}')
ok('报告无 @import/fetch/XMLHttpRequest', not any(k in html_text for k in ['@import','fetch(','XMLHttpRequest']), 'offline js/css')
ok('报告包含全部 check_id', all(i in html_text for i in ids), 'check ids embedded')
ok('报告包含全部 source_id', all(i in html_text for i in sids), 'source ids embedded')
ok('报告包含全部 review_id', all(x['review_id'] in html_text for x in r), 'review ids embedded')
ok('报告无 data:image 内嵌图', 'data:image' not in html_text, 'no embedded images')

result = {'generated_at': '2026-12-20', 'pass': len(errors) == 0, 'errors': errors, 'checks': checks,
          'stats': {'checks': len(v), 'sources': len(s), 'reviews': len(r),
                    'report_bytes': rp.stat().st_size if rp.exists() else 0,
                    'report_sha256': hashlib.sha256(rp.read_bytes()).hexdigest() if rp.exists() else ''}}
(BASE/'verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print('PASS' if result['pass'] else 'FAIL', 'checks', len(checks), 'errors', len(errors))
for e in errors:
    print(' -', e)
sys.exit(0 if result['pass'] else 1)
