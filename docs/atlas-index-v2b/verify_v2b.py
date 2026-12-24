# -*- coding: utf-8 -*-
"""Atlas index v2b: incremental merge on top of docs/atlas-index-v2 (bbbc529).

Reuses the fixed-index loaders/verifiers of docs/atlas-index-v2/verify_v2.py and
adds the three batches delivered after the v2 snapshot:
  * atlas-collection@40b921f docs/atlas-collection-round11 (290 images)
  * atlas-texts-r8@bd2f599 docs/atlas-texts-r8b (4 plates)
  * atlas-collection-r7@9c28c84 docs/atlas-tier-a-supplement (21 images)

Read-only inputs: the same worktrees as v2 plus the three new deliveries.
Writes safe texts under docs/atlas-index-v2b/ and local build data under
build/atlas-index-v2b/. Old accounts (docs/atlas-index-v2) are not modified.
"""
import csv, importlib.util, io, json, sys
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT_WS = HERE.parents[2]
ATLAS_ROOT = ROOT_WS.parent
EI = ROOT_WS / 'atlas-evidence-index'
AC = ROOT_WS / 'atlas-collection'
AC7 = ROOT_WS / 'atlas-collection-r7'
TX = ROOT_WS / 'atlas-texts-r8'
V2 = ROOT_WS / 'atlas-index-r2/docs/atlas-index-v2'
BUILD = ROOT_WS / 'atlas-index-r2/build/atlas-index-v2b'
MAIN_ROOT = Path('/Users/louis/project/march-dali-costume')

sys.path.insert(0, str(EI / 'system/tools/atlas_index'))
spec = importlib.util.spec_from_file_location('verify_v2', V2 / 'verify_v2.py')
v2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v2)

LEDGER_FIELDS = v2.LEDGER_FIELDS
Image.MAX_IMAGE_PIXELS = None


def read_csv(path, delim=','):
    with open(path, encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh, delimiter=delim))


def rel(p):
    return v2.rel(p)


def image_meta(raw):
    return v2.image_meta(raw)


def nearest_old(dh64, dh256):
    return v2.nearest_old(v2.BASE, dh64, dh256)


def committed_rows(repo, commit, folder, name, ext='csv', required=True):
    path = f'{commit}:docs/{folder}/{name}.{ext}'
    try:
        raw = v2.vr.git(repo, 'show', path)
        return v2.rows(raw)
    except Exception:
        if required:
            raise
        return []


def dhash_rgb_default(raw):
    """Reproduce the tier-a source script's dHash (RGB, 9x8 default resample, mean RGB)."""
    with Image.open(io.BytesIO(raw)) as im:
        im = im.convert('RGB').resize((9, 8))
        px = list(im.getdata())
        bits = 0
        for y in range(8):
            row = y * 9
            for x in range(8):
                left = sum(px[row + x]) / 3
                right = sum(px[row + x + 1]) / 3
                bits = (bits << 1) | (1 if left > right else 0)
    return f'{bits:016x}'


def load_round11():
    name = 'round11'
    repo = AC
    commit = '40b921f'
    folder = 'atlas-collection-round11'
    evidence = committed_rows(repo, commit, folder, 'evidence')
    image_delta = committed_rows(repo, commit, folder, 'image-delta')
    report_map = committed_rows(repo, commit, folder, 'report-image-map')
    review = committed_rows(repo, commit, folder, 'review')
    dedup = committed_rows(repo, commit, folder, 'dedup')
    sources = committed_rows(repo, commit, folder, 'sources')
    literature = committed_rows(repo, commit, folder, 'literature')
    branch_scope = committed_rows(repo, commit, folder, 'branch-scope')
    search_log = committed_rows(repo, commit, folder, 'search-log')
    people_raw = v2.vr.git(repo, 'show', f'{commit}:docs/{folder}/people.tsv').decode('utf-8-sig')
    people = list(csv.DictReader(io.StringIO(people_raw), delimiter='\t'))
    expected = 290
    if not (len(evidence) == len(image_delta) == len(report_map) == expected):
        raise ValueError(f'round11: unexpected evidence/image-delta/report-map length '
                         f'{len(evidence)}/{len(image_delta)}/{len(report_map)} vs {expected}')
    review_by_rid, exact_n, fallback = v2.vr.join_reviews(evidence, review)
    report_path = repo / 'evidence/cache/atlas-collection-round11/report/atlas-collection-round11-report.html'
    embedded = v2.ReportImages(report_path).images
    if len(embedded) != expected:
        raise ValueError(f'round11: report images {len(embedded)} != {expected}')
    embedded_counter = Counter(v2.digest(raw) for raw in embedded)
    map_counter = Counter(r['embedded_sha256'] for r in report_map)
    if embedded_counter != map_counter:
        raise ValueError('round11: report embedded hashes differ from report-image-map')
    embedded_set = set(embedded_counter)
    map_by_rid = {r['record_id']: r for r in report_map}
    delta_by_rid = {r['record_id']: r for r in image_delta}
    dedup_by_cid = {r['cid']: r for r in dedup}
    ledger, norm_rows, branch_diffs = [], [], []
    branch_dist = Counter()
    kind_dist = Counter()
    for row in evidence:
        rid = row['record_id']
        rv = review_by_rid[rid]
        cid = rv['cid']
        source_path = (repo / row['local_path']).resolve()
        if not source_path.is_file() or repo.resolve() not in source_path.parents:
            raise ValueError(f'round11:{rid}: missing original {source_path}')
        raw = source_path.read_bytes()
        sha = v2.digest(raw)
        w, h, dh64, dh256 = image_meta(raw)
        delta = delta_by_rid[rid]
        mr = map_by_rid[rid]
        if sha != row['sha256'].lower() or sha != delta['sha256'].lower() or sha != mr['original_sha256'].lower():
            raise ValueError(f'round11:{rid}: SHA-256 mismatch')
        if row.get('bytes') and int(row['bytes']) != len(raw):
            raise ValueError(f'round11:{rid}: evidence bytes mismatch')
        if delta.get('bytes') and int(delta['bytes']) != len(raw):
            raise ValueError(f'round11:{rid}: image-delta bytes mismatch')
        if row.get('pixel_size') and row['pixel_size'].replace('x', '×') != f'{w}×{h}':
            raise ValueError(f'round11:{rid}: pixel_size mismatch {row["pixel_size"]} vs {w}x{h}')
        if delta.get('width') and int(delta['width']) != w:
            raise ValueError(f'round11:{rid}: image-delta width mismatch')
        if delta.get('height') and int(delta['height']) != h:
            raise ValueError(f'round11:{rid}: image-delta height mismatch')
        exp_dh = (row.get('sha_dhash') or '').lower()
        if exp_dh and exp_dh != dh64:
            raise ValueError(f'round11:{rid}: sha_dhash mismatch')
        if delta.get('dhash') and delta['dhash'].lower() != dh64:
            raise ValueError(f'round11:{rid}: image-delta dhash mismatch')
        if mr['embedded_sha256'] not in embedded_set:
            raise ValueError(f'round11:{rid}: embedded sha absent from report')
        raw_branch = (row.get('branch') or '').strip()
        branch = raw_branch if raw_branch in v2.BASE['branches'] else ''
        ra = rv.get('branch_attested', '')
        if branch == '':
            branch_match = 'yes' if ra in ('', '未归支系', '(未归支系)', '未逐图注明') else 'annotation_differs'
        elif ra == branch or ra.startswith(branch + '（') or ra.startswith(branch + '('):
            branch_match = 'yes'
        else:
            branch_match = 'annotation_differs'
        if branch_match != 'yes':
            branch_diffs.append(f'{rid}:{ra}')
        old_exact = sorted(v2.BASE['old_shas'].get(sha, ()))
        nearest_obs, nearest_thumb, hint = nearest_old(dh64, dh256)
        attr_comp = 'caption' if branch else ''
        kind_orig = row.get('kind', '')
        kind_comp = kind_orig
        view_orig = row.get('view', '')
        dedup_row = dedup_by_cid.get(cid, {})
        branch_dist[branch or '(未归支系)'] += 1
        kind_dist[kind_comp] += 1
        lrow = {k: '' for k in LEDGER_FIELDS}
        lrow.update(
            round=name, batch=name, ledger_class='formal_exchange', record_id=rid, cid=cid,
            family_id=row.get('family_id', ''), source_family=row.get('source_family', ''),
            source_url=row.get('source_url', ''), source_media_url=row.get('source_media_url', ''),
            original_path=rel(source_path), local_path=f'atlas-collection/{row["local_path"]}',
            branch=branch, review_branch_attested=ra, branch_match=branch_match,
            attribution_original=row.get('attribution', ''), attribution_comparable=attr_comp,
            kind_original=kind_orig, kind_comparable=kind_comp,
            view_original=view_orig, view_comparable=view_orig, status=row.get('status', 'research'),
            strict_delta=int(row.get('strict_delta') or 0),
            publishable_delta=int(row.get('publishable_delta') or 0), net_new_research_frame=1,
            sha256_declared=row.get('sha256', ''), sha256_recomputed=sha, sha_match='yes',
            sha_dhash_declared=exp_dh, dhash64_recomputed=dh64, dhash256_recomputed=dh256,
            dhash64_match=('yes' if exp_dh == dh64 else 'filled (declared blank)'),
            image_delta_dhash=delta.get('dhash', ''),
            image_delta_dhash_status=('match' if delta.get('dhash', '').lower() == dh64 else 'mismatch'),
            width=w, height=h, bytes=len(raw), pixel_size_declared=row.get('pixel_size', ''),
            report_original_sha256=mr['original_sha256'], report_embedded_sha256=mr['embedded_sha256'],
            report_embed_present='yes', report_embedded_match='yes',
            old_exact_sha_match='|'.join(old_exact), old_dhash64_nearest_distance=nearest_obs[0],
            old_nearest_dhash='|'.join(nearest_obs[2]), old_dhash256_thumb_nearest_distance=nearest_thumb[0],
            old_nearest_thumb_sha=nearest_thumb[1], dhash_hint_le6='yes' if hint else 'no',
            dedup_cid=cid, dedup_decision=dedup_row.get('decision', ''),
            prior_url=row.get('prior_url', ''), prior_hash=row.get('prior_hash', ''),
            prior_visual=row.get('prior_visual', ''), rights=row.get('rights', ''),
            person_or_object=row.get('person_or_object', ''), view=view_orig, parts=row.get('parts', ''),
            occasion=row.get('occasion', ''), caption=row.get('caption', ''), limits=row.get('limits', ''),
            age_attested=rv.get('age_attested', ''), gender_attested=rv.get('gender_attested', ''),
            marital_attested=rv.get('marital_attested', ''), review_include=rv.get('include', ''),
            review_decision=rv.get('decision', ''),
            matrix_entered='yes' if branch in v2.BASE['branches'] else 'no',
            matrix_note='' if branch in v2.BASE['branches'] else '未归支系：保留观察不入正式支系矩阵',
            notes=('atlas-collection@40b921f round11；review join exact；逐图重算 SHA/dHash/宽高并核报告嵌图'
                   + (f'；原branch={raw_branch}' if raw_branch != branch else '')).strip('；'),
            status_original=row.get('status', 'research'), applied_strict_delta=0,
            applied_publishable_delta=0, publishable_claim_note='')
        ledger.append(lrow)
        nraw = {
            'record_id': rid, 'source_url': row.get('source_url', ''),
            'source_family': row.get('source_family', ''), 'locator': row.get('locator', ''),
            'quote': row.get('quote', ''), 'branch': branch, 'locality': row.get('locality', ''),
            'era': row.get('era', ''), 'kind': kind_comp, 'sha256': sha,
            'local_path': row.get('local_path', ''), 'person_or_object': row.get('person_or_object', ''),
            'gender': row.get('gender', ''), 'age': row.get('age', ''),
            'marital_status': row.get('marital_status', ''), 'role': row.get('role', ''),
            'occasion': row.get('occasion', ''), 'parts': row.get('parts', ''),
            'view': view_orig, 'wear_state': row.get('wear_state', ''), 'rights': row.get('rights', ''),
            'status': 'research', 'limits': row.get('limits', ''),
            'attribution': attr_comp,
            'review_ref': (f'atlas-collection@40b921f:docs/{folder}/review.csv#{cid}' if branch else ''),
            'media_url': row.get('source_media_url', ''), 'caption': row.get('caption', ''),
            'age_band': '', 'cohort': '',
        }
        rec = v2.normalized(v2.exchange(nraw, v2.BASE['branches']),
                            f'exchange:{repo.name}:docs/{folder}/evidence.csv',
                            f'docs/{folder}/evidence.csv', scope='exchange')
        if branch and rec['branch'] != branch:
            raise ValueError(f'round11:{rid}: branch lost in comparable normalization')
        rec['asset_id'] = v2.identify(rec)
        rec['local_sha256'] = sha
        rec['view_id'] = rec['asset_id']
        rec['_round'] = name
        rec['_batch'] = name
        rec['_cid'] = cid
        rec['_original_attribution'] = row.get('attribution', '')
        rec['_original_kind'] = kind_orig
        norm_rows.append(rec)
    shas = [r['sha256_recomputed'] for r in ledger]
    dhashes = [r['dhash64_recomputed'] for r in ledger]
    return dict(
        name=name, repo_name='atlas-collection', commit=commit, folder=folder,
        ledger=ledger, normalized=norm_rows, evidence=evidence, review=review,
        sources=sources, literature=literature, branch_scope=branch_scope,
        search_log=search_log, dedup=dedup, image_delta=image_delta, report_map=report_map,
        unique_sha=len(set(shas)), unique_dhash64=len(set(dhashes)),
        dhash_collisions={k: v for k, v in Counter(dhashes).items() if v > 1},
        join_exact=exact_n, join_fallback=fallback, branch_annotation_diffs=len(branch_diffs),
        declared_counts=dict(evidence=len(evidence), image_delta=len(image_delta),
                             report_map=len(report_map), review=len(review), dedup=len(dedup),
                             literature=len(literature), sources=len(sources),
                             branch_scope=len(branch_scope), search_log=len(search_log),
                             people=len(people), expected_images=expected),
    )


