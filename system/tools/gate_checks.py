#!/usr/bin/env python3
"""闸门共享校验。

`gate.py` 与卡片渲染器都从这里读实拍证据，避免两套 G1.5 逻辑漂移。
"""
import re
from pathlib import Path

import yaml

import rules


ROOT = Path(__file__).resolve().parents[2]
EXIT_PASS = 0
EXIT_INPUT = 2
EXIT_BLOCKED = 10

_PHOTO_ID = re.compile(r"E-P\d{3,}")
EVIDENCE_MODES = ("single_set", "composite_verified", "partial_visible")
VIEW_ORDER = ("front", "side", "back", "three_quarter")


class GateInputError(ValueError):
    """输入结构损坏，不能当成业务规则 BLOCKED。"""


class GateBlocked(RuntimeError):
    """规则本身成立，但被业务闸门拒绝。"""

    def __init__(self, rule_id, fails):
        self.rule_id = rule_id
        self.fails = list(fails)
        detail = "；".join(self.fails) if self.fails else f"{rule_id} 未通过"
        super().__init__(f"{rule_id} BLOCKED：{detail}")

    def as_result(self):
        return {"rule": self.rule_id, "status": "BLOCKED", "fails": self.fails}


def read_yaml(path, label=None):
    path = Path(path)
    if not path.exists():
        raise GateInputError(f"{label or path} 不存在：{path}")
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise GateInputError(f"{label or path} YAML 解析失败：{exc}") from exc
    if not isinstance(data, dict):
        raise GateInputError(f"{label or path} 顶层必须是 mapping")
    return data


def normalize_photo_ref(entry, location):
    """返回 (photo_id, overrides)；兼容字符串 ID 与 {id, angle, ...}。"""
    if isinstance(entry, str):
        photo_id, overrides = entry.strip(), {}
    elif isinstance(entry, dict):
        photo_id = entry.get("id")
        overrides = entry
    else:
        raise GateInputError(f"{location} 必须是照片 ID 字符串或含 id 的 mapping")
    if not isinstance(photo_id, str) or not _PHOTO_ID.fullmatch(photo_id.strip()):
        raise GateInputError(f"{location} 的 id 非法：{photo_id!r}（应形如 E-P001）")
    return photo_id.strip(), overrides


def load_photo_record(photo_id, root=ROOT):
    path = Path(root) / "01-evidence/photos" / f"{photo_id}.yaml"
    if not path.exists():
        return path, None
    return path, read_yaml(path, f"实拍登记 {photo_id}")


def resolve_photo_refs(document):
    """证据包用 photos，卡片 spec 用 photo_refs；两者按同一规则校验。"""
    return document["photo_refs"] if "photo_refs" in document else document.get("photos")


def normalize_angle(angle):
    angle = angle or ""
    if "斜" in angle or "3/4" in angle or "四分之三" in angle:
        return "斜侧"
    if "背" in angle:
        return "背面"
    if "正" in angle:
        return "正面"
    if "侧" in angle:
        return "侧面"
    return angle


def normalize_view(value):
    value = normalize_angle(value)
    return {
        "正面": "front",
        "侧面": "side",
        "背面": "back",
        "斜侧": "three_quarter",
        "front": "front",
        "side": "side",
        "back": "back",
        "three_quarter": "three_quarter",
        "three-quarter": "three_quarter",
    }.get(value)


def evidence_mode(document):
    mode = document.get("evidence_mode", "single_set")
    if mode not in EVIDENCE_MODES:
        raise GateInputError(
            f"evidence_mode={mode!r} 非法（须为 {' / '.join(EVIDENCE_MODES)}）"
        )
    return mode


def _nonempty_string(value):
    return isinstance(value, str) and bool(value.strip())


def evidence_photo_ids(document):
    """返回证据集合真正参与合成的照片 ID。

    真实证据包还保存跨年龄、跨场合的旁证；只有 `evidence_set.angles` 里的照片
    才是本次形制判定的核心证据。single_set 没有单独的 evidence_set，全部清单都算。
    """
    if not isinstance(document, dict):
        return []
    mode = evidence_mode(document)
    if mode == "single_set":
        refs = resolve_photo_refs(document)
        if not isinstance(refs, list):
            return []
        result = []
        for index, entry in enumerate(refs):
            photo_id, _ = normalize_photo_ref(entry, f"photos[{index}]")
            result.append(photo_id)
        return result

    evidence_set = document.get("evidence_set")
    if not isinstance(evidence_set, dict):
        return []
    angle_map = evidence_set.get("angles")
    if not isinstance(angle_map, dict):
        return []
    result = []
    for raw_view, values in angle_map.items():
        if normalize_view(raw_view) is None or not isinstance(values, list):
            continue
        for value in values:
            if isinstance(value, str):
                result.append(value)
    return list(dict.fromkeys(result))


