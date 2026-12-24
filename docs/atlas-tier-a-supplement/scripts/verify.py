# -*- coding: utf-8 -*-
"""Structural / cross-reference / boundary verification for atlas-tier-a-supplement."""
import base64, csv, hashlib, json, re, subprocess
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
WS = BASE.parent.parent
WORK = WS / 'build' / 'atlas-tier-a-supplement'
REPORT = WORK / 'report' / 'offline-report.html'
OUT = BASE / 'verification.json'

def rows(name):
    with (BASE / name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))

def main():
    checks = []
    def chk(name, ok, detail=''):
        checks.append({'check': name, 'pass': bool(ok), 'detail': str(detail)})

    ev = rows('evidence.csv'); cap = rows('captions.csv'); dd = rows('dedup.csv')
    rev = rows('review.csv'); src = rows('sources.csv'); lit = rows('literature.csv'); sl = rows('search-log.csv')
    chk('row counts', len(ev)==21 and len(cap)==29 and len(dd)==109 and len(rev)==14 and len(src)==22 and len(lit)==20 and len(sl)==22,
        f'ev={len(ev)} cap={len(cap)} dd={len(dd)} rev={len(rev)} src={len(src)} lit={len(lit)} sl={len(sl)}')
    for label, data, key in [('evidence','ev','evidence_id'),('captions','cap','caption_id'),('dedup','dd','cid'),('review','rev','review_id'),('sources','src','source_id'),('literature','lit','lit_id'),('search-log','sl','log_id')]:
        ids = [r[key] for r in locals()[data]]
        chk(f'{label} unique ids', len(ids)==len(set(ids)) and all(ids), f'{len(ids)} ids')
    # evidence fields & deltas
    chk('evidence strict/publishable zero', all(r['strict_delta']=='0' and r['publishable_delta']=='0' for r in ev), 'all 0')
    chk('evidence themes T1-T4', Counter(r['theme'] for r in ev)==Counter({'T3':17,'T1':2,'T2':1,'T4':1}), Counter(r['theme'] for r in ev))
    chk('evidence caption/source/basis/auth nonempty', all(all(r[k].strip() for k in ('caption_original','caption_type','person_or_object','occasion','occasion_basis','identity_basis','photo_credit','rights_status','evidence_tier','limits','source_url')) for r in ev), '')
    # source refs
    src_ids = {r['source_id'] for r in src}
    chk('evidence source_id in sources', all(r['source_id'] in src_ids for r in ev), sorted({r['source_id'] for r in ev}))
    chk('captions source_id in sources', all(r['source_id'] in src_ids for r in cap), '')
    blob = ' '.join(' '.join(r.values()) for lst in (ev, cap, rev, lit, sl) for r in lst)
    used=set()
    for r in src:
        sid=r['source_id']; url=r['url']; host=re.sub(r'^https?://','',url).split('/')[0]
        if sid in blob or url in blob or host in blob or r['family'] in blob or r['title'][:15] in blob:
            used.add(sid)
    chk('all sources referenced somewhere', used==src_ids, f'missing={sorted(src_ids-used)}')
    # dedup linkage
    cnt = Counter(r['decision'] for r in dd)
    chk('dedup decisions', cnt['new']==21 and cnt['new']+cnt['old-near']+cnt['old-duplicate']+cnt['excluded-out-of-scope']+cnt['excluded-ambiguous']+cnt['excluded-scope']+cnt['excluded-video-frame']==109, dict(cnt))
    new_eids = sorted(r['evidence_id'] for r in dd if r['decision']=='new')
    chk('dedup new evidence ids match evidence', new_eids==sorted(r['evidence_id'] for r in ev), f'{len(new_eids)}')
    chk('dedup hashes formatted', all(len(r['sha256'])==64 and re.fullmatch(r'[0-9a-f]{16}', r['dhash']) for r in dd), '')
    # captions link
    chk('captions cover all evidence', all(any(c['evidence_id_or_old']==e['evidence_id'] and c['lang']=='zh' for c in cap) for e in ev), '')
    chk('captions include 8 old English supplements', sum(1 for c in cap if c['lang']=='en')==8, '')
    # review
    chk('review themes cover T1-T4', {'T1','T2','T3','T4'} <= {r['theme'] for r in rev}, Counter(r['theme'] for r in rev))
    chk('review deltas zero', all(r['strict_delta']=='0' and r['publishable_delta']=='0' for r in rev), '')
    # report-image-map and report
    rim = rows('report-image-map.csv')
    chk('report-image-map rows=21', len(rim)==21, len(rim))
    chk('report-image-map hashes match evidence', all(next(e for e in ev if e['evidence_id']==r['evidence_id'])['sha256']==r['original_sha256'] for r in rim), '')
    chk('selected originals exist in ignored dir', all((WS/r['original_path']).exists() for r in rim), len({r['original_path'] for r in rim}))
    chk('no image bytes under docs dir', not any(p.suffix.lower() in ('.jpg','.jpeg','.png','.webp','.gif') for p in BASE.rglob('*')), 'safe text only')
    chk('report in ignored dir', REPORT.exists() and WORK in REPORT.parents and BASE not in REPORT.parents, str(REPORT.relative_to(WS)) if REPORT.exists() else 'missing')
    if REPORT.exists():
        raw = REPORT.read_text(encoding='utf-8', errors='replace')
        chk('report has no external href', 'href="http' not in raw and "href='http" not in raw and 'href="//' not in raw, '')
        chk('report has no external src', not re.search(r'src=["\']https?://', raw) and not re.search(r'<link[^>]+href=["\']https?://', raw), '')
        chk('report has no external script', not re.search(r'<script[^>]+src=["\']', raw), '')
        chk('report images are data URIs', raw.count('data:image/jpeg;base64,')==21, raw.count('data:image/jpeg;base64,'))
        chk('report has no image file refs', not re.search(r'src=["\'][^"\']*\.(?:jpg|jpeg|png|webp)', raw), '')
    # offline qa if present
    qa_path = BASE / 'offline-qa.json'
    if qa_path.exists():
        qa = json.loads(qa_path.read_text(encoding='utf-8'))
        checks_qa = qa.get('checks', [])
        ok = len(checks_qa)==2 and all(c.get('onLine') is False and c.get('externalLinks')==0 and c.get('externalResources')==0 and c.get('decoded')==c.get('images')==21 and c.get('embedded')==21 and c.get('overflowing')==0 and c.get('scrollWidth',99999)<=c.get('viewport',0) and c.get('honestScrollWidth',99999)<=c.get('viewport',0) for c in checks_qa)
        chk('offline-qa 1280/390 pass', ok, [ (c.get('viewport'), c.get('decoded'), c.get('externalLinks'), c.get('overflowing')) for c in checks_qa])
    # old ledger untouched
    try:
        out = subprocess.check_output(['git','-C',str(WS),'status','--porcelain','--','docs/atlas-collection-round7','docs/atlas-attribution-fix','docs/atlas-geography-check','docs/atlas-draw-readiness','docs/atlas-collection-round10'], text=True)
        chk('read-only old dirs unmodified (git)', out.strip()=='' , out.strip()[:300])
    except Exception as e:
        chk('read-only old dirs unmodified (git)', False, str(e))
    passed = all(c['pass'] for c in checks)
    result = {'generated_at':'2026-12-20','pass':passed,'total':len(checks),'passed':sum(1 for c in checks if c['pass']),'checks':checks,
              'counts':{'evidence':len(ev),'captions':len(cap),'dedup':len(dd),'review':len(rev),'sources':len(src),'literature':len(lit),'search_log':len(sl),'strict_delta':0,'publishable_delta':0},
              'dedup_decisions':dict(cnt)}
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({'pass':passed,'passed':result['passed'],'total':result['total']}, ensure_ascii=False))
    if not passed:
        for c in checks:
            if not c['pass']: print('FAIL', c['check'], c['detail'])
        raise SystemExit(1)

if __name__ == '__main__':
    main()
