# -*- coding: utf-8 -*-
"""结构、计数、离线约束与只读输入校验；写出 verification.json。失败即非零退出。"""
import csv
import json
import hashlib
import sys
from pathlib import Path
from html.parser import HTMLParser
from collections import Counter

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
WS = BASE.parents[1]
ROOT = WS.parent

errors = []
checks = []


def ok(name, cond, detail=''):
    checks.append({'check': name, 'pass': bool(cond), 'detail': str(detail)})
    if not cond:
        errors.append(f'{name}: {detail}')


def read_csv(name, delim=','):
    with (BASE / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter=delim))


m = read_csv('matrix.tsv', '\t')
s = read_csv('sources-index.csv')
summary = json.loads((BASE / 'summary.json').read_text(encoding='utf-8'))
html_text = (BASE / 'offline-report.html').read_text(encoding='utf-8')
md_text = (BASE / 'readiness.md').read_text(encoding='utf-8')

MCOLS = ['row_id', 'row_kind', 'branch_id', 'branch_name', 'branch_level', 'attribution_scope',
         'age_group', 'occasion', 'part', 'part_label', 'tier', 'tier_scope', 'tier_reason',
         'research_images', 'strict_images', 'publishable_images', 'candidate_images',
         'front_clean', 'side_count', 'back_count', 'multi_view_count', 'oblique_count', 'detail_count',
         'top_count', 'group_count', 'view_summary', 'same_person_same_suit', 'form_study_basis',
         'dimension_ratio_basis', 'literature_sources', 'pending_items', 'source_layers', 'source_ids',
         'basis_paths', 'form_items', 'form_images', 'form_observations', 'form_boxes', 'notes']
SCOLS = ['source_id', 'source_class', 'title', 'author_or_issuer', 'year', 'branch_scope', 'evidence_tier',
         'relation', 'locator_type', 'locator_or_path', 'url', 'usable_for', 'caveats', 'used_in',
         'parts', 'entry_ref']

ok('matrix.tsv 表头39列', list(m[0].keys()) == MCOLS, str(list(m[0].keys())))
ok('sources-index.csv 表头16列', list(s[0].keys()) == SCOLS, str(list(s[0].keys())))
ok('matrix 1142行', len(m) == 1142, str(len(m)))
ev = [r for r in m if r['row_kind'] == 'evidence_cell']
fm = [r for r in m if r['row_kind'] == 'form_study_basis']
ok('证据格1131 + 形制格11', len(ev) == 1131 and len(fm) == 11, f'{len(ev)}/{len(fm)}')
ok('sources 224行', len(s) == 224, str(len(s)))
ok('row_id 唯一', len({r['row_id'] for r in m}) == len(m), str(len(m)))
ok('source_id 唯一', len({r['source_id'] for r in s}) == len(s), str(len(s)))
ok('tier枚举合法', all(r['tier'] in ('A', 'B', 'C') for r in m), '')
ok('row_kind枚举合法', all(r['row_kind'] in ('evidence_cell', 'form_study_basis') for r in m), '')
ok('attribution_scope枚举合法', all(r['attribution_scope'] in (
    'branch_attributed', 'branch_context_attributed', 'town_context_attributed', 'type_name_only',
    'exhibit_context', 'state_wide_historical', 'county_or_state_context', 'unattributed_context',
    'part_level_unattributed') for r in m), '')
ok('tier_scope枚举合法', all(r['tier_scope'] in ('branch_partial_only', 'not_drawable', 'part_level_research_only') for r in m), '')

# source refs
sids = {r['source_id'] for r in s}
missing = set()
used = set()
for r in m:
    for x in (r['source_ids'] or '').split(';'):
        x = x.strip()
        if x:
            used.add(x)
            if x not in sids:
                missing.add(x)
ok('matrix 所有 source_ids 存在于 sources-index', not missing, str(sorted(missing)[:10]))
ok('sources 每条有 used_in', all(r['used_in'].strip() for r in s), '')
ok('sources 每条有 title', all(r['title'].strip() for r in s), '')

