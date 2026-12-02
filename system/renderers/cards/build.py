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
import sys, subprocess, pathlib, textwrap
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "system/tools"))
import rules   # noqa: E402  闸门阈值读 qc/rules/*.yaml
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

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
    """G1.5 实拍闸（00-standards/12-photo-first.md）：无多角度实拍不出图。阈值见 qc/rules/G1.5.yaml。"""
    p = rules.params("G1.5")
    refs = spec.get("photo_refs") or []
    if len(refs) < p["min_photos"]:
        raise SystemExit(f"G1.5 BLOCKED：photo_refs 仅 {len(refs)} 条，要求 ≥{p['min_photos']} 张实拍（不得同张裁切）")
    angles = set()
    for r in refs:
        pid = r if isinstance(r, str) else r.get("id")
        path = ROOT / "01-evidence/photos" / f"{pid}.yaml"
        if not path.exists():
            raise SystemExit(f"G1.5 BLOCKED：实拍 {pid} 未登记（01-evidence/photos/{pid}.yaml）")
        d = yaml.safe_load(path.read_text(encoding="utf-8"))
        a = (r.get("angle") if isinstance(r, dict) else None) or d.get("angle")
        if not a:
            raise SystemExit(f"G1.5 BLOCKED：实拍 {pid} 缺 angle，无法证明角度覆盖")
        angles.add(a)
    def _norm(a):
        return "背面" if "背" in (a or "") else ("正面" if "正" in (a or "") else ("侧面" if "侧" in (a or "") else a))
    angles = {_norm(a) for a in angles}
    missing = [x for x in p["required_angles"] if x not in angles]
    if missing:
        raise SystemExit(f"G1.5 BLOCKED：实拍缺 {'/'.join(missing)}，要求{'/'.join(p['required_angles'])}三面齐全")


def check_figure(spec):
    """G1.7 成图闸（00-standards/14-figure-check.md）：人像未通过自检不出卡。阈值见 qc/rules/G1.7.yaml。"""
    p = rules.params("G1.7")
    cid = spec.get("figure_check")
    if p.get("require_figure_check") and not cid:
        raise SystemExit("G1.7 BLOCKED：spec 未挂 figure_check（先画人、再自检、后排版）")
    path = ROOT / "qc/checks" / f"{cid}.yaml"
    if not path.exists():
        raise SystemExit(f"G1.7 BLOCKED：自检记录 qc/checks/{cid}.yaml 不存在")
    d = yaml.safe_load(path.read_text(encoding="utf-8"))
    rounds = d.get("rounds") or []
    if p.get("min_rounds") and len(rounds) < p["min_rounds"]:
        raise SystemExit("G1.7 BLOCKED：自检记录没有任何一轮，等于没检")
    if p.get("require_pass") and not (d.get("verdict") or {}).get("pass"):
        raise SystemExit(f"G1.7 BLOCKED：成图自检未通过（最后一轮 {rounds[-1].get('issue_type') if rounds else '无记录'}），先返工再排版")
    hero = spec.get("hero", {}).get("img")
    if p.get("require_same_hero") and hero and d.get("figure") and hero != d["figure"]:
        raise SystemExit(f"G1.7 BLOCKED：自检针对 {d['figure']}，当前主图是 {hero}（换图须重检）")


def check_head_views(spec):
    """G1.8 四视图闸（00-standards/16）：正面/侧面/背面/斜侧四张缺一不可。阈值见 qc/rules/G1.8.yaml。"""
    p = rules.params("G1.8")
    hv = spec.get("head_views") or {}
    missing_keys = [k for k in p["required_views"] if not hv.get(k)]
    if missing_keys:
        raise SystemExit(f"G1.8 BLOCKED：head_views 缺 {'/'.join(missing_keys)}（正/侧/背/斜侧四视图是强制中间产物）")
    mode = (spec.get("view_mode") or "person")
    if p.get("allowed_view_modes") and mode not in p["allowed_view_modes"]:
        raise SystemExit(f"G1.8 BLOCKED：view_mode={mode} 不在允许值 {'/'.join(p['allowed_view_modes'])}")
    if p.get("require_file_exists"):
        for k in p["required_views"]:
            if not (ROOT / hv[k]).exists():
                raise SystemExit(f"G1.8 BLOCKED：{k} 视图文件不存在 {hv[k]}")

def build(spec_path):
    spec = yaml.safe_load(open(spec_path, encoding="utf-8"))
    gates = [("G1.5", check_photos), ("G1.7", check_figure), ("G1.8", check_head_views)]
    results = []
    try:
        for rid, fn in gates:
            fn(spec)
            results.append({"rule": rid, "status": "PASS", "fails": []})
    except SystemExit as e:
        msg = str(e)
        rid = msg.split()[0].replace("：", "") if msg else "G1"
        results.append({"rule": rid, "status": "BLOCKED", "fails": [msg]})
        rules.record("cards", spec.get("name", "unknown"), results, inputs=[spec_path])
        raise
    rules.record("cards", spec.get("name", "unknown"), results, inputs=[spec_path])
    missing = []
    for im in [spec["hero"]["img"]] + [t["img"] for t in spec["thumbs"]]:
        if not (ROOT / im).exists():
            missing.append(im)
    if not spec.get("sources"):
        raise SystemExit("spec.sources 缺失：卡脚必须有依据")
    for im in missing:
        raise SystemExit(f"缺图：{im}")

    uri = lambda rel: (ROOT / rel).as_uri()
    name = spec["name"]
    thumbs = "\n".join(
        f'<div class="it"><div class="ph"><img src="{uri(t['img'])}" alt=""></div>'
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

    out_html = ROOT / "system/renderers/cards/out" / f"{name}.html"
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html, encoding="utf-8")

    branch = spec.get("branch")
    if not branch:
        raise SystemExit("spec 缺 branch 字段：交付物必须落到 04-package/card/<style>/ 下")
    style = spec.get("style")
    if not style:
        raise SystemExit("spec 缺 style 字段：出图必须属于某个风格系列（03-plate/<style>/）")
    out_png = ROOT / "04-package" / "card" / style / f"{name}.png"
    out_png.parent.mkdir(parents=True, exist_ok=True)
    cmd = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
           "--force-device-scale-factor=2", "--window-size=1080,1440",
           f"--screenshot={out_png}", out_html.as_uri()]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if not out_png.exists():
        raise SystemExit(f"截图失败：{r.stderr[-600:]}")
    print(f"OK  {out_png.relative_to(ROOT)}")

if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "04-package/specs/watercolor/07-heqing-dianbei.yaml")
