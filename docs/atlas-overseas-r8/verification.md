# 核验记录（海外开放馆藏第八轮）

2026-12-20 CST。以下校验均在本地完成；未推送、未改旧账。图片、页面/API/IIIF 快照、联系表、显示副本与单文件报告均在 Git 忽略目录 `evidence/cache/atlas-overseas-r8/`。

## 1. 数据表完整性与行数

| 文件 | 行数 | 列数 | 校验 |
| --- | ---: | ---: | --- |
| `evidence.csv` | 92 | 48 | `record_id`/`cid`/`sha256`/`sha_dhash` 各 92 唯一；`strict_delta` 全 0；`publishable_delta` 1 = 80、0 = 12；`branch`：dali-yunnan 32、未归支系 55、yunlong 1、dali-wase 1、jianchuan-shaxi 1、dali-xizhou 1、weishan 1；`portrait_review`：historical-archive 27、not-applicable-object 24、modern-identifiable-portrait-personality-rights-pending 29、no-identifiable-face 1、historical-archive-research-only 11 |
| `image-delta.csv` | 92 | 20 | 与 evidence 的 `record_id`/`sha256`/`dhash`/`width`/`height`/`bytes` 92/92 一一对应；`status` 80 publishable-candidate + 12 research |
| `dedup.csv` | 105 | 18 | `new-publishable-candidate` 80、`new-research` 12、`excluded-dup-old` 2、`excluded-dup-candidate` 1、`excluded-scope` 10；每行含旧库 dHash 最近距离与最近旧文件（有 dHash 的 104 行）；`include=yes` 的 cid 集合 == evidence 92 cid 集合 |
| `review.csv` | 105 | 21 | `include=yes` 92 + `include=no` 13；cid 集合 == dedup 105 cid 集合；逐行含决定、原因、许可与发布候选标记 |
| `publishable-candidates.csv` | 80 | 18 | 仅 `publishable_delta=1` 行；逐行含 license/license_url/license_basis/attribution/portrait_review/sha256 |
| `sources.csv` | 17 | 13 | 净新合计 92（= evidence 92）；可发布合计 80；`literature_rows` 合计 30（另 4 条 COMMON 许可/API 条款不计入家族，literature 共 34） |
| `literature.csv` | 34 | 15 | `AC8-L-` 编号 34 唯一；15 列对齐；含公开 URL、原文摘录、核验方式与许可 |
| `search-log.csv` | 17 | 9 | 17 路线/换路/止点；`net_new` 32+26+18+11+5 = 92（其余过程/止点行 0） |
| `branch-scope.csv` | 36 | 10 | 与 round5/6 同 36 档；净新合计 92；可发布合计 80；严格 0 |
| `people.tsv` | 9 | 7 | 摄影/采集/出版者原注事实与图-人绑定边界；非图中人物推断 |
| `report-image-map.csv` | 92 | 10 | `original_sha256` 与 evidence/原件 92/92 一致；`embedded_sha256` 与 `report/display/*.jpg` 92/92 一致 |
| `offline-qa.json` | — | — | 最终断网双视口回执（任务 `图谱续核离线验收 offline-FxDQ0T`） |

## 2. 原件与报告哈希核对

- 92 幅原件逐字节重算 SHA-256 与 `evidence.csv`、`image-delta.csv`、`report-image-map.csv` 的 `original_sha256` 全部一致：**92/92，0 差异**；字节数一致 92/92。
- 报告内嵌显示副本（`report/display/<record_id>.jpg`，长边≤960 JPEG q78）SHA-256 与 `report-image-map.csv` 的 `embedded_sha256` 全部一致：**92/92，0 差异**；HTML 中 `src="data:image/jpeg;base64,` 计数 **92**，`<img>` 计数 92。
- 报告：`evidence/cache/atlas-overseas-r8/report/atlas-overseas-r8-report.html`，**14,204,464 字节**，SHA-256 `2028962327c343a8dc2ecaf3cd99674a3f1b552935e2c755012d911f3c36d1de`。
- `report-image-map.csv`：**40,182 字节**，SHA-256 `fb59baa537383ae2e89cdb4768f0944af28bc33521ed41943b35a736a4abaed4`。
- HTML 静态检查：外部 `src`/`href`（非 `data:`/非 `#` 锚点）**0**；`<script>`、`<link>`、`<iframe>` **0**；来源 URL 均以纯文本 `<span class="url">` 展示；内部导航仅 `#` 锚点。

