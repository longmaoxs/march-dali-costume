"""Read-only adapters for the project ledgers and the exchange format."""
import csv
import hashlib
import io
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import yaml

FIELDS = """record_id source_url source_family locator quote branch locality era kind
sha256 local_path person_or_object gender age marital_status role occasion parts view
wear_state rights status limits legacy_id legacy_grade legacy_status attribution
research_grade admission publishable review_ref media_url caption variants age_band
cohort scope origin origin_path width height dhash asset_id local_sha256 pixel_basis view_id""".split()
REQUIRED = FIELDS[:23]
JINHUA = "01-evidence/jianchuan-jinhua-branch"
LANES = ("academic", "gov", "ugc", "overseas")
AGES = ("幼童", "儿童", "少女", "青年", "中年", "老年", "新娘")
COHORTS = ("少年男", "少女", "婚礼新郎", "婚礼新娘", "婚后", "老年")
VIEWS = ("正面", "斜侧", "严格侧面", "背面", "特写")
IMAGE_KINDS = {"photo", "illustration", "exhibition", "craft", "festival-craft", "wedding",
               "documentary", "festival-stage", "market-craft", "catalogue-preview"}
HEX = re.compile(r"[0-9a-f]{64}")
# Preserve known public content locators. Everything else, including signatures,
# cookies, account hints and nested redirect URLs, is dropped.
PUBLIC_QUERY = {"id", "p", "page", "articleid", "aid", "docid", "sn", "idx", "mid", "__biz", "v"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def text(value):
    return "" if value is None else str(value).strip()


def many(value):
    values = value if isinstance(value, list) else text(value).split("|")
    return "|".join(dict.fromkeys(text(item) for item in values if text(item)))


def url(value):
    try:
        parsed = urlsplit(text(value))
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            return ""
        host = parsed.hostname.lower()
        if ":" in host:
            host = f"[{host}]"
        port = parsed.port
        if port and (parsed.scheme, port) not in {("http", 80), ("https", 443)}:
            host += f":{port}"
    except ValueError:
        return ""
    pairs = [(k, v) for k, v in parse_qsl(parsed.query)
             if k.lower() in PUBLIC_QUERY and re.fullmatch(r"[a-zA-Z0-9_=.-]{1,100}", v)]
    fragment = parsed.fragment if re.fullmatch(r"page=\d+", parsed.fragment) else ""
    return urlunsplit((parsed.scheme, host, parsed.path or "/", urlencode(sorted(pairs)), fragment))


def clean_urls(value):
    return re.sub(r"""https?://[^\s<>"'，。；、）]+""",
                  lambda match: url(match[0]), text(value))


def relative(value):
    path = Path(text(value))
    if not value or path.is_absolute() or ".." in path.parts or "://" in str(value):
        return ""
    return path.as_posix()


def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))) if raw else []


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args],
                                   env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"})


class Snapshot:
    """Pin HEAD, and expose changed files only through a separate overlay."""
    def __init__(self, root, label, revision="HEAD"):
        self.root = root.resolve()
        self.label = label
        self.head = git(root, "rev-parse", "--verify", revision + "^{commit}").decode().strip()
        self.files = set(git(root, "ls-tree", "-rz", "--name-only", self.head).decode().strip("\0").split("\0"))
        tracked_changes = git(root, "diff", "--no-renames", "--name-only", "-z", self.head, "--")
        untracked = git(root, "ls-files", "-z", "--others", "--exclude-standard")
        self.changed = set((tracked_changes + untracked).decode().strip("\0").split("\0")) - {""}

    def read(self, path, work=False):
        if work:
            target = (self.root / path).resolve()
            return target.read_bytes() if target.is_relative_to(self.root) and target.is_file() else b""
        if path not in self.files:
            return b""
        if path not in self.changed:
            # Direct read is only an optimization for clean paths. Metadata and
            # image records are otherwise read from the pinned Git tree.
            target = (self.root / path).resolve()
            if target.is_relative_to(self.root) and target.is_file():
                return target.read_bytes()
        return git(self.root, "show", f"{self.head}:{path}")

    def paths(self, prefix, work=False):
        return sorted(p for p in self.files | (self.changed if work else set()) if p.startswith(prefix))

    def yml(self, path, work=False):
        return yaml.safe_load(self.read(path, work)) or {}


def normalized(raw, origin, origin_path, *, scope="baseline"):
    row = {key: clean_urls(raw.get(key)) for key in FIELDS}
    row.update(origin=origin, origin_path=origin_path, scope=scope)
    row["record_id"] = text(raw.get("record_id"))
    row["source_url"] = url(raw.get("source_url"))
    row["media_url"] = url(raw.get("media_url"))
    row["local_path"] = relative(raw.get("local_path"))
    row["parts"] = many(raw.get("parts"))
    row["variants"] = many(raw.get("variants"))
    row["cohort"] = many(raw.get("cohort"))
    if row["research_grade"] not in {"S", "A", "B", "C", "X"}:
        row["research_grade"] = ""
    row["sha256"] = row["sha256"].lower() if HEX.fullmatch(row["sha256"].lower()) else ""
    if not row["record_id"]:
        identity = [origin, origin_path, row["source_url"], row["locator"], row["media_url"], row["sha256"]]
        row["record_id"] = "AX-" + digest("\0".join(identity).encode())[:24]
    return row


