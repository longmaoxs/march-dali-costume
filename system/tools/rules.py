#!/usr/bin/env python3
"""闸门规则的读表器 + 运行记录器。

阈值不在脚本里，在 qc/rules/<rule>.yaml 的 params 段（见 qc/rules/README.md）。
"""
import json, os, datetime, hashlib
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RULES = os.path.join(ROOT, "qc/rules")


def load(rule_id):
    p = os.path.join(RULES, f"{rule_id}.yaml")
    if not os.path.exists(p):
        raise FileNotFoundError(f"规则文件缺失：qc/rules/{rule_id}.yaml")
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def params(rule_id):
    return load(rule_id).get("params") or {}


def _sha(path):
    try:
        with open(path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()[:16]
    except Exception:
        return ""


def record(kind, name, results, inputs=None):
    """把一次闸门运行落盘到 qc/runs/<kind>/<name>/<时间戳>.json。

    results: [{"rule": "G1.5", "status": "BLOCKED"|"PASS", "fails": [...]}]
    """
    ts = datetime.datetime.now()
    if os.environ.get("NO_RECORD"):
        return None
    d = os.path.join(ROOT, "qc/runs", kind, name)
    os.makedirs(d, exist_ok=True)
    statuses = [r["status"] for r in results]
    verdict = "PASS" if statuses and all(s == "PASS" for s in statuses) else (
        "ERROR" if "ERROR" in statuses else "BLOCKED"
    )
    payload = {
        "object": f"{kind}/{name}",
        "ran_at": ts.isoformat(timespec="seconds"),
        "rules": results,
        "inputs": {os.path.relpath(p, ROOT): _sha(p) for p in (inputs or []) if os.path.exists(p)},
        "verdict": verdict,
    }
    out = os.path.join(d, ts.strftime("%Y%m%d-%H%M%S") + ".json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    return out