主要安全文本 SHA-256（最终提交值）：

| 文件 | SHA-256 |
| --- | --- |
| `evidence.csv` | `fc4278e674a183308bba94a88dbe9e00471f856f8d4f95101deef349d42728e4` |
| `image-delta.csv` | `2ffc2f1ef804a4171b358c3f98c5396c6396c0e672d5ae3fcd0735e917e41757` |
| `dedup.csv` | `9382683818ba3b8f375859a31fd2297e0f9966dc967dc1d32ca66e165166f998` |
| `review.csv` | `6d3307e7022619139a81ff78fa4f08d2d6d418fc8d1416158af52e72730bffa4` |
| `sources.csv` | `d0a9ebc51fde51d81658d02afff6bde00608882da5b74a0a85e991bd6175e2aa` |
| `literature.csv` | `12fc82e1415ba871d1eaf60c75ad72843ba748d743e34e360ea2b612fc870cf0` |
| `search-log.csv` | `ac6bd3e5b51b90494e7786f03b29679af349b978822028a52aeaa13201fdf300` |
| `branch-scope.csv` | `61c2bbf7424932940166a72d351d792bc7e70afaac9e0addbcf4162cf47d02c7` |
| `people.tsv` | `48de4864c45289f6d47e65c91199993364d624f42130072db9cf096f8646a65b` |
| `publishable-candidates.csv` | `bfd49d61c33f272a5fbea53ad3bf4898af5be5687c6b32283ec5bcf985246bb1` |
| `report-image-map.csv` | `fb59baa537383ae2e89cdb4768f0944af28bc33521ed41943b35a736a4abaed4` |
| `offline-qa.json` | `08ed3ddb85d04dca4839f9492bd61f014574982f377b1af4243add0041874b35` |

## 3. 离线双视口验收

