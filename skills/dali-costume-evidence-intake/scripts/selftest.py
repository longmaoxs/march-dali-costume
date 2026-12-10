#!/usr/bin/env python3
"""自检：造测试图 → 跑流水线 → 校验 manifest/记录，全程在临时目录。

用法: python selftest.py
返回码 0 = 全通过。
"""
import json, os, re, subprocess, sys, tempfile

from acceptance_selftest import check_acceptance, check_complete_package

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable

def make_images(d):
    from PIL import Image, ImageDraw
    for i in range(3):
        im = Image.new("RGB", (640, 480))
        px = im.load()
        for y in range(480):
            for x in range(640):
                px[x, y] = ((x * (i + 3)) % 256, (y * (i + 5)) % 256, ((x + y) * (i + 7)) % 256)
        ImageDraw.Draw(im).ellipse([100 + i * 60, 120, 300 + i * 60, 320], outline=(255, 255, 255), width=6)
        im.save(os.path.join(d, f"t{i}.jpg"), quality=90)
    # 一张伪图片（HTML 错误页），应被跳过
    open(os.path.join(d, "broken.jpg"), "wb").write(b"<html>403</html>")

def run(cmd, cwd=None):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    if r.returncode != 0:
        print(r.stdout, r.stderr)
        raise SystemExit(f"FAIL: {' '.join(cmd)}")
    return r.stdout

def check_version():
    root = os.path.dirname(HERE)
    vf = os.path.join(root, "VERSION")
    sm = os.path.join(root, "SKILL.md")
    v = open(vf, encoding="utf-8").read().strip() if os.path.exists(vf) else ""
    m = re.search(r'version:\s*"([^"]+)"', open(sm, encoding="utf-8").read())
    sv = m.group(1) if m else ""
    if not v or v != sv:
        raise SystemExit(f"FAIL: VERSION({v}) != SKILL.md({sv})")

def main():
    check_version()
    with tempfile.TemporaryDirectory() as t:
        src = os.path.join(t, "downloads"); os.makedirs(src)
        make_images(src)
        out = os.path.join(t, "cand")
        run([PY, os.path.join(HERE, "pipeline_photos.py"), "--in", src,
             "--branch", "test-branch", "--code", "tb", "--out", out,
             "--batch", "selftest", "--sheet", os.path.join(t, "sheet.jpg")])
        man = os.path.join(out, "manifest-selftest.yaml")
        assert os.path.exists(man), "manifest not written"
        txt = open(man, encoding="utf-8").read()
        assert "candidate_only" in txt and txt.count("- id:") == 3, "expected 3 kept candidates"
        assert not os.path.exists(os.path.join(src, "broken.jpg")), "broken file should be quarantined"

        # 记录器 + 校验器
        recdir = os.path.join(t, "records")
        run([PY, os.path.join(HERE, "new_record.py"), "--type", "photo", "--id", "E-P901",
             "--branch", "test-branch", "--title", "t", "--source", "S1", "--grade", "B",
             "--license", "reference-only", "--field", "angle=背面", "--field", "wear_state=worn",
             "--out", recdir])
        run([PY, os.path.join(HERE, "check_records.py"), recdir, "--csv", os.path.join(t, "check.csv")])

        # 批量补字段（含列表值）
        import csv as _csv
        ann = os.path.join(t, "ann.csv")
        with open(ann, "w", newline="", encoding="utf-8") as f:
            w = _csv.writer(f); w.writerow(["id", "era", "topic", "branches"])
            w.writerow(["E-P901", "2010后", "头饰", '["b1","b2"]'])
        run([PY, os.path.join(HERE, "annotate_fields.py"), "--records", recdir,
             "--csv", ann, "--apply"])
        import yaml as _yaml
        d = _yaml.safe_load(open(os.path.join(recdir, "E-P901.yaml"), encoding="utf-8"))
        assert d.get("era") == "2010后" and d.get("branches") == ["b1", "b2"], "annotate failed"

        # 缺口矩阵
        run([PY, os.path.join(HERE, "gap_matrix.py"), "--records", recdir,
             "--out-csv", os.path.join(t, "m.csv"), "--out-md", os.path.join(t, "g.md")])

        check_acceptance(t)
        check_complete_package(t)
        print("SELFTEST OK: pipeline / new_record / check_records / gap_matrix / evidence acceptance")

if __name__ == "__main__":
    main()