# counts & determinism
ok('summary matrix_rows 1142', summary['matrix_rows'] == 1142, str(summary['matrix_rows']))
ok('summary 研究唯一 1132', summary['unique_research_images_in_matrix'] == 1132, str(summary['unique_research_images_in_matrix']))
ok('summary 严格唯一 18', summary['unique_strict_images_in_matrix'] == 18, str(summary['unique_strict_images_in_matrix']))
ok('summary 可发布唯一 0', summary['unique_publishable_images_in_matrix'] == 0, str(summary['unique_publishable_images_in_matrix']))
ok('summary 候选唯一 567', summary['unique_candidate_images_in_cells'] == 567, str(summary['unique_candidate_images_in_cells']))
ok('matrix 可发布全0', all(int(r['publishable_images']) == 0 for r in m), '')
ok('证据格 tiers 25/703/403', Counter(r['tier'] for r in ev) == Counter({'B': 703, 'C': 403, 'A': 25}), str(Counter(r['tier'] for r in ev)))
ok('全表 tiers 36/703/403', Counter(r['tier'] for r in m) == Counter({'B': 703, 'C': 403, 'A': 36}), str(Counter(r['tier'] for r in m)))
ok('形制格全A且框>0', all(r['tier'] == 'A' and int(r['form_boxes']) > 0 and int(r['form_items']) > 0 for r in fm), '')
ok('形制总件数128/208/989/1890', summary['form_total'] == {'items': 128, 'images': 208, 'observations': 989, 'boxes': 1890, 'multi_view_items': 127, 'with_card_dims': 128, 'branches_with_claim': 0}, str(summary['form_total']))
ok('形制格合计 128/208/989/1890', sum(int(r['form_items']) for r in fm) == 128 and sum(int(r['form_images']) for r in fm) == 208 and sum(int(r['form_observations']) for r in fm) == 989 and sum(int(r['form_boxes']) for r in fm) == 1890, '')
bs = summary['branch_summary']
ok('支系汇总36档', len(bs) == 36, str(len(bs)))
ok('支系汇总研究合计1132/严格18/候选567', sum(b['research_unique'] for b in bs) == 1132 and sum(b['strict_unique'] for b in bs) == 18 and sum(b['candidate_unique'] for b in bs) == 567,
   f"{sum(b['research_unique'] for b in bs)}/{sum(b['strict_unique'] for b in bs)}/{sum(b['candidate_unique'] for b in bs)}")
ok('sources classes 计数', summary['sources_by_class'] == {'literature_history': 95, 'literature_history_p0': 74, 'ledger_or_analysis': 25, 'literature_history_texts': 17, 'form_study': 8, 'historical_plate': 5}, str(summary['sources_by_class']))

# A-tier invariants
for r in ev:
    if r['tier'] == 'A':
        ok(f"A格{r['row_id']} 分支为L3且次数>=2", r['branch_level'] == 'L3' and int(r['research_images']) + int(r['strict_images']) >= 2, f"{r['branch_level']} {r['research_images']}+{r['strict_images']}")
        ok(f"A格{r['row_id']} 非州域/未归", r['branch_id'] not in ('dali-yunnan', 'unattributed') and not r['branch_id'].startswith('appendix'), r['branch_id'])
    if r['row_kind'] == 'form_study_basis':
        ok(f"形制格{r['row_id']} attribution=part_level", r['attribution_scope'] == 'part_level_unattributed' and r['branch_id'] == 'part-level', '')

# readonly input hashes
bad_hash = []
for path_str, h in (summary.get('readonly_input_hashes') or {}).items():
    p = ROOT / path_str
    if not p.exists():
        bad_hash.append(path_str + ':missing')
    elif hashlib.sha256(p.read_bytes()).hexdigest() != h:
        bad_hash.append(path_str + ':changed')
ok('只读输入文件未被改动（哈希与构建时一致）', not bad_hash, str(bad_hash[:5]))
ok('只读输入哈希条数>=30', len(summary.get('readonly_input_hashes') or {}) >= 30, str(len(summary.get('readonly_input_hashes') or {})))

