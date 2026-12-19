"""Build the local atlas evidence index from read-only Git and CSV inputs."""
import argparse
import csv
import io
import json
import re
import sys
import tempfile
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

import yaml
from inputs import (AGES, COHORTS, FIELDS, IMAGE_KINDS, JINHUA, LANES, REQUIRED, VIEWS,
                    Snapshot, candidates, clean_urls, digest, exchange, lane_records, ledger_record,
                    many, normalized, relative, rows, text, url)

from reviews import AUDIT_FIELDS, apply_identity_reviews, reviewed_form
from continuation import Batch, PILOT_REVISION

LOCAL = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(LOCAL / "skills/dali-costume-evidence-intake/scripts"))
from dedupe import dhash, ham  # noqa: E402

COUNTS = ("strict", "candidate", "research", "publishable", "counterevidence", "excluded")
RANK = {"strict": 0, "research": 1, "candidate": 2, "counterevidence": 3, "excluded": 4}
MARKERS = ("未知", "不适用", "未证")
AXES = {
    "gender": ("men", "women"),
    "age": ("幼童", "儿童", "少年", "青年", "中年", "老年"),
    "age_band": AGES,
    "cohort": COHORTS,
    "marital_status": ("未婚", "婚后", "丧偶"),
    "role": ("新郎", "新娘"),
    "occasion": ("daily", "labor", "festival", "wedding", "mourning", "stage"),
    "parts": (),
    "view": VIEWS,
    "era": (),
    "age_band×view": tuple(f"{a}×{v}" for a in AGES for v in VIEWS),
    "cohort×view": tuple(f"{a}×{v}" for a in COHORTS for v in VIEWS),
}
ALIASES = {
    "gender": {"男": "men", "male": "men", "女": "women", "female": "women", "none": "不适用"},
    "age": {"child": "儿童", "young": "青年", "middle": "中年", "elder": "老年"},
    "age_band": {"child": "儿童", "girl": "少女", "young": "青年", "middle": "中年", "elder": "老年", "bride": "新娘"},
    "view": {"front": "正面", "side": "侧面", "profile": "严格侧面", "back": "背面", "three-quarter": "斜侧", "detail": "特写"},
    "marital_status": {"married": "婚后", "已婚": "婚后", "unmarried": "未婚", "widowed": "丧偶"},
    "role": {"bride": "新娘", "groom": "新郎"},
    "occasion": {"日常": "daily", "劳作": "labor", "节庆": "festival", "婚礼": "wedding"},
}


def atomic(path, raw):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
        try:
            handle.write(raw)
            handle.close()
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)


