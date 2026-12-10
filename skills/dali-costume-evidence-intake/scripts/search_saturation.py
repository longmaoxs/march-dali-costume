"""按支系检索日志判定公开检索是否饱和。"""
import csv

ROUTES = ("360", "县融媒", "州日报/云南网", "博物馆/展讯", "地方文献/方志", "短视频/社交", "论坛/问答", "馆藏/档案")
ROUND_END = "轮次结束"


def assess_saturation(path, branch):
    if not path:
        return False, "未提供含轮次的检索日志。"
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not {"branch", "route", "query", "usable", "round", "new_sha"}.issubset(reader.fieldnames or []):
            return False, "日志缺轮次或唯一 SHA 增量，不能核实饱和。"
        rows = [row for row in reader if row["branch"] == branch]

    routes, closed = set(), []
    count = new_sha = usable = 0
    for row in rows:
        try:
            number = int(row["round"])
            sha_delta = int(row["new_sha"])
            usable_delta = int(row["usable"])
        except (TypeError, ValueError):
            return False, "目标支系有缺轮次或缺增量的日志行。"
        if number != len(closed) + 1 or min(sha_delta, usable_delta) < 0:
            return False, "轮次须从 1 连续记录，两个增量须为非负整数。"
        if row["route"] == ROUND_END:
            if not count or sha_delta or usable_delta:
                return False, "轮次结束行之前须有检索记录，结束行的增量须为零。"
            closed.append((new_sha, usable))
            count = new_sha = usable = 0
            continue
        if not (row["route"] or "").strip() or not (row["query"] or "").strip():
            return False, "检索行须记录路线及查询。"
        routes.add(row["route"])
        count += 1
        new_sha += sha_delta
        usable += usable_delta

    missing = [route for route in ROUTES if route not in routes]
    latest = "、".join(f"第 {n} 轮 SHA +{sha} / 可用 +{usable}"
                      for n, (sha, usable) in enumerate(closed, 1) if n > len(closed) - 2)
    passed = not missing and not count and closed[-2:] == [(0, 0), (0, 0)]
    detail = f"已覆盖 {len(ROUTES) - len(missing)}/{len(ROUTES)} 条路线。"
    if missing:
        detail += "缺 " + "、".join(missing) + "。"
    detail += latest + "。" if latest else "无已结束轮次。"
    if count:
        detail += "最近轮次尚未结束。"
    return passed, detail