def validate_evidence_contract(document, root=ROOT):
    """校验三层实拍准入的元数据、兼容性和锚点。

    - single_set：同人同套，保留原有正/侧/背硬门槛。
    - composite_verified：允许不同受试者，但必须同支系、年龄档、核心变体与场合；
      每张进入合成的照片都必须是穿戴态，每个声明视角都要有结构锚点。
    - partial_visible：只允许画有锚点的局部；单张照片必须标 provisional。

    返回业务失败文案；未知 mode 或坏结构抛 GateInputError。
    """
    if not isinstance(document, dict):
        raise GateInputError("证据文档顶层必须是 mapping")
    mode = evidence_mode(document)
    if mode == "single_set":
        return []

    refs = resolve_photo_refs(document)
    if not isinstance(refs, list):
        raise GateInputError("photos/photo_refs 必须是 YAML 列表")
    evidence_set = document.get("evidence_set")
    if not isinstance(evidence_set, dict):
        return ["evidence_mode 不是 single_set 时必须提供 evidence_set mapping"]

    fails = []
    for key in ("ensemble_id", "branch", "variant", "age_group", "era", "occasion", "view_scope", "status"):
        if not _nonempty_string(evidence_set.get(key)):
            fails.append(f"evidence_set.{key} 不能为空")
    if not _nonempty_string(evidence_set.get("inference_limits")):
        fails.append("evidence_set.inference_limits 不能为空（必须写明不得外推的结构）")

    expected_branch = document.get("branch")
    if expected_branch and evidence_set.get("branch") != expected_branch:
        fails.append(
            f"evidence_set.branch={evidence_set.get('branch')} 与目标支系 {expected_branch} 不一致"
        )
    expected_outfit = document.get("outfit")
    if expected_outfit and evidence_set.get("ensemble_id") != expected_outfit:
        fails.append(
            f"evidence_set.ensemble_id={evidence_set.get('ensemble_id')} 与目标套装 {expected_outfit} 不一致"
        )

    allowed_scope = {"worn", "object", "mixed"}
    scope = evidence_set.get("view_scope")
    if scope not in allowed_scope:
        fails.append(f"evidence_set.view_scope={scope!r} 非法（须为 worn/object/mixed）")
    if mode == "composite_verified":
        if scope != "worn":
            fails.append("composite_verified 只能使用穿戴态照片（view_scope 必须为 worn）")
        if evidence_set.get("status") != "representative":
            fails.append("composite_verified 的 status 必须为 representative")
        if not _nonempty_string(evidence_set.get("representation_label")):
            fails.append("composite_verified 必须填写 representation_label（代表性合成形制）")
        if not _nonempty_string(evidence_set.get("compatibility_note")):
            fails.append("composite_verified 必须填写 compatibility_note，说明人物、年代与场合兼容依据")
    if mode == "partial_visible" and evidence_set.get("status") != "provisional":
        fails.append("partial_visible 的 status 必须为 provisional，不能冒充完整核证")

    supported_raw = evidence_set.get("supported_views")
    if not isinstance(supported_raw, list) or not supported_raw:
        fails.append("evidence_set.supported_views 必须是非空列表")
        supported = []
    else:
        supported = []
        for value in supported_raw:
            view = normalize_view(value)
            if view is None:
                fails.append(f"evidence_set.supported_views 含未知视角 {value!r}")
            elif view in supported:
                fails.append(f"evidence_set.supported_views 重复 {view}")
            else:
                supported.append(view)

    angle_map = evidence_set.get("angles")
    if not isinstance(angle_map, dict) or not angle_map:
        fails.append("evidence_set.angles 必须是非空 mapping，逐视角列出照片锚点")
        angle_map = {}
    normalized_angles = {}
    angle_owner = {}
    for raw_view, photo_ids in angle_map.items():
        view = normalize_view(raw_view)
        if view is None:
            fails.append(f"evidence_set.angles 含未知视角 {raw_view!r}")
            continue
        if view in normalized_angles:
            fails.append(f"evidence_set.angles 重复视角 {view}")
            continue
        if not isinstance(photo_ids, list) or not photo_ids:
            fails.append(f"evidence_set.angles.{raw_view} 必须是非空照片 ID 列表")
            continue
        normalized_angles[view] = []
        for photo_id in photo_ids:
            if not isinstance(photo_id, str) or not _PHOTO_ID.fullmatch(photo_id.strip()):
                fails.append(f"evidence_set.angles.{raw_view} 含非法照片 ID {photo_id!r}")
                continue
            photo_id = photo_id.strip()
            if photo_id in angle_owner:
                fails.append(
                    f"{photo_id} 同时挂到 {angle_owner[photo_id]}/{view}（同张照片不能凑两个视角）"
                )
                continue
            angle_owner[photo_id] = view
            normalized_angles[view].append(photo_id)
        if view not in supported:
            fails.append(
                f"evidence_set.angles.{raw_view} 列出了照片，但该视角未列入 supported_views"
            )
    for view in supported:
        if not normalized_angles.get(view):
            fails.append(f"supported_views 缺 {view} 的照片锚点列表")

    all_refs = {}
    seen_refs = set()
    for index, entry in enumerate(refs):
        photo_id, overrides = normalize_photo_ref(entry, f"photos[{index}]")
        if photo_id in seen_refs:
            fails.append(f"{photo_id} 重复引用（同张照片/裁切不能凑多角度）")
            continue
        seen_refs.add(photo_id)
        all_refs[photo_id] = overrides

    core_ids = set(angle_owner)
    records = {}
    for photo_id in sorted(core_ids):
        if photo_id not in all_refs:
            fails.append(f"evidence_set.angles 引用了未纳入 photos 的 {photo_id}")
            continue
        _, photo = load_photo_record(photo_id, root=root)
        if photo is None:
            fails.append(f"{photo_id} 登记了但 01-evidence/photos/{photo_id}.yaml 不存在")
            continue
        records[photo_id] = photo

        target_branch = evidence_set.get("branch")
        if target_branch and photo.get("branch") != target_branch:
            fails.append(f"{photo_id} 支系={photo.get('branch')}，与合成目标 {target_branch} 不一致")
        target_age = evidence_set.get("age_group")
        if target_age and photo.get("age_group") != target_age:
            fails.append(f"{photo_id} 年龄档={photo.get('age_group')}，与合成目标 {target_age} 不一致")
        target_occasion = evidence_set.get("occasion")
        if target_occasion and photo.get("occasion") != target_occasion:
            fails.append(
                f"{photo_id} 场合={photo.get('occasion')}，与合成目标 {target_occasion} 不一致"
            )
        target_variant = evidence_set.get("variant")
        variants = photo.get("variants") if isinstance(photo.get("variants"), list) else []
        if target_variant not in variants:
            fails.append(f"{photo_id} 未登记核心变体 {target_variant}，不能进入当前证据集合")
        if scope == "worn" or (mode == "composite_verified"):
            if photo.get("wear_state") != "worn":
                fails.append(f"{photo_id} wear_state={photo.get('wear_state')}，不能当穿戴态锚点")

        photo_view = normalize_view(photo.get("angle"))
        expected_view = angle_owner.get(photo_id)
        override_angle = all_refs[photo_id].get("angle")
        if override_angle is not None and normalize_view(override_angle) != photo_view:
            fails.append(
                f"{photo_id} 的引用角度 {override_angle!r} 与登记角度 {photo.get('angle')!r} 不一致，不能覆盖"
            )
        if photo_view != expected_view:
            fails.append(
                f"{photo_id} 登记角度 {photo.get('angle')!r} 不是 evidence_set.angles 声明的 {expected_view}"
            )

    anchors = evidence_set.get("anchors")
    if not isinstance(anchors, list) or not anchors:
        fails.append("evidence_set.anchors 必须是非空列表")
        anchors = []
    anchor_views = {view: set() for view in supported}
    anchor_photos = set()
    for index, anchor in enumerate(anchors):
        if not isinstance(anchor, dict):
            fails.append(f"evidence_set.anchors[{index}] 必须是 mapping")
            continue
        photo_id = anchor.get("photo")
        if photo_id not in core_ids:
            fails.append(f"evidence_set.anchors[{index}].photo 未进入 angles：{photo_id!r}")
            continue
        anchor_photos.add(photo_id)
        view = angle_owner.get(photo_id)
        if view in anchor_views:
            anchor_views[view].add(photo_id)
        parts = anchor.get("parts")
        if not isinstance(parts, list) or not parts or any(not _nonempty_string(p) for p in parts):
            fails.append(f"evidence_set.anchors[{index}].parts 必须是非空字符串列表")
        reason = anchor.get("reason")
        if not _nonempty_string(reason):
            fails.append(f"evidence_set.anchors[{index}].reason 不能为空")
        elif len(reason.strip()) < 6:
            fails.append(f"evidence_set.anchors[{index}].reason 过短，须写明具体可见结构")
        photo = records.get(photo_id)
        if photo and photo.get("wear_state") != "worn":
            expected_state = anchor.get("wear_state")
            if expected_state != photo.get("wear_state"):
                fails.append(
                    f"evidence_set.anchors[{index}] 的 {photo_id} 为 {photo.get('wear_state')}，"
                    "必须在锚点里显式声明 wear_state，且 reason 只能写器物结构"
                )
    for view in supported:
        if not anchor_views.get(view):
            fails.append(f"supported_views.{view} 没有登记 anchors 说明可见结构")
    if mode == "composite_verified" and len(core_ids) < 2:
        fails.append("composite_verified 至少需要 2 张独立照片；单张只能使用 partial_visible")
    if mode == "partial_visible" and len(core_ids) == 1 and evidence_set.get("status") != "provisional":
        fails.append("单张独证只能是 provisional")
    return fails