def ledger_record(data, sources, *, pilot=False):
    kind = data.get("type", "")
    source = sources.get(text(data.get("source")), {})
    source_url = source.get("url") or url(data.get("source")) or data.get("url")
    family = data.get("source_family") or source.get("source_family") or (
        "catalogue:" + source["id"] if source.get("id") else "")
    branches = data.get("branches") or [data.get("branch")]
    state = data.get("wear_state", "")
    subject = data.get("subject_type") or (
        "object" if kind == "object" or state in {"object", "flat", "mannequin", "display"} else
        "person" if state == "worn" else "")
    independent = not (data.get("reference_only") or data.get("derived_from") or data.get("crop")
                       or data.get("photo_type") == "derived" or data.get("independent_capture") is False)
    strict = pilot and kind == "photo" and independent and data.get("independent_capture") is True
    # The legacy age band and outfit variant stay traceable. The atlas age value
    # requires a recorded basis; an age entry or captioned garment alone is insufficient.
    age_band = data.get("age_group")
    age = age_band if data.get("age_basis") or data.get("age_evidence") else ""
    gender_source = text(data.get("gender_source"))
    gender = data.get("gender") if (pilot or (gender_source and "infer" not in gender_source)) else ""
    publishable = (data.get("publishable") is True
                   and data.get("license_class") in {"public", "redistributable"}
                   and (data.get("portrait_rights") in {"public", "consented"}
                        or (subject in {"object", "garment", "part"}
                            and data.get("portrait_rights") == "not-applicable")))
    common = dict(record_id=data.get("id"), legacy_id=data.get("id"), source_url=source_url,
                  source_family=family, locator=data.get("locator") or data.get("excerpt"),
                  quote=data.get("quote") or data.get("branch_basis"),
                  locality=data.get("locality") or data.get("shoot_location"),
                  era=data.get("era") or data.get("capture_date"),
                  kind=kind, sha256=data.get("sha256"), local_path=data.get("local_path") or data.get("local"),
                  person_or_object=subject, gender=gender, age=age, age_band=age_band,
                  marital_status=data.get("marital_status"), role=data.get("role"), occasion=data.get("occasion"),
                  parts=data.get("parts"), variants=data.get("variants"), view=data.get("angle"),
                  wear_state=state, rights=data.get("license_class") or data.get("license"),
                  status="strict" if strict else "counterevidence" if kind in {"negative", "attribution"} else "research",
                  legacy_status=data.get("status"), legacy_grade=data.get("grade"),
                  attribution="ledger" if not pilot else "pilot-audited",
                  research_grade="X" if kind in {"negative", "attribution"} else "",
                  admission="pilot-strict" if strict else "",
                  publishable="yes" if publishable else "", review_ref="quota-gates.md" if strict else "",
                  width=data.get("width_px"), height=data.get("height_px"),
                  media_url=data.get("image_url") or data.get("image_source") or
                            (data.get("url") if url(data.get("url")) != url(source_url) and kind == "photo" else ""),
                  caption=data.get("title"),
                  limits=many([data.get("note"), data.get("claim"), data.get("action"), data.get("age_basis"),
                               data.get("branch_basis_note"), many(data.get("use_for")),
                               "派生或仅参照；不作独立曝光" if not independent else ""]))
    for branch in dict.fromkeys(branches):
        yield dict(common, branch=branch)


def candidates(data):
    for item in data.get("candidates", []):
        yield dict(record_id=item.get("id"), source_url=item.get("page_url"),
                   media_url=item.get("image_url"), locator=item.get("image_url"),
                   caption=item.get("title"), local_path=item.get("file"),
                   sha256=item.get("sha256_original"), dhash=item.get("dhash"),
                   width=item.get("original_width"), height=item.get("original_height"),
                   branch=item.get("branch") or data.get("branch"), kind="photo", status="candidate",
                   attribution=item.get("attribution"), rights=item.get("licence_status"),
                   limits=many([item.get("attribution_reason"), item.get("transform"),
                                "原始哈希可能对应本地压缩图的母图"]))


def pick(row, *keys):
    return next((row[k] for k in keys if row.get(k)), "")


