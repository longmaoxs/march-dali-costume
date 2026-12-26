# 验收记录 · atlas-collection-r20-multi-face

验收对象：`report.html`（单文件离线报告，无图片、无外链、无外部字体、无外部脚本）。
验收方式：Chrome headless（`--headless=new --allow-file-access-from-files`）把 `report.html` 同时嵌进 1280px 与 390px 两个 iframe，用页面内 `window.__qa()` 各自实测后回写 `data-qa`，一次跑完两个视口。
验收日期：2026-12-26。

## 一 结论

**通过**。两个视口都是 `scrollWidth == clientWidth`，表格在 `.tablewrap` 内横向滚动，页面整体不出横向溢出。

报告 SHA-256 前 12 位：`20af0f4da4dc`（18 137 字节）。

## 二 两个视口的实测

| 视口宽 | 文档宽 | body 宽 | 溢出节点（滚动容器外） | 页面图片 | 外部资源请求 | 表格 | 表体行 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1280 | 1280 | 1280 | 0 | 0 | 0 | 5 | 46 |
| 390 | 390 | 390 | 0 | 0 | 0 | 5 | 46 |

判据说明：`overflowNodes` 统计「右边界超出視口或左边界为负」且**不在** `.tablewrap` 内的元素；`.tablewrap` 内部超出属设计内的容器自滚动，不计。

## 三 离线与外部依赖

| 项 | 实测 | 期望 |
| --- | --- | --- |
| `<img>` 标签数 | 0 | 0 |
| `<a href>` 数 | 0 | 0 |
| 字符串 `http://` / `https://` 出现次数 | 0 | 0 |
| 外部 `link`／`script src`／`iframe src` | 0 | 0 |
| 内联 `<style>` + 内联 `<script>` | 各 1 | 允许 |

即：`report.html` 不依赖任何网络资源，断网可开；来源链接不写进报告（在 `sources.csv` 里），避免无意造成外链。

## 四 内容自检

| 项 | 实测 | 期望 |
| --- | --- | --- |
| `faces.csv` 数据行 | 10 | 10 |
| `uncertain.csv` 数据行 | 10 | 10 |
| `branch-upgrade.csv` 数据行 | 9 | 9（九支系） |
| `sources.csv` 数据行 | 13 | 13 |
| 报告内「净新帧」KPI | 10 | = faces.csv 行数 |
| 报告内「新增严格面」KPI | 1 | = `adds_new_strict_face=是` 的行数 |
| `strict` 列全 0 | 是 | 是 |
| `publishable` 列全 0 | 是 | 是 |
| `evidence_grade` 仅 A/B/C | 是 | 是 |
| `uncertain.csv` 的 `counted` 列全为「否」 | 是 | 是 |

CSV 复核命令：

```sh
cd docs/atlas-collection-r20-multi-face
python3 -c "import csv;[print(f,len(list(csv.DictReader(open(f))))) for f in ['faces.csv','uncertain.csv','branch-upgrade.csv','sources.csv']]"
awk -F, 'NR>1{print $16}' faces.csv | sort -u   # strict == 0
awk -F, 'NR>1{print $17}' faces.csv | sort -u   # publishable == 0
awk -F, 'NR>1{print $18}' faces.csv | sort -u   # evidence_grade ⊆ {A,B,C}
```

## 五 复现

```sh
cd docs/atlas-collection-r20-multi-face
python3 build_report.py
# 两个视口一次跑完
cat > _work/frames.html <<'EOF'
<!doctype html><meta charset="utf-8"><body style="margin:0">
<iframe id="a" src="../report.html" style="width:1280px;height:900px;border:0"></iframe>
<iframe id="b" src="../report.html" style="width:390px;height:900px;border:0"></iframe>
<script>window.addEventListener('load',function(){setTimeout(function(){
 var a=document.getElementById('a').contentWindow.__qa();
 var b=document.getElementById('b').contentWindow.__qa();
 document.body.setAttribute('data-qa',JSON.stringify({w1280:a,w390:b}));},1200);});</script></body>
EOF
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu \
  --allow-file-access-from-files --window-size=1800,1000 --virtual-time-budget=6000 \
  --dump-dom "file://$PWD/_work/frames.html" | grep -o 'data-qa="[^"]*"'
```

## 六 报错与限制

- Chrome headless 在 macOS 下最小窗口宽为 500px，直接 `--window-size=390` 拿不到 390 视口；故用 390px 宽的 iframe 承载同一份 `report.html`，媒体查询按 iframe 视口生效。这是视口模拟，不是设备像素模拟（未做 DPR 2 的视觉检查）。
- 本验收只证明「离线能开、结构对、不倒溢、计数对」，**不证明内容正确**；内容正确性由 `faces.csv` 的 `identity_basis`、`uncertain.csv` 的 `why_uncertain` 与 `sources.csv` 承担。
- 甸南 `DN-HAT-A` 的同一性判定属三合判（衣着＋场地＋序列），未同框；已在 README 第七节与本文件标注为「需人复核」的点。
