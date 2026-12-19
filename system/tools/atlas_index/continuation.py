"""Pinned handoffs for the December evidence continuation."""
import json

from inputs import JINHUA, clean_urls, exchange, git, many, normalized, rows

ROUND2 = "e17bd1d012901983780a5693c38c19ffac444cda"
FIRST_REVIEW = "ef804aef0e8f320521739f13d87277213ebf7d2d"
STOCK = "51bfd8473153f1a1322ff82fd322cfb8aa6654fb"
PILOT_REVISION = "83d921e6243c374a0093bf370c4683e503ebb32c"
R2_PATH = "docs/atlas-collection-round2"
STOCK_PATH = "docs/atlas-existing-review"
BATCH08_FIGURES = {f"F{number}" for number in range(99, 119)}


class Batch:
    def __init__(self, workspaces):
        self.collection = workspaces / "atlas-collection"
        self.form = workspaces / "atlas-form-pilot"
        self.pilot = workspaces / "jinhua-atlas-pilot"
        self.identity = self.stock("image-identity")

    def r2(self, name):
        return rows(git(self.collection, "show", f"{ROUND2}:{R2_PATH}/{name}.csv"))

    def stock(self, name):
        return rows(git(self.form, "show", f"{STOCK}:{STOCK_PATH}/{name}.csv"))

    def first(self, name):
        return rows(git(self.collection, "show", f"{FIRST_REVIEW}:docs/atlas-collection/{name}.csv"))

    def jinhua(self, name):
        return rows(git(self.pilot, "show", f"{PILOT_REVISION}:{JINHUA}/{name}.csv"))

    def integrate(self, records, branches, roots, inventory):
        # The last twenty figure rows include page leads and cross-branch
        # exclusions. Keep their original verdicts in the separate ledgers.
        records[:] = [row for row in records if not (
            row["origin"] == "pilot" and row["origin_path"] == f"{JINHUA}/quota-figures.csv"
            and row["record_id"] in BATCH08_FIGURES)]
        old = {r["record_id"]: r for r in records if r["origin"].startswith("exchange:atlas-collection:")}
        reviews = self.first("candidate-review")
        for review in reviews:
            row = old[review["record_id"]]
            row["limits"] = many([row["limits"], review["admitted_scope"], review["remaining"]])
            row["review_ref"] = f"atlas-collection@{FIRST_REVIEW[:7]}:candidate-review.csv"
            if review["decision"] == "降为研究":
                row.update(status="research", kind="illustration", attribution="caption",
                           branch="yunlong-guanping", admission="", publishable="")
            if row["record_id"] == "AC-1fe9a60078f49f4f-3c3c31":
                row["parts"] = "head|under-layer"

        def install(items, root, path, revision, label_path=None):
            label = f"exchange:{root.name}:{label_path or path}"
            roots[label] = root
            for item in items:
                records.append(normalized(exchange(item, branches), label, path, scope="exchange"))
            inventory[label] = dict(commit=revision, imported_rows=len(items), source_path=path)

        provenance = {r["record_id"]: r for r in self.r2("asset-provenance")}
        fingerprints = {r["record_id"]: r["dhash"] for r in self.r2("dedup")}
        photos = self.r2("evidence")
        for row in photos:
            row["media_url"] = provenance[row["record_id"]]["media_url"]
            row["dhash"] = fingerprints[row["record_id"]]
            row["view"] = {"side-oblique": "斜侧", "front-oblique": "斜侧",
                           "front-detail": "特写"}.get(row["view"], row["view"])
            if row["age"] == "elder":
                row.update(age_band="老年", age="老年")
            if row["age"] == "middle-aged":
                row.update(age_band="中年", age="中年")
            if row["branch"]:
                row.update(attribution="caption", review_ref=f"{R2_PATH}/asset-provenance.csv")
        install(photos, self.collection, f"{R2_PATH}/evidence.csv", ROUND2)
        literature = self.r2("literature")
        for row in literature:
            row.update(caption=row["finding"], rights="internal-only", attribution="verified",
                       review_ref=f"{R2_PATH}/literature.csv")
        install(literature, self.collection, f"{R2_PATH}/literature.csv", ROUND2)
        install(self.stock("evidence"), self.form, f"{STOCK_PATH}/evidence.csv", STOCK)
        inventory["first-collection-review"] = dict(commit=FIRST_REVIEW, reviewed_rows=len(reviews))

    def search_logs(self):
        path = f"{R2_PATH}/search-log.csv"
        return [dict(origin="round2", input_path=path, scope="exchange",
                     payload=json.dumps({k: clean_urls(v) for k, v in row.items()}, ensure_ascii=False))
                for row in self.r2("search-log")]

    def outputs(self, out, write):
        for name, data in {
            "stock-review": self.stock("review"),
            "missing-originals": self.stock("missing-originals"),
            "first-candidate-review": self.first("candidate-review"),
            "first-duplicate-pairs": self.first("duplicate-pairs"),
            "round2-branch-scope": self.r2("branch-scope"),
            "jinhua-batch08-targets": self.jinhua("batch-08-candidates"),
            "jinhua-batch08-figures": [r for r in self.jinhua("quota-figures")
                                       if r["图版"] in BATCH08_FIGURES],
            "jinhua-batch08-sources": [r for r in self.jinhua("sources")
                                       if r["图组或来源"] in {f"E{n}" for n in range(33, 41)}],
        }.items():
            # These are review and search ledgers, independent of observation counts.
            data = [{k: clean_urls(v) for k, v in row.items()} for row in data]
            write(out / f"{name}.csv", list(data[0]), data)
