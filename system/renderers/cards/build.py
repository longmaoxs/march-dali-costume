#!/usr/bin/env python3
"""Card renderer (v1, data-driven).

用法：
  python system/renderers/cards/build.py 04-package/specs/watercolor/07-heqing-dianbei.yaml
输出：
  system/renderers/cards/out/<name>.html
  out/<branch>/card/<name>.png   （2160×2880，交付物）

契约：
  - spec 里的每张图必须真实存在，缺图直接报错，不静默降级；
  - spec 必须给出 sources（依据），渲染时落到卡脚，杜绝无出处出图。
"""
import os
import pathlib
import subprocess
import sys
import tempfile

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "system/tools"))
import rules   # noqa: E402  闸门阈值读 qc/rules/*.yaml
from gate_checks import (  # noqa: E402
    EXIT_BLOCKED,
    EXIT_INPUT,
    EXIT_PASS,
    GateBlocked,
    GateInputError,
    check_g1_5,
    evidence_mode,
    read_yaml,
)

CHROME = os.environ.get(
    "CHROME",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
)

CSS = """
@page { size: 1080px 1440px; margin: 0; }
*{margin:0;padding:0;box-sizing:border-box;}
html,body{background:#E9E4DA;}
:root{--paper:#F6F1E7;--ink:#241F1B;--ink2:#4A433B;--ink3:#857B6D;--red:#9C2B22;}
.card{position:relative;width:1080px;height:1440px;background:var(--paper);
  padding:46px 52px 0 52px;font-family:"Songti SC","STSong",serif;color:var(--ink);overflow:hidden;}
.top{display:flex;justify-content:space-between;align-items:baseline;}
.kicker{font-size:21px;letter-spacing:.14em;color:var(--ink3);}
.num{font-family:Georgia,serif;font-size:19px;letter-spacing:.12em;color:var(--ink3);}
.rule{height:2px;background:var(--ink);margin:10px 0 10px;}
.h2{font-size:46px;line-height:1.18;letter-spacing:.01em;font-weight:600;}
.h2 em{font-style:normal;color:var(--red);}
.ph{overflow:hidden;background:#EFE9DE;}
.ph img{width:100%;height:100%;object-fit:cover;display:block;}
.main{display:flex;gap:22px;margin-top:10px;height:770px;}
.left{width:660px;flex:0 0 660px;display:flex;flex-direction:column;}
.hero{width:660px;height:718px;}
.heroCap{border-top:1px solid #C9BCA6;margin-top:9px;padding-top:8px;}
.heroCap .nm{font-size:24px;letter-spacing:.04em;}
.heroCap .tag{font-size:16px;letter-spacing:.1em;color:var(--ink3);margin-left:14px;}
.right{flex:1;display:grid;grid-template-columns:1fr 1fr;gap:30px 14px;align-content:center;}
.it .ph{width:100%;height:187px;}
.it .ph img{object-position:50% 14%;}
.lab{font-size:17px;letter-spacing:.03em;color:var(--ink2);margin-top:6px;text-align:right;}
.lab .who{font-size:16px;color:var(--ink3);margin-left:8px;}
.blocks{margin-top:20px;}
.blk{display:flex;gap:16px;border-top:1px solid #D3C8B5;padding:9px 0 8px;}
.lb{flex:0 0 86px;font-size:18px;letter-spacing:.24em;color:var(--red);padding-top:3px;}
.tx{font-size:20px;line-height:1.55;color:var(--ink2);}
.tx.geo{color:var(--ink3);letter-spacing:.02em;}
.starNote{position:absolute;left:52px;bottom:26px;font-size:14px;line-height:1.55;
  letter-spacing:.03em;color:var(--ink3);width:560px;}
.logo{position:absolute;right:52px;bottom:18px;display:flex;align-items:flex-end;gap:12px;}
.sig{font-family:"Bradley Hand","Brush Script MT",cursive;font-size:38px;line-height:1;
  color:#38312A;transform:rotate(-3deg);opacity:.9;}
.seal{width:46px;height:46px;transform:rotate(3deg);}
.seal img{width:100%;height:100%;display:block;}
"""

def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

def check_photos(spec):
    """G1.5 实拍闸：按同人、可靠合成、局部可见三层判定。"""
    fails = check_g1_5(spec)
    if fails:
        raise GateBlocked("G1.5", fails)


