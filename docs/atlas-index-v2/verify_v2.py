# -*- coding: utf-8 -*-
"""Atlas index v2: independent verification + merge across delivered batches.

Read-only inputs:
  * atlas-evidence-index/build/atlas-index-continuation (fixed baseline 2bbfd4e/7c31ab4)
  * atlas-collection rounds 3-10; atlas-collection-r7 round7
  * atlas-archive-r8 docs/atlas-collection-archive
  * atlas-texts-r8 docs/atlas-texts-r8
  * atlas-form-pilot docs/atlas-diannan-zhoucheng, atlas-zhoucheng-wedding, forms r3-r3h, garment-study
  * atlas-evidence-index docs/atlas-branch-history, branch-history-p0
  * atlas-collection-r7 docs/atlas-geography-check, attribution-fix, draw-readiness
Uncommitted / undelivered batches are recorded but not counted.

Writes safe texts under docs/atlas-index-v2/ and local build data under build/atlas-index-v2/.
"""
import csv, io, json, re, sys, hashlib
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT_WS = HERE.parents[2]
ATLAS_ROOT = ROOT_WS.parent
EI = ROOT_WS / 'atlas-evidence-index'
AC = ROOT_WS / 'atlas-collection'
AC7 = ROOT_WS / 'atlas-collection-r7'
AR = ROOT_WS / 'atlas-archive-r8'
TX = ROOT_WS / 'atlas-texts-r8'
FP = ROOT_WS / 'atlas-form-pilot'
OV = ROOT_WS / 'atlas-overseas-r8'
BUILD = ROOT_WS / 'atlas-index-r2/build/atlas-index-v2'
MAIN_ROOT = Path('/Users/louis/project/march-dali-costume')

sys.path.insert(0, str(EI / 'system/tools/atlas_index'))
import verify_rounds as vr
from build import count_material, matrix, COUNTS, AXES, dhash, identify
from inputs import IMAGE_KINDS, digest, rows, exchange, normalized
from verify_continuation import ReportImages

Image.MAX_IMAGE_PIXELS = None

LEDGER_FIELDS = ['round', 'batch', 'ledger_class', 'record_id', 'cid', 'family_id', 'source_family',
    'source_url', 'source_media_url', 'original_path', 'local_path', 'branch', 'review_branch_attested',
    'branch_match', 'attribution_original', 'attribution_comparable', 'kind_original', 'kind_comparable',
    'view_original', 'view_comparable', 'status', 'strict_delta', 'publishable_delta',
    'net_new_research_frame', 'sha256_declared', 'sha256_recomputed', 'sha_match', 'sha_dhash_declared',
    'dhash64_recomputed', 'dhash256_recomputed', 'dhash64_match', 'image_delta_dhash',
    'image_delta_dhash_status', 'width', 'height', 'bytes', 'pixel_size_declared', 'report_original_sha256',
    'report_embedded_sha256', 'report_embed_present', 'report_embedded_match', 'old_exact_sha_match',
    'old_dhash64_nearest_distance', 'old_nearest_dhash', 'old_dhash256_thumb_nearest_distance',
    'old_nearest_thumb_sha', 'dhash_hint_le6', 'dedup_cid', 'dedup_decision', 'prior_url', 'prior_hash',
    'prior_visual', 'rights', 'person_or_object', 'view', 'parts', 'occasion', 'caption', 'limits',
    'age_attested', 'gender_attested', 'marital_attested', 'review_include', 'review_decision',
    'matrix_entered', 'matrix_note', 'notes', 'status_original', 'applied_strict_delta',
    'applied_publishable_delta', 'publishable_claim_note']


def read_csv(path, delim=','):
    with open(path, encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh, delimiter=delim))


def rel(p):
    try:
        return str(Path(p).resolve().relative_to(ROOT_WS))
    except Exception:
        return str(p)


def sha_of(path):
    return digest(Path(path).read_bytes())


def image_meta(raw):
    with Image.open(io.BytesIO(raw)) as im:
        im.load()
        w, h = im.size
    return w, h, dhash(io.BytesIO(raw)), dhash(io.BytesIO(raw), 16)


def nearest_old(base, dh64, dh256):
    nearest_obs = min(((vr.ham(dh64, value), value, sorted(ids))
                       for value, ids in base['old_dhash'].items()), default=(99, '', []))
    nearest_thumb = sorted(
        (min(vr.ham(dh64, short) * 4, vr.ham(dh256, long)), stem)
        for stem, short, long in base['thumb_hashes'])[:1]
    nt = nearest_thumb[0] if nearest_thumb else (999, '')
    hint = nt[0] <= 6 or nearest_obs[0] <= 6
    return nearest_obs, nt, hint


def base_ledger_from_r34(batch, repo_name, config):
    out = []
    for r in batch['ledger']:
        row = {k: r.get(k, '') for k in LEDGER_FIELDS}
        row.update(round=config['round'], batch=config['round'], ledger_class='formal_exchange',
                   original_path=f"{repo_name}/{r['local_path']}", local_path=f"{repo_name}/{r['local_path']}",
                   branch_match='yes', report_embedded_match='yes' if r['report_embed_present'] == 'yes' else 'no',
                   review_include='yes', review_decision='new-research',
                   matrix_entered='yes' if r['branch'] in BASE['branches'] else 'no',
                   matrix_note='' if r['branch'] in BASE['branches'] else '未归支系：保留观察不入正式支系矩阵',
                   notes=('r3/r4固定索引原始核验；' + (f"review join fallback={batch['join_fallback']}" if batch['join_fallback'] else '')),
                   status_original=r['status'], applied_strict_delta=r['strict_delta'],
                   applied_publishable_delta=r['publishable_delta'], publishable_claim_note='')
        out.append(row)
    return out


