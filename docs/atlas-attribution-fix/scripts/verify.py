# -*- coding: utf-8 -*-
"""结构与离线约束校验；写出 verification.json。失败即非零退出。"""
import csv
import hashlib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
WS = BASE.parent.parent
REPORT = WS / 'build' / 'atlas-attribution-fix' / 'offline-report.html'

CCOLS = ['correction_id', 'topic_id', 'round', 'record_type', 'record_id', 'old_ledger_ref',
         'old_attribution_issue', 'action', 'correction_or_annotation', 'evidence_ids',
         'evidence_level', 'status', 'notes']
ECOLS = ['evidence_id', 'topic_id', 'topic', 'item_or_claim', 'source_ids', 'source_urls', 'quote_excerpt',
         'evidence_tier', 'resolution', 'old_records', 'pending', 'notes']
RCOLS = ['review_id', 'topic_id', 'question', 'finding', 'evidence_level', 'resolution', 'confirmed',
         'ambiguous_or_unresolved', 'recommended_action', 'source_ids', 'affected_records', 'notes']
SCOLS = ['source_id', 'title', 'publisher', 'author', 'published_at', 'accessed_at', 'url', 'page_type',
         'access_status', 'reliability', 'quote_excerpt', 'used_for', 'notes']
DCOLS = ['dedup_id', 'topic_id', 'source_id', 'url', 'match_status', 'matched_ref', 'action', 'notes']
LCOLS = ['seq', 'topic_id', 'route', 'method', 'query_or_url', 'public_status', 'result_summary',
         'stop_or_switch', 'notes']

EV = {'明确记载', '间接推断', '存疑'}
RES = {'确认', '部分确认', '更正', '存疑', '未找到', '补充线索'}
ACT = {'更正', '标注', '保留存疑', '补证线索', '确认'}
STATUS = {'已更正', '已标注', '仍待考', '已确认'}
RTYPE = {'evidence', 'museum-records', 'dedup/review', 'branch-scope'}
TOPICS = {'T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7'}

errors = []
checks = []


def ok(name, cond, detail=''):
    checks.append({'check': name, 'pass': bool(cond), 'detail': detail})
    if not cond:
        errors.append(f'{name}: {detail}')


def read_csv(name, delim=','):
    with (BASE / name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter=delim))