def load_texts_r8b():
    name = 'texts-r8b'
    repo = TX
    commit = 'bd2f599'
    folder = 'atlas-texts-r8b'
    plates = committed_rows(repo, commit, folder, 'plates')
    review = committed_rows(repo, commit, folder, 'review')
    rmap = committed_rows(repo, commit, folder, 'report-image-map')
    lit = committed_rows(repo, commit, folder, 'literature', ext='tsv')
    sources = committed_rows(repo, commit, folder, 'sources')
    if not (len(plates) == len(rmap) == 4):
        raise ValueError('texts-r8b: unexpected plate/map count')
    report_path = repo / 'evidence/cache/atlas-texts-r8b/report/atlas-texts-r8b-report.html'
    embedded = v2.ReportImages(report_path).images
    if len(embedded) != 4 or Counter(v2.digest(x) for x in embedded) != Counter(r['embedded_sha256'] for r in rmap):
        raise ValueError('texts-r8b: report embedded hashes differ from map')
    embedded_set = {v2.digest(x) for x in embedded}
    map_by_id = {r['plate_id']: r for r in rmap}
    rev_by_plate = {r['plate_id']: r for r in review if r.get('plate_id')}
    if set(rev_by_plate) != {p['plate_id'] for p in plates}:
        raise ValueError('texts-r8b: review plate ids do not match plates')
    ledger, norm_rows, branch_diffs = [], [], []
    for p in plates:
        pid = p['plate_id']
        rv = rev_by_plate[pid]
        if rv.get('decision') != 'included-plate' or rv.get('include') != 'yes':
            raise ValueError(f'texts-r8b:{pid}: review is not included-plate')
        source_path = (repo / p['local_path']).resolve()
        if not source_path.is_file() or repo.resolve() not in source_path.parents:
            raise ValueError(f'texts-r8b:{pid}: missing original')
        raw = source_path.read_bytes()
        sha = v2.digest(raw)
        w, h, dh64, dh256 = image_meta(raw)
        if sha != p['sha256'].lower():
            raise ValueError(f'texts-r8b:{pid}: SHA mismatch')
        if dh64 != p['dhash'].lower():
            raise ValueError(f'texts-r8b:{pid}: dhash mismatch')
        if str(w) != p['width'] or str(h) != p['height'] or str(len(raw)) != p['bytes']:
            raise ValueError(f'texts-r8b:{pid}: dimensions/bytes mismatch')
        mr = map_by_id[pid]
        if mr['original_sha256'].lower() != sha or mr['embedded_sha256'] not in embedded_set:
            raise ValueError(f'texts-r8b:{pid}: report map mismatch')
        nearest_obs, nearest_thumb, hint = nearest_old(dh64, dh256)
        old_exact = sorted(v2.BASE['old_shas'].get(sha, ()))
        branch_scope = p.get('branch_scope', '')
        lrow = {k: '' for k in LEDGER_FIELDS}
        lrow.update(
            round=name, batch=name, ledger_class='formal_exchange_historical_plate',
            record_id=pid, cid=pid, family_id=p.get('family_id', ''), source_family=p.get('family_id', ''),
            source_url=p.get('source_page_url', ''), source_media_url=p.get('source_image_url', ''),
            original_path=rel(source_path), local_path=f'atlas-texts-r8/{p["local_path"]}',
            branch='', review_branch_attested=branch_scope, branch_match='yes',
            attribution_original='historical-plate', attribution_comparable='',
            kind_original=p.get('plate_type', 'historical-plate'), kind_comparable='illustration',
            view_original='', view_comparable='正面', status='research', strict_delta=0,
            publishable_delta=0, net_new_research_frame=1,
            sha256_declared=p['sha256'], sha256_recomputed=sha, sha_match='yes',
            sha_dhash_declared=p['dhash'], dhash64_recomputed=dh64, dhash256_recomputed=dh256,
            dhash64_match='yes', image_delta_dhash=p['dhash'], image_delta_dhash_status='match',
            width=w, height=h, bytes=len(raw), pixel_size_declared=f'{p["width"]}×{p["height"]}',
            report_original_sha256=mr['original_sha256'], report_embedded_sha256=mr['embedded_sha256'],
            report_embed_present='yes', report_embedded_match='yes',
            old_exact_sha_match='|'.join(old_exact), old_dhash64_nearest_distance=nearest_obs[0],
            old_nearest_dhash='|'.join(nearest_obs[2]), old_dhash256_thumb_nearest_distance=nearest_thumb[0],
            old_nearest_thumb_sha=nearest_thumb[1], dhash_hint_le6='yes' if hint else 'no',
            dedup_cid=pid, dedup_decision=p.get('dedup_status', ''), rights=p.get('rights', ''),
            person_or_object='historical plate', view='', parts=p.get('components', ''), occasion='',
            caption=p.get('caption_zh', ''), limits=p.get('limits', ''),
            age_attested=p.get('age_attested', ''), gender_attested=p.get('gender_attested', ''),
            marital_attested='', review_include=rv.get('include', ''),
            review_decision=rv.get('decision', ''), matrix_entered='no',
            matrix_note=f'历史图版跨府分类，不建立现代支系归属（原branch_scope={branch_scope}），保留观察不入正式支系矩阵',
            notes=(f'atlas-texts-r8@bd2f599 r8b补遗；plate_type={p.get("plate_type","")}；license_class={p.get("license_class","")}；'
                   '公有领域/CC-BY-NC历史图版仅内部研究；固定索引按空支系保留观察；不属于现代支系严格/可发布'),
            status_original='research', applied_strict_delta=0, applied_publishable_delta=0,
            publishable_claim_note='')
        ledger.append(lrow)
        raw_norm = {
            'record_id': pid, 'source_url': p.get('source_page_url', ''),
            'source_family': p.get('family_id', ''), 'locator': p.get('locator', ''),
            'quote': p.get('caption_original', ''), 'branch': '', 'locality': '',
            'era': p.get('year', ''), 'kind': 'illustration', 'sha256': sha,
            'local_path': p.get('local_path', ''), 'person_or_object': 'historical plate',
            'gender': p.get('gender_attested', ''), 'age': p.get('age_attested', ''),
            'marital_status': '', 'role': '', 'occasion': '', 'parts': p.get('components', ''),
            'view': '正面', 'wear_state': 'object', 'rights': p.get('rights', ''),
            'status': 'research', 'limits': p.get('limits', ''), 'attribution': '',
            'review_ref': '', 'media_url': p.get('source_image_url', ''),
            'caption': p.get('caption_zh', ''), 'age_band': '', 'cohort': ''}
        rec = v2.normalized(v2.exchange(raw_norm, v2.BASE['branches']),
                            'exchange:atlas-texts-r8:docs/atlas-texts-r8b/plates.csv',
                            'docs/atlas-texts-r8b/plates.csv', scope='exchange')
        rec['asset_id'] = v2.identify(rec)
        rec['local_sha256'] = sha
        rec['view_id'] = rec['asset_id']
        rec['_round'] = name
        rec['_batch'] = name
        rec['_original_kind'] = p.get('plate_type', 'historical-plate')
        norm_rows.append(rec)
    return dict(
        name=name, repo_name='atlas-texts-r8', commit=commit, folder=folder,
        ledger=ledger, normalized=norm_rows, evidence=[], review=review, sources=sources,
        literature=lit, branch_scope=[], search_log=[], dedup=[], image_delta=[],
        report_map=rmap, unique_sha=len({r['sha256_recomputed'] for r in ledger}),
        unique_dhash64=len({r['dhash64_recomputed'] for r in ledger}), dhash_collisions={},
        join_exact=4, join_fallback=0, branch_annotation_diffs=len(branch_diffs),
        declared_counts=dict(evidence=0, image_delta=0, report_map=len(rmap), review=len(review),
                             dedup=0, literature=len(lit), sources=len(sources), expected_images=4),
        license_classes=dict(Counter(p.get('license_class', '') for p in plates)),
        branch_scopes=dict(Counter(p.get('branch_scope', '') for p in plates)),
    )