def load_exchange_batch(name, repo_name, commit, folder, cache_rel, report_rel, expected_images,
                        kind_map, view_alias, extra_note='', expected_cells=None):
    repo = ROOT_WS / repo_name
    def committed(fname, ext='csv'):
        raw = vr.git(repo, 'show', f'{commit}:docs/{folder}/{fname}.{ext}')
        return rows(raw)
    evidence = committed('evidence')
    image_delta = committed('image-delta')
    report_map = committed('report-image-map')
    review = committed('review')
    dedup = committed('dedup') if (repo / f'docs/{folder}/dedup.csv').exists() else []
    sources = committed('sources') if (repo / f'docs/{folder}/sources.csv').exists() else []
    literature = committed('literature') if (repo / f'docs/{folder}/literature.csv').exists() else []
    branch_scope = committed('branch-scope') if (repo / f'docs/{folder}/branch-scope.csv').exists() else []
    try:
        search_log = committed('search-log')
    except Exception:
        search_log = []
    if not (len(evidence) == len(image_delta) == len(report_map) == expected_images):
        raise ValueError(f'{name}: unexpected evidence/image-delta/report-map length '
                         f'{len(evidence)}/{len(image_delta)}/{len(report_map)} vs {expected_images}')
    review_by_rid, exact_n, fallback = vr.join_reviews(evidence, review)
    cache = (repo / cache_rel).resolve()
    report_path = cache / report_rel
    embedded = ReportImages(report_path).images
    if len(embedded) != expected_images:
        raise ValueError(f'{name}: report images {len(embedded)} != {expected_images}')
    embedded_counter = Counter(digest(raw) for raw in embedded)
    map_counter = Counter(r['embedded_sha256'] for r in report_map)
    if embedded_counter != map_counter:
        raise ValueError(f'{name}: report embedded hashes differ from report-image-map')
    embedded_set = set(embedded_counter)
    map_by_rid = {r['record_id']: r for r in report_map}
    delta_by_rid = {r['record_id']: r for r in image_delta}
    dedup_by_cid = {r['cid']: r for r in dedup}
    ledger, norm_rows, errors, branch_diffs = [], [], [], []
    for row in evidence:
        rid = row['record_id']
        cid = review_by_rid[rid]['cid']
        rv = review_by_rid[rid]
        source_path = (repo / row['local_path']).resolve()
        if not source_path.is_file() or repo.resolve() not in source_path.parents:
            raise ValueError(f'{name}:{rid}: missing original {source_path}')
        raw = source_path.read_bytes()
        sha = digest(raw)
        w, h, dh64, dh256 = image_meta(raw)
        delta = delta_by_rid[rid]
        map_row = map_by_rid[rid]
        # declared hash / dHash / dimensions / bytes checks
        if sha != row['sha256'].lower() or sha != delta['sha256'].lower() or sha != map_row['original_sha256'].lower():
            raise ValueError(f'{name}:{rid}: SHA-256 mismatch')
        if row.get('bytes') and int(row['bytes']) != len(raw):
            raise ValueError(f'{name}:{rid}: evidence bytes mismatch')
        if delta.get('bytes') and int(delta['bytes']) != len(raw):
            raise ValueError(f'{name}:{rid}: image-delta bytes mismatch')
        if row.get('pixel_size') and row['pixel_size'].replace('x', '×') != f'{w}×{h}':
            raise ValueError(f'{name}:{rid}: pixel_size mismatch {row["pixel_size"]} vs {w}x{h}')
        if delta.get('width') and int(delta['width']) != w:
            raise ValueError(f'{name}:{rid}: image-delta width mismatch')
        if delta.get('height') and int(delta['height']) != h:
            raise ValueError(f'{name}:{rid}: image-delta height mismatch')
        exp_dh = (row.get('sha_dhash') or '').lower()
        if exp_dh and exp_dh != dh64:
            raise ValueError(f'{name}:{rid}: sha_dhash mismatch')
        if delta.get('dhash') and delta['dhash'].lower() != dh64:
            raise ValueError(f'{name}:{rid}: image-delta dhash mismatch')
        if map_row['embedded_sha256'] not in embedded_set:
            raise ValueError(f'{name}:{rid}: embedded sha absent from report')
        # review / branch
        ra = rv.get('branch_attested', '')
        branch = (row.get('branch') or '').strip()
        if branch == '':
            branch_match = 'yes' if ra in ('', '未归支系') else 'annotation_differs'
        elif ra == branch or ra.startswith(branch + '（') or ra.startswith(branch + '('):
            branch_match = 'yes'
        else:
            branch_match = 'annotation_differs'
        if branch_match != 'yes':
            branch_diffs.append(f'{rid}:{ra}')
        # old baseline checks
        old_exact = sorted(BASE['old_shas'].get(sha, ()))
        nearest_obs, nearest_thumb, hint = nearest_old(BASE, dh64, dh256)
        attr_comp = 'caption' if branch else ''
        kind_comp = kind_map.get(row.get('kind', ''), row.get('kind', ''))
        view_orig = row.get('view', '')
        view_comp = view_alias.get(view_orig, view_orig)
        dedup_row = dedup_by_cid.get(cid, {})
        lrow = {k: '' for k in LEDGER_FIELDS}
        lrow.update(
            round=name, batch=name, ledger_class='formal_exchange', record_id=rid, cid=cid,
            family_id=row.get('family_id', ''), source_family=row.get('source_family', ''),
            source_url=row.get('source_url', ''), source_media_url=row.get('source_media_url', ''),
            original_path=rel(source_path), local_path=f"{repo_name}/{row['local_path']}",
            branch=branch, review_branch_attested=ra, branch_match=branch_match,
            attribution_original=row.get('attribution', ''), attribution_comparable=attr_comp,
            kind_original=row.get('kind', ''), kind_comparable=kind_comp,
            view_original=view_orig, view_comparable=view_comp, status=row.get('status', 'research'),
            strict_delta=int(row.get('strict_delta') or 0), publishable_delta=int(row.get('publishable_delta') or 0),
            net_new_research_frame=1, sha256_declared=row.get('sha256', ''),
            sha256_recomputed=sha, sha_match='yes', sha_dhash_declared=exp_dh,
            dhash64_recomputed=dh64, dhash256_recomputed=dh256,
            dhash64_match=('yes' if exp_dh == dh64 else ('filled (declared blank)' if not exp_dh else 'no')),
            image_delta_dhash=delta.get('dhash', ''),
            image_delta_dhash_status=('match' if delta.get('dhash', '').lower() == dh64 else
                                      ('declared_blank_filled' if not delta.get('dhash') else 'mismatch')),
            width=w, height=h, bytes=len(raw), pixel_size_declared=row.get('pixel_size', ''),
            report_original_sha256=map_row['original_sha256'], report_embedded_sha256=map_row['embedded_sha256'],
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
            matrix_entered='yes' if branch in BASE['branches'] else 'no',
            matrix_note='' if branch in BASE['branches'] else '未归支系：保留观察不入正式支系矩阵',
            notes=(extra_note + (f'; review join fallback={fallback}' if fallback else '')).strip(';'),
            status_original=row.get('status', 'research'), applied_strict_delta=int(row.get('strict_delta') or 0),
            applied_publishable_delta=int(row.get('publishable_delta') or 0), publishable_claim_note='')
        ledger.append(lrow)
        # normalized record for fixed-index merge
        nraw = dict(row)
        nraw['attribution'] = attr_comp
        nraw['review_ref'] = (f'{repo_name}@{commit}:docs/{folder}/review.csv#{cid}' if branch else '')
        nraw['media_url'] = row.get('source_media_url', '')
        nraw['kind'] = kind_comp
        nraw['view'] = view_comp
        nraw['status'] = row.get('status', 'research')
        rec = normalized(exchange(nraw, BASE['branches']),
                         f'exchange:{repo_name}:docs/{folder}/evidence.csv',
                         f'docs/{folder}/evidence.csv', scope='exchange')
        if branch and rec['branch'] != branch:
            raise ValueError(f'{name}:{rid}: branch lost in comparable normalization')
        rec['asset_id'] = identify(rec)
        rec['local_sha256'] = sha
        rec['view_id'] = rec['asset_id']
        rec['_round'] = name
        rec['_batch'] = name
        rec['_cid'] = cid
        rec['_original_attribution'] = row.get('attribution', '')
        rec['_original_kind'] = row.get('kind', '')
        norm_rows.append(rec)
    shas = [r['sha256_recomputed'] for r in ledger]
    dhashes = [r['dhash64_recomputed'] for r in ledger]
    collisions = {k: v for k, v in Counter(dhashes).items() if v > 1}
    return dict(name=name, repo_name=repo_name, commit=commit, folder=folder, ledger=ledger,
                normalized=norm_rows, evidence=evidence, review=review, sources=sources,
                literature=literature, branch_scope=branch_scope, search_log=search_log,
                dedup=dedup, image_delta=image_delta, report_map=report_map,
                unique_sha=len(set(shas)), unique_dhash64=len(set(dhashes)),
                dhash_collisions=collisions, join_exact=exact_n, join_fallback=fallback,
                branch_annotation_diffs=len(branch_diffs),
                declared_counts=dict(evidence=len(evidence), image_delta=len(image_delta),
                                     report_map=len(report_map), review=len(review), dedup=len(dedup),
                                     literature=len(literature), sources=len(sources),
                                     expected_images=expected_images, expected_cells=expected_cells))


def load_texts_r8():
    repo = TX
    base = repo / 'docs/atlas-texts-r8'
    plates = read_csv(base / 'plates.csv')
    review = read_csv(base / 'review.csv')
    rmap = read_csv(base / 'report-image-map.csv')
    lit = read_csv(base / 'literature.tsv', delim='\t')
    sources = read_csv(base / 'sources.csv')
    if not (len(plates) == len(rmap) == 5):
        raise ValueError('texts-r8: unexpected plate/map count')
    embedded = ReportImages(repo / 'evidence/cache/atlas-texts-r8/report/atlas-texts-r8-report.html').images
    if len(embedded) != 5 or Counter(digest(x) for x in embedded) != Counter(r['embedded_sha256'] for r in rmap):
        raise ValueError('texts-r8: report embedded hashes differ from map')
    embedded_set = {digest(x) for x in embedded}
    map_by_id = {r['plate_id']: r for r in rmap}
    rev_by_plate = {r['plate_id']: r for r in review}
    ledger, norm_rows = [], []
    for p in plates:
        pid = p['plate_id']
        source_path = (repo / p['local_path']).resolve()
        if not source_path.is_file():
            raise ValueError(f'texts-r8:{pid}: missing original')
        raw = source_path.read_bytes()
        sha = digest(raw)
        w, h, dh64, dh256 = image_meta(raw)
        if sha != p['sha256'].lower():
            raise ValueError(f'texts-r8:{pid}: SHA mismatch')
        if dh64 != p['dhash'].lower():
            raise ValueError(f'texts-r8:{pid}: dhash mismatch')
        if str(w) != p['width'] or str(h) != p['height'] or str(len(raw)) != p['bytes']:
            raise ValueError(f'texts-r8:{pid}: dimensions/bytes mismatch')
        mr = map_by_id[pid]
        if mr['original_sha256'].lower() != sha or mr['embedded_sha256'] not in embedded_set:
            raise ValueError(f'texts-r8:{pid}: report map mismatch')
        rv = rev_by_plate.get(pid, {})
        nearest_obs, nearest_thumb, hint = nearest_old(BASE, dh64, dh256)
        old_exact = sorted(BASE['old_shas'].get(sha, ()))
        branch_scope = p.get('branch_scope', '')
        lrow = {k: '' for k in LEDGER_FIELDS}
        lrow.update(
            round='texts-r8', batch='texts-r8', ledger_class='formal_exchange_historical_plate',
            record_id=pid, cid=pid, family_id=p.get('family_id', ''), source_family=p.get('family_id', ''),
            source_url=p.get('source_page_url', ''), source_media_url=p.get('source_image_url', ''),
            original_path=rel(source_path), local_path=f'atlas-texts-r8/{p["local_path"]}',
            branch='', review_branch_attested=branch_scope, branch_match='yes',
            attribution_original='historical-plate', attribution_comparable='', kind_original=p.get('plate_type', 'historical-plate'),
            kind_comparable='illustration', view_original='', view_comparable='正面',
            status='research', strict_delta=0, publishable_delta=0, net_new_research_frame=1,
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
            notes='公有领域历史图版；固定索引合并按空支系保留观察；不属于现代支系严格/可发布')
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
        rec = normalized(exchange(raw_norm, BASE['branches']),
                         'exchange:atlas-texts-r8:docs/atlas-texts-r8/plates.csv',
                         'docs/atlas-texts-r8/plates.csv', scope='exchange')
        rec['asset_id'] = identify(rec)
        rec['local_sha256'] = sha
        rec['view_id'] = rec['asset_id']
        rec['_round'] = 'texts-r8'
        rec['_batch'] = 'texts-r8'
        rec['_original_kind'] = 'historical-photo'
        norm_rows.append(rec)
    return dict(name='texts-r8', repo_name='atlas-texts-r8', commit='9ba1a0e', folder='atlas-texts-r8',
                ledger=ledger, normalized=norm_rows, evidence=[], review=review, sources=sources,
                literature=lit, branch_scope=[], search_log=[], dedup=[],
                image_delta=[], report_map=rmap, unique_sha=len({r['sha256_recomputed'] for r in ledger}),
                unique_dhash64=len({r['dhash64_recomputed'] for r in ledger}), dhash_collisions={},
                join_exact=0, join_fallback=0, branch_annotation_diffs=0,
                declared_counts=dict(evidence=0, image_delta=0, report_map=len(rmap), review=len(review),
                                     dedup=0, literature=len(lit), sources=len(sources), expected_images=5))