def check_figure(spec):
    """G1.7 成图闸（00-standards/14-figure-check.md）：人像未通过自检不出卡。阈值见 qc/rules/G1.7.yaml。"""
    p = rules.params("G1.7")
    cid = spec.get("figure_check")
    if p.get("require_figure_check") and not cid:
        raise GateBlocked("G1.7", ["spec 未挂 figure_check（先画人、再自检、后排版）"])
    if not cid:
        return
    if not isinstance(cid, str) or pathlib.Path(cid).name != cid:
        raise GateInputError(f"figure_check 非法：{cid!r}")
    path = ROOT / "qc/checks" / f"{cid}.yaml"
    if not path.exists():
        raise GateBlocked("G1.7", [f"自检记录 qc/checks/{cid}.yaml 不存在"])
    d = read_yaml(path, f"自检记录 {cid}")
    rounds = d.get("rounds") or []
    if not isinstance(rounds, list):
        raise GateInputError(f"qc/checks/{cid}.yaml 的 rounds 必须是列表")
    if p.get("min_rounds") and len(rounds) < p["min_rounds"]:
        raise GateBlocked("G1.7", ["自检记录没有任何一轮，等于没检"])
    if p.get("require_pass") and not (d.get("verdict") or {}).get("pass"):
        last_issue = rounds[-1].get("issue_type") if rounds and isinstance(rounds[-1], dict) else "无记录"
        raise GateBlocked("G1.7", [f"成图自检未通过（最后一轮 {last_issue}），先返工再排版"])
    hero = (spec.get("hero") or {}).get("img") if isinstance(spec.get("hero"), dict) else None
    if p.get("require_same_hero") and hero and d.get("figure") and hero != d["figure"]:
        raise GateBlocked("G1.7", [f"自检针对 {d['figure']}，当前主图是 {hero}（换图须重检）"])


def check_head_views(spec):
    """G1.8 四视图闸（00-standards/16）：正面/侧面/背面/斜侧四张缺一不可。阈值见 qc/rules/G1.8.yaml。"""
    p = rules.params("G1.8")
    mode = evidence_mode(spec)
    if mode == "partial_visible":
        raise GateBlocked(
            "G1.8",
            ["partial_visible 只能做局部研究图，不能进入完整四视图卡面"],
        )
    if mode == "composite_verified":
        evidence_set = spec.get("evidence_set") or {}
        supported = {str(value) for value in evidence_set.get("supported_views", [])}
        aliases = {
            "正面": "front",
            "侧面": "side",
            "背面": "back",
            "斜侧": "three_quarter",
        }
        supported = {aliases.get(value, value) for value in supported}
        missing_sources = [key for key in p["required_views"] if key not in supported]
        if missing_sources:
            raise GateBlocked(
                "G1.8",
                [f"composite_verified 的实拍锚点未覆盖 {'/'.join(missing_sources)}，不得生成完整四视图"],
            )
    hv = spec.get("head_views") or {}
    if not isinstance(hv, dict):
        raise GateInputError("head_views 必须是 mapping")
    missing_keys = [k for k in p["required_views"] if not hv.get(k)]
    if missing_keys:
        raise GateBlocked("G1.8", [f"head_views 缺 {'/'.join(missing_keys)}（正/侧/背/斜侧四视图是强制中间产物）"])
    mode = (spec.get("view_mode") or "person")
    if p.get("allowed_view_modes") and mode not in p["allowed_view_modes"]:
        raise GateBlocked("G1.8", [f"view_mode={mode} 不在允许值 {'/'.join(p['allowed_view_modes'])}"])
    if p.get("require_file_exists"):
        for k in p["required_views"]:
            if not (ROOT / hv[k]).exists():
                raise GateBlocked("G1.8", [f"{k} 视图文件不存在 {hv[k]}"])


def require_string(spec, key, label=None):
    value = spec.get(key)
    if not isinstance(value, str) or not value.strip():
        raise GateInputError(f"spec.{key} 必须是非空字符串")
    return value


def preflight(spec):
    name = require_string(spec, "name")
    require_string(spec, "kicker")
    require_string(spec, "num")
    require_string(spec, "branch")
    require_string(spec, "style")

    title = spec.get("title")
    if not isinstance(title, list) or len(title) != 2 or not all(isinstance(v, str) for v in title):
        raise GateInputError("spec.title 必须是两条字符串")
    hero = spec.get("hero")
    if not isinstance(hero, dict):
        raise GateInputError("spec.hero 必须是 mapping")
    for key in ("img", "nm", "tag"):
        if not isinstance(hero.get(key), str) or not hero[key]:
            raise GateInputError(f"spec.hero.{key} 必须是非空字符串")

    thumbs = spec.get("thumbs")
    if not isinstance(thumbs, list):
        raise GateInputError("spec.thumbs 必须是列表")
    for index, thumb in enumerate(thumbs):
        if not isinstance(thumb, dict) or not all(isinstance(thumb.get(k), str) and thumb[k] for k in ("img", "lab", "who")):
            raise GateInputError(f"spec.thumbs[{index}] 必须含非空 img/lab/who")

    blocks = spec.get("blocks")
    if not isinstance(blocks, list):
        raise GateInputError("spec.blocks 必须是列表")
    for index, block in enumerate(blocks):
        if not isinstance(block, dict) or not all(isinstance(block.get(k), str) and block[k] for k in ("lb", "tx")):
            raise GateInputError(f"spec.blocks[{index}] 必须含非空 lb/tx")

    sources = spec.get("sources")
    if not isinstance(sources, list) or not sources or not all(isinstance(s, str) and s for s in sources):
        raise GateInputError("spec.sources 必须是非空字符串列表")

    images = [hero["img"]] + [thumb["img"] for thumb in thumbs] + ["docs/figures/brand/seal_L.png"]
    missing = [image for image in images if not (ROOT / image).exists()]
    if missing:
        raise GateInputError(f"缺图：{'；'.join(missing)}")
    return name


