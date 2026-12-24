# 核验记录（docs/atlas-bookplates）

2026-12-20 CST。所有校验在本地完成；未推送、未改旧账。图片、预览、联系表、显示副本与单文件报告均在Git忽略目录 `evidence/cache/atlas-bookplates/`，`docs/atlas-bookplates/` 仅安全文本。

## 1. 数据表完整性

| 文件 | 行数 | 列数 | 校验 |
| --- | ---: | ---: | --- |
| `evidence.csv` | 52 | 48 | 列对齐；`record_id`唯一52；唯一SHA-256 52、唯一dHash 52；`strict_delta`/`publishable_delta`全0；分支：general-baizu 42、dali-zhoucheng 3、hunan-baizu 2、dali-binchuan 1、dali-xiangyun 1、chuxiong-shuangbai 1、yuxi-yuanjiang 1、multi-branch 1 |
| `bookplates-records.csv` | 52 | 18 | 书名/著者/出版社/年份/ISBN·书号/版次/页码·图版/题注/来源类型/来源URL/媒体URL/版权状态/可核出处/访问日期/边界逐图齐备 |
| `image-delta.csv` | 52 | 25 | 与evidence记录/SHA/dHash/字节/题注/分支一一对应（SHA差异0、dHash差异0） |
| `dedup.csv` | 138 | 20 | 列对齐；`accepted-research-new` 52、`excluded-dup-self` 21、`excluded-scope` 64、`excluded-low-metadata` 1；`baseline_exact`全`no`；每行含旧库dHash最近距离与最近旧文件 |
| `review.csv` | 138 | 19 | 列对齐；纳入52逐图复核；排除86记原因；`include`与dedup一致（52 yes/86 no） |
| `sources.csv` | 13 | 11 | 13条来源路线；净新图合计52；严格/可发布0；文献行与literature对应 |
| `literature.csv` | 38 | 14 | `ABP-L-001`–`ABP-L-038`唯一；含版权页/目录/OPAC/IA原文摘录及排除书刊/封面记录 |
| `search-log.csv` | 31 | 9 | 逐路线公开状态/候选/净新/止点/换路；含范围B变体再试 |
| `branch-scope.csv` | 11 | 8 | 11档支系/语境；净新图合计52；严格/可发布0；dali-jianchuan/eryuan/xizhou仅见于multi-branch折页内页A（未单列图幅，计数0并注明） |
| `blocked-urls-retry.csv` | 93 | 18 | 8列原blocked-urls全量+变体/命中/核对/最终状态；93=不再试10+截断合并1+重试82；重试82=文字页变体恢复1+仅原快照9+通用壳7+仅栏目/目录6+无快照59 |
| `report-image-map.csv` | 52 | 12 | `original_sha256`与原件/evidence一致52/52；`embedded_sha256`与报告内嵌显示副本一致52/52；`cid`无空值 |

## 2. 原件与报告哈希核对

- 52幅原件（`evidence/cache/atlas-bookplates/originals/ABP-*.jpg`）逐字节SHA-256与`evidence.csv`一致：**52/52，0差异**；`pixel_size`与原件尺寸**52/52一致**；原件文件数=52。
- 报告内嵌显示副本（`report/display/<record_id>.jpg`）52个文件，SHA-256与`report-image-map.csv`的`embedded_sha256`全部一致：**52/52，0差异**；报告HTML中`src="data:image/jpeg;base64,`计数**52**；非锚点`href`计数**0**。
- 报告：`evidence/cache/atlas-bookplates/report/atlas-bookplates-report.html`，**8,596,703 字节**，SHA-256 `bf4f3cee8ac9e16ac8df5403569b6214116f71319eaa353b0cb1221c2adb9f22`；报告已写入离线验收说明。
- 安全文本SHA-256：`evidence.csv` `5f889a1bf7b124ef63f59fd1efbbf8c82fed0d66b00d14e678cf96dd3a43690c`；`bookplates-records.csv` `1fb500d327ff12573f1b8e695f4f43d4d8c69eac3121109aab5c9bf7a8fd1b60`；`image-delta.csv` `f48636ac4373cbd2d2d077037afe88f2e53120aa882b426c8e9956715b008d47`；`dedup.csv` `ebd92826a3922cdbb4634a1ca44ae0c70e100ed17d7d27aedffdb720a2cab14b`；`review.csv` `ba8f5fb305af9cc4648faf0284d9316694f0ec3bb67a51a6247e3c20c4483553`；`sources.csv` `222db04298760d0e4743ccb2dde14630cc88e2e64b2d4fb8ace6be4bfb0959c1`；`literature.csv` `6d7961e72701226ee4e142bd09a2530dc765670749cdddeca203417d58eb0b50`；`search-log.csv` `384ac8cea6237ff30529553b6d1c61fb1e989b0f15fffc71b8a16f05bc0129ce`；`branch-scope.csv` `aed6bc6877e6114653840d3e91fbcf38fd89efdd509fd3653e48e9406342c549`；`blocked-urls-retry.csv` `699828926be521df1c146563744681c9f0bd4f471a4ac842c110f1c10f54a2a4`；`report-image-map.csv` `b00d69360517f6306b2fc40cbc92e6f707e8596f91b9469537d09521c74d80c4`；`build_report.py` `d1c55cd15afba4615b2c50d39e6cde13af2e759f3cff25409ad31a12930a7adb`；`offline-qa.json` `608048c2906b268d5ad3efc10ea03d0100d13811e2b5ff411188040e1dd8ab5b`。