def lane_records(records, path):
    # A lane is a search target, not a branch attribution.
    for row in records:
        first = lambda *k: pick(row, *k)
        verdict = first("判定", "verdict", "资格", "处置", "状态")
        subject = first("主体类型", "subject_type")
        kind = "photo"
        if "学术" in path or "academic" in path:
            kind = "photo" if "照" in first("记录类型") else "literature"
        if "手绘" in subject or "非照片" in subject:
            kind = "illustration"
        if "video-sources" in path:
            kind = "video-metadata"
        video = first("视频ID或链接", "BV号")
        page = first("来源URL", "source_page_url", "原页", "来源页", "报道", "帖子规范URL")
        if not page and re.fullmatch(r"BV\w+", video):
            page = "https://www.bilibili.com/video/" + video
        elif not page:
            page = video
        local = first("local_file", "本地路径", "下载文件", "本地落盘文件", "本地文件/图号", "本地文件")
        if local and path.startswith("build/"):
            lane_dir = Path(*Path(path).parts[:3])
            local = local if local.startswith("build/") else str(lane_dir / local)
        image = first("image_url", "图片直链", "图源", "原文件入口", "图源入口")
        if kind == "photo" and any(x in subject for x in ("视频", "文字", "页面")) and not image:
            kind = "literature"
        if not page and not image and not first("SHA256", "sha256"):
            continue
        yield dict(record_id=first("本地编号", "建议记录ID", "suggested_id", "lane_id", "建议编号", "图版", "照片"),
                   source_url=page, source_family=first("来源家族"), media_url=image,
                   locator=url(image) or local or video,
                   quote=first("锚定证据原文（逐字引用）", "锚定证据原文（逐字）", "anchor_quote_or_basis", "锚定与内容"),
                   branch="", kind=kind, sha256=first("SHA256", "sha256", "下载后SHA256", "所验图像SHA256", "所验文件SHA256"),
                   local_path=local if path.startswith("build/") else "",
                   person_or_object=subject, view=first("视角", "angle"), parts=first("部件类别", "parts"),
                   occasion=first("场合", "occasion"), age_band=first("年龄档", "age_group"),
                   rights=first("授权状态", "license_class", "授权", "license"),
                   status="excluded" if any(x in verdict for x in ("排除", "剔除", "否决", "淘汰"))
                   else "research" if kind in {"literature", "video-metadata", "illustration"} else "candidate",
                   legacy_status=verdict, attribution="search-target:jianchuan-jinhua",
                   caption=first("title", "标题", "题名", "图题", "页面标题/件名", "页面标题", "页面标题/题名"),
                   limits=many([first("理由与边界", "reason", "理由", "定性与理由", "共同证据边界", "观察和适用范围", "观察与适用范围"),
                                "检索靶点金华；逐件归属待复审"]))


def exchange(data, known_branches, *, form_pilot=False, collection=False):
    row = dict(data)
    status = row.get("status")
    authority = row.get("attribution") in {"verified", "caption", "field", "catalogue"}
    valid = row.get("branch") in known_branches and authority and (row.get("quote") or row.get("review_ref"))
    if form_pilot and row.get("branch") in known_branches and url(row.get("source_url")) and row.get("locator"):
        # This reviewed handoff predates the optional attribution column. Use
        # the explicit comparison scope and retain its research/candidate tier.
        valid = status in {"research", "candidate"}
        row["attribution"] = "pilot-reviewed" if status == "research" else "pilot-search-target"
    if collection and row.get("kind") in {"exhibition", "catalogue-preview"} and status == "research":
        branch = known_branches.get(row.get("branch"), {})
        name = branch.get("names", {}).get("zh", "").split("·")[-1].split("（")[0]
        label = text(row.get("quote"))
        if name and name in label and any(word in label for word in ("服饰", "新娘装", "新娘服", "新郎服", "少女服")):
            valid = bool(url(row.get("source_url")) and row.get("locator"))
            row["attribution"] = "caption"
    if not valid:
        requested_branch = row.get("branch")
        row["branch"] = ""
        row["limits"] = many([row.get("limits"), "缺少支系证据或归属为活动/行政地名",
                              "原交接提出支系：" + requested_branch if requested_branch else ""])
    if status == "strict" and not (valid and row.get("kind") == "photo" and row.get("review_ref")
                                   and row.get("admission") == "strict-audited"
                                   and (url(row.get("source_url")) or url(row.get("media_url")))
                                   and (HEX.fullmatch(text(row.get("sha256")).lower()) or relative(row.get("local_path")))):
        row["status"] = "candidate"
    if not row.get("status"):
        row["status"] = "candidate"
    if row["status"] not in {"candidate", "strict", "research", "counterevidence", "excluded"}:
        row["status"] = "candidate"
    if row.get("kind") in {"ai-generated", "synthetic-photo"}:
        row["status"] = "excluded"
    if row.get("status") != "strict":
        row["admission"] = ""
    if not (valid and row.get("rights") in {"public", "redistributable"}
            and row.get("publishable") == "yes" and row.get("review_ref")
            and row.get("status") in {"strict", "research"}):
        row["publishable"] = ""
    return row
