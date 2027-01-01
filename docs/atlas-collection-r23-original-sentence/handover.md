# handover · R23-W1 原句回补专项（4 条已有线索）

## 一句话交接

4 条线索里 **3 条拿到公开无登录原页的逐字原句**（EW35／EW45／EW67），**1 组（EW31／EW32 大理·海东）确认无原句**，并查实 EW32 挂 S004 属串源。3 条中只有 EW45 原句早就在册（本轮确认无新增）；EW35 原句只落「洱海东岸」未点名挖色；EW67 是快懂百科词条级 C，无缠法层数尺寸。

## 交给协调方要判的几件事

1. **EW31／EW32 海东：确认无原句，仍是要述。** 三处挂源都核过：EW31 挂 S012 腾讯《大理新娘服饰》全文无「海东／鼓钉帽」；EW32 挂 S004《鹤庆甸南与甸北白族服饰的差异》只写鹤庆甸南／甸北（且原页安全验证拦截）；yaml 另标的 E-L008（S006 大理州政府页）全文无「海东／挑花帕／宽檐／罩网／鼓钉」。EW32 的 S004 归属与 E-L008 归属都不成立；「帕外包帽」双层关系（V05）无原句，不能定变体。
2. **EW35 挖色：原句找到，但只落区域层。** 央视原句主体是「洱海东岸妇女」，未点名挖色；按地名不推村，不建议直接当挖色村级句抬格。是否作为区域级线索收，请协调方判。
3. **EW67 兰坪：原页原句找到，但只是词条级 C。** 句给「中老年妇女打包头，或戴线帽」与「大部分人穿着与时代无异」，无缠法、层数、尺寸；且词条参考条目所指兰坪在线微信原页被验证码拦截。建议只登记、不单独抬格。
4. **附行（库内未列）海东老年赶会服**：省博展签有原句「头戴蓝色围巾、黑色纱帕包头」（B，昆明信息港／春城文艺）。它落「海东＋老年＋头帕」，但与 EW32「蓝布帕外包黑色宽檐帽」不符；是否另立登记，请协调方判，不能拿来替代 EW32 原句或证明 V05。

## 断点与拦截（均已停手，未重试）

- 微信公众平台（兰坪在线《兰坪•民族团结丨(民族) 白族》等）：HTTP 200 跳转验证码页「环境异常」，未读正文、未取作引文；其文字经快懂百科词条引用可读（URL 与日期 2023-09-27 已核对）。
- 中国期刊网 S004 原页：HTTP 200 但为「安全访问确认」页，未读正文；库内 `01-evidence/raw/S004/text.md` 为同页摘录，可核无海东。
- 百度百科（白族服饰、兰坪白族普米族自治县等）：HTTP 403 百度安全验证，未取。
- 大理白族网《海东服饰韵风月》：连接超时（HTTP 000），m.dali8.net 镜像 404，未取。
- 旧链 `cctv.com/geography/mfms/20010627/266.html`：HTTP 404；存活页为 `cctv.cn/lm/121/14/21629.html`。
- 本轮未遇 429；无遗留重试。

## 复跑与核对

```sh
# 看结论与逐条
cat docs/atlas-collection-r23-original-sentence/README.md
cat docs/atlas-collection-r23-original-sentence/original-sentences.csv
# 看每条检索与状态
cat docs/atlas-collection-r23-original-sentence/search-log.csv
# 看逐字摘录与 HTTP 状态
ls docs/atlas-collection-r23-original-sentence/raw/
# 看断言
cat docs/atlas-collection-r23-original-sentence/verification.md
```

## 纪律回执

- 未联系任何机构、未发私信、未登录、未绕墙、未买书、未下付费内容；图片未下载、未推送。
- 未改 `docs/atlas-part-headwrap-v1/`、`master-parts.csv`、五册与底册计数（120 格 25／29／18／48）、4 格口径、`02-form/` 下任何 yaml。
- 只新建 `docs/atlas-collection-r23-original-sentence/` 并只提交该目录。
- `strict`＝0、`publishable`＝0（未作为证据等级使用）。

WORKER_DONE: yes 3 docs/atlas-collection-r23-original-sentence