def check_g1_5(document, root=ROOT):
    """执行 G1.5，返回失败文案；输入结构错误抛 GateInputError。"""
    p = rules.params("G1.5")
    if not isinstance(document, dict):
        raise GateInputError("证据文档顶层必须是 mapping")
    mode = evidence_mode(document)
    photo_refs = resolve_photo_refs(document)
    if photo_refs is None:
        photo_refs = []
    if not isinstance(photo_refs, list):
        raise GateInputError("photos/photo_refs 必须是 YAML 列表")

    fails = validate_evidence_contract(document, root=root)
    core_ids = evidence_photo_ids(document)
    min_photos = p.get("min_photos")
    if not isinstance(min_photos, int) or min_photos < 1:
        raise GateInputError("qc/rules/G1.5.yaml 缺少有效的 min_photos")
    if mode == "composite_verified":
        minimum = p.get("composite_min_photos")
        if not isinstance(minimum, int) or minimum < 1:
            raise GateInputError("qc/rules/G1.5.yaml 缺有效的 composite_min_photos")
    elif mode == "partial_visible":
        minimum = p.get("partial_min_photos")
        if not isinstance(minimum, int) or minimum < 1:
            raise GateInputError("qc/rules/G1.5.yaml 缺有效的 partial_min_photos")
    else:
        minimum = min_photos
    if len(core_ids) < minimum:
        fails.append(f"核心实拍 {len(core_ids)} 张，要求 ≥{minimum}（不得为同张裁切）")
    if not core_ids:
        fails.append("photos 清单为空：文字描述不能替代实拍")

    angles = set()
    seen_photos = set()
    near_ok = False
    allowed_ok = False
    allowed_grades = set(p.get("allowed_grades") or [])

    refs_by_id = {}
    for index, entry in enumerate(photo_refs):
        photo_id, overrides = normalize_photo_ref(entry, f"photos[{index}]")
        if photo_id in seen_photos:
            fails.append(f"{photo_id} 重复引用（同张照片/裁切不能凑多角度）")
            continue
        seen_photos.add(photo_id)
        refs_by_id[photo_id] = overrides

    for photo_id in core_ids:
        overrides = refs_by_id.get(photo_id, {})
        path, photo = load_photo_record(photo_id, root=root)
        if photo is None:
            fails.append(f"{photo_id} 登记了但 01-evidence/photos/{photo_id}.yaml 不存在")
            continue

        angle = overrides.get("angle") if "angle" in overrides else photo.get("angle")
        if not angle:
            fails.append(f"{photo_id} 缺 angle（正/侧/背/俯）")
        else:
            angles.add(normalize_angle(angle))

        if p.get("require_url") and not photo.get("url"):
            fails.append(f"{photo_id} 缺 url，无法核对")
        if not p.get("allow_staged", False) and photo.get("staged"):
            fails.append(f"{photo_id} 为摆拍/演出照，不能单独定形制")

        near = overrides.get("near") if "near" in overrides else photo.get("near")
        if near:
            near_ok = True
        if photo.get("grade") in allowed_grades:
            allowed_ok = True
        if mode == "single_set" and photo.get("wear_state") != "worn":
            fails.append(f"{photo_id} 不是穿戴态（{photo.get('wear_state')}），不能进入 single_set 视角")

    if mode == "single_set":
        missing = [a for a in (p.get("required_angles") or []) if a not in angles]
        if missing:
            required = "/".join(p.get("required_angles") or [])
            fails.append(f"缺角度 {'/'.join(missing)}（要求{required}三面齐全，见 00-standards/12、16）")
    if mode == "single_set" and len(core_ids) >= minimum and p.get("require_near") and not near_ok:
        fails.append("无近景照（关键饰件/后部结构须 ≥1 张近景）")
    if core_ids and allowed_grades and not allowed_ok:
        fails.append(f"无 {'/'.join(sorted(allowed_grades))} 级实拍（低级别照不得开画）")
    return fails
