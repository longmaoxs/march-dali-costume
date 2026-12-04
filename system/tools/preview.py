"""把 Markdown 生成为自包含 HTML：图片 base64 内嵌，双击即开，不依赖相对路径。

用法：
    python system/tools/preview.py README.md docs/preview/README.html
    python system/tools/preview.py docs/case/2026-12-01-heqing-dianbei-head.md docs/case/2026-12-01-heqing-dianbei-head.html

背景：本地部分 Markdown 预览器不解析相对图片路径，图全断。内嵌是最省事的解法。
规则：图片长边缩到 1100px、JPEG q82，控制单文件体积；SVG 原样内嵌。
"""
import base64
import io
import pathlib
import re
import sys

import markdown
from PIL import Image

MAX_W = 1100
CSS = """
body{max-width:960px;margin:0 auto;padding:32px 24px 80px;background:#faf8f4;color:#1c1c1c;
font-family:"PingFang SC","Hiragino Sans GB","Source Han Serif SC",serif;line-height:1.75;font-size:16px}
h1{font-size:30px;border-bottom:2px solid #1c1c1c;padding-bottom:12px}
h2{font-size:22px;margin-top:40px;border-left:6px solid #c0392b;padding-left:12px}
h3{font-size:18px;margin-top:28px}
img{max-width:100%;display:block;margin:16px auto;border:1px solid #e2ddd2;background:#fff}
table{border-collapse:collapse;width:100%;margin:16px 0;font-size:14px}
th,td{border:1px solid #ddd6c8;padding:8px 10px;text-align:left;vertical-align:top}
th{background:#f0ebdf}
code{background:#efeae0;padding:2px 5px;border-radius:3px;font-size:13px}
pre{background:#efeae0;padding:14px;overflow-x:auto;border-radius:4px}
blockquote{border-left:4px solid #c0392b;margin:16px 0;padding:6px 16px;color:#555}
"""


def embed(src: str, base: pathlib.Path) -> str:
    p = (base / src).resolve()
    # 出图有 full/ 与 thumb/ 两档：页面优先用 thumb（长边 480 的 webp），体积差一个数量级
    if "/full/" in p.as_posix():
        cand = pathlib.Path(p.as_posix().replace("/full/", "/thumb/")).with_suffix(".webp")
        if cand.exists():
            p = cand
    if not p.exists():
        print(f"!! 缺图 {src}", file=sys.stderr)
        return src
    if p.suffix.lower() == ".svg":
        data = base64.b64encode(p.read_bytes()).decode()
        return f"data:image/svg+xml;base64,{data}"
    im = Image.open(p)
    if im.width > MAX_W:
        im = im.resize((MAX_W, round(im.height * MAX_W / im.width)), Image.LANCZOS)
    im = im.convert("RGB")
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=82)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def build(src_md: pathlib.Path, out_html: pathlib.Path) -> None:
    text = src_md.read_text(encoding="utf-8")
    base = src_md.parent
    text = re.sub(
        r"!\[([^\]]*)\]\(([^)\s]+)\)",
        lambda m: f"![{m.group(1)}]({embed(m.group(2), base)})",
        text,
    )
    # README 允许用 <img width="100%"> 排满宽图；HTML 图片同样要内嵌，否则预览页断图。
    text = re.sub(
        r'(<img\b[^>]*?\bsrc=["\'])([^"\']+)(["\'])',
        lambda m: m.group(1) + embed(m.group(2), base) + m.group(3),
        text,
        flags=re.IGNORECASE,
    )
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "toc"])
    html = (
        "<!doctype html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
        f"<title>{src_md.stem}</title><style>{CSS}</style></head><body>"
        f"{body}<footer style=\"margin-top:60px;color:#888;font-size:13px\">"
        "march-dali-costume · 自包含预览（图片已内嵌）</footer></body></html>"
    )
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html, encoding="utf-8")
    print(f"OK  {out_html}  ({out_html.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    build(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]))
