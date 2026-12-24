# 交接 · r13 云龙·兰坪

## 本轮状态

- 净新 94 幅（A 级），候选 615，旧库重复 140，严格可发布 0。
- 覆盖：云龙 16（县城梨花节 5、诺邓天池 3、诺邓村 1、长新 4、宝丰 2、云龙年俗 1）；兰坪 78（金顶 59、营盘黄梅 6、石登 5、中排 4、河西共兴 1、拉玛人未逐村 3）。
- 表格与脚本在 `docs/atlas-collection-r13-yunlong-lanping/`；图片与离线报告只在 `evidence/cache/atlas-collection-r13-yunlong-lanping/`（Git 忽略）。

## 下一轮优先补的 5 个缺口

1. **云龙·白石镇**：本轮检索只到县域活动页。建议改走“白石镇人民政府/云龙关注”政务号页面，按村名（云头、顺荡、中和、松水）逐村搜“白族刺绣”“嫁衣”“老年协会”，并查白石镇综合文化站活动稿。
2. **云龙·漕涧镇**：多族镇（白、彝、阿昌、回）。本轮仅幼儿园多族服装（B 级）。建议搜“漕涧 仁山 白族 嫁衣”“漕涧 白族 老年协会 歌舞”，注意仁山丹梯完小为阿昌族，不计白族。
3. **云龙·关坪乡**：旧库已 36 幅同源图，本轮净新 0。若需增量，走 2026 年后的关坪刺绣培训、村 BA/冬至节新稿，先用 dHash 比对 `baseline.json` 再收。
4. **兰坪·通甸镇**：镇域出图几乎全是普米族。白族线索是罗古箐端午的“白族手帕舞/素雅围裙”（`LIT21`），但报纸版图不可裁切；建议找通甸村、德胜村的白族文艺队演出稿。
5. **兰坪·啦井镇**：只有古镇与食物图。桃树村白族四弦传承人稿（`LIT22`）是文字依据，可继续搜“啦井 桃树 白族 打跳”“啦井 白族 嫁衣”，以及啦井盐马古道文化节的群众歌舞图。

## 可复用线索

- **稳定的图片源**：`lanping.gov.cn`（金顶/石登/中排/啦井 xxgk 页）图片为站内 PNG，正文图多为 500–1100px，`harvest.py` 可直接取；`ylx.gov.cn` 云龙县政府页图常为懒加载，需检查 `data-src`。
- **不可用**：新浪博客（`blog.sina.cn` 防盗链，0 张）、搜狐移动站 CDN（`m.sohu.com` 图片 0 张）、`www.ynswtzb.gov.cn`（证书主机名不匹配）。遇到同稿可换 `news.qq.com`、`163.com`、`chinanews.com` 镜像。
- **二月会**是兰坪出图密度最高的场合：金顶街道每年 5 月与 7 月各发一篇（游演稿 + 摄影大赛获奖稿），2026 年两篇合计可出 48 幅 A 级；2025 年开幕稿另有 5 幅。
- **去重**：先跑 `scan_baseline.py` 重建 `baseline.json`（会包含本轮新增候选），再跑 `dedup.py`；阈值保持 dHash64 ≤6，低于此值按近似同图排除。

## 口径提醒

- “兰坪白族情人节”在公开来源中不存在，实际是通甸罗古箐的**普米族情人节**；兰坪白族的法定节日是**二月会**。写稿时不要沿用错误说法。
- 二月会、火把节、罗古箐端午都是多族同场，来源不逐图注明族别；这类图一律进 B 级，不计净新，避免把普米、傈僳、彝族服饰算成白族。
- 那马人（那玛人）与拉玛人同为白族支系，但分布不同：那马人在河西乡共兴村，拉玛人在营盘、石登、中排、兔峨一带；不要互串。
- 所有图未授权，严格可发布 0；下一轮若要做发布版，需逐图联系版权方，本轮不做。

## 复跑顺序

```bash
/usr/bin/python3 docs/atlas-collection-r13-yunlong-lanping/scan_baseline.py
/usr/bin/python3 docs/atlas-collection-r13-yunlong-lanping/harvest.py [新source_id ...]
/usr/bin/python3 docs/atlas-collection-r13-yunlong-lanping/dedup.py
# 人工看图后，在 review_build.py 的 INC / B_TIER 里增删 cid，再：
/usr/bin/python3 docs/atlas-collection-r13-yunlong-lanping/review_build.py
/usr/bin/python3 docs/atlas-collection-r13-yunlong-lanping/build_report.py
```