def render(spec, out_html, out_png):
    uri = lambda rel: (ROOT / rel).as_uri()
    thumbs = "\n".join(
        f'<div class="it"><div class="ph"><img src="{uri(t["img"])}" alt=""></div>'
        f'<div class="lab">{esc(t["lab"])}<span class="who">{esc(t["who"])}</span></div></div>'
        for t in spec["thumbs"])
    blocks = "\n".join(
        f'<div class="blk"><div class="lb">{esc(b["lb"])}</div>'
        f'<div class="tx{" geo" if b.get("muted") else ""}">{esc(b["tx"])}</div></div>'
        for b in spec["blocks"])
    src_txt = "依据：" + "；".join(spec["sources"])
    if spec.get("credit"):
        src_txt += "。" + spec["credit"]

    html = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<title>{esc(spec['kicker'])}</title><style>{CSS}</style></head><body>
<div class="card">
  <div class="top"><div class="kicker">{esc(spec['kicker'])}</div><div class="num">{esc(spec['num'])}</div></div>
  <div class="rule"></div>
  <div class="h2">{esc(spec['title'][0])}<em>{esc(spec['title'][1])}</em></div>
  <div class="main">
    <div class="left">
      <div class="ph hero"><img src="{uri(spec['hero']['img'])}" alt=""></div>
      <div class="heroCap"><div class="nm">{esc(spec['hero']['nm'])}<span class="tag">{esc(spec['hero']['tag'])}</span></div></div>
    </div>
    <div class="right">{thumbs}</div>
  </div>
  <div class="blocks">{blocks}</div>
  <div class="starNote">{esc(src_txt)}</div>
  <div class="logo"><div class="sig">Louis Culture</div><div class="seal"><img src="{uri('docs/figures/brand/seal_L.png')}" alt=""></div></div>
</div></body></html>"""

    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html, encoding="utf-8")
    out_png.parent.mkdir(parents=True, exist_ok=True)
    if not pathlib.Path(CHROME).exists():
        raise GateInputError(f"Chrome 不存在：{CHROME}（可用 CHROME=... 指定）")

    fd, temp_name = tempfile.mkstemp(prefix=f".{out_png.stem}.", suffix=".png", dir=out_png.parent)
    os.close(fd)
    temp_png = pathlib.Path(temp_name)
    temp_png.unlink()
    try:
        cmd = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
               "--force-device-scale-factor=2", "--window-size=1080,1440",
               f"--screenshot={temp_png}", out_html.as_uri()]
        completed = subprocess.run(cmd, capture_output=True, text=True)
        if completed.returncode != 0:
            detail = (completed.stderr or completed.stdout or "").strip()[-600:]
            raise RuntimeError(f"Chrome 退出码 {completed.returncode}：{detail}")
        if not temp_png.exists() or temp_png.stat().st_size == 0:
            raise RuntimeError("Chrome 未生成有效截图")
        os.replace(temp_png, out_png)
    finally:
        temp_png.unlink(missing_ok=True)


def print_record(out):
    if out is None:
        print("记录未落盘（测试模式：NO_RECORD=1）")
    else:
        print(f"记录已落盘：{pathlib.Path(out).relative_to(ROOT)}")


def run_gates(spec):
    gates = [("G1.5", check_photos), ("G1.7", check_figure), ("G1.8", check_head_views)]
    results = []
    for rid, fn in gates:
        try:
            fn(spec)
        except GateBlocked as exc:
            print(str(exc))
            results.append(exc.as_result())
        else:
            print(f"[{rid}] PASS")
            results.append({"rule": rid, "status": "PASS", "fails": []})
    return results


def build(spec_path):
    path = pathlib.Path(spec_path)
    if not path.is_absolute():
        path = ROOT / path
    spec = read_yaml(path, "卡片 spec")
    name = spec.get("name") if isinstance(spec.get("name"), str) else path.stem
    results = run_gates(spec)
    if any(item["status"] == "BLOCKED" for item in results):
        out = rules.record("cards", name, results, inputs=[path])
        print_record(out)
        return EXIT_BLOCKED

    name = preflight(spec)
    out_html = ROOT / "system/renderers/cards/out" / f"{name}.html"
    out_png = ROOT / "04-package" / "card" / spec["style"] / f"{name}.png"
    render(spec, out_html, out_png)

    out = rules.record("cards", name, results, inputs=[path])
    print_record(out)
    print(f"OK  {out_png.relative_to(ROOT)}")
    return EXIT_PASS

if __name__ == "__main__":
    spec_arg = sys.argv[1] if len(sys.argv) > 1 else "04-package/specs/watercolor/07-heqing-dianbei.yaml"
    try:
        raise SystemExit(build(spec_arg))
    except GateInputError as exc:
        print(f"ERROR 输入错误：{exc}", file=sys.stderr)
        raise SystemExit(EXIT_INPUT)
    except Exception as exc:
        if os.environ.get("BUILD_DEBUG"):
            raise
        print(f"ERROR 运行错误：{exc}", file=sys.stderr)
        raise SystemExit(EXIT_INPUT)