## 3. 离线双视口验收

- 脚本：`evidence/cache/atlas-bookplates/verify_offline.js`（复制报告到新建空目录、Chrome CDP `Network.emulateNetworkConditions{offline:true}`并`Network.setCacheDisabled{true}`，对1280与390视口逐图`img.decode()`）。
- 命令：

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-archive-r8
(cat evidence/cache/atlas-bookplates/verify_offline.js) | ego-browser nodejs
```

- 回执（`offline-qa.json`，任务`书刊图版采集离线验收 offline-frhgjP`）：

```json
{
  "task": "书刊图版采集离线验收 offline-frhgjP",
  "checks": [
    {"onLine": false, "images": 52, "embedded": 52, "decoded": 52, "externalLinks": 0, "externalResources": 0, "viewport": 1280, "width": 1280},
    {"onLine": false, "images": 52, "embedded": 52, "decoded": 52, "externalLinks": 0, "externalResources": 0, "viewport": 390, "width": 390}
  ]
}
```

- 结论：1280/390两视口均断网`navigator.onLine=false`、52/52为`data:image`内嵌并逐一decode成功、外部链接0、外部资源请求0、无横向溢出（`viewport==width`）。

## 4. 去重与口径交叉校验

- 旧库基线：扫描11,423个图像文件，8,612个旧SHA-256、2,589旧URL；8,105个可解码图像计算64位dHash，5,950唯一键（3个异常）；覆盖atlas-collection 1–9轮+binchuan+r7+archive r8+overseas/texts r8+索引+form-pilot+jinhua lanes+主仓01-evidence缓存。
- 138候选与旧库SHA：`baseline_exact=yes` 0；旧库dHash最近距离≤10者：5（1幅，zhanzhe_00 vs atlas-texts-r8 garnier p096）、10（2幅：zhongguo_baizu_wenhua_12 vs round9 bc-tongmao25-08；xiongdi4_00 vs 索引缩略图）；逐组并排目检（`evidence/cache/atlas-bookplates/qa/near_dhash_pairs.jpg`）均非同画面，未构成旧库重复；其余≥11。
- 本轮内部：52纳入SHA/dHash均唯一；排除同画面/别册重复21（如an8_06单页p11与an9_03跨页p10-11、an11_04与an9_04、an11_06与an_14、an_24与an11_05、an_26/an_27、an2_00/an9_00/zhongguo2_00/zhongguo2_02/dali2_00/xiongdi4b_00封面、xiongdi4b_09-13另一册同页、zhanjianjie_00-02同设计折页）、范围/载体64（豆瓣11综合封面、BIFT封面同图未另计、其他民族页、非图版/版权页/目录页、现代创意设计、误标《四川扎染》、元江碑刻页等）、低元数据1（zhongguo_baizu_wenhua2_07）；52+21+64+1=138。
- 著录/身份边界：人物姓名/年龄/婚况/民族/支系只录原注；新娘/新郎/已婚青年用为服式类别；题注遮挡/未注者只按书题/章节归general-baizu，不据外观落实到村寨；书刊著录差异（1985/1986、2016 CIP/2017印次、无ISBN/内部资料）均照录。
- 严格准入净增0、可发布净增0；未创建正式验收记录、未改旧账、未重算矩阵格、未推送。

## 5. 范围B交叉校验

- `docs/atlas-collection-archive/blocked-urls.csv` 93行与`blocked-urls-retry.csv` 93行逐行编号一致（row_no 1–93）。
- 分类合计：archive r8已恢复/处理不再试10 + 截断URL合并1 + 重试82 = 93；重试82=变体文字页恢复1（#10，tcmap www，20240625164139，无服饰图）+仅原快照/门户9 + 通用壳页7 + 仅栏目/上级目录6 + 无快照59。
- 累计尝试URL变体773次；未登录、未绕验证码/付费/登录墙、未联系机构；`archive.today` 等镜像沿用验证码页停止结论；范围B新增图版0。

## 6. 复跑

```sh
cd /Users/louis/orca/workspaces/march-dali-costume/atlas-archive-r8
python3 docs/atlas-bookplates/build_report.py
(cat evidence/cache/atlas-bookplates/verify_offline.js) | ego-browser nodejs
cp evidence/cache/atlas-bookplates/report/offline-qa.json evidence/cache/atlas-bookplates/offline-qa.json
cp evidence/cache/atlas-bookplates/offline-qa.json docs/atlas-bookplates/offline-qa.json
```

重建报告会更新生成时间与报告/内嵌哈希；重建后须按上文重跑离线脚本并核对`report-image-map.csv`内嵌哈希。图片/预览/联系表/显示副本/报告均在忽略目录，不入库、不推送。
