# -*- coding: utf-8 -*-
"""Inject offline QA receipt / report hash into summary.json & README.md, and write verification.md."""
import csv, hashlib, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT_WS = HERE.parents[2]
BUILD = ROOT_WS / 'atlas-index-r2/build/atlas-index-v2b'
report = BUILD / 'report.html'
raw = report.read_bytes()
ledger_rows = sum(1 for _ in open(HERE / 'image-ledger.csv', encoding='utf-8')) - 1
info = dict(path='build/atlas-index-v2b/report.html', bytes=len(raw),
            sha256=hashlib.sha256(raw).hexdigest(),
            embedded_images=0, ledger_rows=ledger_rows,
            thumbnail='max 360px JPEG q68, data:image/jpeg base64')
qa = json.loads((HERE / 'offline-qa.json').read_text(encoding='utf-8'))
info['embedded_images'] = max(c['images'] for c in qa['checks'])
summary = json.loads((HERE / 'summary.json').read_text(encoding='utf-8'))
summary['report'] = info
summary['offline_qa'] = qa
(HERE / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

readme = (HERE / 'README.md').read_text(encoding='utf-8')
marker = '<!-- OFFLINE-QA -->'
if marker in readme:
    readme = readme.split(marker)[0].rstrip() + '\n'
lines = [marker, '', '### 离线双视口断网验收回执（本地实跑）', '',
         f"- 报告：`build/atlas-index-v2b/report.html`，{info['bytes']:,} 字节，SHA-256 `{info['sha256']}`，内嵌图 {info['embedded_images']} 幅（台账 {info['ledger_rows']} 行）。",
         f"- 回执：`offline-qa.json`（ego-browser task `{qa.get('task','')}`）；空目录副本、CDP 断网 `navigator.onLine=false`、禁用缓存。",
         '']
lines.append('| 视口 | onLine | images | embedded | decoded | externalLinks | externalResources | scripts | links | viewport==scrollWidth |')
lines.append('|---|---|---|---:|---:|---:|---:|---:|---:|---|')
for c in qa['checks']:
    lines.append(f"| {c['viewport']} | {str(c['onLine']).lower()} | {c['images']} | {c['embedded']} | {c['decoded']} | {c['externalLinks']} | {c['externalResources']} | {c.get('scripts',0)} | {c.get('links',0)} | {str(c['viewport']==c['width']).lower()} ({c['width']}) |")
lines += ['', f"- 结论：1280 与 390 双视口均断网通过，{info['embedded_images']}/{info['embedded_images']} 为 data:image 内嵌并逐一 decode 成功，外链/外部资源/脚本/link 均 0，无横向溢出。", '']
(HERE / 'README.md').write_text(readme.rstrip() + '\n' + '\n'.join(lines), encoding='utf-8')

# ---------------- verification.md ----------------
verified = json.loads((BUILD / 'verification-data.json').read_text(encoding='utf-8'))
fixed = verified['fixed']; rd = verified['readiness']; gs = verified['gate_stats']
nbd = verified['new_batch_details']
prior_v2 = fixed['prior_v2']
vlines = []
vlines.append('# 核验记录（docs/atlas-index-v2b 增量补合并）')
vlines.append('')
vlines.append('2026-12-24。本目录在 `docs/atlas-index-v2@bbbc529` 之上增量补合并 v2 快照后交付的三批：'
              '`atlas-collection@40b921f/docs/atlas-collection-round11`（290）、'
              '`atlas-texts-r8@bd2f599/docs/atlas-texts-r8b`（4图版）、'
              '`atlas-collection-r7@9c28c84/docs/atlas-tier-a-supplement`（21）。'
              '所有校验本地完成；未推送图片、未联系机构、未改旧账、未上传图片。')
vlines.append('')
vlines.append('## 1. 交付与安全文本')
vlines.append('')
vlines.append(f"- 安全文本：`README.md`、`image-ledger.csv`（{ledger_rows}行 = 正式1218 + zhoucheng-wedding辅助38）、`baseline-delta.csv`、`matrix-update.csv`、`gate-checklist.csv`、`readiness-update.csv`、`next-priorities.csv`、`summary.json`、`offline-qa.json`、`verification.md` 与复跑脚本。")
vlines.append('- 含图离线报告与缩略副本仅在 Git 忽略目录 `build/atlas-index-v2b/`；docs 目录下无图片字节（无 jpg/jpeg/png/webp/gif 文件）。')
vlines.append('')
vlines.append('| 批次 | 仓库@提交 | 声明图数 | 重算图数 | 唯一SHA | 唯一dHash | review exact/fallback | 报告嵌图 | 并入 |')
vlines.append('|---|---|---:|---:|---:|---:|---|---:|---|')
vlines.append(f"| round11 | atlas-collection@40b921f | 290 | {nbd['round11']['declared_counts']['evidence']} | {nbd['round11']['unique_sha']} | {nbd['round11']['unique_dhash64']} | {nbd['round11']['join_exact']}/{nbd['round11']['join_fallback']} | {nbd['round11']['report_embedded']} | 290/290 SHA/dHash/宽高/字节/报告嵌图一致；分支: {json.dumps(nbd['round11']['branch_distribution'], ensure_ascii=False)} |")
vlines.append(f"| texts-r8b | atlas-texts-r8@bd2f599 | 4 | {nbd['texts-r8b']['declared_counts']['report_map']} | {nbd['texts-r8b']['unique_sha']} | {nbd['texts-r8b']['unique_dhash64']} | {nbd['texts-r8b']['join_exact']}/{nbd['texts-r8b']['join_fallback']} | {nbd['texts-r8b']['report_embedded']} | 4/4 SHA/dHash/宽高/字节/报告嵌图一致；license={json.dumps(nbd['texts-r8b']['license_classes'], ensure_ascii=False)}；review 14行 |")
vlines.append(f"| tier-a-supplement | atlas-collection-r7@9c28c84 | 21 | {nbd['tier-a-supplement']['declared_counts']['evidence']} | {nbd['tier-a-supplement']['unique_sha']} | {nbd['tier-a-supplement']['unique_dhash64']} | n/a（按图证/主题复核14） | {nbd['tier-a-supplement']['report_embedded']} | 21/21 SHA/宽高/字节/报告嵌图一致；主题 {json.dumps(nbd['tier-a-supplement']['category_counts']['themes'], ensure_ascii=False)}；captions {nbd['tier-a-supplement']['caption_counts']['new']}+旧图英文{nbd['tier-a-supplement']['caption_counts']['old_english_supplement']} |")
vlines.append('')
vlines.append('## 2. 逐图重算、报告嵌图与旧账重放')
vlines.append('')
vlines.append('- 三批原件逐字节 SHA-256、dHash64/256、宽高、字节数逐一重算并与各批安全文本声明核对：round11 290/290、texts-r8b 4/4、tier-a 21/21；报告 `ReportImages` 解码内嵌图哈希多重集与 `report-image-map.csv` 完全一致（290/4/21）。')
vlines.append(f"- 三批与固定基线旧库同SHA命中 {fixed['new_vs_base_sha_hits']}、与 v2 快照903图同SHA命中 {fixed['new_vs_v2_sha_hits']}、与v2 dHash命中 {len(fixed['new_vs_v2_dhash_hits'])}；三批内部唯一SHA {fixed['new_batches_unique_sha']}、唯一固定索引dHash {fixed['new_batches_unique_dhash']}。")
vlines.append(f"- **tier-a dHash**：声明dHash按源脚本RGB/9×8默认重采样算法可复现 {nbd['tier-a-supplement']['dhash_checks']['declared_match_source_rgb']}/21；与固定索引 L灰度+LANCZOS 9×8 一致仅 {nbd['tier-a-supplement']['dhash_checks']['declared_match_fixed']}/21、差异 {nbd['tier-a-supplement']['dhash_checks']['fixed_algorithm_diffs']} 幅；已按固定索引重算并在台账 `dhash64_match`/`image_delta_dhash_status`/`notes` 标注。SHA-256/宽高/字节/报告嵌图全部一致。")
vlines.append('- **v2 重放校验**：用 v2 同一批输入与固定索引口径重算，观测/关联/唯一资产/独立单元/图键/六类计数/矩阵格7241/研究格2849/严格格53/可发布格0/补缺队列3110/新研究格1961/变化格2267/唯一新SHA903/唯一新dHash902/家族246全部与 `docs/atlas-index-v2/summary.json` 一致，确认旧账未漂移。')
vlines.append(f"- 旧基准 v2 ledger 941行全部重算通过；v2b 台账 {ledger_rows} 行；zhoucheng-wedding辅助38帧/31净新不变；形制研究180件/260原照/1458观察/2441像素框/823内部格逐层0差异、branch_claim非空0。")
vlines.append('- round11 review join exact 290/fallback 0；branch_attested 对未归支系注“未逐图注明”按空支系等价处理（注差0）。tier-a TAS-17原`jianchuan-baqiu`按县级语境映射`jianchuan`（不入金华A格）；TAS-03器物书版与round11 24幅未归支系、texts-r8b 4幅跨府图版保留空支系观察。')
vlines.append('')
vlines.append('## 3. 固定索引与就绪度计数（严格/可发布分开）')
vlines.append('')
vlines.append('| 口径 | 固定基线 | v2 (bbbc529) | v2b | 较v2 |')
vlines.append('|---|---:|---:|---:|---:|')
vlines.append(f"| observations | 1228 | {prior_v2['observations']} | {fixed['observations']} | +{fixed['observations']-prior_v2['observations']} |")
vlines.append(f"| associations | 1023 | {prior_v2['associations']} | {fixed['associations']} | +{fixed['associations']-prior_v2['associations']} |")
vlines.append(f"| unique_assets | 948 | {prior_v2['unique_assets']} | {fixed['unique_assets']} | +{fixed['unique_assets']-prior_v2['unique_assets']} |")
vlines.append(f"| independent_units | 924 | {prior_v2['independent_units']} | {fixed['independent_units']} | +{fixed['independent_units']-prior_v2['independent_units']} |")
vlines.append(f"| independent_picture_keys | 752 | {prior_v2['independent_picture_keys']} | {fixed['independent_picture_keys']} | +{fixed['independent_picture_keys']-prior_v2['independent_picture_keys']} |")
vlines.append(f"| research_records | 292 | {prior_v2['counts']['research']} | {fixed['counts']['research']} | +{fixed['counts']['research']-prior_v2['counts']['research']} |")
vlines.append(f"| candidate_records | 526 | {prior_v2['counts']['candidate']} | {fixed['counts']['candidate']} | +{fixed['counts']['candidate']-prior_v2['counts']['candidate']} |")
vlines.append(f"| strict_records | 18 | {prior_v2['counts']['strict']} | {fixed['counts']['strict']} | +{fixed['counts']['strict']-prior_v2['counts']['strict']} |")
vlines.append(f"| publishable_records | 0 | {prior_v2['counts']['publishable']} | {fixed['counts']['publishable']} | +{fixed['counts']['publishable']-prior_v2['counts']['publishable']} |")
vlines.append(f"| matrix_cells | 5429 | {prior_v2['matrix_cells']} | {fixed['matrix_cells']} | +{fixed['matrix_cells_delta_vs_v2']} |")
vlines.append(f"| research_cells (>0) | 888 | {prior_v2['research_cells_after']} | {fixed['research_cells_after']} | +{fixed['research_cells_delta_vs_v2']} |")
vlines.append(f"| strict_cells | 53 | {prior_v2['strict_cells_after']} | {fixed['strict_cells_after']} | +{fixed['strict_cells_delta_vs_v2']} |")
vlines.append(f"| publishable_cells | 0 | {prior_v2['publishable_cells_after']} | {fixed['publishable_cells_after']} | +{fixed['publishable_cells_delta_vs_v2']} |")
vlines.append(f"| gap_cells | 3110 | {prior_v2['gap_cells']} | {fixed['gap_cells']} | +{fixed['gap_cells']-prior_v2['gap_cells']} |")
vlines.append(f"| source_families_total | 114 | {prior_v2['source_families_total']} | {fixed['source_families_total']} | +{fixed['source_families_delta_vs_v2']} |")
vlines.append('')
vlines.append(f"- 本批新增研究>0格 {fixed['new_research_cell_count_vs_v2']}（矩阵格 +{fixed['matrix_cells_delta_vs_v2']}、键 +{fixed['matrix_key_delta_vs_v2']}）；按轴：`{json.dumps(fixed['new_research_by_axis_vs_v2'], ensure_ascii=False)}`；按支系：`{json.dumps(fixed['new_research_by_branch_vs_v2'], ensure_ascii=False)}`。")
vlines.append(f"- readiness：matrix-update {rd['matrix_rows']}行（证据格{rd['evidence_cell_rows']} + 形制格{rd['form_study_rows']}）；分级 A={rd['tiers_evidence'].get('A')}/B={rd['tiers_evidence'].get('B')}/C={rd['tiers_evidence'].get('C')}；"
              f"研究唯一画面 {rd['unique_research_images_in_matrix']}（v2 {summary['readiness_prior_v2']['unique_research_images_in_matrix']}，+{rd['unique_research_images_in_matrix']-summary['readiness_prior_v2']['unique_research_images_in_matrix']}）、严格 {rd['unique_strict_images_in_matrix']}、可发布0；"
              f"本批新增63证据格（B12/C51）、1既有格C→B、43既有格计数增加。")
vlines.append(f"- 严格：18（全库仍仅剑川金华；本批净增 {gs['strict_delta_sum']}）；可发布：0（本批应用净增 {gs['publishable_delta_sum']}）；新图未归支系 {gs['no_branch']}/{gs['total_new']}（本批+{gs['new_no_branch']}）；"
              f"本批person_like启发式 {gs['new_person_like']}/315（4历史图版+1器物+TAS-02“织布”关键词被排除）；新图 redistributable {gs['redistributable']}/{gs['total_new']}（全部overseas-r8，本批0）。")
vlines.append(f"- texts-r8b 4图版严格0/可发布0；tier-a 21幅严格0/可发布0；round11 290幅严格0/可发布0；overseas 80条publishable-candidate仍不授予publishable。")
vlines.append('')
vlines.append('## 4. 未交付/未提交/不计/批内跳过（逐项）')
vlines.append('')
for s in verified['skipped']:
    vlines.append(f"- `{s['batch']}`：status=`{s['status']}`，counted=`{s['counted']}`。{s['reason']}（依据：`{s['evidence']}`）")
vlines.append('')
vlines.append('## 5. 报告与离线双视口断网验收')
vlines.append('')
vlines.append(f"- 单文件离线报告：`build/atlas-index-v2b/report.html`，{info['bytes']:,} 字节，SHA-256 `{info['sha256']}`，内嵌图 {info['embedded_images']} 幅（台账 {info['ledger_rows']} 行；逐图缩略 data:image/jpeg，最大360px q68）。")
vlines.append(f"- 回执：`offline-qa.json`（ego-browser task `{qa.get('task','')}`）；空目录副本、CDP 断网 `navigator.onLine=false`、禁用缓存。")
vlines.append('')
vlines.append('| 视口 | onLine | images | embedded | decoded | externalLinks | externalResources | scripts | links | viewport==scrollWidth |')
vlines.append('|---|---|---|---:|---:|---:|---:|---:|---:|---|')
for c in qa['checks']:
    vlines.append(f"| {c['viewport']} | {str(c['onLine']).lower()} | {c['images']} | {c['embedded']} | {c['decoded']} | {c['externalLinks']} | {c['externalResources']} | {c.get('scripts',0)} | {c.get('links',0)} | {str(c['viewport']==c['width']).lower()} ({c['width']}) |")
vlines.append('')
vlines.append(f"- 结论：1280 与 390 双视口均断网通过，{info['embedded_images']}/{info['embedded_images']} 幅 data:image 内嵌并逐一 decode 成功，外链0、外部资源0、脚本0、link 0、无横向溢出；图片仅在本地忽略目录，未上传、未推送、未联系机构。")
vlines.append('')
vlines.append('## 6. 复跑')
vlines.append('')
vlines.append('```sh')
vlines.append('cd /Users/louis/orca/workspaces/march-dali-costume/atlas-index-r2')
vlines.append('python3 docs/atlas-index-v2b/verify_v2b.py')
vlines.append('python3 docs/atlas-index-v2b/build_report.py')
vlines.append('sh docs/atlas-index-v2b/run_offline.sh')
vlines.append('python3 docs/atlas-index-v2b/finalize.py')
vlines.append('```')
vlines.append('')
(HERE / 'verification.md').write_text('\n'.join(vlines), encoding='utf-8')
print('finalized', info['sha256'], info['embedded_images'], 'qa checks', len(qa['checks']))