# deliverable dir safe text only
allowed_ext = {'.tsv', '.csv', '.md', '.html', '.py', '.js', '.sh', '.json'}
bad_files = []
for p in BASE.rglob('*'):
    if p.is_file() and p.suffix.lower() not in allowed_ext:
        bad_files.append(str(p.relative_to(BASE)))
ok('交付目录仅安全文本（无图片/二进制）', not bad_files, str(bad_files))

# HTML checks
class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
        self.srcs = []
        self.tags = []
        self.imgs = 0
        self.links = 0
        self.iframes = 0
        self.attrs = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        d = dict(attrs)
        self.attrs.append((tag, attrs))
        if 'href' in d:
            self.hrefs.append(d['href'])
        if 'src' in d:
            self.srcs.append(d['src'])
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
ok('报告无 @import/fetch/XMLHttpRequest', not any(k in html_text for k in ['@import', 'fetch(', 'XMLHttpRequest']), '')
ok('报告无 data:image', 'data:image' not in html_text, '')
ok('报告无 http:// 或 https:// 的 href/src', not any('http' in (dict(a).get('href', '') + dict(a).get('src', '')) for _, a in p.attrs), '')
ok('报告含全部 row_id', all(r['row_id'] in html_text for r in m), 'row ids')
ok('报告含全部 source_id', all(r['source_id'] in html_text for r in s), 'source ids')
ok('报告含全部 A 档 row_id', all(r['row_id'] in html_text for r in ev if r['tier'] == 'A'), 'A row ids')
ok('报告含 10 条 findings', html_text.count('class="finding"') == 10, str(html_text.count('class="finding"')))
ok('报告含 12 张 pilot 卡', html_text.count('class="card pilot-card"') == 12, str(html_text.count('class="card pilot-card"')))
ok('报告含 1142 个 matrix-row', html_text.count('class="matrix-row"') == 1142, str(html_text.count('class="matrix-row"')))
ok('报告含 36 行支系汇总', html_text.count('id="branch-summary"') == 1 and len(bs) == 36, '')
ok('报告含 128 件形制清单', all(it['id'] in html_text for it in summary['form_items']), 'form items')
ok('报告含筛选控件', all(x in html_text for x in ['id="q"', 'id="branchFilter"', 'id="partFilter"', 'data-tier-filter="A"', 'id="matrix-visible-count"']), '')
ok('readiness.md 存在且含结论/排序/待决', len(md_text) > 10000 and '绘图试点排序' in md_text and '下一批高价值补证排序' in md_text and '待决项与未决归属' in md_text, len(md_text))

# manifest consistency
manifest = json.loads((BASE / 'build-manifest.json').read_text(encoding='utf-8'))
bad_manifest = []
for fname, meta in manifest.get('files', {}).items():
    fp = BASE / fname
    if not fp.exists() or hashlib.sha256(fp.read_bytes()).hexdigest() != meta.get('sha256'):
        bad_manifest.append(fname)
ok('build-manifest.json 哈希与产物一致', not bad_manifest, str(bad_manifest))

result = {
    'generated_at': '2026-12-20',
    'pass': len(errors) == 0,
    'errors': errors,
    'checks': checks,
    'stats': {
        'matrix_rows': len(m), 'evidence_cells': len(ev), 'form_rows': len(fm),
        'sources': len(s), 'tiers': dict(Counter(r['tier'] for r in m)),
        'report_bytes': (BASE / 'offline-report.html').stat().st_size,
        'report_sha256': hashlib.sha256((BASE / 'offline-report.html').read_bytes()).hexdigest(),
        'matrix_sha256': hashlib.sha256((BASE / 'matrix.tsv').read_bytes()).hexdigest(),
        'sources_sha256': hashlib.sha256((BASE / 'sources-index.csv').read_bytes()).hexdigest(),
    },
}
(BASE / 'verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('PASS' if result['pass'] else 'FAIL', 'checks', len(checks), 'errors', len(errors))
for e in errors:
    print(' -', e)
sys.exit(0 if result['pass'] else 1)