def load_diannan_zhoucheng():
    rows_all = read_csv(FP / 'docs/atlas-diannan-zhoucheng/image-delta.csv')
    new = [r for r in rows_all if r.get('decision') == '新研究']
    ledger, norm_rows = [], []
    for r in new:
        source_path = (FP / r['path']).resolve()
        if not source_path.is_file():
            raise ValueError(f'dz:{r["id"]}: missing original')
        raw = source_path.read_bytes()
        sha = digest(raw)
        w, h, dh64, dh256 = image_meta(raw)
        if sha != r['sha256'].lower() or str(w) != r['width'] or str(h) != r['height']:
            raise ValueError(f'dz:{r["id"]}: SHA or dimensions mismatch')
        scope = r.get('scope', '')
        branch = 'heqing-diannan' if scope == '甸南' else ('dali-zhoucheng' if scope == '周城' else '')
        if scope in ('旁支·白族', '旁支·洱源', '旁支·剑川三河', '旁支·鹤庆县域', '旁支·大理州域'):
            branch = ''
        old_exact = sorted(BASE['old_shas'].get(sha, ()))
        nearest_obs, nearest_thumb, hint = nearest_old(BASE, dh64, dh256)
        subj, loc, vis = r.get('subject', ''), r.get('locator', ''), r.get('visible', '')
        text_all = ' '.join([subj, loc, vis])
        is_obj = (any(k in subj for k in ['上衣', '背心', '长衫', '挡袖', '帽', '围腰', '云肩', '鞋'])
                  and '人台' not in subj and '劳作' not in subj and '受访' not in subj and '展示人物' not in subj)
        kind_comp = 'exhibition' if is_obj else 'documentary'
        attr_comp = ('catalogue' if is_obj else 'caption') if branch else ''
        lrow = {k: '' for k in LEDGER_FIELDS}
        lrow.update(
            round='supplements-diannan-zhoucheng', batch='supplements-diannan-zhoucheng',
            ledger_class='formal_exchange', record_id=r['id'], cid=r['id'], family_id=r.get('family', ''),
            source_family=r.get('family', ''), source_url=r.get('source_page', ''),
            source_media_url=r.get('media_url', ''), original_path=rel(source_path),
            local_path=f'atlas-form-pilot/{r["path"]}', branch=branch,
            review_branch_attested=r.get('scope', ''), branch_match='yes',
            attribution_original=r.get('decision', ''), attribution_comparable=attr_comp,
            kind_original='object' if is_obj else 'documentary', kind_comparable=kind_comp,
            view_original=r.get('view', ''), view_comparable=r.get('view', ''),
            status='research', strict_delta=0, publishable_delta=0, net_new_research_frame=1,
            sha256_declared=r['sha256'], sha256_recomputed=sha, sha_match='yes', sha_dhash_declared='',
            dhash64_recomputed=dh64, dhash256_recomputed=dh256, dhash64_match='filled (declared blank)',
            image_delta_dhash='', image_delta_dhash_status='not_declared',
            width=w, height=h, bytes=len(raw), pixel_size_declared=f'{r["width"]}×{r["height"]}',
            old_exact_sha_match='|'.join(old_exact), old_dhash64_nearest_distance=nearest_obs[0],
            old_nearest_dhash='|'.join(nearest_obs[2]), old_dhash256_thumb_nearest_distance=nearest_thumb[0],
            old_nearest_thumb_sha=nearest_thumb[1], dhash_hint_le6='yes' if hint else 'no',
            dedup_cid=r['id'], dedup_decision=r.get('decision', ''), rights=r.get('portrait_rights', ''),
            person_or_object=subj, view=r.get('view', ''), parts=text_all,
            occasion='', caption=loc + ' ' + vis, limits=r.get('limits', ''),
            age_attested='', gender_attested='', marital_attested='',
            review_include='yes', review_decision=r.get('decision', ''),
            matrix_entered='yes' if branch in BASE['branches'] else 'no',
            matrix_note='' if branch in BASE['branches'] else '旁支/语境未归支系，不入正式支系矩阵',
            notes='atlas-diannan-zhoucheng 补采：safe text declares SHA/width/height；no dhash declared (recomputed 64/256)')
        ledger.append(lrow)
        nraw = {
            'record_id': 'DZ-' + r['id'], 'source_url': r.get('source_page', ''),
            'source_family': r.get('family', ''), 'locator': loc, 'quote': vis, 'branch': branch,
            'locality': '', 'era': '', 'kind': kind_comp, 'sha256': sha, 'local_path': r.get('path', ''),
            'person_or_object': subj, 'gender': '', 'age': '', 'marital_status': '', 'role': subj,
            'occasion': '', 'parts': text_all, 'view': r.get('view', ''), 'wear_state': 'object' if is_obj else 'worn',
            'rights': r.get('portrait_rights', ''), 'status': 'research', 'limits': r.get('limits', ''),
            'attribution': attr_comp,
            'review_ref': f"atlas-form-pilot/docs/atlas-diannan-zhoucheng/image-delta.csv#{r['id']}" if branch else '',
            'media_url': r.get('media_url', ''), 'caption': loc + ' ' + vis, 'age_band': '', 'cohort': ''}
        rec = normalized(exchange(nraw, BASE['branches']),
                         'exchange:atlas-form-pilot:docs/atlas-diannan-zhoucheng/image-delta.csv',
                         'docs/atlas-diannan-zhoucheng/image-delta.csv', scope='exchange')
        rec['asset_id'] = identify(rec)
        rec['local_sha256'] = sha
        rec['view_id'] = rec['asset_id']
        rec['_round'] = 'supplements-diannan-zhoucheng'
        rec['_batch'] = 'supplements-diannan-zhoucheng'
        rec['_original_kind'] = 'object' if is_obj else 'documentary'
        norm_rows.append(rec)
    return dict(name='supplements-diannan-zhoucheng', repo_name='atlas-form-pilot', commit='5a9ed91',
                folder='atlas-diannan-zhoucheng', ledger=ledger, normalized=norm_rows, evidence=[],
                review=[], sources=[], literature=[], branch_scope=[], search_log=[], dedup=[],
                image_delta=rows_all, report_map=[],
                unique_sha=len({r['sha256_recomputed'] for r in ledger}),
                unique_dhash64=len({r['dhash64_recomputed'] for r in ledger}), dhash_collisions={},
                join_exact=0, join_fallback=0, branch_annotation_diffs=0,
                declared_counts=dict(evidence=0, image_delta=len(rows_all), report_map=0, review=0,
                                     dedup=0, literature=0, sources=0, expected_images=23))


