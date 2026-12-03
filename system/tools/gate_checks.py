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


def load_photo_record(photo_id):
    path = ROOT / "01-evidence/photos" / f"{photo_id}.yaml"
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


def check_g1_5(photo_refs):
    """执行 G1.5，返回失败文案；输入结构错误抛 GateInputError。"""
    p = rules.params("G1.5")
    if photo_refs is None:
        photo_refs = []
    if not isinstance(photo_refs, list):
        raise GateInputError("photos/photo_refs 必须是 YAML 列表")

    fails = []
    min_photos = p.get("min_photos")
    if not isinstance(min_photos, int) or min_photos < 1:
        raise GateInputError("qc/rules/G1.5.yaml 缺少有效的 min_photos")
    if len(photo_refs) < min_photos:
        fails.append(f"实拍 {len(photo_refs)} 张，要求 ≥{min_photos}（不得为同张裁切）")
    if not photo_refs:
        fails.append("photos 清单为空：文字描述不能替代实拍")

    angles = set()
    seen_photos = set()
    near_ok = False
    allowed_ok = False
    allowed_grades = set(p.get("allowed_grades") or [])

    for index, entry in enumerate(photo_refs):
        photo_id, overrides = normalize_photo_ref(entry, f"photos[{index}]")
        if photo_id in seen_photos:
            fails.append(f"{photo_id} 重复引用（同张照片/裁切不能凑多角度）")
            continue
        seen_photos.add(photo_id)
        path, photo = load_photo_record(photo_id)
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

    missing = [a for a in (p.get("required_angles") or []) if a not in angles]
    if missing:
        required = "/".join(p.get("required_angles") or [])
        fails.append(f"缺角度 {'/'.join(missing)}（要求{required}三面齐全，见 00-standards/12、16）")
    if len(photo_refs) >= min_photos and p.get("require_near") and not near_ok:
        fails.append("无近景照（关键饰件/后部结构须 ≥1 张近景）")
    if photo_refs and allowed_grades and not allowed_ok:
        fails.append(f"无 {'/'.join(sorted(allowed_grades))} 级实拍（低级别照不得开画）")
    return fails
