"""Apply documented identity reviews without changing any byte identifiers."""
import re

from inputs import IMAGE_KINDS

AUDIT_FIELDS = ("review_id decision asset_a asset_b record_a record_b local_sha_a local_sha_b "
                "origin_a origin_b source_a source_b locator_a locator_b note").split()


def apply_identity_reviews(records, reviews):
    observations = {(r["origin"], r["record_id"], r["asset_id"]): r for r in records}
    parents = {}

    def representative(asset):
        while asset in parents:
            asset = parents[asset]
        return asset

    audited = []
    for review in reviews:
        result = dict(review, application="未应用")
        audited.append(result)
        a, b = (review[f"asset_{side}"] for side in "ab")
        matched = [observations.get((review[f"origin_{side}"], review[f"record_{side}"],
                                     review[f"asset_{side}"])) for side in "ab"]
        if not all(matched):
            result["application"] = "缺对应台账"
            continue
        if not all(re.fullmatch(r"sha256:[0-9a-f]{64}", key) for key in (a, b)):
            result["application"] = "缺完整哈希"
            continue
        if review["decision"] == "same_bytes" and a == b:
            result["application"] = "原始哈希相同"
        elif review["decision"] == "same_view" and a != b:
            if not all(r["kind"] in IMAGE_KINDS and r["local_sha256"] and
                       r["local_sha256"] == review[f"local_sha_{side}"]
                       for side, r in zip("ab", matched)):
                result["application"] = "本地核验文件缺失或字节变更"
                continue
            left, right = sorted((representative(a), representative(b)))
            if left != right:
                parents[right] = left
            result["application"] = "并排核验已应用"
    for row in records:
        row["view_id"] = representative(row["asset_id"])
    return audited


def reviewed_form(branch, form_revision, stock_revision=""):
    """Use form review outcomes only at revisions actually checked by the pilot."""
    if form_revision not in {"734a3b6dada48a4b09b6ea0925f838448e340114",
                             "2544449cb5dc1dc66ecece17e2f11371313b1074"}:
        return "", "", ""
    local_scopes = {
        "dali-zhoucheng": "穿戴动作、头饰和衣层局部；人物身份与年龄按原注",
        "eryuan-fengyu": "头部正面、斜侧、帽件及群像内可见局部；不可补全整装",
        "heqing-diannan": "侧面或斜侧可见帽缘、袖套和围腰；缺同套与婚礼身份",
    }
    if branch not in local_scopes:
        return "", "", ""
    stock_scopes = {
        "dali-zhoucheng": "本主节黑包头斜侧、彩缘和挂带；迎亲与出街仅有文字新证",
        "heqing-diannan": "老年劳作正向半身和挡袖、帽盘、云肩、手巾画样、衣领局部；缺同套侧背与固定点",
    }
    if stock_revision and branch in stock_scopes:
        return ("L3 局部可见", stock_scopes[branch],
                f"atlas-form-pilot@{stock_revision[:7]}:docs/atlas-existing-review/README.md")
    return ("L3 局部可见", local_scopes[branch],
            f"atlas-form-pilot@{form_revision[:7]}:docs/atlas-form-pilot/README.md")