def load_binchuan_wase():
    rows_all = read_csv(AC / 'docs/atlas-binchuan-wase/evidence-delta.csv')
    new = [r for r in rows_all if str(r.get('net_views', '')).strip() == '1']
    bmap = {'萂村': 'binchuan', '宾川县范围': 'binchuan', '鹤庆甸南': 'heqing-diannan', '挖色': 'dali-wase',
            '挖色镇范围': 'dali-wase', '州域馆陈，产地待核': 'dali-yunnan', '大理沙村': 'dali-yunnan',
            '鹤庆新华': 'heqing', '宾川三河': 'dali-yunnan'}
    ledger, norm_rows = [], []
    for r in new:
        source_path = (AC / r['original_file']).resolve()
        if not source_path.is_file():
            raise ValueError(f'bw:{r["record_id"]}: missing original')
        raw = source_path.read_bytes()
        sha = digest(raw)
        w, h, dh64, dh256 = image_meta(raw)
        if sha != r['sha256'].lower() or str(w) != r['width'] or str(h) != r['height']:
            raise ValueError(f'bw:{r["record_id"]}: SHA or dimensions mismatch')
        if r.get('dhash') and r['dhash'].lower() != dh64:
            raise ValueError(f'bw:{r["record_id"]}: declared dhash mismatch')
        branch = bmap.get(r.get('branch', ''), '')
        age_raw = r.get('attested_age', '')
        age_val = '' if age_raw in ('不适用', '未证') else age_raw
        cap = (r.get('original_caption_or_context', '') + ' ' + r.get('visible_structure', '')).strip()
        occ_raw = r.get('attested_occasion', '')
        is_obj = age_raw == '不适用'
        kind_comp = 'exhibition' if is_obj else 'documentary'
        attr_comp = ('catalogue' if is_obj else 'caption') if branch else ''
        old_exact = sorted(BASE['old_shas'].get(sha, ()))
        nearest_obs, nearest_thumb, hint = nearest_old(BASE, dh64, dh256)
        lrow = {k: '' for k in LEDGER_FIELDS}
        lrow.update(
            round='supplements-binchuan-wase', batch='supplements-binchuan-wase',
            ledger_class='formal_exchange', record_id=r['record_id'], cid=r['record_id'],
            family_id=r.get('source_id', ''), source_family=r.get('source_id', ''),
            source_url=r.get('source_url', ''), source_media_url=r.get('original_media_url', ''),
            original_path=rel(source_path), local_path=f'atlas-collection/{r["original_file"]}',
            branch=branch, review_branch_attested=r.get('branch', ''), branch_match='yes',
            attribution_original=r.get('branch', ''), attribution_comparable=attr_comp,
            kind_original='object' if is_obj else 'documentary', kind_comparable=kind_comp,
            view_original=r.get('view', ''), view_comparable=r.get('view', ''),
            status='research', strict_delta=0, publishable_delta=0, net_new_research_frame=1,
            sha256_declared=r['sha256'], sha256_recomputed=sha, sha_match='yes',
            sha_dhash_declared=r.get('dhash', ''), dhash64_recomputed=dh64, dhash256_recomputed=dh256,
            dhash64_match='yes' if r.get('dhash', '').lower() == dh64 else 'filled (declared blank)',
            image_delta_dhash=r.get('dhash', ''),
            image_delta_dhash_status='match' if r.get('dhash', '').lower() == dh64 else 'not_declared',
            width=w, height=h, bytes=len(raw), pixel_size_declared=f'{r["width"]}×{r["height"]}',
            old_exact_sha_match='|'.join(old_exact), old_dhash64_nearest_distance=nearest_obs[0],
            old_nearest_dhash='|'.join(nearest_obs[2]), old_dhash256_thumb_nearest_distance=nearest_thumb[0],
            old_nearest_thumb_sha=nearest_thumb[1], dhash_hint_le6='yes' if hint else 'no',
            dedup_cid=r['record_id'], dedup_decision='new-research', rights=r.get('rights', ''),
            person_or_object=r.get('original_caption_or_context', ''), view=r.get('view', ''),
            parts=cap, occasion='' if occ_raw == '未证' else occ_raw, caption=cap,
            limits=r.get('limits', ''), age_attested=age_raw, gender_attested=r.get('attested_gender', ''),
            marital_attested=r.get('attested_marriage', ''), review_include='yes',
            review_decision='new-research', matrix_entered='yes' if branch in BASE['branches'] else 'no',
            matrix_note='' if branch in BASE['branches'] else '未归支系：保留观察不入正式支系矩阵',
            notes=f'atlas-binchuan-wase 补采：原branch标签={r.get("branch", "")}；declared SHA/dHash/宽高逐图重算')
        ledger.append(lrow)
        nraw = {
            'record_id': 'BW-' + r['record_id'], 'source_url': r.get('source_url', ''),
            'source_family': r.get('source_id', ''), 'locator': r.get('original_media_url', ''),
            'quote': r.get('visible_structure', ''), 'branch': branch, 'locality': '',
            'era': '', 'kind': kind_comp, 'sha256': sha, 'local_path': r.get('original_file', ''),
            'person_or_object': r.get('original_caption_or_context', ''), 'gender': r.get('attested_gender', '') if r.get('attested_gender') not in ('未证', '不适用') else '',
            'age': age_val, 'marital_status': r.get('attested_marriage', '') if r.get('attested_marriage') not in ('未证', '不适用') else '',
            'role': age_raw, 'occasion': '' if occ_raw == '未证' else occ_raw, 'parts': cap,
            'view': r.get('view', ''), 'wear_state': 'object' if is_obj else 'worn',
            'rights': r.get('rights', ''), 'status': 'research', 'limits': r.get('limits', ''),
            'attribution': attr_comp,
            'review_ref': f"atlas-collection/docs/atlas-binchuan-wase/evidence-delta.csv#{r['record_id']}" if branch else '',
            'media_url': r.get('original_media_url', ''), 'caption': cap, 'age_band': '', 'cohort': ''}
        rec = normalized(exchange(nraw, BASE['branches']),
                         'exchange:atlas-collection:docs/atlas-binchuan-wase/evidence-delta.csv',
                         'docs/atlas-binchuan-wase/evidence-delta.csv', scope='exchange')
        rec['asset_id'] = identify(rec)
        rec['local_sha256'] = sha
        rec['view_id'] = rec['asset_id']
        rec['_round'] = 'supplements-binchuan-wase'
        rec['_batch'] = 'supplements-binchuan-wase'
        rec['_original_kind'] = 'object' if is_obj else 'documentary'
        norm_rows.append(rec)
    return dict(name='supplements-binchuan-wase', repo_name='atlas-collection', commit='f63e3d5',
                folder='atlas-binchuan-wase', ledger=ledger, normalized=norm_rows, evidence=[],
                review=[], sources=[], literature=[], branch_scope=[], search_log=[], dedup=[],
                image_delta=rows_all, report_map=[],
                unique_sha=len({r['sha256_recomputed'] for r in ledger}),
                unique_dhash64=len({r['dhash64_recomputed'] for r in ledger}), dhash_collisions={},
                join_exact=0, join_fallback=0, branch_annotation_diffs=0,
                declared_counts=dict(evidence=0, image_delta=len(rows_all), report_map=0, review=0,
                                     dedup=0, literature=0, sources=0, expected_images=40))


def load_zhoucheng_wedding():
    rows_all = read_csv(FP / 'docs/atlas-zhoucheng-wedding/image-delta.csv')
    with_file = [r for r in rows_all if r.get('file') and r.get('sha256')]
    ledger, errors = [], []
    for r in with_file:
        p = (FP / 'build/atlas-zhoucheng-wedding' / r['file']).resolve()
        if not p.is_file():
            errors.append(f"{r['id']}: missing {p}")
            continue
        raw = p.read_bytes()
        sha = digest(raw)
        w, h, dh64, dh256 = image_meta(raw)
        if sha != r['sha256'].lower():
            errors.append(f"{r['id']}: SHA mismatch")
        if r.get('width') and int(r['width']) != w or r.get('height') and int(r['height']) != h:
            errors.append(f"{r['id']}: dimensions mismatch {r.get('width')}x{r.get('height')} vs {w}x{h}")
        old_exact = sorted(BASE['old_shas'].get(sha, ()))
        nearest_obs, nearest_thumb, hint = nearest_old(BASE, dh64, dh256)
        lrow = {k: '' for k in LEDGER_FIELDS}
        lrow.update(
            round='zhoucheng-wedding', batch='zhoucheng-wedding', ledger_class='analysis_only_not_matrix',
            record_id=r['id'], cid=r['id'], family_id=r.get('family', ''),
            source_family=r.get('family', ''), source_url=r.get('source_url', ''),
            source_media_url=r.get('media_url', ''), original_path=rel(p),
            local_path=f'atlas-form-pilot/build/atlas-zhoucheng-wedding/{r["file"]}',
            branch='dali-zhoucheng' if r['id'].startswith('Z23') else ('heqing' if r['id'].startswith('N26') else ''),
            review_branch_attested=r.get('source', ''), branch_match='yes',
            attribution_original='analysis-figure', attribution_comparable='',
            kind_original=r.get('mime', ''), kind_comparable='photo',
            view_original=r.get('angle', ''), view_comparable=r.get('angle', ''),
            status=r.get('status', ''), strict_delta=int(r.get('strict') or 0),
            publishable_delta=int(r.get('publishable') or 0), net_new_research_frame=r.get('net_frame', 0),
            sha256_declared=r['sha256'], sha256_recomputed=sha, sha_match='yes' if sha == r['sha256'].lower() else 'no',
            sha_dhash_declared='', dhash64_recomputed=dh64, dhash256_recomputed=dh256,
            dhash64_match='filled (declared blank)', image_delta_dhash='',
            image_delta_dhash_status='not_declared', width=w, height=h, bytes=len(raw),
            pixel_size_declared=f'{r.get("width","")}×{r.get("height","")}',
            old_exact_sha_match='|'.join(old_exact), old_dhash64_nearest_distance=nearest_obs[0],
            old_nearest_dhash='|'.join(nearest_obs[2]), old_dhash256_thumb_nearest_distance=nearest_thumb[0],
            old_nearest_thumb_sha=nearest_thumb[1], dhash_hint_le6='yes' if hint else 'no',
            dedup_cid=r['id'], dedup_decision=r.get('status', ''), rights='',
            person_or_object=r.get('source', ''), view=r.get('angle', ''), parts='',
            occasion='', caption=r.get('reason', ''), limits=r.get('reason', ''),
            review_include='', review_decision=r.get('status', ''), matrix_entered='no',
            matrix_note='周城婚礼批为分析/研究格台账，非 exchange 交换表；计入readiness矩阵与补证排序，不入固定索引正式矩阵',
            notes=f"status={r.get('status')}; net_frame={r.get('net_frame')}; target_research={r.get('target_research')}; cross_branch={r.get('cross_branch')}")
        ledger.append(lrow)
    net_new = sum(int(r.get('net_frame') or 0) for r in rows_all)
    target_research = sum(int(r.get('target_research') or 0) for r in rows_all)
    return dict(rows_all=rows_all, ledger=ledger, files_checked=len(with_file),
                errors=errors, status_counts=dict(Counter(r.get('status') for r in rows_all)),
                net_frames=net_new, target_research=target_research,
                strict_sum=sum(int(r.get('strict') or 0) for r in rows_all),
                publishable_sum=sum(int(r.get('publishable') or 0) for r in rows_all))


