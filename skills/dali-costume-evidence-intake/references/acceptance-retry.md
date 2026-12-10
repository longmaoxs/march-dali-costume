# 验收续跑

## 领取和复验

1. 用 `check_professional_gate.py` 传冻结计划、逐项结论和 `--continuation <运行目录>`，以 `--expect` 指定用户目标。退出 1 是所选门禁 FAIL，立即读运行目录的 `handoff.json`。退出 2 时先修复输入错误，再运行原验收命令。冻结计划、支系、目标和输入路径绑定到本次运行。
2. 收据 `status=continue` 时执行其中的 `claim` 命令。先做返回项的目标缺口。必答缺口排在整包补全与专业门槛之前。领取后重跑 claim 返回同一项。结合 `source`、`query`、`alternatives` 和[检索路线](search-routes.md)选实际的站点、目录、书目或档案入口。结合 `prior_search`、`routes`、`attempts` 和当前项的 `visits` 跳过已访问项，零增量后按下一轮的新路线走。查询建议碰到已访入口时，从新出处、不同年代或关联藏品收窄，并记录实际使用的检索式。
3. Agent 查找和定位原件，逐图核身份、场合、部件、视角和重复，复核文本支持与权利。发现后续可查入口用 `queue-source --id N --url URL` 落盘，跨批后从 `active.pending_sources` 继续。每抓一页用 `retry_acceptance.py --directory "$run" visit --id N --url "$url" --chars N` 记账。把合格材料按正常方式入册并更新审计与 answers。下载、判图、原件内容判断和外部许可需要 Agent 处理。
4. 用 `retry_acceptance.py --directory "$run" record --id N --result result.json` 提交实际结果，随后执行收据的 `recheck`。每项都复验。脚本重算门禁、按实际 SHA 和受检合格证据计唯一增量、记录复验、跳过已补缺口；余下每个可做缺口在一轮尝试一次。输入错误修好后重跑同一个 `recheck`。复验后由同一 Agent 领取下一项，直到终点或需要换批。

结果 JSON 示例：

```json
{
  "query": "实际使用的查询词或目录定位",
  "visited": ["URL、档案号或实际检索入口，含本项逐页已登记访问"],
  "outcome": "searched",
  "reason": "找到转载两条，图注均无采集社区",
  "lesson": "两条均回到同一展讯，下轮按展览档号找原始图档",
  "sha256": [],
  "hits": 2,
  "pages": 0,
  "chars": 0
}
```

`sha256` 填本次实际取得候选的 SHA-256。用过 `visit` 后 `pages` 和 `chars` 填 0，避免双记。公开入口不可达记 `blocked` 并列出障碍和验证方式，后续切路。本地字段和报告修复记 `repaired`。仅在有原件不可公开取得、授权拒绝或其它可复核的外部证据，且剩余可行路径全部受该限制时，才把该缺口记 `external`。在 `visited` 附可追溯出处，在 `reason` 写核实过程和解除条件。页面报错、单次无结果或上线下补证计划，仍按单路结果处理。证据仍待 Agent 核实。按现有授权处理对外联系与敏感资料。

## 换批和 Orca 交接

60% 时保存收据和当前进度，80% 时停止本线程抓取。已完成的领取项先记录并重验，或保留未完成的领取和已访定位。需换线程时共享同一持久运行目录。上一个执行线程退出后，新线程执行收据的 `resume`，再按 `active` 接着做或执行 `claim`。批次和页字预算重置，检索轮次、已访、审计、唯一增量和复验历史接续。一个运行目录由单个执行线程操作，换批时等待旧执行者退出。

已有 Orca 协调者时，worker 按原任务协议回报 `worker_done`，附 `handoff.json` 的绝对路径、所处工作区及可访问的记录路径。该回报唤醒协调者。协调者看到 `handoff` 或需要换线程的 `continue`，读取收据，立即在同一可访问工作区派续跑批次，交给新 worker 执行收据的 `resume`、`claim` 和 `recheck`。未完成领取时，新 worker 使用 `active` 的已访入口和同一领取 ID；若收据为 `recheck`，先执行重验。已有线程能继续时就地续跑。此路径使用 worker 回报触发交接，Orca 当前没有独立验收失败事件。

## 停止和复现

- `passed` 表示用户所选目标已 PASS。其余门禁保留实际判定。
- `saturated` 要求八条公开路线均实际执行，并有两个连续结束的零唯一 SHA、零可用增量轮次。每个剩余缺口还须试过两条不同公开检索路线，最近两轮均有成功执行的检索。受阻入口不算已跑通路线。旧日志保留在 `prior_search`，其中的入口用于去重，续跑饱和由可逐项追溯的 `round-search.csv` 核实。
- `external_block` 表示剩余缺口全有已记录的外部原因及凭据。按收据列出解除条件和线下补证对象。
- 归档最终核验摘要、`handoff.json`、`run-state.json`、`round-search.csv` 及输入版本。收据含复验命令、未过状态、可执行下一项和按路线的经验。状态文件保存冻结问题、查询与访问、失败原因、可用增量、复验输入摘要、每次尝试的经验和剩余缺口。饱和或阻断时保留 FAIL，按[报告模板](report-template.md)交付有边界的档案。用收据的 `recheck` 和同版输入复现最终门禁。

## 回归验证

在含本地提交 `dd71f27` 的项目工作区运行 `python3 skills/dali-costume-evidence-intake/scripts/retry_acceptance_selftest.py`。试件从该提交读取金华登记、冻结问题、审计与旧日志，合成后续尝试和停止条件，临时目录随测试清除。