def json_file(path, data):
    atomic(path, (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode())


def csv_file(path, fields, records):
    data = io.StringIO(newline="")
    writer = csv.DictWriter(data, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    atomic(path, data.getvalue().encode())


def main_records(snap, path, work, sources):
    data = snap.yml(path, work)
    if "/photo-candidates/" in path:
        return list(candidates(data))
    excerpt = relative(data.get("excerpt"))
    if excerpt and not data.get("quote"):
        excerpt_path = excerpt if excerpt.startswith("01-evidence/") else "01-evidence/" + excerpt
        quoted = [line[2:] for line in snap.read(excerpt_path, work).decode("utf-8-sig").splitlines()
                  if line.startswith("> ")]
        if quoted:
            data["quote"] = "\n".join(quoted)
    return list(ledger_record(data, sources)) if data.get("id") else []


def input_paths(snap, work):
    if snap.label == "main":
        kinds = {"photos", "literature", "objects", "negative", "oral", "photo-candidates"}
        return [p for p in snap.paths("01-evidence/", work)
                if p.split("/")[1] in kinds and p.endswith(".yaml")]
    if snap.label == "pilot":
        paths = [p for p in snap.paths(JINHUA + "/", work) if
                 "/quota-records/" in p or Path(p).name in {
                     "figures.csv", "quota-figures.csv", "candidate-groups.csv",
                     "batch-07-candidates.csv", "video-sources.csv"}]
        return paths + [p for p in snap.paths("build/jinhua-branch/batch-07-social/", work)
                        if p.endswith("/manifest-proposed.csv")]
    lane = snap.label.removeprefix("lane-")
    return [p for p in snap.paths(f"build/jinhua-branch/batch-07-{lane}/", work)
            if p.endswith(("/findings-manifest.csv", "/video-sources.csv"))]


def source_meta(snap, work):
    paths = snap.paths("02-form/sources/", work)
    records = [snap.yml(p, work) for p in paths if p.endswith(".yaml") and snap.read(p, work)]
    return {r["id"]: r for r in records if r.get("id")}


def scan(snap, work, failures):
    found = []
    sources = source_meta(snap, work) if snap.label == "main" else {}
    for path in input_paths(snap, work):
        try:
            if snap.label == "main":
                raw = main_records(snap, path, work, sources)
            elif path.endswith(".yaml"):
                data = snap.yml(path, work)
                raw = list(ledger_record(data, {}, pilot=True)) if data.get("id") else []
            else:
                raw = lane_records(rows(snap.read(path, work)), path)
            for item in raw:
                found.append(normalized(item, snap.label, path))
        except (OSError, ValueError, csv.Error, UnicodeError, TypeError, yaml.YAMLError) as err:
            failures.append(dict(origin=snap.label, path=path, error=type(err).__name__, next="修复格式后重跑"))
    return found


def identify(row):
    if row["sha256"]:
        return "sha256:" + row["sha256"]
    if row["media_url"]:
        return "media:" + row["media_url"]
    if row["source_url"] and row["locator"]:
        return "located:" + digest("\0".join((row["kind"], row["source_url"], row["locator"])).encode())
    return "record:" + row["origin"] + ":" + row["record_id"]


def relation(row):
    return (row["origin"], row["origin_path"], row["record_id"], row["branch"],
            row["media_url"], row["sha256"])


def image_info(records, snapshots, exchange_roots, out, cache, failures):
    media = {}
    for row in records:
        declared = row["sha256"]
        path = row["local_path"]
        origin = row["origin"]
        raw = b""
        if row["kind"] in IMAGE_KINDS and path:
            try:
                if origin in snapshots:
                    snap = snapshots[origin]
                    in_git = path in snap.files
                    raw = snap.read(path, row["scope"] == "snapshot-change" or not in_git)
                    row["pixel_basis"] = "committed-bytes" if in_git and row["scope"] == "baseline" else "local-bytes"
                else:
                    root = exchange_roots[origin].resolve()
                    resolved = (root / path).resolve()
                    raw = resolved.read_bytes() if resolved.is_relative_to(root) and resolved.is_file() else b""
                    row["pixel_basis"] = "local-bytes"
                if not raw:
                    raise FileNotFoundError
                local_sha = digest(raw)
                row["local_sha256"] = local_sha
                info = cache.get(local_sha)
                thumb = out / "thumbs" / (local_sha + ".jpg")
                if info is None or not thumb.is_file():
                    with Image.open(io.BytesIO(raw)) as source:
                        source.load()
                        width, height = ImageOps.exif_transpose(source).size
                        info = (width, height, dhash(io.BytesIO(raw)))
                        display = ImageOps.exif_transpose(source).convert("RGB")
                        display.thumbnail((240, 180))
                        buffer = io.BytesIO()
                        display.save(buffer, format="JPEG", quality=82)
                        atomic(thumb, buffer.getvalue())
                    cache[local_sha] = info
                row["width"], row["height"] = map(str, info[:2])
                row["dhash"] = info[2]
                if declared and declared != local_sha:
                    if origin == "main" and "/photo-candidates/" in row["origin_path"]:
                        row["limits"] = many([row["limits"], "已验本地副本，母图哈希沿台账"])
                        row["pixel_basis"] = "local-derivative"
                    else:
                        failures.append(dict(origin=origin, path=path, error="SHA256与本地字节不同",
                                             next="复核是否为原件的缩放副本；核对原始SHA256"))
                        row["limits"] = many([row["limits"], "哈希冲突，暂按本地版本，人工复核"])
                        row["sha256"] = local_sha
                        if row["status"] == "strict":
                            row["status"], row["admission"] = "candidate", ""
                        row["publishable"] = ""
                else:
                    row["sha256"] = local_sha
                media[identify(row)] = thumb
            except (OSError, ValueError, Image.DecompressionBombError) as err:
                row["pixel_basis"] = ""
                if row["scope"] == "exchange" and row["status"] == "strict" and not declared:
                    row["status"], row["admission"], row["publishable"] = "candidate", "", ""
                failures.append(dict(origin=origin, path=path, error=type(err).__name__,
                                     next="恢复合法本地文件，再运行原命令"))
        if not row["pixel_basis"] and row["width"] and row["height"]:
            row["pixel_basis"] = "ledger"
        row["asset_id"] = identify(row)
    return media


def link_media(records):
    # Verified media URLs with exactly one associated byte identity can link
    # records without local bytes. Multi-image article URLs are never used here.
    aliases = defaultdict(set)
    for row in records:
        if row["media_url"] and row["sha256"]:
            aliases[row["media_url"]].add(row["asset_id"])
    for row in records:
        choices = aliases.get(row["media_url"], ())
        if not row["sha256"] and len(choices) == 1:
            row["asset_id"] = next(iter(choices))


def family_groups(records, main_sources, pilot_sources):
    # A family asserted by a ledger connects alternate pages to the same
    # original. Different pages alone never establish independence.
    pages = defaultdict(set)
    for item in [*main_sources.values(), *pilot_sources]:
        page = url(item.get("url"))
        if page and item.get("source_family"):
            pages[page].add(text(item["source_family"]))
    for row in records:
        if row["source_url"] and row["source_family"]:
            pages[row["source_url"]].add(row["source_family"])
    parents = {}
    def root(value):
        while value in parents:
            value = parents[value]
        return value
    for families in pages.values():
        if families:
            canonical = min(families)
            for family in sorted(families - {canonical}):
                left, right = sorted((root(family), root(canonical)))
                if left != right:
                    parents[right] = left
    for row in records:
        choices = pages.get(row["source_url"], ())
        if row["source_family"] or choices:
            row["source_family"] = root(row["source_family"] or min(choices))


def value(row, axis):
    raw = row[axis]
    if axis == "cohort":
        tags = set(raw.split("|")) - {""}
        age = set(value(row, "age"))
        gender = set(value(row, "gender"))
        role = set(value(row, "role"))
        if "men" in gender and "少年" in age:
            tags.add("少年男")
        if "少女" in age:
            tags.add("少女")
        if "老年" in age:
            tags.add("老年")
        if "婚后" in value(row, "marital_status"):
            tags.add("婚后")
        if "wedding" in value(row, "occasion"):
            tags.update(f"婚礼{r}" for r in ("新娘", "新郎") if r in role)
        raw = "|".join(sorted(tags))
    if axis in {"age", "age_band", "cohort", "gender", "role", "marital_status"} and not raw:
        if row["person_or_object"] in {"object", "part", "garment"}:
            return ["不适用"]
    aliases = ALIASES.get(axis, {})
    return [aliases.get(v, v) for v in raw.split("|") if v] or ["未知"]


def axis_values(row, axis):
    if "×" not in axis:
        return value(row, axis)
    left, right = axis.split("×")
    return [f"{a}×{b}" for a in value(row, left) for b in value(row, right)]


def buckets(row):
    cols = [row["status"]] if row["status"] in COUNTS else []
    if row["publishable"] == "yes" and row["status"] in {"strict", "research"}:
        cols.append("publishable")
    return cols


def count_material(records, *, key="view_id"):
    status = {}
    publishable = set()
    for row in records:
        asset = row.get(key) or row["asset_id"]
        if row["status"] in RANK and RANK[row["status"]] < RANK.get(status.get(asset), 99):
            status[asset] = row["status"]
        if "publishable" in buckets(row):
            publishable.add(asset)
    counts = Counter(status.values())
    counts["publishable"] = len(publishable)
    return {label: counts[label] for label in COUNTS}


def queue_evidence(counts):
    for key, label in (("strict", "有严格记录"), ("research", "有研究线索"), ("candidate", "有待核候选")):
        if counts[key]:
            return label
    return "待搜证"


def matrix(branches, records, part_ids, form_revision="", stock_revision=""):
    groups = defaultdict(list)
    for row in records:
        groups[row["branch"]].append(row)
    coverage, cells, gaps = [], [], []
    for branch, metadata in branches.items():
        subset = groups[branch]
        counts = count_material(subset)
        families = {row["source_family"] for row in subset if row["source_family"]
                    and row["status"] in {"strict", "research"}}
        maturity, form_scope, form_source = reviewed_form(branch, form_revision, stock_revision)
        coverage.append(dict(branch=branch, name=metadata.get("names", {}).get("zh", ""),
                             catalogue_level=metadata.get("level", ""), queue_evidence=queue_evidence(counts),
                             form_maturity=maturity or "未专项评估", form_scope=form_scope, form_source=form_source,
                             documented_families=len(families), **counts))
        for axis, expected in AXES.items():
            seen = defaultdict(list)
            for row in subset:
                for item in axis_values(row, axis):
                    seen[item].append(row)
            expected = tuple(part_ids) if axis == "parts" else expected
            markers = MARKERS if "×" not in axis else ()
            for item in dict.fromkeys((*expected, *markers, *sorted(seen))):
                counts = count_material(seen[item])
                cells.append(dict(branch=branch, axis=axis, value=item, **counts,
                                  evidence_state="有记录" if seen[item] else "未证"))
                if item in expected and not counts["strict"] and metadata.get("level") == "L3":
                    weight = {"cohort×view": 0, "parts": 1, "cohort": 2, "view": 3, "age_band": 4}.get(axis, 5)
                    gaps.append(dict(branch=branch, axis=axis, value=item, priority=weight,
                                     current_evidence=queue_evidence(counts), research=counts["research"],
                                     candidate=counts["candidate"], form_scope=form_scope,
                                     next="保留局部研究用途，补原刊图注、相应视角与授权" if counts["research"] else
                                          "复核已登记影像及其归属" if counts["candidate"] else
                                          "查具名服式、地点与原始图版"))
    gaps.sort(key=lambda row: (row["priority"], row["axis"], row["value"], row["branch"]))
    return coverage, cells, gaps


def visual_outputs(out, records, media, reviews=()):
    qual = []
    images = {}
    for row in records:
        if row["kind"] not in IMAGE_KINDS:
            continue
        key = row["asset_id"]
        width, height = [int(row[k]) if row[k].isdigit() else 0 for k in ("width", "height")]
        qual.append(dict(asset_id=key, record_id=row["record_id"], origin=row["origin"], branch=row["branch"],
                         width=width or "", height=height or "",
                         quality="未核像素" if not min(width, height) else
                         "短边小于640" if min(width, height) < 640 else "短边至少640",
                         basis=row["pixel_basis"], local_thumbnail="yes" if key in media else ""))
        if re.fullmatch(r"[a-fA-F0-9]{16}", row["dhash"]):
            images.setdefault(key, row["dhash"])
    checked = {frozenset((r["asset_a"], r["asset_b"])): r for r in reviews
               if r["application"] == "并排核验已应用"}
    near = []
    for (left, a), (right, b) in combinations(sorted(images.items()), 2):
        distance = ham(a, b)
        if distance <= 6:
            review = checked.get(frozenset((left, right)))
            near.append(dict(asset_a=left, asset_b=right, distance=distance,
                             decision="人工确认同画面" if review else "待人工复判",
                             review_id=review["review_id"] if review else ""))
    csv_file(out / "image-quality.csv", "asset_id record_id origin branch width height quality basis local_thumbnail".split(), qual)
    csv_file(out / "near-images.csv", "asset_a asset_b distance decision review_id".split(), near)
    # Generate a local paginated contact sheet with stable evidence labels.
    label_by_asset = {}
    for row in records:
        label_by_asset.setdefault(row["asset_id"], row["record_id"])
    thumbs = sorted(media.items())
    for start in range(0, len(thumbs), 48):
        entries = thumbs[start:start + 48]
        sheet = Image.new("RGB", (1000, ((len(entries) + 3)//4) * 206), "white")
        draw = ImageDraw.Draw(sheet)
        for index, (asset, thumb) in enumerate(entries):
            x, y = (index % 4) * 250, (index // 4) * 206
            with Image.open(thumb) as im:
                sheet.paste(im, (x + (250 - im.width)//2, y))
            label = label_by_asset[asset].encode("ascii", "replace").decode()[:24]
            draw.text((x + 8, y + 182), label + "  " + asset[-12:], fill="black")
        buffer = io.BytesIO()
        sheet.save(buffer, format="JPEG", quality=84)
        atomic(out / f"contact-{start//48+1:03d}.jpg", buffer.getvalue())
    for stale in out.glob("contact-*.jpg"):
        if int(stale.stem.split("-")[1]) > (len(thumbs)+47)//48:
            stale.unlink()
    return len(thumbs), len(near)


def ledger_logs(snap, work=False):
    for path in snap.paths("", work):
        relevant = (path.startswith(JINHUA + "/") and snap.label == "pilot" or
                    path.startswith("build/jinhua-branch/batch-07-") or
                    snap.label == "main" and path.startswith("01-evidence/packs/"))
        if not relevant or not (path.endswith(".csv") and "search-log" in Path(path).name):
            continue
        if work and path not in snap.changed:
            continue
        for item in rows(snap.read(path, work)):
            yield dict(origin=snap.label, input_path=path,
                       scope="snapshot-change" if work else "baseline",
                       payload=json.dumps({k: clean_urls(v) for k, v in item.items()
                                           if k and not any(s in k.lower() for s in ("token", "cookie", "authorization"))},
                                          ensure_ascii=False))


def intake_attempts(main):
    for path in main.paths("01-evidence/raw/"):
        if not path.endswith("/meta.yaml"):
            continue
        data = main.yml(path)
        yield dict(origin="main", input_path=path, scope="baseline",
                   source_url=url(data.get("url")), status=text(data.get("completeness")),
                   next=clean_urls(data.get("next") or data.get("missing")))


def pilot_families(pilot):
    return [dict(url=row.get("原文"), source_family="pilot:" + text(row["图组或来源"]))
            for row in rows(pilot.read(JINHUA + "/sources.csv")) if row.get("图组或来源")]


def reconcile(main, branches, records):
    branch_export = {r["branch"] for r in rows(main.read("data/branches.csv"))}
    export_photos = {r["id"] for r in rows(main.read("data/evidence.csv"))}
    actual_photos = {r["record_id"] for r in records if r["origin"] == "main" and
                     r["origin_path"].startswith("01-evidence/photos/") and r["kind"] == "photo"}
    raw_yaml = [p for p in main.paths("02-form/branches/") if p.endswith(".yaml")]
    return dict(branch_catalogue=len(branches), status_yaml_count=len(raw_yaml),
                branch_export=len(branch_export), branch_missing_export=sorted(set(branches)-branch_export),
                branch_extra_export=sorted(branch_export-set(branches)),
                structural_yaml=sorted(Path(p).stem for p in raw_yaml if Path(p).stem not in branches),
                photo_ledger=len(actual_photos), photo_export=len(export_photos),
                photo_missing_export=sorted(actual_photos-export_photos),
                photo_extra_export=sorted(export_photos-actual_photos))


def load_exchange(target, branches, revisions=None):
    if target.is_dir():
        root, path = target, target / "evidence.csv"
        nested = target / "docs" / target.name / "evidence.csv"
        nested_label = f"exchange:{target.name}:{nested.relative_to(target).as_posix()}"
        if nested_label in (revisions or {}) or (not path.exists() and nested.exists()):
            path = nested
    elif target.parent.parent.name == "docs" and (target.parent.parent.parent / ".git").exists():
        root, path = target.parent.parent.parent, target
    else:
        root, path = target.parent, target
    local_path = path.relative_to(root).as_posix()
    label = "exchange:" + root.name + ":" + local_path
    try:
        revision = (revisions or {}).get(label)
        snap = Snapshot(root, label, revision or "HEAD") if (root / ".git").exists() else None
        committed = snap.read(local_path) if snap else path.read_bytes()
        content = committed if revision else path.read_bytes()
        header = next(csv.reader(io.StringIO(content.decode("utf-8-sig"))), [])
        if not set(REQUIRED).issubset(header):
            raise ValueError("exchange schema")
        if committed:
            committed_header = next(csv.reader(io.StringIO(committed.decode("utf-8-sig"))), [])
            if not set(REQUIRED).issubset(committed_header):
                raise ValueError("committed exchange schema")
        form_pilot = root.name == "atlas-form-pilot" and local_path == "docs/atlas-form-pilot/evidence.csv"
        collection = root.name == "atlas-collection" and local_path == "docs/atlas-collection/evidence.csv"
        base = [normalized(exchange(item, branches, form_pilot=form_pilot, collection=collection),
                           label, local_path, scope="exchange")
                for item in rows(committed)]
        pending = [normalized(exchange(item, branches, form_pilot=form_pilot, collection=collection), label, local_path,
                              scope="snapshot-change")
                   for item in rows(content)] if committed != content else []
        if committed != content:
            baseline = {relation(row): row for row in base}
            for row in pending:
                baseline_row = baseline.get(relation(row))
                if baseline_row is not None and dict(row, scope="exchange") == baseline_row:
                    row["scope"] = "unchanged"
            after = {relation(row) for row in pending}
            pending.extend(dict(row, scope="snapshot-removal") for row in base if relation(row) not in after)
            pending = [r for r in pending if r["scope"] != "unchanged"]
        info = dict(digest=digest(content), baseline_digest=digest(committed),
                    imported_rows=len(base), pending_rows=len(pending),
                    commit=snap.head if snap else "", source_path=local_path)
        return label, root, base, pending, info, None
    except (OSError, ValueError, UnicodeError, csv.Error) as err:
        failure = dict(origin=label, path=local_path, error=type(err).__name__,
                       next="补齐UTF-8 CSV 及交换字段，原命令续跑")
        return label, root, [], [], {}, failure


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", required=True, type=Path)
    parser.add_argument("--workspaces", required=True, type=Path,
                        help="directory containing the pilot and the four lane workspaces")
    parser.add_argument("--exchange", action="append", default=[], type=Path,
                        help="workspace with evidence.csv or an individual CSV")
    parser.add_argument("--revisions", type=Path, help="pin repository commits and suppress live overlays")
    parser.add_argument("--image-review", type=Path, default=LOCAL / "docs/atlas-image-identity-audit.csv")
    parser.add_argument("--continuation", action="store_true", help="apply the pinned December follow-up")
    parser.add_argument("--out", type=Path, default=LOCAL / "build/atlas-index")
    args = parser.parse_args()
    revisions = json.loads(args.revisions.read_bytes()) if args.revisions else {}
    if args.continuation and not revisions:
        parser.error("--continuation requires --revisions for the original baseline")
    out = args.out.resolve()
    if not out.is_relative_to((LOCAL / "build").resolve()):
        parser.error("--out 必须位于本工具工作区的 build/ 内")
    out.mkdir(parents=True, exist_ok=True)
    (out / "thumbs").mkdir(exist_ok=True)
    snapshots = {"main": Snapshot(args.main, "main", revisions.get("main", "HEAD")),
                 "pilot": Snapshot(args.workspaces / "jinhua-atlas-pilot", "pilot",
                                   PILOT_REVISION if args.continuation else revisions.get("pilot", "HEAD"))}
    snapshots.update({f"lane-{name}": Snapshot(args.workspaces / f"jinhua-lane-{name}", f"lane-{name}",
                                                       revisions.get(f"lane-{name}", "HEAD"))
                      for name in LANES})
    main, pilot = snapshots["main"], snapshots["pilot"]
    branches = {}
    for path in main.paths("02-form/branches/"):
        if path.endswith(".yaml"):
            item = main.yml(path)
            if item.get("id") and item.get("level"):
                branches[item["id"]] = item
    slots = main.yml("02-form/parts-schema.yaml").get("parts", {})
    ALIASES["parts"] = {alias: part for part, definition in slots.items()
                        for alias in [definition.get("name_zh"), *definition.get("aliases", [])] if alias}
    failures, records, changes, logs, inventory = [], [], [], [], {}
    for snap in snapshots.values():
        baseline = scan(snap, False, failures)
        records.extend(baseline)
        current = scan(snap, True, failures) if snap.changed and snap.label not in revisions else baseline
        old = {relation(row): row for row in baseline}
        new = {relation(row): row for row in current}
        for key in sorted(old.keys() | new.keys()):
            if old.get(key) == new.get(key):
                continue
            changes.append(dict(new.get(key) or old[key],
                                scope="snapshot-change" if key in new else "snapshot-removal"))
        logs.extend(ledger_logs(snap))
        if snap.label not in revisions:
            logs.extend(ledger_logs(snap, True))
        inventory[snap.label] = dict(commit=snap.head, baseline_rows=len(baseline),
                                     changed_paths=[] if snap.label in revisions else sorted(snap.changed),
                                     relevant_changed_rows=sum(r["origin"] == snap.label for r in changes))
    exchange_roots = {}
    for target in dict.fromkeys(path.resolve() for path in args.exchange):
        label, root, imported, pending, info, failure = load_exchange(target, branches, revisions)
        if label in exchange_roots:
            if root == exchange_roots[label]:
                continue
            parser.error("同名交换输入，请使用不同的工作区目录名")
        exchange_roots[label] = root
        records.extend(imported)
        changes.extend(pending)
        if failure:
            failures.append(failure)
        else:
            inventory[label] = info
    batch = Batch(args.workspaces) if args.continuation else None
    if batch:
        for name in ("atlas-collection", "atlas-form-pilot"):
            label = f"exchange:{name}:docs/{name}/evidence.csv"
            if label not in inventory or inventory[label]["commit"] != revisions.get(label):
                parser.error(f"--continuation requires the pinned --exchange input {name}")
        batch.integrate(records, branches, exchange_roots, inventory)
        logs.extend(batch.search_logs())
    by_relation = {relation(row): row for row in records}
    records = [by_relation[key] for key in sorted(by_relation)]
    for row in records + changes:
        if row["branch"] and row["branch"] not in branches:
            row["limits"] = many([row["limits"], "原登记归属 " + row["branch"] + " 不在支系目录"])
            row["branch"] = ""
    cache_path = out / "image-cache.json"
    cache = json.loads(cache_path.read_bytes()) if cache_path.exists() else {}
    media = image_info(records, snapshots, exchange_roots, out, cache, failures)
    image_info([r for r in changes if r["scope"] != "snapshot-removal"],
               snapshots, exchange_roots, out, cache, failures)
    link_media(records)
    family_groups(records, source_meta(main, False), pilot_families(pilot))
    review_bytes = args.image_review.read_bytes()
    reviews = apply_identity_reviews(records, rows(review_bytes) + (batch.identity if batch else []))
    csv_file(out / "image-identity-audit.csv", [*AUDIT_FIELDS, "application"], reviews)
    prior_views = {r["view_id"] for r in records if r["scope"] == "baseline" and r["kind"] in IMAGE_KINDS}
    indexed_assets = {r["asset_id"] for r in records if r["scope"] == "baseline"}
    indexed_relations = {(r["asset_id"], r["branch"]) for r in records if r["scope"] == "baseline"}
    for label in sorted(exchange_roots):
        if label not in inventory:
            continue
        imported = [r for r in records if r["origin"] == label]
        assets = {r["asset_id"] for r in imported}
        associations = {(r["asset_id"], r["branch"]) for r in imported}
        picture_views = {r["view_id"] for r in imported if r["kind"] in IMAGE_KINDS}
        inventory[label].update(
            indexed_picture_views=len(picture_views),
            picture_views_unmatched_to_baseline=len(picture_views - prior_views),
            unique_assets=len(assets), new_assets=len(assets - indexed_assets),
            new_associations=len(associations - indexed_relations),
            kinds=dict(Counter(r["kind"] for r in imported)),
            status_counts=dict(Counter(r["status"] for r in imported)),
        )
        prior_views.update(picture_views)
        indexed_assets.update(assets)
        indexed_relations.update(associations)
    form_origin = "exchange:atlas-form-pilot:docs/atlas-form-pilot/evidence.csv"
    form_revision = inventory.get(form_origin, {}).get("commit", "")
    coverage, cells, gaps = matrix(branches, records, slots, form_revision,
                                   inventory.get("exchange:atlas-form-pilot:docs/atlas-existing-review/evidence.csv",
                                                 {}).get("commit", ""))
    if batch:
        batch.outputs(out, csv_file)
    n_thumbs, n_near = visual_outputs(out, records, media, reviews)
    fields = ("branch name catalogue_level queue_evidence form_maturity form_scope form_source "
              "documented_families").split() + list(COUNTS)
    csv_file(out / "coverage.csv", fields, coverage)
    csv_file(out / "matrix.csv", ["branch", "axis", "value", *COUNTS, "evidence_state"], cells)
    csv_file(out / "priority-gaps.csv", "branch axis value priority current_evidence research candidate form_scope next".split(), gaps)
    # Full provenance holds every input observation. Exchange view is one asset
    # association per branch with provenance/captions available through asset_id.
    csv_file(out / "observations.csv", FIELDS, records)
    associations = {}
    for row in sorted(records, key=lambda r: (RANK.get(r["status"], 10), not r["publishable"])):
        associations.setdefault((row["asset_id"], row["branch"]), row)
    csv_file(out / "evidence.csv", FIELDS,
             [dict(row, record_id="AX-" + digest((row["asset_id"] + "\0" + row["branch"]).encode())[:24])
              for row in associations.values()])
    csv_file(out / "captions.csv",
             "asset_id view_id record_id branch source_url locator quote caption limits origin origin_path".split(),
             [r for r in records if r["caption"] or r["quote"] or r["locator"]])
    csv_file(out / "workspace-snapshot.csv", FIELDS, changes)
    csv_file(out / "search-history.csv", "origin input_path scope payload".split(), logs)
    csv_file(out / "search-retry.csv", "origin input_path scope payload".split(),
             [r for r in logs if re.search(r"429|403|超时|限流|受阻|拦截|失败|timeout|blocked", r["payload"], re.I)])
    csv_file(out / "source-attempts.csv", "origin input_path scope source_url status next".split(),
             intake_attempts(main))
    csv_file(out / "failures.csv", "origin path error next".split(),
             [dict(zip(("origin", "path", "error", "next"), f))
              for f in sorted({tuple(f[k] for k in ("origin", "path", "error", "next")) for f in failures})])
    csv_file(out / "sources.csv", ["source_url", "source_family", "observations", "asset_count"],
             [dict(source_url=page, source_family=family, observations=len(group), asset_count=len(set(group)))
              for (page, family), group in source_groups(records).items()])
    csv_file(out / "source-registry.csv", "source_id source_url original_grade family".split(),
             [dict(source_id=k, source_url=url(v.get("url")), original_grade=v.get("grade"),
                   family=v.get("source_family") or "catalogue:" + k)
              for k, v in source_meta(main, False).items()])
    json_file(cache_path, cache)
    counts = count_material(records)
    summary = dict(catalogue=reconcile(main, branches, records), inputs=inventory, records=len(records),
                   image_review_sha256=digest(review_bytes),
                   associations=len(associations), unique_assets=len({r["asset_id"] for r in records}),
                   independent_units=len({r["view_id"] for r in records}),
                   picture_asset_keys=len({r["asset_id"] for r in records if r["kind"] in IMAGE_KINDS}),
                   independent_picture_keys=len({r["view_id"] for r in records if r["kind"] in IMAGE_KINDS}),
                   image_review_states=dict(Counter(r["application"] for r in reviews)),
                   byte_counts=count_material(records, key="asset_id"),
                   counts=counts, kinds=dict(Counter(r["kind"] for r in records)),
                   snapshot_rows=len(changes), snapshot_strict=sum(r["status"] == "strict" and
                   r["scope"] == "snapshot-change" for r in changes),
                   search_log_rows=len(logs), local_thumbnails=n_thumbs, near_pairs=n_near,
                   matrix_cells=len(cells), gap_cells=len(gaps), failure_events=len(failures))
    json_file(out / "run.json", summary)
    lines = ["# 全支系证据覆盖", "", f'唯一素材 {summary["unique_assets"]}，素材—支系关联 {len(associations)}，'
             f'输入观察 {len(records)}，逐图审后汇总单位 {summary["independent_units"]}，'
             f'工作区变更快照 {len(changes)}。', "",
             "|支系|地理层级|排队证据|形制专项复核|家族|严格|候选|研究|可发布|反证|",
             "|---|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for row in coverage:
        lines.append("|" + "|".join(str(row[k]) for k in
                     ("branch", "catalogue_level", "queue_evidence", "form_maturity", "documented_families", "strict",
                      "candidate", "research", "publishable", "counterevidence")) + "|")
    lines.extend(["", "分支计数可以重叠。逐轴补缺见 priority-gaps.csv，来源与文字定位见 observations.csv。"])
    atomic(out / "coverage.md", ("\n".join(lines) + "\n").encode())
    print(json.dumps({k: v for k, v in summary.items() if k != "inputs"}, ensure_ascii=False))


def source_groups(records):
    groups = defaultdict(list)
    for row in records:
        if row["source_url"]:
            groups[(row["source_url"], row["source_family"])].append(row["asset_id"])
    return dict(sorted(groups.items()))


if __name__ == "__main__":
    run()