def load_form_studies():
    layers = [('r3', 'atlas-furen-form-r3', 'atlas-furen-form-r3'),
              ('r3b', 'atlas-furen-form-r3b', 'atlas-furen-form-r3b'),
              ('r3c', 'atlas-furen-form-r3c', 'atlas-furen-form-r3c'),
              ('r3d', 'atlas-furen-form-r3d', 'atlas-furen-form-r3d'),
              ('r3e', 'atlas-furen-form-r3e', 'atlas-furen-form-r3e'),
              ('r3f', 'atlas-furen-form-r3f', 'atlas-furen-form-r3f'),
              ('r3g', 'atlas-furen-form-r3g', 'atlas-furen-form-r3g'),
              ('r3h', 'atlas-furen-form-r3h', 'atlas-furen-form-r3h')]
    round3_shas = set()
    for r in read_csv(AC / 'docs/atlas-collection-round3/evidence.csv'):
        round3_shas.add(r['sha256'].lower())
    summary, errors = [], []
    total = Counter()
    for layer, dirname, buildname in layers:
        data = json.loads((FP / 'docs' / dirname / 'observations.json').read_text(encoding='utf-8'))
        tsv_text = (FP / 'docs' / dirname / 'evidence.tsv').read_text(encoding='utf-8-sig')
        tsv_rows = list(csv.DictReader(io.StringIO(tsv_text), delimiter='\t'))
        cells = (data.get('research_grid') or {}).get('cells', []) if isinstance(data.get('research_grid'), dict) else []
        orig_dir = FP / 'build' / buildname / 'originals'
        items, images, obs, boxes, sha_ok, dhash_set, sha_set = data.get('items', []), 0, 0, 0, 0, set(), set()
        in_round3 = 0
        for it in items:
            for img in it.get('images', []):
                f = orig_dir / img['file']
                if not f.is_file():
                    errors.append(f'{layer}:{it.get("id")}: missing original {img["file"]}')
                    continue
                raw = f.read_bytes()
                sha = digest(raw)
                w, h, dh64, dh256 = image_meta(raw)
                if sha != img['sha256'].lower():
                    errors.append(f'{layer}:{img["file"]}: sha mismatch')
                if img.get('bytes') and int(img['bytes']) != len(raw):
                    errors.append(f'{layer}:{img["file"]}: bytes mismatch')
                if (img.get('width') and int(img['width']) != w) or (img.get('height') and int(img['height']) != h):
                    errors.append(f'{layer}:{img["file"]}: dimensions mismatch')
                sha_ok += 1
                sha_set.add(sha); dhash_set.add(dh64)
                if sha in round3_shas:
                    in_round3 += 1
                images += 1
            obs += len(it.get('observations', []))
            boxes += sum(len(o.get('boxes', [])) for o in it.get('observations', []))
        # verify boxes within bounds by file
        dims = {}
        for it in items:
            for img in it.get('images', []):
                dims[img['file']] = (int(img['width']), int(img['height']))
        box_ok = 0
        for it in items:
            for o in it.get('observations', []):
                for b in o.get('boxes', []):
                    if b.get('file') not in dims:
                        errors.append(f'{layer}:{it.get("id")}: box unknown file {b.get("file")}')
                        continue
                    w, h = dims[b['file']]
                    x1, y1, x2, y2 = b['px']
                    if not (0 <= x1 <= x2 <= w and 0 <= y1 <= y2 <= h):
                        errors.append(f'{layer}:{it.get("id")}: box out of bounds')
                    else:
                        box_ok += 1
        branch_claims = sum(1 for it in items if str(it.get('branch_claim', '')).strip())
        s = dict(layer=layer, dirname=dirname, items=len(items), images=images, observations=obs,
                 boxes=boxes, cells=len(cells), sha_ok=sha_ok, unique_sha=len(sha_set),
                 unique_dhash64=len(dhash_set), in_round3_originals=in_round3,
                 evidence_tsv_rows=len(tsv_rows), evidence_tsv_cols=len(tsv_rows[0]) if tsv_rows else 0,
                 box_ok=box_ok, branch_claims_nonempty=branch_claims,
                 declarations_note=f"{len(items)} items/{images} originals/{obs} observations/{boxes} boxes verified")
        summary.append(s)
        for k in ('items', 'images', 'observations', 'boxes', 'cells', 'sha_ok', 'unique_sha', 'unique_dhash64'):
            total[k] += s[k]
    # garment-study
    gs = json.loads((FP / 'docs/atlas-garment-study/observations.json').read_text(encoding='utf-8'))
    gs_tsv_text = (FP / 'docs/atlas-garment-study/evidence.tsv').read_text(encoding='utf-8-sig')
    gs_tsv_rows = list(csv.DictReader(io.StringIO(gs_tsv_text), delimiter='\t'))
    dz_sha = {}
    for r in read_csv(FP / 'docs/atlas-diannan-zhoucheng/image-delta.csv'):
        if r.get('sha256'):
            dz_sha.setdefault(r['sha256'].lower(), r['id'])
    gs_sha_ok, gs_images, gs_obs, gs_boxes, gs_sha_set = 0, 0, 0, 0, set()
    for it in gs.get('items', []):
        for key, img in (it.get('images') or {}).items():
            rid = img['record_id']
            f = FP / 'build/atlas-diannan-zhoucheng/originals' / rid
            if not f.is_file():
                errors.append(f'garment:{rid}: missing original')
                continue
            raw = f.read_bytes()
            sha = digest(raw)
            w, h, dh64, dh256 = image_meta(raw)
            if sha != img['sha256'].lower():
                errors.append(f'garment:{rid}: sha mismatch')
            if int(img.get('width', 0)) != w or int(img.get('height', 0)) != h:
                errors.append(f'garment:{rid}: dimensions mismatch')
            gs_sha_ok += 1; gs_images += 1; gs_sha_set.add(sha)
        gs_obs += len(it.get('rows', []))
        for row in it.get('rows', []):
            for k in ('front_px', 'back_px'):
                if row.get(k):
                    gs_boxes += 1
    gs_summary = dict(layer='garment', dirname='atlas-garment-study', items=len(gs.get('items', [])),
                      images=gs_images, observations=gs_obs, boxes=gs_boxes, cells=0,
                      sha_ok=gs_sha_ok, unique_sha=len(gs_sha_set), unique_dhash64=len(gs_sha_set),
                      in_round3_originals=0, evidence_tsv_rows=len(gs_tsv_rows),
                      evidence_tsv_cols=len(gs_tsv_rows[0]) if gs_tsv_rows else 0,
                      box_ok=gs_boxes, branch_claims_nonempty=sum(1 for it in gs.get('items', []) if str(it.get('branch_claim', '')).strip()),
                      declarations_note='3 items/6 originals/18 observation rows/36 boxes')
    summary.append(gs_summary)
    for k in ('items', 'images', 'observations', 'boxes', 'cells', 'sha_ok', 'unique_sha'):
        total[k] += gs_summary[k]
    return dict(layers=summary, total=dict(total), errors=errors)


def build_fixed_merge(base, all_batches):
    norm_rows = [rec for b in all_batches for rec in b['normalized']]
    combined = base['observations'] + norm_rows
    counts = count_material(combined)
    _, updated_cells, updated_gaps = matrix(base['branches'], combined, base['parts'])
    old_map = base['matrix']
    new_map = {(r['branch'], r['axis'], r['value']): r for r in updated_cells}
    new_research = sorted(k for k, row in new_map.items()
                          if int(row['research']) > 0 and (k not in old_map or int(old_map[k]['research']) == 0))
    changed = sorted(k for k in old_map.keys() | new_map.keys()
                     if (k in old_map) != (k in new_map)
                     or any(int(old_map.get(k, {}).get(f, 0)) != int(new_map.get(k, {}).get(f, 0)) for f in COUNTS))
    new_research_cells = Counter(k[0] for k in new_research)
    old_research_cells = Counter(k[0] for k, v in old_map.items() if int(v['research']) > 0)
    new_research_by_axis = Counter(k[1] for k in new_research)
    # sha uniqueness
    all_shas = Counter()
    for r in norm_rows:
        if r['sha256']:
            all_shas[r['sha256'].lower()] += 1
    all_dh = Counter()
    for lrow in (r for b in all_batches for r in b['ledger']):
        all_dh[lrow['dhash64_recomputed']] += 1
    unique_new_sha = len(all_shas)
    old_hits = sum(1 for sha in all_shas if sha in BASE['old_shas'])
    # branch coverage update
    groups = defaultdict(list)
    for row in combined:
        groups[row['branch']].append(row)
    branch_rows = []
    for old in base['coverage']:
        b = old['branch']
        subset = groups[b]
        c = count_material(subset)
        row = dict(branch=b, name=old['name'], catalogue_level=old['catalogue_level'],
                   baseline_research=int(old['research']), baseline_strict=int(old['strict']),
                   baseline_candidate=int(old['candidate']), baseline_publishable=int(old['publishable']),
                   updated_research=c['research'], updated_strict=c['strict'],
                   updated_candidate=c['candidate'], updated_publishable=c['publishable'],
                   strict_delta=c['strict'] - int(old['strict']),
                   publishable_delta=c['publishable'] - int(old['publishable']),
                   new_research_cells=new_research_cells.get(b, 0),
                   baseline_research_cells=old_research_cells.get(b, 0))
        branch_rows.append(row)
    # unattributed
    subset = [r for r in combined if r['branch'] == '']
    c = count_material(subset)
    branch_rows.append(dict(branch='', name='（未归支系）', catalogue_level='',
                            baseline_research=0, baseline_strict=0, baseline_candidate=0, baseline_publishable=0,
                            updated_research=c['research'], updated_strict=c['strict'],
                            updated_candidate=c['candidate'], updated_publishable=c['publishable'],
                            strict_delta=0, publishable_delta=0,
                            new_research_cells=0, baseline_research_cells=0))
    # independent picture keys (comparable kinds in IMAGE_KINDS)
    picture_keys_new = sum(1 for r in norm_rows if r['kind'] in IMAGE_KINDS)
    old_families = {r['source_family'] for r in base['observations'] if r['source_family']}
    new_families = {r['source_family'] for r in norm_rows if r['source_family']}
    # verify combined unique sha by ledger
    old_unique_assets = base['run']['unique_assets']
    # independent units: baseline run 924 + new unique view_id (all unique SHA)
    view_ids = {r.get('view_id') or r.get('asset_id') for r in combined}
    return dict(
        observations=len(combined), associations=len(base['evidence']) + len(norm_rows),
        unique_assets=old_unique_assets + unique_new_sha,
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
        new_research_by_axis=dict(new_research_by_axis), new_research_by_branch=dict(new_research_cells),
        branch_rows=branch_rows,
        source_families_total=len(old_families | new_families),
        new_source_families=len(new_families - old_families),
        new_families=len(new_families),
        normalized_count=len(norm_rows), old_hits=old_hits,
        unique_new_sha=unique_new_sha, unique_new_dhash=len(all_dh),
        dhash_collisions={k: v for k, v in all_dh.items() if v > 1},
        combined_unique_view_ids=len(view_ids),
        new_picture_keys_new=picture_keys_new,
    )



