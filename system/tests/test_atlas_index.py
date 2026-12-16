"""Regression tests for atlas evidence imports and coverage."""
import csv
import io
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/atlas_index"))
from build import (count_material, identify, image_info, link_media, matrix, relation,
                   visual_outputs)
from inputs import REQUIRED, digest, exchange, ledger_record, normalized, rows, url
from reviews import apply_identity_reviews


class AtlasIndexTest(unittest.TestCase):
    def test_reviewed_picture_retains_bytes_and_rejects_changed_local_proof(self):
        records = [normalized(dict(record_id=rid, kind="photo", status="research",
                                   sha256=digest(rid.encode()), branch=branch),
                              "fixture", "photos.csv")
                   for rid, branch in (("one", "north"), ("two", "south"))]
        review = {"review_id": "VIS-test", "decision": "same_view"}
        for row, side in zip(records, "ab"):
            row["asset_id"] = identify(row)
            row["local_sha256"] = row["sha256"]
            review.update({f"asset_{side}": row["asset_id"], f"origin_{side}": row["origin"],
                           f"record_{side}": row["record_id"], f"local_sha_{side}": row["local_sha256"]})
        self.assertEqual(apply_identity_reviews(records, [review])[0]["application"], "并排核验已应用")
        self.assertEqual(count_material(records)["research"], 1)
        self.assertEqual(count_material(records, key="asset_id")["research"], 2)
        self.assertEqual([r["branch"] for r in records], ["north", "south"])
        records[0]["local_sha256"] = digest(b"changed")
        self.assertEqual(apply_identity_reviews(records, [review])[0]["application"], "本地核验文件缺失或字节变更")
        self.assertEqual(count_material(records)["research"], 2)

    def test_one_strict_photo_is_queue_evidence_not_form_maturity(self):
        row = normalized(dict(record_id="one", kind="photo", status="strict",
                              branch="other", wear_state="worn", parts="head"),
                         "fixture", "photos.csv")
        row["asset_id"] = identify(row)
        branches = {"other": {"level": "L3"}, "eryuan-fengyu": {"level": "L3"}}
        revision = "2544449cb5dc1dc66ecece17e2f11371313b1074"
        coverage, _, _ = matrix(branches, [row], ["head"], revision)
        self.assertEqual(coverage[0]["queue_evidence"], "有严格记录")
        self.assertEqual(coverage[0]["form_maturity"], "未专项评估")
        self.assertEqual(coverage[1]["form_maturity"], "L3 局部可见")
        self.assertEqual(coverage[1]["strict"], 0)

    def test_exchange_header_and_unicode(self):
        output = io.StringIO(newline="")
        writer = csv.DictWriter(output, fieldnames=REQUIRED)
        writer.writeheader()
        writer.writerow(dict(record_id="AT-001", quote="逐字，引文\n下一行", parts="head|apron"))
        row = rows(output.getvalue().encode("utf-8-sig"))[0]
        self.assertEqual(row["quote"], "逐字，引文\n下一行")
        self.assertEqual(row["parts"], "head|apron")
        self.assertIn("limits", row)

    def test_url_credentials_signatures_and_fragments(self):
        actual = url("HTTPS://alice:secret@EXAMPLE.org:443/article?id=33&token=secret&"
                     "xsec_token=xyz&X-Amz-Signature=no&idx=2&utm_source=x#page=7")
        self.assertEqual(actual, "https://example.org/article?id=33&idx=2#page=7")
        self.assertEqual(url("file:///etc/passwd"), "")
        self.assertEqual(url("https://example.org:999999"), "")

    def test_missing_attribution_and_traversal(self):
        raw = dict(record_id="x", branch="jinhua", kind="photo", status="strict",
                   attribution="event", local_path="../other/asset.jpg", locality="剑川古城",
                   source_url="https://example.org/photo", marital_status="")
        record = normalized(exchange(raw, {"jinhua"}), "fixture", "evidence.csv")
        self.assertEqual(record["branch"], "")
        self.assertEqual(record["status"], "candidate")
        self.assertEqual(record["locality"], raw["locality"])
        self.assertEqual(record["local_path"], "")
        self.assertEqual(record["marital_status"], "")

    def test_repeat_relations_and_byte_identity_across_branches(self):
        original = dict(record_id="fixture", branch="one", sha256=digest(b"image"),
                        kind="photo", status="research", parts="head|apron")
        one = normalized(original, "fixture", "evidence.csv")
        two = normalized(dict(original, branch="two"), "fixture", "evidence.csv")
        unique = {relation(row): row for row in (one, two, one, two)}
        self.assertEqual(len(unique), 2)
        for row in unique.values():
            row["asset_id"] = identify(row)
        self.assertEqual(count_material(unique.values())["research"], 1)
        metadata = {"one": {"level": "L3"}, "two": {"level": "L3"}}
        coverage, cells, _ = matrix(metadata, unique.values(), ["head", "apron"])
        self.assertEqual([row["research"] for row in coverage], [1, 1])
        self.assertEqual(sum(row["research"] for row in cells if row["axis"] == "parts"), 4)

    def test_article_url_does_not_merge_multiple_exposures(self):
        common = dict(source_url="https://example.org/article", kind="photo")
        first = normalized(dict(common, record_id="p1"), "fixture", "one.csv")
        second = normalized(dict(common, record_id="p2"), "fixture", "one.csv")
        self.assertNotEqual(identify(first), identify(second))
        hashed = normalized(dict(common, record_id="p3", sha256=digest(b"image"),
                                 media_url="https://example.org/image.jpg"), "fixture", "two.csv")
        alias = normalized(dict(common, record_id="p4", media_url=hashed["media_url"]), "fixture", "two.csv")
        for row in (hashed, alias):
            row["asset_id"] = identify(row)
        link_media([hashed, alias])
        self.assertEqual(hashed["asset_id"], alias["asset_id"])

    def test_group_exception_scope_and_blank_demographics(self):
        raw = dict(id="x", type="photo", branch="jianchuan-jinhua", independent_capture=True,
                   age_group="青年", gender="men", gender_source="inferred_from_title",
                   variants=["bride"], wear_state="worn")
        baseline = next(ledger_record(raw, {}))
        local_pilot = next(ledger_record(raw, {}, pilot=True))
        self.assertEqual(baseline["status"], "research")
        self.assertEqual(local_pilot["status"], "strict")
        self.assertEqual((baseline["age"], baseline["marital_status"], baseline["gender"]), ("", None, ""))

    def test_missing_unknown_and_not_applicable_have_distinct_cells(self):
        original = {"branch": "one", "kind": "photo", "status": "research"}
        inputs = [dict(original, record_id="p1", person_or_object="person"),
                  dict(original, record_id="p2", person_or_object="object"),
                  dict(original, record_id="p3", person_or_object="person", age="未证")]
        records = [normalized(item, "fixture", "evidence.csv") for item in inputs]
        for record in records:
            record["asset_id"] = identify(record)
        _, cells, _ = matrix({"one": {"level": "L3"}}, records, [])
        ages = {cell["value"]: cell for cell in cells if cell["axis"] == "age"}
        for key in ("未知", "不适用", "未证"):
            self.assertEqual(ages[key]["research"], 1)
        self.assertEqual(ages["青年"]["evidence_state"], "未证")
        self.assertEqual(ages["青年"]["research"], 0)

    def test_form_handoff_preserves_individual_and_catalogue_limits(self):
        base = dict(branch="dali-zhoucheng", source_url="https://example.org/article",
                    locator="图注", kind="photo")
        individual = normalized(exchange(dict(base, status="research", age="51岁",
                                              marital_status="已婚经历", person_or_object="person"),
                                         {"dali-zhoucheng"}, form_pilot=True), "fixture", "evidence.csv")
        candidate = normalized(exchange(dict(base, status="candidate", person_or_object="object"),
                                        {"dali-zhoucheng"}, form_pilot=True), "fixture", "evidence.csv")
        for row in [individual, candidate]:
            row["asset_id"] = identify(row)
        _, cells, _ = matrix({"dali-zhoucheng": {"level": "L3"}}, [individual], [])
        marriage = next(r for r in cells if r["axis"] == "cohort" and r["value"] == "婚后")
        self.assertEqual(marriage["research"], 0)
        self.assertEqual(individual["age"], "51岁")
        self.assertEqual((candidate["kind"], candidate["sha256"], candidate["status"]),
                         ("photo", "", "candidate"))

    def test_near_images_are_not_merged_and_contact_sheet_decodes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root / "out"
            (out / "thumbs").mkdir(parents=True)
            image = Image.new("RGB", (120, 120), "white")
            draw = ImageDraw.Draw(image)
            draw.rectangle((10, 10, 50, 95), fill="black")
            image.save(root / "first.png")
            image.save(root / "copy.png")
            image.resize((240, 240)).save(root / "resized.png")
            records = [normalized(dict(record_id=path, kind="photo", status="candidate", local_path=path),
                                  "fixture", "evidence.csv")
                       for path in ("first.png", "copy.png", "resized.png")]
            failures = []
            media = image_info(records, {}, {"fixture": root}, out, {}, failures)
            self.assertEqual(failures, [])
            self.assertEqual(count_material(records)["candidate"], 2)
            self.assertEqual(visual_outputs(out, records, media), (2, 1))
            with Image.open(out / "contact-001.jpg") as result:
                result.verify()


if __name__ == "__main__":
    unittest.main()