def load_tier_a_supplement():
    name = 'tier-a-supplement'
    repo = AC7
    commit = '9c28c84'
    folder = 'atlas-tier-a-supplement'
    evidence = committed_rows(repo, commit, folder, 'evidence')
    rmap = committed_rows(repo, commit, folder, 'report-image-map')
    review = committed_rows(repo, commit, folder, 'review')
    dedup = committed_rows(repo, commit, folder, 'dedup')
    sources = committed_rows(repo, commit, folder, 'sources')
    literature = committed_rows(repo, commit, folder, 'literature')
    captions = committed_rows(repo, commit, folder, 'captions')
    search_log = committed_rows(repo, commit, folder, 'search-log')
    expected = 21
    if not (len(evidence) == len(rmap) == expected):
        raise ValueError('tier-a-supplement: unexpected evidence/report-map length')
    report_path = repo / 'build/atlas-tier-a-supplement/report/offline-report.html'
    embedded = v2.ReportImages(report_path).images
    if len(embedded) != expected:
        raise ValueError(f'tier-a-supplement: report images {len(embedded)} != {expected}')
    if Counter(v2.digest(x) for x in embedded) != Counter(r['embedded_sha256'] for r in rmap):
        raise ValueError('tier-a-supplement: report embedded hashes differ from report-image-map')
    embedded_set = {v2.digest(x) for x in embedded}
    map_by_id = {r['evidence_id']: r for r in rmap}
    source_map = {r['source_id']: r for r in sources}
    dedup_new = {r['evidence_id']: r for r in dedup if r.get('decision') == 'new'}
    ledger, norm_rows, branch_diffs = [], [], []
    dhash_match_n = 0
    dhash_source_match_n = 0
    branch_map_dist = Counter()
    theme_dist = Counter()
    for row in evidence:
        eid = row['evidence_id']
        source_path = (repo / row['local_path']).resolve()
        if not source_path.is_file() or repo.resolve() not in source_path.parents:
            raise ValueError(f'tier-a:{eid}: missing original {source_path}')
        raw = source_path.read_bytes()
        sha = v2.digest(raw)
        w, h, dh64, dh256 = image_meta(raw)
        mr = map_by_id[eid]
        if sha != row['sha256'].lower() or mr['original_sha256'].lower() != sha:
            raise ValueError(f'tier-a:{eid}: SHA mismatch')
        if str(w) != row['width'] or str(h) != row['height'] or len(raw) != int(row['bytes']):
            raise ValueError(f'tier-a:{eid}: dimensions/bytes mismatch')
        if int(mr['original_bytes']) != len(raw) or mr['width'] != str(w) or mr['height'] != str(h):
            raise ValueError(f'tier-a:{eid}: report-map original metadata mismatch')
        if mr['embedded_sha256'] not in embedded_set:
            raise ValueError(f'tier-a:{eid}: embedded sha absent from report')
        declared_dh = (row.get('dhash') or '').lower()
        dh_match = (dh64 == declared_dh)
        dhash_match_n += int(dh_match)
        if declared_dh and dhash_rgb_default(raw) == declared_dh:
            dhash_source_match_n += 1
        raw_branch = (row.get('branch_id') or '').strip()
        if raw_branch == 'jianchuan-baqiu':
            branch = 'jianchuan'
            map_note = ('原branch_id=jianchuan-baqiu（剑川·坝区，未注乡镇）不在35支系目录；'
                        '按县级语境映射jianchuan，不入金华A格')
        elif raw_branch in v2.BASE['branches']:
            branch = raw_branch
            map_note = ''
        else:
            branch = ''
            map_note = f'原branch_id={raw_branch}（未归支系/器物书版）；保留空支系观察，不入正式支系矩阵'
        branch_map_dist[raw_branch] += 1
        theme_dist[row.get('theme', '')] += 1
        is_obj = '器物' in (row.get('person_or_object') or '')
        kind_comp = 'exhibition' if is_obj else 'documentary'
        attr_comp = ('catalogue' if is_obj else 'caption') if branch else ''
        old_exact = sorted(v2.BASE['old_shas'].get(sha, ()))
        nearest_obs, nearest_thumb, hint = nearest_old(dh64, dh256)
        family = (source_map.get(row.get('source_id', ''), {}) or {}).get('family', row.get('source_id', ''))
        dedup_row = dedup_new.get(eid, {})
        note_bits = ['atlas-collection-r7@9c28c84 tier-a-supplement；逐图重算SHA/宽高并核报告嵌图']
        if map_note:
            note_bits.append(map_note)
        if not dh_match:
            note_bits.append(
                '声明dHash按源脚本RGB/9×8默认重采样算得，与固定索引L/LANCZOS dHash不同；'
                '固定索引按重算值并入并记录差异')
        lrow = {k: '' for k in LEDGER_FIELDS}
        lrow.update(
            round=name, batch=name, ledger_class='formal_exchange', record_id=eid, cid=eid,
            family_id=family, source_family=family,
            source_url=row.get('source_url', ''), source_media_url=row.get('media_url', ''),
            original_path=rel(source_path), local_path=f'atlas-collection-r7/{row["local_path"]}',
            branch=branch, review_branch_attested=raw_branch, branch_match='yes',
            attribution_original=row.get('branch_basis', ''), attribution_comparable=attr_comp,
            kind_original=row.get('evidence_tier', ''), kind_comparable=kind_comp,
            view_original=row.get('view', ''), view_comparable=row.get('view', ''),
            status='research', strict_delta=0, publishable_delta=0, net_new_research_frame=1,
            sha256_declared=row.get('sha256', ''), sha256_recomputed=sha, sha_match='yes',
            sha_dhash_declared=declared_dh, dhash64_recomputed=dh64, dhash256_recomputed=dh256,
            dhash64_match=('yes' if dh_match else 'no (source RGB/9×8 default-resample vs fixed-index L/LANCZOS)'),
            image_delta_dhash=declared_dh,
            image_delta_dhash_status=('match' if dh_match else 'algorithm_diff (source RGB/9×8 default-resample)'),
            width=w, height=h, bytes=len(raw),
            pixel_size_declared=f"{row['width']}×{row['height']}",
            report_original_sha256=mr['original_sha256'], report_embedded_sha256=mr['embedded_sha256'],
            report_embed_present='yes', report_embedded_match='yes',
            old_exact_sha_match='|'.join(old_exact), old_dhash64_nearest_distance=nearest_obs[0],
            old_nearest_dhash='|'.join(nearest_obs[2]), old_dhash256_thumb_nearest_distance=nearest_thumb[0],
            old_nearest_thumb_sha=nearest_thumb[1], dhash_hint_le6='yes' if hint else 'no',
            dedup_cid=eid, dedup_decision=dedup_row.get('decision', ''),
            rights=row.get('rights_status', ''),
            person_or_object=row.get('person_or_object', ''), view=row.get('view', ''),
            parts=row.get('parts_visible', ''), occasion=row.get('occasion', ''),
            caption=row.get('caption_original', ''), limits=row.get('limits', ''),
            age_attested=row.get('age', ''), gender_attested=row.get('gender', ''),
            marital_attested=row.get('marital_status', ''), review_include='yes',
            review_decision=row.get('decision', ''),
            matrix_entered='yes' if branch in v2.BASE['branches'] else 'no',
            matrix_note='' if branch in v2.BASE['branches'] else
                        '未归支系/器物书版：保留观察不入正式支系矩阵',
            notes='；'.join(note_bits),
            status_original='research', applied_strict_delta=0, applied_publishable_delta=0,
            publishable_claim_note='')
        ledger.append(lrow)
        nraw = {
            'record_id': eid, 'source_url': row.get('source_url', ''),
            'source_family': family,
            'locator': (row.get('source_title', '') + ' | ' + row.get('source_date', '')).strip(' |'),
            'quote': row.get('caption_original', '') or row.get('identity_basis', ''),
            'branch': branch, 'locality': row.get('locality', ''), 'era': '',
            'kind': kind_comp, 'sha256': sha, 'local_path': row.get('local_path', ''),
            'person_or_object': row.get('person_or_object', ''),
            'gender': row.get('gender', ''), 'age': row.get('age', ''),
            'marital_status': row.get('marital_status', ''), 'role': '',
            'occasion': row.get('occasion', ''), 'parts': row.get('parts_visible', ''),
            'view': row.get('view', ''), 'wear_state': 'object' if is_obj else 'worn',
            'rights': row.get('rights_status', ''), 'status': 'research',
            'limits': row.get('limits', ''), 'attribution': attr_comp,
            'review_ref': (f'atlas-collection-r7@9c28c84:docs/{folder}/evidence.csv#{eid}' if branch else ''),
            'media_url': row.get('media_url', ''), 'caption': row.get('caption_original', ''),
            'age_band': '', 'cohort': '',
        }
        rec = v2.normalized(v2.exchange(nraw, v2.BASE['branches']),
                            f'exchange:{repo.name}:docs/{folder}/evidence.csv',
                            f'docs/{folder}/evidence.csv', scope='exchange')
        if branch and rec['branch'] != branch:
            raise ValueError(f'tier-a:{eid}: branch lost in comparable normalization')
        rec['asset_id'] = v2.identify(rec)
        rec['local_sha256'] = sha
        rec['view_id'] = rec['asset_id']
        rec['_round'] = name
        rec['_batch'] = name
        rec['_original_attribution'] = row.get('branch_basis', '')
        rec['_original_kind'] = row.get('evidence_tier', '')
        norm_rows.append(rec)
    shas = [r['sha256_recomputed'] for r in ledger]
    dhashes = [r['dhash64_recomputed'] for r in ledger]
    new_caps = [c for c in captions if c.get('image_status') == 'new']
    old_caps = [c for c in captions if c.get('image_status') != 'new']
    return dict(
        name=name, repo_name='atlas-collection-r7', commit=commit, folder=folder,
        ledger=ledger, normalized=norm_rows, evidence=[], review=review, sources=sources,
        literature=literature, branch_scope=[], search_log=search_log, dedup=dedup,
        image_delta=[], report_map=rmap,
        unique_sha=len(set(shas)), unique_dhash64=len(set(dhashes)),
        dhash_collisions={k: v for k, v in Counter(dhashes).items() if v > 1},
        join_exact=0, join_fallback=0, branch_annotation_diffs=len(branch_diffs),
        declared_counts=dict(evidence=len(evidence), image_delta=0, report_map=len(rmap),
                             review=len(review), dedup=len(dedup), literature=len(literature),
                             sources=len(sources), captions=len(captions), search_log=len(search_log),
                             expected_images=expected),
        category_counts=dict(themes=dict(theme_dist), branches=dict(branch_map_dist)),
        dhash_checks=dict(declared_match_fixed=dhash_match_n,
                          declared_match_source_rgb=dhash_source_match_n,
                          fixed_algorithm_diffs=len(ledger) - dhash_match_n),
        caption_counts=dict(new=len(new_caps), old_english_supplement=len(old_caps)),
        dedup_decisions=dict(Counter(r.get('decision', '') for r in dedup)),
    )