def load_overseas_r8():
    repo = OV
    commit = vr.git(repo, 'rev-parse', 'HEAD').decode().strip()
    def committed(fname, ext='csv'):
        return rows(vr.git(repo, 'show', f'{commit}:docs/atlas-overseas-r8/{fname}.{ext}'))
    evidence = committed('evidence')
    image_delta = committed('image-delta')
    report_map = committed('report-image-map')
    review = committed('review')
    dedup = committed('dedup')
    sources = committed('sources')
    literature = committed('literature')
    branch_scope = committed('branch-scope')
    search_log = committed('search-log')
    if not (len(evidence) == len(image_delta) == len(report_map) == 92):
        raise ValueError('overseas-r8: unexpected evidence/image-delta/report-map length')
    rev_by_cid = {r['cid']: r for r in review}
    review_by_rid = {r['record_id']: rev_by_cid[r['cid']] for r in evidence}
    report_path = repo / 'evidence/cache/atlas-overseas-r8/report/atlas-overseas-r8-report.html'
    embedded = ReportImages(report_path).images
    if len(embedded) != 92:
        raise ValueError(f'overseas-r8: report images {len(embedded)} != 92')
    if Counter(digest(x) for x in embedded) != Counter(r['embedded_sha256'] for r in report_map):
        raise ValueError('overseas-r8: report embedded hashes differ from map')
    embedded_set = {digest(x) for x in embedded}
    map_by_rid = {r['record_id']: r for r in report_map}
    delta_by_rid = {r['record_id']: r for r in image_delta}
    dedup_by_cid = {r['cid']: r for r in dedup}
    kind_map = {'photo': 'photo', 'illustration': 'illustration', 'photo-print': 'photo',
                'museum-object': 'exhibition', 'postcard': 'illustration'}
    def map_view(v):
        low = (v or '').lower()
        if 'close-up' in low or 'flat object' in low:
            return '特写'
        if 'profile' in low:
            return '严格侧面'
        if 'three-quarter' in low:
            return '斜侧'
        if 'back' in low:
            return '背面'
        return '正面'
    ledger, norm_rows, branch_diffs = [], [], []
    for row in evidence:
        rid = row['record_id']
        rv = review_by_rid[rid]
        cid = row['cid']
        source_path = (repo / row['local_path']).resolve()
        if not source_path.is_file() or repo.resolve() not in source_path.parents:
            raise ValueError(f'overseas-r8:{rid}: missing original')
        raw = source_path.read_bytes()
        sha = digest(raw)
        w, h, dh64, dh256 = image_meta(raw)
        delta = delta_by_rid[rid]
        mr = map_by_rid[rid]
        if sha != row['sha256'].lower() or sha != delta['sha256'].lower() or sha != mr['original_sha256'].lower():
            raise ValueError(f'overseas-r8:{rid}: SHA mismatch')
        if int(row.get('bytes') or 0) != len(raw):
            raise ValueError(f'overseas-r8:{rid}: bytes mismatch')
        if row.get('pixel_size') and row['pixel_size'].replace('x', '×') != f'{w}×{h}':
            raise ValueError(f'overseas-r8:{rid}: pixel_size mismatch')
        if int(delta.get('width') or 0) != w or int(delta.get('height') or 0) != h:
            raise ValueError(f'overseas-r8:{rid}: image-delta dimensions mismatch')
        if row.get('sha_dhash') and row['sha_dhash'].lower() != dh64:
            raise ValueError(f'overseas-r8:{rid}: sha_dhash mismatch')
        if delta.get('dhash') and delta['dhash'].lower() != dh64:
            raise ValueError(f'overseas-r8:{rid}: image-delta dhash mismatch')
        if mr['embedded_sha256'] not in embedded_set:
            raise ValueError(f'overseas-r8:{rid}: embedded sha absent from report')
        branch = (row.get('branch') or '').strip()
        ra = rv.get('branch_attested', '')
        if branch == '':
            branch_match = 'yes' if not ra or ra in ('未归支系', '未标') else 'annotation_differs'
        elif ra == branch or ra.startswith(branch) or branch in str(ra):
            branch_match = 'yes'
        else:
            branch_match = 'annotation_differs'
        if branch_match != 'yes':
            branch_diffs.append(f'{rid}:{ra}')
        old_exact = sorted(BASE['old_shas'].get(sha, ()))
        nearest_obs, nearest_thumb, hint = nearest_old(BASE, dh64, dh256)
        old = row.get('status', 'research')
        merged_status = 'research'
        kind_comp = kind_map.get(row.get('kind', ''), 'photo')
        view_orig = row.get('view', '')
        view_comp = map_view(view_orig)
        attr_comp = 'caption' if branch else ''
        license_class = row.get('license_class', '')
        lrow = {k: '' for k in LEDGER_FIELDS}
        lrow.update(
            round='overseas-r8', batch='overseas-r8', ledger_class='formal_exchange',
            record_id=rid, cid=cid, family_id=row.get('family_id', ''), source_family=row.get('family_id', ''),
            source_url=row.get('source_url', ''), source_media_url=row.get('source_media_url', ''),
            original_path=rel(source_path), local_path=f'atlas-overseas-r8/{row["local_path"]}',
            branch=branch, review_branch_attested=ra, branch_match=branch_match,
            attribution_original=row.get('attribution', ''), attribution_comparable=attr_comp,
            kind_original=row.get('kind', ''), kind_comparable=kind_comp,
            view_original=view_orig, view_comparable=view_comp, status=merged_status,
            status_original=old, strict_delta=int(row.get('strict_delta') or 0),
            publishable_delta=int(row.get('publishable_delta') or 0), net_new_research_frame=1,
            applied_strict_delta=0, applied_publishable_delta=0,
            publishable_claim_note=('声明publishable_delta=1（许可候选）；固定索引未获publishable=yes/review_ref/admission，' +
                                    ('现代可辨识人像待肖像/人格权复核' if str(row.get('portrait_review','')).startswith('modern') else '仅许可+出处达标候选，不直接计可发布')
                                    if str(row.get('publishable_delta')) == '1' else ''),
            sha256_declared=row.get('sha256', ''), sha256_recomputed=sha, sha_match='yes',
            sha_dhash_declared=(row.get('sha_dhash') or '').lower(),
            dhash64_recomputed=dh64, dhash256_recomputed=dh256, dhash64_match='yes',
            image_delta_dhash=delta.get('dhash', ''),
            image_delta_dhash_status='match' if delta.get('dhash', '').lower() == dh64 else 'not_declared',
            width=w, height=h, bytes=len(raw), pixel_size_declared=row.get('pixel_size', ''),
            report_original_sha256=mr['original_sha256'], report_embedded_sha256=mr['embedded_sha256'],
            report_embed_present='yes', report_embedded_match='yes',
            old_exact_sha_match='|'.join(old_exact), old_dhash64_nearest_distance=nearest_obs[0],
            old_nearest_dhash='|'.join(nearest_obs[2]), old_dhash256_thumb_nearest_distance=nearest_thumb[0],
            old_nearest_thumb_sha=nearest_thumb[1], dhash_hint_le6='yes' if hint else 'no',
            dedup_cid=cid, dedup_decision=dedup_by_cid.get(cid, {}).get('decision', ''),
            prior_url='', prior_hash='', prior_visual='', rights=license_class,
            person_or_object=row.get('person_or_object', ''), view=view_orig, parts=row.get('parts', ''),
            occasion=row.get('occasion', ''), caption=row.get('caption', ''), limits=row.get('limits', ''),
            age_attested=rv.get('age_attested', ''), gender_attested=rv.get('gender_attested', ''),
            marital_attested=rv.get('marital_attested', ''), review_include=rv.get('include', ''),
            review_decision=rv.get('decision', ''),
            matrix_entered='yes' if branch in BASE['branches'] else 'no',
            matrix_note='' if branch in BASE['branches'] else '未归支系/非白族原注：保留观察不入正式支系矩阵',
            notes=(f"overseas-r8 committed {commit[:7]}；status_original={old}；rights_status={row.get('rights_status','')}；"
                   f"portrait_review={row.get('portrait_review','')}；publishable候选声明不作为固定索引publishable=yes"))
        ledger.append(lrow)
        nraw = {
            'record_id': rid, 'source_url': row.get('source_url', ''),
            'source_family': row.get('family_id', ''), 'locator': row.get('locator', ''),
            'quote': row.get('original_caption', '') or row.get('caption', ''),
            'branch': branch, 'locality': row.get('locality', ''), 'era': row.get('era', ''),
            'kind': kind_comp, 'sha256': sha, 'local_path': row.get('local_path', ''),
            'person_or_object': row.get('person_or_object', ''),
            'gender': row.get('gender', ''), 'age': row.get('age', ''),
            'marital_status': row.get('marital_status', ''), 'role': row.get('role', ''),
            'occasion': row.get('occasion', ''), 'parts': row.get('parts', ''),
            'view': view_comp, 'wear_state': row.get('wear_state', ''), 'rights': license_class,
            'status': merged_status, 'limits': row.get('limits', ''),
            'attribution': attr_comp,
            'review_ref': f'atlas-overseas-r8@{commit[:7]}:docs/atlas-overseas-r8/review.csv#{cid}' if branch else '',
            'media_url': row.get('source_media_url', ''), 'caption': row.get('caption', ''),
            'age_band': '', 'cohort': '', 'publishable': ''}
        rec = normalized(exchange(nraw, BASE['branches']),
                         'exchange:atlas-overseas-r8:docs/atlas-overseas-r8/evidence.csv',
                         'docs/atlas-overseas-r8/evidence.csv', scope='exchange')
        rec['asset_id'] = identify(rec)
        rec['local_sha256'] = sha
        rec['view_id'] = rec['asset_id']
        rec['_round'] = 'overseas-r8'
        rec['_batch'] = 'overseas-r8'
        rec['_original_kind'] = row.get('kind', '')
        norm_rows.append(rec)
    shas = [r['sha256_recomputed'] for r in ledger]
    dhashes = [r['dhash64_recomputed'] for r in ledger]
    return dict(name='overseas-r8', repo_name='atlas-overseas-r8', commit=commit[:7], folder='atlas-overseas-r8',
                ledger=ledger, normalized=norm_rows, evidence=evidence, review=review, sources=sources,
                literature=literature, branch_scope=branch_scope, search_log=search_log, dedup=dedup,
                image_delta=image_delta, report_map=report_map,
                unique_sha=len(set(shas)), unique_dhash64=len(set(dhashes)),
                dhash_collisions={k: v for k, v in Counter(dhashes).items() if v > 1},
                join_exact=92, join_fallback=0, branch_annotation_diffs=len(branch_diffs),
                declared_counts=dict(evidence=len(evidence), image_delta=len(image_delta),
                                     report_map=len(report_map), review=len(review), dedup=len(dedup),
                                     literature=len(literature), sources=len(sources), expected_images=92,
                                     declared_publishable_delta=sum(1 for r in evidence if str(r.get('publishable_delta')) == '1')))