- 脚本：`evidence/cache/atlas-overseas-r8/verify_offline_run.js`（复制报告到新建空目录、Chrome CDP `Network.setCacheDisabled(true)`、`Network.emulateNetworkConditions{offline:true}`，对 1280 与 390 视口逐图 `img.decode()`）。
- 命令：

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-overseas-r8
(
  python3 -c 'import json,pathlib; print("const reportPath = " + json.dumps(str(pathlib.Path("evidence/cache/atlas-overseas-r8/report/atlas-overseas-r8-report.html").resolve())) + "; const expectedImages = 92;")'
  cat evidence/cache/atlas-overseas-r8/verify_offline_run.js
) | ego-browser nodejs
cp evidence/cache/atlas-overseas-r8/report/offline-qa.json evidence/cache/atlas-overseas-r8/offline-qa.json
cp evidence/cache/atlas-overseas-r8/report/offline-qa.json docs/atlas-overseas-r8/offline-qa.json
```

- 最终回执（`offline-qa.json`，任务 `图谱续核离线验收 offline-FxDQ0T`）：

```json
{
  "task": "图谱续核离线验收 offline-FxDQ0T",
  "checks": [
    {"onLine": false, "images": 92, "embedded": 92, "decoded": 92, "externalLinks": 0, "externalResources": 0, "viewport": 1280, "width": 1280},
    {"onLine": false, "images": 92, "embedded": 92, "decoded": 92, "externalLinks": 0, "externalResources": 0, "viewport": 390, "width": 390}
  ]
}
```

- 结论：1280/390 两视口均断网 `navigator.onLine=false`、92/92 为 data:image 内嵌并逐一 decode 成功、外部链接 0、外部资源请求 0、无横向溢出（`viewport==width`）。报告内“离线核验”提示在生成时读取上一轮回执（同为 92/92 双视口数值）；最终回执文件为本节 `offline-qa.json`（任务 `offline-FxDQ0T`）。

## 4. 去重与口径交叉校验

- 旧库基线：`baseline.json` 扫描 11,075 个图像文件，获 **7,028 SHA-256 / 1,924 URL**；`baseline-dhash.json` 扫描 11,074 个 jpg/png/webp/bmp（2 个不可读），获 **4,585 个图像 64 位 dHash**；涵盖 atlas-collection round1–6 与 r7 缓存、form-pilot、evidence-index build（含旧索引 thumbs）、主仓 01-evidence、archive/texts r8 等。旧 S017 28 候选/11 幅 E-P021..031 均未被重复计。
- 入选 92 幅：旧库同字节命中 **0**；内部 dHash 两两比对最近距离 **>8**（无内部近重复）；唯一 SHA 92、唯一 dHash 92。
- 旧同图 1：Wellcome `L0031314`（Madeng longjia Miao，work gntnxj47）dHash `0a3d54dcdc9ad327`，与旧 `atlas-evidence-index/build/atlas-index/thumbs/d21a906d579f57a1aa5124b0e001de3dd9111ddf3eeda1cc64a85b785cd77af2.jpg` 距离 0；旧记录 `AX-438775053b010cada68e3542`（OS-K01，pilot:E28）已收 800×653 副本，故排除。其 Commons 同名副本同样排除（dHash 0）。
- 候选内部别名 1：Commons `Poyi (Poren) working in the field Wellcome L0031303.jpg` 与 Wellcome `L0031303` dHash 0（`59e3a3271998e4dc`），不重复计，保留 Wellcome 最高公开原件。
- dHash 提示人工复核：HPC `FC01-08` dHash 5 命中旧 round2 联系表网格图 `atlas-collection/evidence/cache/atlas-collection-round2/public/jiuhe-contact.jpg`（多格联系表，非单幅画面），已联系表+原件并排确认非同图，保留。
- 范围排除 10 行：Wellcome L0031302（地图；旧索引 OS-X02 同批已排除）+ 另 9 项（Baiyi/白彝存疑、Nguoi bach 越南/Photoshop、背身清塘、Nuodeng Grandmother 过暗、Dali 540 日常便装、Girl in Dali 便装、HPC Hv08-130 大理碧云寺建筑+哈佛燕京全权利、HPC FC01-02 域外 Shan States、HPC FC01-17 驮具）——合计 10；另 4 个 Commons 排除候选因原图 429 未下载，未入 dedup（已在 README 说明）。
- 许可/发布口径逐行核对：`publishable_delta=1` 的 80 行 `license` 全为 PD / CC0 / CC BY / CC BY-SA / PDM；`publishable_delta=0` 的 12 行为 CC BY-NC-ND 4.0（10）、All rights reserved（1）、CC BY 2.5 但出处链弱（1）。`evidence.csv` 行数与 `publishable-candidates.csv` 80 行、`sources.csv` 合计 80、`branch-scope.csv` 合计 80 一致。
- 身份/支系边界：`Bai Sharen` 图版题字目检“白沙人”，非白族；`白猓猓`/`葛猓猓`/`黑猓猓`为彝族支系；Wellcome 图册无白族/Minjia 图版；Commons 历史图与 HPC 各帧按原注均为非白族或未定；`93 years old` 仅绑定 `Bai Minority, Yunnan`；HPC FC01-03/21 同人不同装、FC01-08/26 两套图注并存、FC01-21 日期 1915–1902 与 1896–1902 并存均保留原文。

## 5. 复跑

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-overseas-r8
python3 evidence/cache/atlas-overseas-r8/build_dataset.py
python3 evidence/cache/atlas-overseas-r8/build_meta.py
python3 docs/atlas-overseas-r8/build_report.py
# 重建后按第3节重跑 ego-browser 离线脚本并更新 offline-qa.json 与本文件哈希
git status --short
```

说明：`build_report.py` 读取 docs 下全部 CSV/TSV 与忽略目录原件生成报告、显示副本与 `report-image-map.csv`；显示副本 JPEG 重编码在相同 Pillow 版本下确定性一致（本轮两次重建 `report-image-map.csv` 哈希均为 `fb59baa5…`）；报告 HTML 含生成时间与离线核验提示，重建会更新报告哈希，须以最终一次为准。`build_dataset.py`/`build_meta.py` 位于忽略目录，仅用于从已缓存元数据/原件重建安全文本，不改旧账；`evidence.csv`、`image-delta.csv`、`dedup.csv`、`review.csv`、`sources.csv`、`literature.csv`、`search-log.csv`、`branch-scope.csv`、`people.tsv`、`publishable-candidates.csv` 在当前缓存状态下逐字节确定（SHA 见第2节）。