def build_fixed_merge_v2b(base, v2_batches, new_batches):
    """Recompute fixed-index counts/matrix for v2 (cross-checked) and v2b (v2 + 3 batches)."""
    v2_norm = [rec for b in v2_batches for rec in b['normalized']]
    new_norm = [rec for b in new_batches for rec in b['normalized']]
    all_norm = v2_norm + new_norm

    def state(norm):
        combined = base['observations'] + norm
        counts = v2.count_material(combined)
        _, cells, gaps = v2.matrix(base['branches'], combined, base['parts'])
        cmap = {(r['branch'], r['axis'], r['value']): r for r in cells}
        return combined, counts, cells, gaps, cmap

    v2_combined, v2_counts, v2_cells, v2_gaps, v2_map = state(v2_norm)
    combined, counts, updated_cells, updated_gaps, new_map = state(all_norm)
    old_map = base['matrix']
    # Cross-check that the v2-only replay reproduces docs/atlas-index-v2/summary.json
    prior = json.loads((V2 / 'summary.json').read_text(encoding='utf-8'))
    pf = prior['fixed_index']
    v2_research_cells = sum(1 for v in v2_map.values() if int(v['research']) > 0)
    v2_strict_cells = sum(1 for v in v2_map.values() if int(v['strict']) > 0)
    v2_pub_cells = sum(1 for v in v2_map.values() if int(v['publishable']) > 0)
    v2_new_research = sorted(k for k, r in v2_map.items()
                             if int(r['research']) > 0 and (k not in old_map or int(old_map[k]['research']) == 0))
    v2_changed = sorted(k for k in old_map.keys() | v2_map.keys()
                        if (k in old_map) != (k in v2_map)
                        or any(int(old_map.get(k, {}).get(f, 0)) != int(v2_map.get(k, {}).get(f, 0))
                               for f in v2.COUNTS))
    v2_shas = Counter(r['sha256'].lower() for r in v2_norm if r['sha256'])
    v2_dh = Counter(lrow['dhash64_recomputed'] for b in v2_batches for lrow in b['ledger'])
    old_families = {r['source_family'] for r in base['observations'] if r['source_family']}
    v2_families = {r['source_family'] for r in v2_norm if r['source_family']}
    checks = [
        (len(v2_combined), pf['observations'], 'observations'),
        (v2_counts, pf['counts'], 'counts'),
        (len(v2_map), pf['matrix_cells'], 'matrix_cells'),
        (v2_research_cells, pf['research_cells_after'], 'research_cells_after'),
        (v2_strict_cells, pf['strict_cells_after'], 'strict_cells_after'),
        (v2_pub_cells, pf['publishable_cells_after'], 'publishable_cells_after'),
        (len(v2_gaps), pf['gap_cells'], 'gap_cells'),
        (len(v2_new_research), pf['new_research_cell_count'], 'new_research_cell_count'),
        (len(v2_changed), pf['changed_cell_count'], 'changed_cell_count'),
        (len(v2_shas), pf['unique_new_sha'], 'unique_new_sha'),
        (len(v2_dh), pf['unique_new_dhash'], 'unique_new_dhash'),
        (sum(1 for r in v2_norm if r['kind'] in v2.IMAGE_KINDS),
         pf['independent_picture_keys'] - base['run']['independent_picture_keys'], 'picture_keys'),
        (len(old_families | v2_families), pf['source_families_total'], 'source_families_total'),
        (len(v2_families - old_families), pf['new_source_families'], 'new_source_families'),
    ]
    for actual, expected, label in checks:
        if actual != expected:
            raise ValueError(f'v2 replay mismatch for {label}: {actual} != {expected}')
    v2_state = dict(counts=v2_counts, observations=len(v2_combined),
                    associations=len(base['evidence']) + len(v2_norm),
                    unique_assets=base['run']['unique_assets'] + len(v2_shas),
                    independent_units=base['run']['independent_units'] + len(v2_shas),
                    independent_picture_keys=base['run']['independent_picture_keys'] +
                    sum(1 for r in v2_norm if r['kind'] in v2.IMAGE_KINDS),
                    matrix_cells=len(v2_map), research_cells_after=v2_research_cells,
                    strict_cells_after=v2_strict_cells, publishable_cells_after=v2_pub_cells,
                    gap_cells=len(v2_gaps), new_research_cell_count=len(v2_new_research),
                    changed_cell_count=len(v2_changed), unique_new_sha=len(v2_shas),
                    unique_new_dhash=len(v2_dh), source_families_total=len(old_families | v2_families),
                    new_source_families=len(v2_families - old_families))
    # updated (v2 + new)
    all_shas = Counter(r['sha256'].lower() for r in all_norm if r['sha256'])
    new_shas = Counter(r['sha256'].lower() for r in new_norm if r['sha256'])
    all_dh = Counter(lrow['dhash64_recomputed'] for b in v2_batches + new_batches for lrow in b['ledger'])
    unique_new_sha = len(all_shas)
    old_hits = sum(1 for sha in all_shas if sha in base['old_shas'])
    v2_ledger_shas = {r['sha256_recomputed'].lower() for b in v2_batches for r in b['ledger']}
    new_vs_v2_sha_hits = sum(1 for sha in new_shas if sha in v2_ledger_shas)
    new_vs_base_sha_hits = sum(1 for sha in new_shas if sha in base['old_shas'])
    new_vs_v2_dhash_hits = [k for k, c in Counter(lrow['dhash64_recomputed'] for b in new_batches for lrow in b['ledger']).items()
                            if k in set(lrow['dhash64_recomputed'] for b in v2_batches for lrow in b['ledger'])]
    new_research = sorted(k for k, row in new_map.items()
                          if int(row['research']) > 0 and (k not in old_map or int(old_map[k]['research']) == 0))
    new_research_vs_v2 = sorted(k for k, row in new_map.items()
                                if int(row['research']) > 0 and (k not in v2_map or int(v2_map[k]['research']) == 0))
    changed = sorted(k for k in old_map.keys() | new_map.keys()
                     if (k in old_map) != (k in new_map)
                     or any(int(old_map.get(k, {}).get(f, 0)) != int(new_map.get(k, {}).get(f, 0))
                            for f in v2.COUNTS))
    changed_vs_v2 = sorted(k for k in v2_map.keys() | new_map.keys()
                           if (k in v2_map) != (k in new_map)
                           or any(int(v2_map.get(k, {}).get(f, 0)) != int(new_map.get(k, {}).get(f, 0))
                                  for f in v2.COUNTS))
    new_research_cells = Counter(k[0] for k in new_research)
    new_research_by_axis = Counter(k[1] for k in new_research)
    new_research_by_axis_vs_v2 = Counter(k[1] for k in new_research_vs_v2)
    new_research_by_branch_vs_v2 = Counter(k[0] for k in new_research_vs_v2)
    new_research_by_axis_v2 = Counter(k[1] for k in v2_new_research)
    # branch coverage update
    groups = defaultdict(list)
    groups_v2 = defaultdict(list)
    for row in combined:
        groups[row['branch']].append(row)
    for row in v2_combined:
        groups_v2[row['branch']].append(row)
    branch_rows = []
    for old in base['coverage']:
        b = old['branch']
        c = v2.count_material(groups[b])
        c2 = v2.count_material(groups_v2[b])
        branch_rows.append(dict(
            branch=b, name=old['name'], catalogue_level=old['catalogue_level'],
            baseline_research=int(old['research']), baseline_strict=int(old['strict']),
            baseline_candidate=int(old['candidate']), baseline_publishable=int(old['publishable']),
            v2_research=c2['research'], v2_strict=c2['strict'], v2_candidate=c2['candidate'],
            v2_publishable=c2['publishable'],
            updated_research=c['research'], updated_strict=c['strict'],
            updated_candidate=c['candidate'], updated_publishable=c['publishable'],
            strict_delta=c['strict'] - int(old['strict']),
            publishable_delta=c['publishable'] - int(old['publishable']),
            delta_research_vs_v2=c['research'] - c2['research'],
            new_research_cells=new_research_cells.get(b, 0),
            new_research_cells_vs_v2=new_research_by_branch_vs_v2.get(b, 0),
            baseline_research_cells=sum(1 for k, v in old_map.items()
                                        if k[0] == b and int(v['research']) > 0)))
    subset = [r for r in combined if r['branch'] == '']
    c = v2.count_material(subset)
    subset_v2 = [r for r in v2_combined if r['branch'] == '']
    c2 = v2.count_material(subset_v2)
    branch_rows.append(dict(
        branch='', name='（未归支系）', catalogue_level='',
        baseline_research=0, baseline_strict=0, baseline_candidate=0, baseline_publishable=0,
        v2_research=c2['research'], v2_strict=c2['strict'], v2_candidate=c2['candidate'],
        v2_publishable=c2['publishable'],
        updated_research=c['research'], updated_strict=c['strict'],
        updated_candidate=c['candidate'], updated_publishable=c['publishable'],
        strict_delta=0, publishable_delta=0,
        delta_research_vs_v2=c['research'] - c2['research'],
        new_research_cells=0, new_research_cells_vs_v2=0, baseline_research_cells=0))
    picture_keys_new = sum(1 for r in all_norm if r['kind'] in v2.IMAGE_KINDS)
    all_families = old_families | {r['source_family'] for r in all_norm if r['source_family']}
    new_families = {r['source_family'] for r in new_norm if r['source_family']}
    view_ids = {r.get('view_id') or r.get('asset_id') for r in combined}
    return dict(
        observations=len(combined), associations=len(base['evidence']) + len(all_norm),
        unique_assets=base['run']['unique_assets'] + unique_new_sha,
        independent_units=base['run']['independent_units'] + unique_new_sha,
        independent_picture_keys=base['run']['independent_picture_keys'] + picture_keys_new,
        counts=counts,
        matrix_cells=len(updated_cells), matrix_key_delta=len(set(new_map) - set(old_map)),
        baseline_matrix_cells=len(old_map),
        research_cells_before=sum(1 for v in old_map.values() if int(v['research']) > 0),
        research_cells_after=sum(1 for v in new_map.values() if int(v['research']) > 0),
        strict_cells_before=sum(1 for v in old_map.values() if int(v['strict']) > 0),
        strict_cells_after=sum(1 for v in new_map.values() if int(v['strict']) > 0),
        publishable_cells_before=sum(1 for v in old_map.values() if int(v['publishable']) > 0),
        publishable_cells_after=sum(1 for v in new_map.values() if int(v['publishable']) > 0),
        gap_cells=len(updated_gaps),
        new_research_cell_count=len(new_research), changed_cell_count=len(changed),
        new_research_by_axis=dict(new_research_by_axis),
        new_research_by_branch=dict(new_research_cells),
        branch_rows=branch_rows,
        source_families_total=len(all_families),
        new_source_families=len(all_families - old_families),
        new_families=len(new_families),
        normalized_count=len(all_norm), old_hits=old_hits,
        unique_new_sha=unique_new_sha, unique_new_dhash=len(all_dh),
        dhash_collisions={k: v for k, v in all_dh.items() if v > 1},
        combined_unique_view_ids=len(view_ids),
        new_picture_keys_new=picture_keys_new,
        # incremental vs v2
        prior_v2=v2_state,
        matrix_cells_delta_vs_v2=len(new_map) - len(v2_map),
        matrix_key_delta_vs_v2=len(set(new_map) - set(v2_map)),
        research_cells_delta_vs_v2=sum(1 for v in new_map.values() if int(v['research']) > 0) - v2_research_cells,
        strict_cells_delta_vs_v2=sum(1 for v in new_map.values() if int(v['strict']) > 0) - v2_strict_cells,
        publishable_cells_delta_vs_v2=sum(1 for v in new_map.values() if int(v['publishable']) > 0) - v2_pub_cells,
        new_research_cell_count_vs_v2=len(new_research_vs_v2),
        changed_cell_count_vs_v2=len(changed_vs_v2),
        new_research_by_axis_vs_v2=dict(new_research_by_axis_vs_v2),
        new_research_by_branch_vs_v2=dict(new_research_by_branch_vs_v2),
        new_research_by_axis_prior_v2=dict(new_research_by_axis_v2),
        new_batches_images=len(new_norm),
        new_batches_unique_sha=len(new_shas),
        new_batches_unique_dhash=len({lrow['dhash64_recomputed'] for b in new_batches for lrow in b['ledger']}),
        new_vs_base_sha_hits=new_vs_base_sha_hits,
        new_vs_v2_sha_hits=new_vs_v2_sha_hits,
        new_vs_v2_dhash_hits=new_vs_v2_dhash_hits,
        source_families_delta_vs_v2=len(all_families) - len(old_families | v2_families),
    )


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    # 1) readiness matrix / readiness-update (v2b copy, includes 3 new batches)
    import readiness_core
    readiness_core.main()
    readiness_data = json.loads((BUILD / 'readiness-data.json').read_text(encoding='utf-8'))

    # 2) fixed baseline + v2 loader module globals
    v2.BASE = v2.vr.load_baseline(EI / 'build/atlas-index-continuation', MAIN_ROOT)

    # 3) v2 batches (reuse v2 loaders verbatim)
    cfg3 = dict(round='round3', commit='d0790e5', dhash_commit='d0790e5d0348d26463cf20bee04b11c789f700eb',
                repo='atlas-collection', folder='atlas-collection-round3',
                cache='evidence/cache/atlas-collection-round3',
                report='report/atlas-collection-round3-report.html', expected_images=322, expected_cells=24)
    cfg4 = dict(round='round4', commit='c29304c', dhash_commit='c29304c1bf6f1825f46ae0aa14ca21f18e186e43',
                repo='atlas-collection', folder='atlas-collection-round4',
                cache='evidence/cache/atlas-collection-round4',
                report='report/atlas-collection-round4-report.html', expected_images=92, expected_cells=86)
    b3 = v2.vr.load_round(cfg3, ROOT_WS, v2.BASE)
    b4 = v2.vr.load_round(cfg4, ROOT_WS, v2.BASE)
    batches = []
    batches.append(dict(name='round3', repo_name='atlas-collection', commit='d0790e5',
                        folder='atlas-collection-round3', ledger=v2.base_ledger_from_r34(b3, 'atlas-collection', cfg3),
                        normalized=b3['normalized'], evidence=b3['evidence'], review=b3['review'],
                        sources=b3['sources'], literature=b3['literature'], branch_scope=b3['branch_scope'],
                        search_log=b3['search_log'], dedup=b3['dedup'], image_delta=b3['image_delta'],
                        report_map=b3['report_map'],
                        unique_sha=len({r['sha256_recomputed'] for r in b3['ledger']}),
                        unique_dhash64=len({r['dhash64_recomputed'] for r in b3['ledger']}),
                        dhash_collisions={}, join_exact=b3['join_exact'], join_fallback=b3['join_fallback'],
                        branch_annotation_diffs=0,
                        declared_counts=dict(evidence=len(b3['evidence']), image_delta=len(b3['image_delta']),
                                             report_map=len(b3['report_map']), review=len(b3['review']),
                                             dedup=len(b3['dedup']), literature=len(b3['literature']),
                                             sources=len(b3['sources']), expected_images=322, expected_cells=24)))
    batches.append(dict(name='round4', repo_name='atlas-collection', commit='c29304c',
                        folder='atlas-collection-round4', ledger=v2.base_ledger_from_r34(b4, 'atlas-collection', cfg4),
                        normalized=b4['normalized'], evidence=b4['evidence'], review=b4['review'],
                        sources=b4['sources'], literature=b4['literature'], branch_scope=b4['branch_scope'],
                        search_log=b4['search_log'], dedup=b4['dedup'], image_delta=b4['image_delta'],
                        report_map=b4['report_map'],
                        unique_sha=len({r['sha256_recomputed'] for r in b4['ledger']}),
                        unique_dhash64=len({r['dhash64_recomputed'] for r in b4['ledger']}),
                        dhash_collisions={}, join_exact=b4['join_exact'], join_fallback=b4['join_fallback'],
                        branch_annotation_diffs=0,
                        declared_counts=dict(evidence=len(b4['evidence']), image_delta=len(b4['image_delta']),
                                             report_map=len(b4['report_map']), review=len(b4['review']),
                                             dedup=len(b4['dedup']), literature=len(b4['literature']),
                                             sources=len(b4['sources']), expected_images=92, expected_cells=86)))
    specs = [
        ('round5', 'atlas-collection', '632fad5', 'atlas-collection-round5',
         'evidence/cache/atlas-collection-round5', 'report/atlas-collection-round5-report.html', 17,
         {'documentary': 'documentary', 'performance': 'festival-stage'}, {}, ''),
        ('round6', 'atlas-collection', '65a8234', 'atlas-collection-round6',
         'evidence/cache/atlas-collection-round6', 'report/atlas-collection-round6-report.html', 27,
         {'documentary': 'documentary'}, {}, ''),
        ('round7', 'atlas-collection-r7', '014cbb3', 'atlas-collection-round7',
         'evidence/cache/atlas-collection-round7', 'report/atlas-collection-round7-report.html', 34,
         {'museum-object': 'exhibition', 'exhibition': 'exhibition', 'documentary': 'documentary'},
         {'front-oblique': '斜侧', 'close-up': '特写', 'flat': '特写', 'flat-front': '特写', 'multiple': '正面'},
         'review branch_attested 多为中文/馆藏名称，非等值ID；以 evidence.branch（有效ID）并入矩阵并保留 review 原注'),
        ('round8', 'atlas-collection', '10e8d17', 'atlas-collection-round8',
         'evidence/cache/atlas-collection-round8', 'report/atlas-collection-round8-report.html', 94,
         {'documentary': 'documentary', 'object': 'exhibition'}, {}, ''),
        ('round9', 'atlas-collection', 'b819d1d', 'atlas-collection-round9',
         'evidence/cache/atlas-collection-round9', 'report/atlas-collection-round9-report.html', 84,
         {'documentary': 'documentary', 'object': 'exhibition'}, {},
         '声明唯一dHash 83/84（1对白底多视合成同版式碰撞），逐图重算复现并于台账标注'),
        ('round10', 'atlas-collection', 'f63e3d5', 'atlas-collection-round10',
         'evidence/cache/atlas-collection-round10', 'report/atlas-collection-round10-report.html', 49,
         {'documentary': 'documentary', 'object': 'exhibition'}, {}, ''),
        ('archive-r8', 'atlas-archive-r8', '24da994', 'atlas-collection-archive',
         'evidence/cache/atlas-collection-archive', 'report/atlas-collection-archive-report.html', 24,
         {'documentary': 'documentary'}, {}, 'Wayback公开存档原件；当前页/存档URL及时间列随safe text保留'),
    ]
    for sp in specs:
        batches.append(v2.load_exchange_batch(*sp))
    batches.append(v2.load_texts_r8())
    batches.append(v2.load_diannan_zhoucheng())
    batches.append(v2.load_binchuan_wase())
    batches.append(v2.load_overseas_r8())
    v2_batches = list(batches)

    # 4) new batches delivered after the v2 snapshot
    new_batches = [load_round11(), load_texts_r8b(), load_tier_a_supplement()]
    all_batches = v2_batches + new_batches

    # 5) auxiliary analyses (unchanged)
    zw = v2.load_zhoucheng_wedding()
    forms = v2.load_form_studies()

    # 6) fixed-index merge: cross-checked v2 state + v2b updated state
    fixed = build_fixed_merge_v2b(v2.BASE, v2_batches, new_batches)

    # 7) ledger output (formal merged images + auxiliary zhoucheng frames)
    ledger_rows = [r for b in all_batches for r in b['ledger']] + zw['ledger']
    for r in ledger_rows:
        if not r.get('status_original'):
            r['status_original'] = r.get('status', '')
        if r.get('applied_strict_delta') in ('', None):
            r['applied_strict_delta'] = r.get('strict_delta', 0)
        if r.get('applied_publishable_delta') in ('', None):
            r['applied_publishable_delta'] = r.get('publishable_delta', 0)
    with open(HERE / 'image-ledger.csv', 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=LEDGER_FIELDS, extrasaction='ignore')
        w.writeheader()
        for r in ledger_rows:
            w.writerow({k: r.get(k, '') for k in LEDGER_FIELDS})

    # 8) delivered / skipped / stop-point notes
    skipped = []
    r11_files = new_batches[0]['declared_counts']
    r8b_files = new_batches[1]['declared_counts']
    tier_files = new_batches[2]['declared_counts']
    r11_committed = bool(v2.vr.git(AC, 'ls-files', '--', 'docs/atlas-collection-round11').decode().strip())
    r8b_committed = bool(v2.vr.git(TX, 'ls-files', '--', 'docs/atlas-texts-r8b').decode().strip())
    tier_committed = bool(v2.vr.git(AC7, 'ls-files', '--', 'docs/atlas-tier-a-supplement').decode().strip())
    skipped.append(dict(
        batch='round11',
        status='delivered_committed_and_counted' if r11_committed else 'delivered_uncommitted',
        counted='yes_research_only_strict0_publishable0',
        reason=('atlas-collection@40b921f docs/atlas-collection-round11 已提交交付并纳入290图逐图核验；'
                '全部internal-only/无开放可分发许可/无肖像同意，严格净增0、可发布净增0；24幅未归支系保留观察不入正式支系矩阵'),
        evidence='git -C atlas-collection log -1; image-ledger.csv round11 rows', file_counts=r11_files))
    skipped.append(dict(
        batch='texts-r8b',
        status='delivered_committed_and_counted' if r8b_committed else 'delivered_uncommitted',
        counted='yes_research_only_publishable_0',
        reason=('atlas-texts-r8@bd2f599 docs/atlas-texts-r8b 已提交交付并纳入4图版逐图核验；'
                'P01-P03公有领域、P04原著PD但Bodleian数字影像CC BY-NC 4.0；均仅内部研究、缺publishable=yes+review_ref+admission，'
                '跨府历史图版不入现代支系严格/矩阵，严格净增0、可发布净增0'),
        evidence='git -C atlas-texts-r8 log -1; image-ledger.csv texts-r8b rows', file_counts=r8b_files))
    OV = ROOT_WS / 'atlas-overseas-r8'
    OV_HEAD_SHORT = v2.vr.git(OV, 'rev-parse', '--short', 'HEAD').decode().strip() if OV.exists() else ''
    ov_status = 'absent'
    ov_files = sorted((OV / 'docs/atlas-overseas-r8').glob('*')) if (OV / 'docs/atlas-overseas-r8').exists() else []
    if ov_files:
        git_status = v2.vr.git(OV, 'status', '--porcelain', '--', 'docs/atlas-overseas-r8').decode().strip()
        ov_status = 'untracked_uncommitted' if git_status.startswith('??') else 'committed_or_tracked'
        if ov_status == 'committed_or_tracked' and (OV / 'docs/atlas-overseas-r8/README.md').is_file():
            ov_status = 'committed_delivered_and_counted'
        ov_counts = {}
        try:
            ov_ev = read_csv(OV / 'docs/atlas-overseas-r8/evidence.csv')
            ov_img = read_csv(OV / 'docs/atlas-overseas-r8/image-delta.csv')
            ov_rev = read_csv(OV / 'docs/atlas-overseas-r8/review.csv')
            ov_pub = read_csv(OV / 'docs/atlas-overseas-r8/publishable-candidates.csv')
            ov_counts = dict(evidence=len(ov_ev), image_delta=len(ov_img), review=len(ov_rev),
                             publishable_candidates=len(ov_pub),
                             publishable_delta_claims=sum(1 for r in ov_ev if str(r.get('publishable_delta')) == '1'),
                             statuses=dict(Counter(r.get('status') for r in ov_ev)))
        except Exception as e:
            ov_counts = {'error': str(e)}
        if ov_status == 'committed_delivered_and_counted':
            skipped.append(dict(
                batch='overseas-r8', status=ov_status,
                counted='yes_images_but_publishable_claims_not_granted',
                reason=(f"docs/atlas-overseas-r8 已提交交付（HEAD {OV_HEAD_SHORT}）并纳入92图逐图核验；"
                        f"其 evidence 声明 {ov_counts.get('publishable_delta_claims', 0)} 条 publishable-candidate/publishable_delta=1，"
                        "按固定索引口径缺 publishable=yes+review_ref+admission，且29幅现代可辨识人像/肖像待核，故仅作为许可候选记录，不计为publishable"),
                evidence='git -C atlas-overseas-r8 log -1; image-ledger.csv overseas-r8 rows',
                file_counts=ov_counts))
        else:
            skipped.append(dict(batch='overseas-r8', status=ov_status, counted='no',
                                reason=('docs/atlas-overseas-r8 存在但 git status 为未跟踪(??)，按未提交批次注明不计；'
                                        f"且其 evidence 声明 {ov_counts.get('publishable_delta_claims', 0)} 条 publishable-candidate/publishable_delta=1，"
                                        "未经固定索引 rights/publishable=yes/review_ref 复核，不得直接计为可发布"),
                                evidence='git -C atlas-overseas-r8 status --porcelain -- docs/atlas-overseas-r8',
                                file_counts=ov_counts))
    else:
        skipped.append(dict(batch='overseas-r8', status='not_delivered', counted='no',
                            reason='atlas-overseas-r8/docs/atlas-overseas-r8 不存在', evidence='ls'))
    p1_dir = EI / 'docs/atlas-branch-history-p1'
    p1_ready = (p1_dir / 'README.md').is_file() and any(p1_dir.glob('literature*.tsv'))
    p1_tracked = bool(v2.vr.git(EI, 'ls-files', '--', 'docs/atlas-branch-history-p1').decode().strip())
    if p1_ready and p1_tracked:
        p1_status = 'delivered_committed'
    elif p1_ready:
        p1_status = 'delivered_untracked_uncommitted'
    elif p1_dir.exists():
        p1_status = 'in_progress_no_safe_texts'
    else:
        p1_status = 'not_delivered'
    p1_counts = {}
    if p1_ready:
        try:
            lit_p1 = read_csv(p1_dir / 'literature.tsv', delim='\t')
            rev_p1 = read_csv(p1_dir / 'review.csv')
            p1_counts = dict(literature_rows=len(lit_p1), review_rows=len(rev_p1),
                             readme_bytes=(p1_dir / 'README.md').stat().st_size)
        except Exception as e:
            p1_counts = {'error': str(e)}
    skipped.append(dict(
        batch='branch-history-p1', status=p1_status, counted='no',
        reason=('atlas-evidence-index/docs/atlas-branch-history-p1 安全文本已生成但 git 未跟踪（未提交），'
                '按“未提交批次注明不计”原则不并入统计，仅记录交付参考；其文献非影像，不改变矩阵/严格/可发布'
                if p1_status == 'delivered_untracked_uncommitted'
                else ('已提交交付，文献类无影像（40条文献/17复核）；不计影像矩阵，不改变严格/可发布'
                      if p1_status == 'delivered_committed'
                      else 'atlas-evidence-index/docs/atlas-branch-history-p1 缺 README.md 与 literature*.tsv 安全文本；按未交付注明不计')),
        evidence='git -C atlas-evidence-index ls-files -- docs/atlas-branch-history-p1; ls docs/atlas-branch-history-p1',
        file_counts=p1_counts))
    skipped.append(dict(
        batch='atlas-tier-a-supplement',
        status='delivered_committed_and_counted' if tier_committed else 'delivered_uncommitted',
        counted='yes_research_only_supplement_strict0_publishable0',
        reason=('atlas-collection-r7@9c28c84 docs/atlas-tier-a-supplement 已提交交付并纳入21图逐图核验；'
                f"含2视频封面/海报、1书版器物图、1拼图与17新闻/工艺/群像图；严格净增0、可发布净增0；"
                f"21幅声明dHash按源RGB/9×8默认重采样算得，与固定索引L/LANCZOS重算一致{new_batches[2]['dhash_checks']['declared_match_fixed']}/21，"
                f"{new_batches[2]['dhash_checks']['fixed_algorithm_diffs']}幅按固定索引重算值并入并标注差异；"
                "TAS-17原branch_id=jianchuan-baqiu按县级语境记jianchuan"),
        evidence='git -C atlas-collection-r7 log -1; image-ledger.csv tier-a-supplement rows', file_counts=tier_files))

    # in-batch skipped / excluded / stop-point items (explicitly not counted)
    r11_dedup = dict(Counter(r.get('decision', '') for r in new_batches[0]['dedup']))
    skipped.append(dict(
        batch='round11-in-batch-excluded',
        status='delivered_in_batch_skipped', counted='no',
        reason=(f"round11 dedup {len(new_batches[0]['dedup'])}候选：纳入290；旧库同图/同字节/旧索引67；"
                "候选内部重复5；范围/失效/占位排除137（观远占位/范围、乔崎9、赵渝7旧SHA、色影无忌8、林添福、搜狐59旧、新浪鹤庆婚礼62 GIF占位等）；"
                "排除候选均不重计、不混入净新或发布计数"),
        evidence='atlas-collection/docs/atlas-collection-round11/dedup.csv',
        file_counts=dict(dedup_decisions=r11_dedup)))
    r8b_review_dec = dict(Counter(r.get('decision', '') for r in new_batches[1]['review']))
    skipped.append(dict(
        batch='texts-r8b-stop-points',
        status='delivered_with_stop_points', counted='no',
        reason=('texts-r8b review 14行：4图版纳入；文字/文字页4；排除/止点6。未交付止点：NLC武英殿本《皇清職貢圖》阅读器未登录、'
                '《天啟滇志》未逐册定位白人条、哈佛燕京伯麟图说API 403、HathiTrust 403/超时、Fitzgerald 1941版权未过、'
                '苗蛮图/百苗图负向排查；均未计图版，不改变严格/可发布'),
        evidence='atlas-texts-r8/docs/atlas-texts-r8b/review.csv',
        file_counts=dict(review_decisions=r8b_review_dec)))
    skipped.append(dict(
        batch='tier-a-in-batch-excluded',
        status='delivered_in_batch_skipped', counted='no',
        reason=('tier-a dedup 109候选：new 21；old-near 34/old-duplicate 7旧图不重计；排除47'
                '（范围外40/图注图序歧义5/栏目海报1/视频快照1）；T1同场四视图/周城型采集地、T2凤凰帽原刊、'
                'T3金华严格四视图、T4头饰局部高清均未得；排除/旧图均不计净增或发布'),
        evidence='atlas-collection-r7/docs/atlas-tier-a-supplement/dedup.csv',
        file_counts=dict(dedup_decisions=new_batches[2]['dedup_decisions'])))

    # 9) literature / doc counts
    bh_entries = json.loads((EI / 'docs/atlas-branch-history/literature-entries.json').read_text(encoding='utf-8'))
    bh_entries = bh_entries.get('entries', bh_entries) if isinstance(bh_entries, dict) else bh_entries
    bh_rows = read_csv(EI / 'docs/atlas-branch-history/literature-by-branch.tsv', delim='\t')
    p0_lit = read_csv(EI / 'docs/atlas-branch-history-p0/literature.tsv', delim='\t')
    p0_review = read_csv(EI / 'docs/atlas-branch-history-p0/review.csv')
    geo = read_csv(AC7 / 'docs/atlas-geography-check/village-branch.tsv', delim='\t')
    geo_review = read_csv(AC7 / 'docs/atlas-geography-check/review.csv')
    attr_corr = read_csv(AC7 / 'docs/atlas-attribution-fix/corrections.tsv', delim='\t')
    attr_ev = read_csv(AC7 / 'docs/atlas-attribution-fix/evidence.csv')
    attr_review = read_csv(AC7 / 'docs/atlas-attribution-fix/review.csv')
    lit_counts = dict(branch_history_entries=len(bh_entries), branch_history_rows=len(bh_rows),
                      branch_history_direct=sum(1 for r in bh_rows if r.get('relation') == 'direct'),
                      branch_history_context=sum(1 for r in bh_rows if r.get('relation') != 'direct'),
                      p0_entries=len(p0_lit), p0_review_rows=len(p0_review),
                      texts_literature=0, texts_r8_literature=0, texts_r8b_literature=0,
                      round11_literature=0, tier_a_literature=0,
                      texts_plates=len(read_csv(TX / 'docs/atlas-texts-r8/plates.csv')),
                      texts_r8b_plates=len(new_batches[1]['ledger']),
                      rounds_literature=sum(len(b['literature']) for b in all_batches),
                      geography_items=len(geo), geography_review=len(geo_review),
                      attr_corrections=len(attr_corr), attr_evidence=len(attr_ev), attr_review=len(attr_review),
                      p1_entries=p1_counts.get('literature_rows', 0), p1_review_rows=p1_counts.get('review_rows', 0),
                      round11_branch_scope=len(new_batches[0]['branch_scope']),
                      round11_search_log=len(new_batches[0]['search_log']),
                      round11_review=len(new_batches[0]['review']), round11_dedup=len(new_batches[0]['dedup']),
                      texts_r8b_sources=len(new_batches[1]['sources']), texts_r8b_review=len(new_batches[1]['review']),
                      tier_a_sources=len(new_batches[2]['sources']), tier_a_review=len(new_batches[2]['review']),
                      tier_a_captions=new_batches[2]['declared_counts'].get('captions', 0),
                      tier_a_dedup=len(new_batches[2]['dedup']),
                      tier_a_search_log=len(new_batches[2]['search_log']))
    for b in all_batches:
        if b['name'] == 'texts-r8':
            lit_counts['texts_r8_literature'] = len(b['literature'])
            lit_counts['texts_literature'] = len(b['literature'])
        if b['name'] == 'texts-r8b':
            lit_counts['texts_r8b_literature'] = len(b['literature'])
        if b['name'] == 'round11':
            lit_counts['round11_literature'] = len(b['literature'])
        if b['name'] == 'tier-a-supplement':
            lit_counts['tier_a_literature'] = len(b['literature'])

    # 10) gate checklist stats from all formal merged rows (1218) in image-ledger
    formal_ledger = [r for r in ledger_rows if r['round'] != 'zhoucheng-wedding']
    total_new = len(formal_ledger)
    no_branch = sum(1 for r in formal_ledger if not (r.get('branch') or '').strip())
    kind_counter = Counter(r.get('kind_comparable', '') for r in formal_ledger)
    obj_kw = ['器物', '馆藏', '藏品', '展品', '人台', '离体', '部件', '绣片', '童帽', 'T恤', '布', '织', '鞋', '帽', '纸扎', '文献', '展柜', 'historical', 'plate']
    def is_person_like(r):
        po = r.get('person_or_object', '') or ''
        if r.get('kind_comparable') not in ('documentary', 'photo', 'wedding', 'festival-stage'):
            return False
        return not any(k in po for k in obj_kw)
    person_like = [r for r in formal_ledger if is_person_like(r)]
    miss_age = sum(1 for r in person_like if not (r.get('age_attested') or '').strip())
    miss_gender = sum(1 for r in person_like if not (r.get('gender_attested') or '').strip())
    miss_marital = sum(1 for r in person_like if not (r.get('marital_attested') or '').strip())
    back_count = sum(1 for r in formal_ledger if any(k in (r.get('view_original') or '') for k in ('背面', 'back', '背向', '侧后', '后向')))
    rights_counter = Counter(r.get('rights', '') for r in formal_ledger)
    redistrib = sum(1 for r in formal_ledger if (r.get('rights') or '') in ('public', 'redistributable'))
    strict_delta_sum = sum(int(r.get('applied_strict_delta') or 0) for r in formal_ledger)
    pub_delta_sum = sum(int(r.get('applied_publishable_delta') or 0) for r in formal_ledger)
    declared_pub_delta_sum = sum(int(r.get('publishable_delta') or 0) for r in formal_ledger)
    ov_license_candidates = sum(1 for r in formal_ledger if r.get('publishable_claim_note'))
    ov_redistrib = sum(1 for r in formal_ledger if r['round'] == 'overseas-r8' and r.get('rights') in ('public', 'redistributable'))
    new_formal_ledger = [r for r in formal_ledger if r['round'] in ('round11', 'texts-r8b', 'tier-a-supplement')]
    new_no_branch = sum(1 for r in new_formal_ledger if not (r.get('branch') or '').strip())
    new_kind_counter = Counter(r.get('kind_comparable', '') for r in new_formal_ledger)
    new_person_like = [r for r in new_formal_ledger if is_person_like(r)]
    new_rights_redistrib = sum(1 for r in new_formal_ledger if (r.get('rights') or '') in ('public', 'redistributable'))
    new_back_count = sum(1 for r in new_formal_ledger if any(k in (r.get('view_original') or '') for k in ('背面', 'back', '背向', '侧后', '后向')))
    gate_rows = [
        dict(gate='strict', code='S1', condition='独立照片逐图审核、status=strict与admission=strict-audited',
             rule_or_requirement='交换表严格需有效支系依据+kind=photo+review_ref+admission=strict-audited+URL/哈希',
             baseline_state='严格18（仅剑川金华试点）；可发布0',
             affected_records=total_new, total_scope=total_new,
             records_examples=(f'全部{total_new}张合并新图（v2 903 + round11 290 + texts-r8b 4 + tier-a 21）status=research；'
                               '无新strict审核记录；形制180件另列S7'),
             next_action='按金华逐图审核流程另立严格准入批次；研究复核不能直接升格',
             evidence_source='build/atlas-index-continuation coverage/matrix; image-ledger.csv; rounds evidence.status/review_ref',
             updated_state=f'严格18；净增{strict_delta_sum}'),
        dict(gate='strict', code='S2', condition='可追溯支系归属（branch+有效attribution+quote/review_ref）',
             rule_or_requirement='branch须为目录有效ID，attribution为verified/caption/field/catalogue之一，且有引文或复核位置',
             baseline_state='35支系均有研究线索；仅金华有严格记录',
             affected_records=no_branch, total_scope=total_new,
             records_examples=(f'新图未归支系{no_branch}/{total_new}（v2 309 + 本批 round11 24未归支系 + texts-r8b 4跨府历史图版空支系 + '
                               'tier-a 1未归支系/器物书版；另 tier-a TAS-17原jianchuan-baqiu按县级语境记jianchuan）；'
                               '其余按有效支系ID并入'),
             next_action='补采集村/支系原文或馆卡采集记录；未归支系保持空支系只入观察与总账，不入正式支系矩阵',
             evidence_source='image-ledger.csv branch/matrix_entered; review.branch_attested; texts-r8b README; attribution-fix',
             updated_state=f'未归支系新图{no_branch}；有形制器物180件branch_claim全空'),
        dict(gate='strict', code='S3', condition='片种与独立曝光确认（kind=photo/独立拍摄，不把馆藏卡/翻拍当严格照）',
             rule_or_requirement='严格交换记录须kind=photo；馆藏器物、文献页、翻拍、社区图记按研究/候选另记',
             baseline_state='基线严格18均来自金华试点独立实拍',
             affected_records=total_new - kind_counter.get('photo', 0), total_scope=total_new,
             records_examples='可比kind分布：' + '|'.join(f'{k}:{v}' for k, v in kind_counter.most_common()) +
                              '；本批 round11 290 photo（含张孝雷6为2×2四格展陈拼合、非独立单幅）、texts-r8b 4 historical illustration、tier-a 20 documentary+1 exhibition（含视频封面/海报2、拼图1、书版器物1）；馆藏/展陈/文献/历史图版均非严格',
             next_action='仅把可核独立实拍/可授权人物照另立严格审查；馆藏卡、翻拍与历史图版保持研究口径',
             evidence_source='image-ledger.csv kind_original/kind_comparable; form observations card/image fields',
             updated_state=f'可比kind=photo {kind_counter.get("photo", 0)}/{total_new}；严格净增0'),
        dict(gate='strict', code='S4', condition='逐图人物身份/年龄/性别/婚况原注与同人同套证据链',
             rule_or_requirement='同一条只凭明示证据入身份/年龄/婚姻格；不由外观或群像推个人',
             baseline_state='基线已有部分人物研究格；金华严格人物13/71',
             affected_records=len(person_like), total_scope=total_new,
             records_examples=(f'新图中人物/群像口径{len(person_like)}（启发式按kind+person_or_object排除器物/文献）；'
                               f'无age={miss_age}、无gender={miss_gender}、无marital={miss_marital}；'
                               'round11 290幅逐图无姓名/年龄/婚况/村籍原注（仅专辑/组照题名），tier-a 17工艺/群像图未绑定个人，texts-r8b历史图版不作个人身份；多数逐图无题注不绑定个人'),
             next_action='逐图补姓名/年龄/性别/婚况与同人同套正侧背原注；禁止以外观、馆卡用途词或群体叙述代个人身份；未成年人需监护人同意',
             evidence_source='rounds evidence/review; README审核边界; people.tsv; form card文字另列',
             updated_state=f'人物/群像口径{len(person_like)}；缺原注仍大'),
        dict(gate='strict', code='S5', condition='同人同套正/侧/背与多角度成套覆盖',
             rule_or_requirement='严格准入需同人同套可见多视角；老年、少年男、少女、婚礼双方、婚后等仍缺成套',
             baseline_state='基线缺同人同套侧背；L3多数支系0严格',
             affected_records=total_new, total_scope=total_new,
             records_examples=(f'新图view含背面/back/侧后={back_count}；round11张孝雷6幅为2×2四格正/背成对拼合（12组正背，无侧视、非同一人原注/非同套四视图）；'
                               'tier-a TAS-20为三河村背后群像、TAS-16为4拼图，均非同人同套四视图；r8/r9/r10/r11/tier-a均报告同人同套正/侧/背全身0；'
                               'zhoucheng-wedding同场正/背/侧后但非同套全件、非四视图；形制仅离体正反/多角度'),
             next_action='优先周城实婚新娘/新郎、甸南新娘、杨文焕/张岳芳/赵焕珍/段银开/杨艺华/施达、玄金花同人正侧背；补少年男/少女与监护人同意；张孝雷展陈未裁切单幅/侧视',
             evidence_source='image-ledger.csv view; r8/r9/r10/round11 README; zhoucheng-wedding figures.tsv; readiness-update.csv same_person_same_suit',
             updated_state=f'同人同套全套正/侧/背全身仍0；侧/背线索图{back_count}张'),
        dict(gate='strict', code='S6', condition='项目实拍配额与专业/技术门禁（101总张、71人物、30成衣/部件、实拍比例）',
             rule_or_requirement='沿用项目固定配额与原实拍比例；不因研究图增加而放宽',
             baseline_state='18/101照片（人物13/71、成衣部件5/30）；技术和专业配额FAIL；可发布0',
             affected_records=total_new, total_scope=total_new,
             records_examples='严格净增0；研究图增加不改变实拍配额；技术/专业配额与完整包仍未达标；可发布0',
             next_action='保留门禁；补人物背面与特写、年龄组覆盖、独立腰带、非鞋类部件及授权',
             evidence_source='docs/atlas-evidence-index.md; build/atlas-index-continuation jinhua-gates.txt; qc/rules/G1.5*.yaml',
             updated_state='严格18/101；人物13/71；成衣部件5/30；技术/专业配额FAIL'),
        dict(gate='strict', code='S7', condition='局部形制研究对象正式入索引前置（180件馆藏器物）',
             rule_or_requirement='形制研究仅内部观察索引；正式矩阵/支系/规格需另开流程',
             baseline_state='r3起10件；r3b-r3g+garment 128件；本次r3h补至180件（辅仁177+AF-120/121/122 3）',
             affected_records=forms['total']['images'], total_scope=forms['total']['items'],
             records_examples=(f"形制研究{forms['total']['items']}件/{forms['total']['images']}原照/"
                               f"{forms['total']['observations']}观察/{forms['total']['boxes']}像素框；"
                               f"research cells {forms['total']['cells']}；branch_claim非空0；正式矩阵/严格/可发布增量0；三批新交付未新增形制研究层"),
             next_action='补原征集卡、采集村、带尺标同平面正背、解扣/内面/衬里近照与授权后另走正式准入',
             evidence_source='atlas-form-pilot/docs/atlas-furen-form-r3..r3h/observations.json; atlas-garment-study/observations.json',
             updated_state='180件/260原照；branch_claim=0；正式矩阵增量0'),
        dict(gate='publishable', code='P1', condition='影像再分发许可（rights=public/redistributable）',
             rule_or_requirement='发布资格需经复核的权利结论；填rights=public/redistributable',
             baseline_state='基线可发布0；金华18张严格亦缺授权',
             affected_records=total_new - redistrib, total_scope=total_new,
             records_examples=('新图rights分布：' + '|'.join(f'{k or "空"}:{v}' for k, v in rights_counter.most_common(8)) +
                               '；texts-r8b P01-P03公有领域/P04原著PD但数字影像CC BY-NC 4.0，均仅内部研究、声明publishable=0；'
                               'overseas-r8 81幅license_class=redistributable含80许可候选(29现代人像待肖像复核)+1弱出处研究；'
                               'round11 290与tier-a 21均internal-only/未见开放许可'),
             next_action='逐图取得公开/可再分发书面或页面明示许可并留复核引用；未获许可不上传、不推送',
             evidence_source='image-ledger.csv rights; texts-r8b README; overseas-r8 skipped note; baseline gate-checklist',
             updated_state=f'可发布0；新图rights=public/redistributable {redistrib}/{total_new}（全部来自overseas-r8许可候选，缺publishable=yes/review_ref/肖像复核）；本批新增0'),
        dict(gate='publishable', code='P2', condition='人物肖像同意/人格权清理',
             rule_or_requirement='人物照需同意或公开授权；器物照不适用肖像但仍需影像许可',
             baseline_state='基线可发布0；金华人物照同样缺同意',
             affected_records=len(person_like), total_scope=total_new,
             records_examples=(f'新图人物/群像口径{len(person_like)}（本批新增{len(new_person_like)}）；'
                               'README均标人物照无肖像同意/未成年需监护人同意；round11观远/张孝雷等人物照无肖像同意；'
                               'tier-a含未具名织布奶奶/培训现场群像/海报人物，未获肖像同意；器物/局部不适用肖像但仍缺影像许可'),
             next_action='取得肖像同意或改为不识别个人/仅器物图；儿童少年需监护人同意',
             evidence_source='rounds README/review/people.tsv; image-ledger rights/person_or_object',
             updated_state=f'肖像同意0；人物口径{len(person_like)}'),
        dict(gate='publishable', code='P3', condition='publishable=yes及权利复核引用review_ref',
             rule_or_requirement='发布资格需要经复核的权利与肖像结论，填publishable=yes和审核引用',
             baseline_state='基线发布0/18严格',
             affected_records=total_new, total_scope=total_new,
             records_examples=(f'new strict_delta合计{strict_delta_sum}、publishable_delta合计{pub_delta_sum}；未创建任何发布审核记录；'
                               'overseas-r8已提交92图声明80条publishable-candidate/publishable_delta=1但缺publishable=yes+review_ref+admission且29现代人像肖像待核，应用publishable_delta=0；'
                               'round11/texts-r8b/tier-a均声明strict=0/publishable=0，不因公有领域或可公开读取而自动计发布'),
             next_action='待权利/肖像/审核链齐备后另建发布审核表并复核；不得以批内status或publishable_delta自认发布',
             evidence_source='image-ledger.csv strict_delta/publishable_delta; baseline run.json',
             updated_state='publishable=yes 0；可发布0'),
        dict(gate='publishable', code='P4', condition='第三方内容链与高清原件授权（水印/预览/社区帖/翻拍/历史扫描/媒体供图）',
             rule_or_requirement='馆藏预览、社区帖、画册页翻拍、历史扫描、媒体/通讯员供图均需核原始权利链',
             baseline_state='基线可发布0；来源链未核',
             affected_records=total_new, total_scope=total_new,
             records_examples=('r7馆藏图水印/无馆藏号0/34；r3辅仁254原照与r3h 52单照带馆方水印；r5画册页翻拍13；'
                               'round11观远269幅带GUAN YUAN SHE YING水印、张孝雷展陈2×2拼合翻拍展品、博客/媒体转载页未见开放许可；'
                               'tier-a含视频封面/海报2、拼图1、书版翻拍1、新闻/政务转载页5来源；'
                               'texts-r8b P01-P03公有领域扫描经Commons/BnF/IA、P04 Bodleian CC BY-NC 4.0需署名非商业；'
                               'archive Wayback存档；r9/r10/tier-a 48小时预览/JS壳/验证页/登录墙止点仍存；overseas 80许可候选含28-29现代人像需肖像或ghost化'),
             next_action='按来源族逐项核授权链与原件；公开页/存档页/公有领域扫描不自动等同再分发许可',
             evidence_source='rounds sources/limits/verification; texts/archive/round11/tier-a README; image-ledger source_url/limits',
             updated_state=f'可发布0；新图{total_new}全部缺可分发/肖像复核'),
        dict(gate='publishable', code='P5', condition='基线金华18严格照片与完整包发布门禁',
             rule_or_requirement='严格照18张可发布仍0；完整包/授权/肖像缺口未解',
             baseline_state='可发布0/18；完整包未达标',
             affected_records=18, total_scope=18,
             records_examples='金华18张严格人物/部件照仍缺授权与肖像结论；tier-a新增金华工艺/教学与三河村群体图13+4幅仍非严格、无授权/肖像；研究图不改变完整包门禁',
             next_action='先补金华已严格18张授权与肖像；再走发布审核',
             evidence_source='docs/atlas-evidence-index.md; build/atlas-index-continuation coverage; atlas-collection-r7/docs/atlas-tier-a-supplement/README.md',
             updated_state='可发布0/18；完整包未达标'),
    ]
    with open(HERE / 'gate-checklist.csv', 'w', encoding='utf-8', newline='') as fh:
        fields = list(gate_rows[0].keys())
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        w.writerows(gate_rows)

    new_batch_details = {
        'round11': dict(declared_counts=r11_files, unique_sha=new_batches[0]['unique_sha'],
                        unique_dhash64=new_batches[0]['unique_dhash64'],
                        dhash_collisions=len(new_batches[0]['dhash_collisions']),
                        join_exact=new_batches[0]['join_exact'], join_fallback=new_batches[0]['join_fallback'],
                        branch_annotation_diffs=new_batches[0]['branch_annotation_diffs'],
                        branch_distribution=dict(Counter(r['branch'] or '(未归支系)' for r in new_batches[0]['ledger'])),
                        kind_distribution=dict(Counter(r['kind_comparable'] for r in new_batches[0]['ledger'])),
                        dedup_decisions=dict(Counter(r.get('decision', '') for r in new_batches[0]['dedup'])),
                        review_include=dict(Counter(r.get('include', '') for r in new_batches[0]['review'])),
                        report_embedded=290),
        'texts-r8b': dict(declared_counts=r8b_files, unique_sha=new_batches[1]['unique_sha'],
                          unique_dhash64=new_batches[1]['unique_dhash64'],
                          dhash_collisions=len(new_batches[1]['dhash_collisions']),
                          join_exact=new_batches[1]['join_exact'], join_fallback=new_batches[1]['join_fallback'],
                          branch_annotation_diffs=new_batches[1]['branch_annotation_diffs'],
                          license_classes=new_batches[1]['license_classes'],
                          branch_scopes=new_batches[1]['branch_scopes'],
                          review_decisions=dict(Counter(r.get('decision', '') for r in new_batches[1]['review'])),
                          report_embedded=4),
        'tier-a-supplement': dict(declared_counts=tier_files, unique_sha=new_batches[2]['unique_sha'],
                                  unique_dhash64=new_batches[2]['unique_dhash64'],
                                  dhash_collisions=len(new_batches[2]['dhash_collisions']),
                                  join_exact=new_batches[2]['join_exact'], join_fallback=new_batches[2]['join_fallback'],
                                  branch_annotation_diffs=new_batches[2]['branch_annotation_diffs'],
                                  category_counts=new_batches[2]['category_counts'],
                                  dhash_checks=new_batches[2]['dhash_checks'],
                                  caption_counts=new_batches[2]['caption_counts'],
                                  dedup_decisions=new_batches[2]['dedup_decisions'],
                                  report_embedded=21),
    }
    verified = dict(
        ledger_rows=ledger_rows,
        batches=[{k: v for k, v in b.items() if k not in ('ledger', 'normalized', 'evidence', 'review', 'sources', 'literature', 'branch_scope', 'search_log', 'dedup', 'image_delta', 'report_map')}
                 for b in all_batches],
        batch_counts={b['name']: dict(images=len(b['ledger']), unique_sha=b['unique_sha'],
                                      unique_dhash64=b['unique_dhash64'],
                                      dhash_collisions=len(b['dhash_collisions']),
                                      join_exact=b['join_exact'], join_fallback=b['join_fallback'],
                                      branch_annotation_diffs=b['branch_annotation_diffs'],
                                      literature=len(b['literature']), sources=len(b['sources']))
                      for b in all_batches},
        new_batch_details=new_batch_details,
        fixed=fixed, skipped=skipped, literature=lit_counts,
        forms=forms,
        zhoucheng_wedding=dict(files_checked=zw['files_checked'], errors=zw['errors'],
                               status_counts=zw['status_counts'], net_frames=zw['net_frames'],
                               target_research=zw['target_research'],
                               strict_sum=zw['strict_sum'], publishable_sum=zw['publishable_sum']),
        readiness={k: v for k, v in readiness_data.items() if k not in ('form_items', 'branch_summary')},
        readiness_branch_summary=readiness_data['branch_summary'],
        gate_stats=dict(total_new=total_new, no_branch=no_branch, kind_counter=dict(kind_counter),
                        person_like=len(person_like), miss_age=miss_age, miss_gender=miss_gender,
                        miss_marital=miss_marital, back_count=back_count,
                        rights_counter=dict(rights_counter), redistributable=redistrib,
                        strict_delta_sum=strict_delta_sum, publishable_delta_sum=pub_delta_sum,
                        declared_publishable_delta_sum=declared_pub_delta_sum,
                        overseas_license_candidates=ov_license_candidates,
                        overseas_redistributable=ov_redistrib,
                        new_total=len(new_formal_ledger), new_no_branch=new_no_branch,
                        new_kind_counter=dict(new_kind_counter), new_person_like=len(new_person_like),
                        new_redistributable=new_rights_redistrib, new_back_count=new_back_count),
    )
    (BUILD / 'verification-data.json').write_text(json.dumps(verified, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('ledger rows', len(ledger_rows), 'formal batches', len(all_batches), 'fixed counts', fixed['counts'])
    print('matrix cells', fixed['matrix_cells'], 'research cells', fixed['research_cells_before'], '->', fixed['research_cells_after'],
          'strict cells', fixed['strict_cells_after'], 'new research cells vs base', fixed['new_research_cell_count'],
          'vs v2', fixed['new_research_cell_count_vs_v2'])
    print('v2 prior check OK:', fixed['prior_v2'])
    print('delta vs v2:', {k: fixed[k] for k in ('matrix_cells_delta_vs_v2', 'research_cells_delta_vs_v2',
                                                 'strict_cells_delta_vs_v2', 'publishable_cells_delta_vs_v2',
                                                 'new_vs_base_sha_hits', 'new_vs_v2_sha_hits')})
    print('forms total', forms['total'], 'errors', len(forms['errors']))
    print('skipped', [(s['batch'], s['status'], s['counted']) for s in skipped])


if __name__ == '__main__':
    main()