def main():
    global BASE
    BUILD.mkdir(parents=True, exist_ok=True)
    # 1) readiness matrix / readiness-update first
    import readiness_core
    readiness_core.main()
    readiness_data = json.loads((BUILD / 'readiness-data.json').read_text(encoding='utf-8'))

    # 2) fixed baseline
    BASE = vr.load_baseline(EI / 'build/atlas-index-continuation', MAIN_ROOT)

    # 3) rounds 3/4 via fixed script
    cfg3 = dict(round='round3', commit='d0790e5', dhash_commit='d0790e5d0348d26463cf20bee04b11c789f700eb',
                repo='atlas-collection', folder='atlas-collection-round3',
                cache='evidence/cache/atlas-collection-round3',
                report='report/atlas-collection-round3-report.html', expected_images=322, expected_cells=24)
    cfg4 = dict(round='round4', commit='c29304c', dhash_commit='c29304c1bf6f1825f46ae0aa14ca21f18e186e43',
                repo='atlas-collection', folder='atlas-collection-round4',
                cache='evidence/cache/atlas-collection-round4',
                report='report/atlas-collection-round4-report.html', expected_images=92, expected_cells=86)
    b3 = vr.load_round(cfg3, ROOT_WS, BASE)
    b4 = vr.load_round(cfg4, ROOT_WS, BASE)
    batches = []
    batches.append(dict(name='round3', repo_name='atlas-collection', commit='d0790e5',
                        folder='atlas-collection-round3', ledger=base_ledger_from_r34(b3, 'atlas-collection', cfg3),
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
                        folder='atlas-collection-round4', ledger=base_ledger_from_r34(b4, 'atlas-collection', cfg4),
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

    # 4) generic exchange batches: r5-r10, archive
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
        batches.append(load_exchange_batch(*sp))
    batches.append(load_texts_r8())
    batches.append(load_diannan_zhoucheng())
    batches.append(load_binchuan_wase())
    batches.append(load_overseas_r8())

    # 5) auxiliary analyses
    zw = load_zhoucheng_wedding()
    forms = load_form_studies()

    # 6) fixed-index merge
    fixed = build_fixed_merge(BASE, batches)

    # 7) ledger output (only formal merged images + auxiliary zhoucheng frames)
    ledger_rows = [r for b in batches for r in b['ledger']] + zw['ledger']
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

    # 8) skipped / uncommitted / undelivered notes
    skipped = []
    OV_HEAD_SHORT = vr.git(OV, 'rev-parse', '--short', 'HEAD').decode().strip() if OV.exists() else ''
    # round11
    if (AC / 'docs/atlas-collection-round11').exists():
        r11 = 'delivered'
    else:
        r11 = 'not_delivered'
    skipped.append(dict(batch='round11', status=r11, counted='no',
                        reason='atlas-collection/docs/atlas-collection-round11 尚不存在，按未交付跳过并注明',
                        evidence='ls atlas-collection/docs'))
    if (TX / 'docs/atlas-texts-r8b').exists():
        r8b = 'delivered'
    else:
        r8b = 'not_delivered'
    skipped.append(dict(batch='texts-r8b', status=r8b, counted='no',
                        reason='atlas-texts-r8/docs 下仅 atlas-texts-r8，无 r8b 交付目录',
                        evidence='ls atlas-texts-r8/docs'))
    # overseas-r8 untracked check
    ov_status = 'absent'
    ov_files = sorted((OV / 'docs/atlas-overseas-r8').glob('*')) if (OV / 'docs/atlas-overseas-r8').exists() else []
    if ov_files:
        git_status = vr.git(OV, 'status', '--porcelain', '--', 'docs/atlas-overseas-r8').decode().strip()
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
            skipped.append(dict(batch='overseas-r8', status=ov_status, counted='yes_images_but_publishable_claims_not_granted',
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
    # branch-history-p1 (may still be in progress: require README + main safe table)
    p1_dir = EI / 'docs/atlas-branch-history-p1'
    p1_ready = (p1_dir / 'README.md').is_file() and any(p1_dir.glob('literature*.tsv'))
    p1_tracked = bool(vr.git(EI, 'ls-files', '--', 'docs/atlas-branch-history-p1').decode().strip())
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
    skipped.append(dict(batch='branch-history-p1', status=p1_status, counted='no',
                        reason=('atlas-evidence-index/docs/atlas-branch-history-p1 安全文本已生成但 git 未跟踪（未提交），'
                                '按“未提交批次注明不计”原则不并入统计，仅记录交付参考；其文献非影像，不改变矩阵/严格/可发布' if p1_status == 'delivered_untracked_uncommitted'
                                else ('已提交交付，文献类无影像' if p1_status == 'delivered_committed'
                                      else 'atlas-evidence-index/docs/atlas-branch-history-p1 缺 README.md 与 literature*.tsv 安全文本；build/atlas-branch-history-p1-shots 仅截图缓存；按未交付注明不计')),
                        evidence='git -C atlas-evidence-index ls-files -- docs/atlas-branch-history-p1; ls docs/atlas-branch-history-p1',
                        file_counts=p1_counts))
    # tier-a-supplement
    tier_docs = AC7 / 'docs/atlas-tier-a-supplement'
    tier_build = AC7 / 'build/atlas-tier-a-supplement'
    if tier_docs.exists() and any(tier_docs.iterdir()):
        tier_status = 'delivered'
    else:
        tier_status = 'not_delivered'
    skipped.append(dict(batch='atlas-tier-a-supplement', status=tier_status, counted='no',
                        reason='只存在空壳 build/atlas-tier-a-supplement/{originals,pages,qa,report}，无 docs/atlas-tier-a-supplement 安全文本，按未交付跳过并注明',
                        evidence='ls atlas-collection-r7/build/atlas-tier-a-supplement'))

    # 9) literature / doc counts from other deliveries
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
                      texts_literature=len(batches[-3]['literature']) if len(batches) >= 3 else 0,
                      rounds_literature=sum(len(b['literature']) for b in batches),
                      geography_items=len(geo), geography_review=len(geo_review),
                      attr_corrections=len(attr_corr), attr_evidence=len(attr_ev), attr_review=len(attr_review),
                      texts_plates=len(read_csv(TX / 'docs/atlas-texts-r8/plates.csv')),
                      p1_entries=p1_counts.get('literature_rows', 0), p1_review_rows=p1_counts.get('review_rows', 0))
    # fix texts_literature (batches[-3] is texts? order: r3,r4,r5,r6,r7,r8,r9,r10,archive,texts,dz,bw -> -3 is texts)
    for b in batches:
        if b['name'] == 'texts-r8':
            lit_counts['texts_literature'] = len(b['literature'])

    # 10) gate checklist stats computed from the 811 formal merged rows in image-ledger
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
    declared_pub_delta_sum = sum(int(r.get('publishable_delta') or 0) for r in formal_ledger)
    ov_license_candidates = sum(1 for r in formal_ledger if r.get('publishable_claim_note'))
    ov_redistrib = sum(1 for r in formal_ledger if r['round'] == 'overseas-r8' and r.get('rights') in ('public', 'redistributable'))
    gate_rows = [
        dict(gate='strict', code='S1', condition='独立照片逐图审核、status=strict与admission=strict-audited',
             rule_or_requirement='交换表严格需有效支系依据+kind=photo+review_ref+admission=strict-audited+URL/哈希',
             baseline_state='严格18（仅剑川金华试点）；可发布0',
             affected_records=total_new, total_scope=total_new,
             records_examples='全部903张合并新图（r3–r10/存档/texts/补采/海外）status=research；无新strict审核记录；形制180件另列S7',
             next_action='按金华逐图审核流程另立严格准入批次；研究复核不能直接升格',
             evidence_source='build/atlas-index-continuation coverage/matrix; image-ledger.csv; rounds evidence.status/review_ref',
             updated_state=f'严格18；净增{strict_delta_sum}'),
        dict(gate='strict', code='S2', condition='可追溯支系归属（branch+有效attribution+quote/review_ref）',
             rule_or_requirement='branch须为目录有效ID，attribution为verified/caption/field/catalogue之一，且有引文或复核位置',
             baseline_state='35支系均有研究线索；仅金华有严格记录',
             affected_records=no_branch, total_scope=total_new,
             records_examples=(f'新图未归支系{no_branch}/{total_new}：含texts-r8历史图版5（跨府分类不作现代支系归属）、'
                               'r3/r4未归支系242、r8未归支系4、r6未归支系3、海外未归/非白族55、补采旁支/语境等；其余按有效支系ID并入'),
             next_action='补采集村/支系原文或馆卡采集记录；未归支系保持空支系只入观察与总账，不入正式支系矩阵',
             evidence_source='image-ledger.csv branch/matrix_entered; review.branch_attested; texts-r8 README; attribution-fix',
             updated_state=f'未归支系新图{no_branch}；有形制器物180件branch_claim全空'),
        dict(gate='strict', code='S3', condition='片种与独立曝光确认（kind=photo/独立拍摄，不把馆藏卡/翻拍当严格照）',
             rule_or_requirement='严格交换记录须kind=photo；馆藏器物、文献页、翻拍、社区图记按研究/候选另记',
             baseline_state='基线严格18均来自金华试点独立实拍',
             affected_records=total_new - kind_counter.get('photo', 0), total_scope=total_new,
             records_examples='可比kind分布：' + '|'.join(f'{k}:{v}' for k, v in kind_counter.most_common()) + '；馆藏/展陈/文献/历史图版均非独立实拍',
             next_action='仅把可核独立实拍/可授权人物照另立严格审查；馆藏卡、翻拍与历史图版保持研究口径',
             evidence_source='image-ledger.csv kind_original/kind_comparable; form observations card/image fields',
             updated_state=f'可比kind=photo {kind_counter.get("photo", 0)}/{total_new}；严格净增0'),
        dict(gate='strict', code='S4', condition='逐图人物身份/年龄/性别/婚况原注与同人同套证据链',
             rule_or_requirement='同一条只凭明示证据入身份/年龄/婚姻格；不由外观或群像推个人',
             baseline_state='基线已有部分人物研究格；金华严格人物13/71',
             affected_records=len(person_like), total_scope=total_new,
             records_examples=(f'新图中人物/群像口径{len(person_like)}（启发式按kind+person_or_object排除器物/文献）；'
                               f'无age={miss_age}、无gender={miss_gender}、无marital={miss_marital}；多数逐图无题注不绑定个人'),
             next_action='逐图补姓名/年龄/性别/婚况与同人同套正侧背原注；禁止以外观、馆卡用途词或群体叙述代个人身份；未成年人需监护人同意',
             evidence_source='rounds evidence/review; README审核边界; people.tsv; form card文字另列',
             updated_state=f'人物/群像口径{len(person_like)}；缺原注仍大'),
        dict(gate='strict', code='S5', condition='同人同套正/侧/背与多角度成套覆盖',
             rule_or_requirement='严格准入需同人同套可见多视角；老年、少年男、少女、婚礼双方、婚后等仍缺成套',
             baseline_state='基线缺同人同套侧背；L3多数支系0严格',
             affected_records=total_new, total_scope=total_new,
             records_examples=(f'新图view含背面/back/侧后={back_count}；r8/r9/r10均报告同人同套正/侧/背全身0；'
                               'zhoucheng-wedding同场正/背/侧后但非同套全件、非四视图；形制仅离体正反/多角度'),
             next_action='优先周城实婚新娘/新郎、甸南新娘、杨文焕/张岳芳/赵焕珍/段银开/杨艺华/施达、玄金花同人正侧背；补少年男/少女与监护人同意',
             evidence_source='image-ledger.csv view; r8/r9/r10 README; zhoucheng-wedding figures.tsv; readiness-update.csv same_person_same_suit',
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
                               f"research cells {forms['total']['cells']}；branch_claim非空0；正式矩阵/严格/可发布增量0"),
             next_action='补原征集卡、采集村、带尺标同平面正背、解扣/内面/衬里近照与授权后另走正式准入',
             evidence_source='atlas-form-pilot/docs/atlas-furen-form-r3..r3h/observations.json; atlas-garment-study/observations.json',
             updated_state=f"180件/260原照；branch_claim=0；正式矩阵增量0"),
        dict(gate='publishable', code='P1', condition='影像再分发许可（rights=public/redistributable）',
             rule_or_requirement='发布资格需经复核的权利结论；填rights=public/redistributable',
             baseline_state='基线可发布0；金华18张严格亦缺授权',
             affected_records=total_new - redistrib, total_scope=total_new,
             records_examples=('新图rights分布：' + '|'.join(f'{k or "空"}:{v}' for k, v in rights_counter.most_common(8)) +
                               '；texts-r8 5图版为公有领域但仅内部研究口径；overseas-r8 81幅license_class=redistributable含80许可候选(29现代人像待肖像复核)+1弱出处研究'),
             next_action='逐图取得公开/可再分发书面或页面明示许可并留复核引用；未获许可不上传、不推送',
             evidence_source='image-ledger.csv rights; texts-r8 README; overseas-r8 skipped note; baseline gate-checklist',
             updated_state=f'可发布0；新图rights=public/redistributable {redistrib}/{total_new}（全部来自overseas-r8许可候选，缺publishable=yes/review_ref/肖像复核）'),
        dict(gate='publishable', code='P2', condition='人物肖像同意/人格权清理',
             rule_or_requirement='人物照需同意或公开授权；器物照不适用肖像但仍需影像许可',
             baseline_state='基线可发布0；金华人物照同样缺同意',
             affected_records=len(person_like), total_scope=total_new,
             records_examples=f'新图人物/群像口径{len(person_like)}；README均标人物照无肖像同意/未成年需监护人同意；器物/局部约{total_new-len(person_like)}不适用肖像但仍缺影像许可',
             next_action='取得肖像同意或改为不识别个人/仅器物图；儿童少年需监护人同意',
             evidence_source='rounds README/review/people.tsv; image-ledger rights/person_or_object',
             updated_state=f'肖像同意0；人物口径{len(person_like)}'),
        dict(gate='publishable', code='P3', condition='publishable=yes及权利复核引用review_ref',
             rule_or_requirement='发布资格需要经复核的权利与肖像结论，填publishable=yes和审核引用',
             baseline_state='基线发布0/18严格',
             affected_records=total_new, total_scope=total_new,
             records_examples=f'new strict_delta合计{strict_delta_sum}、publishable_delta合计{pub_delta_sum}；未创建任何发布审核记录；overseas-r8已提交92图声明80条publishable-candidate/publishable_delta=1但缺publishable=yes+review_ref+admission且29现代人像肖像待核，应用publishable_delta=0',
             next_action='待权利/肖像/审核链齐备后另建发布审核表并复核；不得以批内status或publishable_delta自认发布',
             evidence_source='image-ledger.csv strict_delta/publishable_delta; baseline run.json',
             updated_state='publishable=yes 0；可发布0'),
        dict(gate='publishable', code='P4', condition='第三方内容链与高清原件授权（水印/预览/社区帖/翻拍/历史扫描/媒体供图）',
             rule_or_requirement='馆藏预览、社区帖、画册页翻拍、历史扫描、媒体/通讯员供图均需核原始权利链',
             baseline_state='基线可发布0；来源链未核',
             affected_records=total_new, total_scope=total_new,
             records_examples=('r7馆藏图水印/无馆藏号0/34；r3辅仁254原照与r3h 52单照带馆方水印；r5画册页翻拍13；'
                               'r8/r9/r10媒体/通讯员供图与社区/微信/预览；archive Wayback存档；texts IA公有领域扫描；'
                               'r9/r10 48小时预览/JS壳/验证页止点仍存；overseas 80许可候选含Commons/Wellcome/SMVK/Europeana，28-29现代人像需肖像或ghost化'),
             next_action='按来源族逐项核授权链与原件；公开页/存档页/公有领域扫描不自动等同再分发许可',
             evidence_source='rounds sources/limits/verification; texts/archive README; image-ledger source_url/limits',
             updated_state=f'可发布0；新图{total_new}全部缺可分发/肖像复核'),
        dict(gate='publishable', code='P5', condition='基线金华18严格照片与完整包发布门禁',
             rule_or_requirement='严格照18张可发布仍0；完整包/授权/肖像缺口未解',
             baseline_state='可发布0/18；完整包未达标',
             affected_records=18, total_scope=18,
             records_examples='金华18张严格人物/部件照仍缺授权与肖像结论；研究图不改变完整包门禁',
             next_action='先补金华已严格18张授权与肖像；再走发布审核',
             evidence_source='docs/atlas-evidence-index.md; build/atlas-index-continuation coverage',
             updated_state='可发布0/18；完整包未达标'),
    ]
    with open(HERE / 'gate-checklist.csv', 'w', encoding='utf-8', newline='') as fh:
        fields = list(gate_rows[0].keys())
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        w.writerows(gate_rows)

    # 11) summary / delta / priorities / README / report-data
    # We will build them in separate helper script for readability.
    verified = dict(
        ledger_rows=ledger_rows, batches=[{k: v for k, v in b.items() if k not in ('ledger', 'normalized', 'evidence', 'review', 'sources', 'literature', 'branch_scope', 'search_log', 'dedup', 'image_delta', 'report_map')}
                                           for b in batches],
        batch_counts={b['name']: dict(images=len(b['ledger']), unique_sha=b['unique_sha'],
                                      unique_dhash64=b['unique_dhash64'],
                                      dhash_collisions=len(b['dhash_collisions']),
                                      join_exact=b['join_exact'], join_fallback=b['join_fallback'],
                                      branch_annotation_diffs=b['branch_annotation_diffs'],
                                      literature=len(b['literature']), sources=len(b['sources']))
                      for b in batches},
        fixed=fixed, skipped=skipped, literature=lit_counts,
        forms=forms, zhoucheng_wedding=dict(files_checked=zw['files_checked'], errors=zw['errors'],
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
                        declared_publishable_delta_sum=declared_pub_delta_sum, overseas_license_candidates=ov_license_candidates, overseas_redistributable=ov_redistrib),
    )
    (BUILD / 'verification-data.json').write_text(json.dumps(verified, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('ledger rows', len(ledger_rows), 'formal batches', len(batches), 'fixed counts', fixed['counts'])
    print('matrix cells', fixed['matrix_cells'], 'research cells', fixed['research_cells_before'], '->', fixed['research_cells_after'],
          'strict cells', fixed['strict_cells_after'], 'new research cells', fixed['new_research_cell_count'])
    print('forms total', forms['total'], 'errors', len(forms['errors']))
    print('zw', verified['zhoucheng_wedding'])
    print('skipped', [(s['batch'], s['status'], s['counted']) for s in skipped])


if __name__ == '__main__':
    main()