def main():
    c = read_csv('corrections.tsv', '\t')
    e = read_csv('evidence.csv')
    r = read_csv('review.csv')
    s = read_csv('sources.csv')
    d = read_csv('dedup.csv')
    l = read_csv('search-log.csv')

    ok('corrections.tsv 表头13列', list(c[0].keys()) == CCOLS, str(list(c[0].keys())))
    ok('evidence.csv 表头', list(e[0].keys()) == ECOLS, str(list(e[0].keys())))
    ok('review.csv 表头', list(r[0].keys()) == RCOLS, str(list(r[0].keys())))
    ok('sources.csv 表头', list(s[0].keys()) == SCOLS, str(list(s[0].keys())))
    ok('dedup.csv 表头', list(d[0].keys()) == DCOLS, str(list(d[0].keys())))
    ok('search-log.csv 表头', list(l[0].keys()) == LCOLS, str(list(l[0].keys())))

    ok('corrections 110行', len(c) == 110, str(len(c)))
    ok('evidence 42行', len(e) == 42, str(len(e)))
    ok('review 17行', len(r) == 17, str(len(r)))
    ok('sources 54行', len(s) == 54, str(len(s)))
    ok('dedup 54行', len(d) == 54, str(len(d)))
    ok('search-log 16行', len(l) == 16, str(len(l)))

    for name, rows, key in [('correction_id', c, 'correction_id'), ('evidence_id', e, 'evidence_id'),
                            ('review_id', r, 'review_id'), ('source_id', s, 'source_id'),
                            ('dedup_id', d, 'dedup_id'), ('seq', l, 'seq')]:
        vals = [x[key] for x in rows]
        ok(f'{name} 唯一', len(vals) == len(set(vals)), f'{len(vals)} vs {len(set(vals))}')

    sids = {x['source_id'] for x in s}
    eids = {x['evidence_id'] for x in e}
    used = set()
    bad = []
    for row in e:
        refs = [x.strip() for x in row['source_ids'].split(';') if x.strip()]
        if not refs:
            bad.append((row['evidence_id'], '(empty source_ids)'))
        for x in refs:
            used.add(x)
            if x not in sids:
                bad.append((row['evidence_id'], x))
        if row['evidence_tier'] not in EV:
            errors.append(f"bad evidence_tier {row['evidence_id']} {row['evidence_tier']}")
        if row['resolution'] not in RES:
            errors.append(f"bad evidence resolution {row['evidence_id']} {row['resolution']}")
        if row['topic_id'] not in TOPICS:
            errors.append(f"bad evidence topic {row['evidence_id']} {row['topic_id']}")
        if not row['quote_excerpt'].strip() or not row['source_urls'].strip():
            errors.append(f"empty quote/url {row['evidence_id']}")
    ok('evidence 来源引用存在', not bad, str(bad[:5]))

    bad_corr = []
    for row in c:
        refs = [x.strip() for x in row['evidence_ids'].split(';') if x.strip()]
        for x in refs:
            if x not in eids:
                bad_corr.append((row['correction_id'], x))
        if row['action'] not in ACT:
            errors.append(f"bad action {row['correction_id']} {row['action']}")
        if row['status'] not in STATUS:
            errors.append(f"bad status {row['correction_id']} {row['status']}")
        if row['evidence_level'] not in EV:
            errors.append(f"bad corr level {row['correction_id']} {row['evidence_level']}")
        if row['record_type'] not in RTYPE:
            errors.append(f"bad record_type {row['correction_id']} {row['record_type']}")
        if row['topic_id'] not in TOPICS:
            errors.append(f"bad corr topic {row['correction_id']} {row['topic_id']}")
        for k in ['record_id', 'old_ledger_ref', 'old_attribution_issue', 'correction_or_annotation']:
            if not row[k].strip():
                errors.append(f"empty {k} in {row['correction_id']}")
    ok('corrections 证据引用存在', not bad_corr, str(bad_corr[:5]))
    ok('corrections 枚举与必填字段合法', not any(x.startswith(('bad action', 'bad status', 'bad corr', 'bad record_type', 'empty ')) for x in errors), 'action/status/level/type/fields')

    bad_r = []
    for row in r:
        refs = [x.strip() for x in row['source_ids'].split(';') if x.strip()]
        for x in refs:
            used.add(x)
            if x not in sids:
                bad_r.append((row['review_id'], x))
        if row['topic_id'] not in TOPICS:
            errors.append(f"bad review topic {row['review_id']} {row['topic_id']}")
        if row['evidence_level'] not in EV:
            errors.append(f"bad review level {row['review_id']} {row['evidence_level']}")
        if row['resolution'] not in RES:
            errors.append(f"bad review resolution {row['review_id']} {row['resolution']}")
    ok('review 来源引用存在', not bad_r, str(bad_r[:5]))
    ok('review 枚举合法', not any(x.startswith(('bad review',)) for x in errors), 'topic/level/resolution')

    ok('所有来源均被 evidence/review 引用（无孤儿）', sids - used == set(), str(sorted(sids - used)))

    badurl = [x['source_id'] for x in s if not re.match(r'^https?://', x['url'].strip())]
    ok('sources URL 均为 http(s)', not badurl, str(badurl))
    badquote = [x['source_id'] for x in s if not x['quote_excerpt'].strip()]
    ok('sources 均有原文摘录', not badquote, str(badquote))

    # dedup consistency
    ok('dedup source_id 覆盖全部来源', {x['source_id'] for x in d} == sids, str(len({x['source_id'] for x in d})))
    bad_d = [x['dedup_id'] for x in d if not re.match(r'^https?://', x['url'].strip())]
    ok('dedup URL 均为 http(s)', not bad_d, str(bad_d))

    # deliverable dir safe text only
    allowed_ext = {'.tsv', '.csv', '.md', '.py', '.js', '.sh', '.json'}
    bad_files = []
    for p in BASE.rglob('*'):
        if p.is_file() and p.suffix.lower() not in allowed_ext:
            bad_files.append(str(p.relative_to(BASE)))
    ok('交付目录仅安全文本（无图片/二进制/报告HTML）', not bad_files, str(bad_files))

    # report in ignored build dir
    ok('离线报告存在于忽略目录 build/atlas-attribution-fix/', REPORT.exists(), str(REPORT))
    html_text = REPORT.read_text(encoding='utf-8') if REPORT.exists() else ''

    class P(HTMLParser):
        def __init__(self):
            super().__init__()
            self.hrefs = []
            self.srcs = []
            self.imgs = 0
            self.links = 0
            self.iframes = 0

        def handle_starttag(self, tag, attrs):
            a = dict(attrs)
            if 'href' in a:
                self.hrefs.append(a['href'])
            if 'src' in a:
                self.srcs.append(a['src'])
            if tag == 'img':
                self.imgs += 1
            if tag == 'link':
                self.links += 1
            if tag == 'iframe':
                self.iframes += 1

    p = P()
    p.feed(html_text)
    ext_hrefs = [h for h in p.hrefs if not h.startswith('#')]
    ok('报告无外部 href', not ext_hrefs, str(ext_hrefs[:3]))
    ok('报告无 src 属性', not p.srcs, str(p.srcs[:3]))
    ok('报告无 img/link/iframe', p.imgs == 0 and p.links == 0 and p.iframes == 0, f'img={p.imgs},link={p.links},iframe={p.iframes}')
    ok('报告无 @import/fetch(/XMLHttpRequest', not any(k in html_text for k in ['@import', 'fetch(', 'XMLHttpRequest']), 'offline js/css')
    ok('报告无 data:image 内嵌图', 'data:image' not in html_text, 'no embedded images')
    ok('报告包含全部 correction_id', all(x['correction_id'] in html_text for x in c), 'correction ids')
    ok('报告包含全部 evidence_id', all(x['evidence_id'] in html_text for x in e), 'evidence ids')
    ok('报告包含全部 review_id', all(x['review_id'] in html_text for x in r), 'review ids')
    ok('报告包含全部 source_id', all(x['source_id'] in html_text for x in s), 'source ids')
    ok('报告包含全部 dedup_id', all(x['dedup_id'] in html_text for x in d), 'dedup ids')

    # manifest consistency
    mpath = BASE / 'build-manifest.json'
    manifest_ok = False
    manifest_detail = 'missing'
    if mpath.exists():
        try:
            m = json.loads(mpath.read_text(encoding='utf-8'))
            same = REPORT.exists() and m['report_bytes'] == REPORT.stat().st_size and m['report_sha256'] == hashlib.sha256(REPORT.read_bytes()).hexdigest()
            counts_ok = (m['counts'] == {'corrections': len(c), 'evidence': len(e), 'review': len(r), 'sources': len(s),
                                        'dedup': len(d), 'search_log': len(l), 'findings': 14, 'topic_cards': len(r)})
            manifest_ok = same and counts_ok
            manifest_detail = f"same={same} counts={counts_ok}"
        except Exception as exc:
            manifest_detail = f'error: {exc}'
    ok('build-manifest.json 与报告/数据一致', manifest_ok, manifest_detail)

    result = {
        'generated_at': '2026-12-20',
        'pass': len(errors) == 0,
        'errors': errors,
        'checks': checks,
        'stats': {
            'corrections': len(c), 'evidence': len(e), 'review': len(r), 'sources': len(s),
            'dedup': len(d), 'search_log': len(l),
            'report_path': str(REPORT.relative_to(WS)) if REPORT.exists() else str(REPORT),
            'report_bytes': REPORT.stat().st_size if REPORT.exists() else 0,
            'report_sha256': hashlib.sha256(REPORT.read_bytes()).hexdigest() if REPORT.exists() else '',
        },
    }
    (BASE / 'verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('PASS' if result['pass'] else 'FAIL', 'checks', len(checks), 'errors', len(errors))
    for x in errors:
        print(' -', x)
    sys.exit(0 if result['pass'] else 1)


if __name__ == '__main__':
    main()
