"""检查每个目录都有 README.md（说明用途）。缺一份即报错。

用法：python system/tools/check_dirs.py
豁免：.git / 缓存 / archive/legacy 下的历史快照（其父目录已说明）。
"""
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SKIP = {".git", "__pycache__", ".venv", ".venv-atlas", "node_modules"}

missing = []
for d in ROOT.rglob("*"):
    if not d.is_dir():
        continue
    rel = d.relative_to(ROOT)
    if any(p in SKIP for p in rel.parts):
        continue
    if rel.parts[0].startswith("."):
        continue
    if rel.parts[:2] == ("archive", "legacy"):
        continue
    if not (d / "README.md").exists():
        missing.append(str(rel))

if missing:
    print("缺 README.md 的目录：")
    for m in missing:
        print("  -", m)
    sys.exit(1)
print("OK  所有目录都有 README.md")
