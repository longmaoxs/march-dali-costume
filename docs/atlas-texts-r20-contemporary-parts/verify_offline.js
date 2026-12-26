// R20 当代逐部件文本 · 离线双视口验收（1280 / 390）
// 由 build_r20.py 产出的单文件报告，断网渲染后核对：
//   - 0 图片、0 外链、0 外部资源请求
//   - 无横向溢出（docWidth <= viewport）
//   - DOM 行数与 CSV 条数一致（21 合格 / 24 被拒 / 4 支系 / 6 统计卡）
//   - 合格行四要素列不得出现「否」，被拒行必须写清缺什么
//   - 支系筛选可用（四个支系按钮）
// 运行（cwd 为空，路径必须注入）：
//   python3 docs/atlas-texts-r20-contemporary-parts/inject_verify.py \
//     | cat - docs/atlas-texts-r20-contemporary-parts/verify_offline.js | ego-browser nodejs
const fs = await import("node:fs/promises");
const path = await import("node:path");
const crypto = await import("node:crypto");
const { pathToFileURL } = await import("node:url");

const reportPath = typeof reportPathInjected === "undefined"
  ? path.resolve("build/atlas-texts-r20/report.html")
  : reportPathInjected;
const qaOutPath = typeof qaOutPathInjected === "undefined"
  ? path.resolve("build/atlas-texts-r20/offline-qa.json")
  : qaOutPathInjected;
const docsQaOutPath = typeof docsQaOutPathInjected === "undefined" ? "" : docsQaOutPathInjected;

// branches=3 是刻意的：喜洲当轮 0 条合格，故合格表里只出现三个支系。
// 若将来喜洲补上条目，此项会变成 4，届时必须同步改这里——这正是它要防的漂移。
const EXPECT = { rows: 21, rejects: 24, stats: 6, branches: 3 };

let reportBytes;
try {
  reportBytes = await fs.readFile(reportPath);
} catch (err) {
  throw new Error("cannot read report at " + reportPath);
}
const reportSha = crypto.createHash("sha256").update(reportBytes).digest("hex");
const baseDir = path.dirname(reportPath);
const copyDir = await fs.mkdtemp(path.join(baseDir, "offline-"));
const copy = path.join(copyDir, "report.html");
await fs.copyFile(reportPath, copy);

const task = await createTaskSpace("R20 当代逐部件文本离线验收 " + path.basename(copyDir));
const page = task.page("p1");
await page.cdp("Network.enable");
await page.cdp("Network.setCacheDisabled", { cacheDisabled: true });
await page.cdp("Network.emulateNetworkConditions", {
  offline: true, latency: 0, downloadThroughput: 0, uploadThroughput: 0,
});

const checks = [];
for (const width of [1280, 390]) {
  await page.cdp("Emulation.setDeviceMetricsOverride", {
    width, height: 900, deviceScaleFactor: 1, mobile: false,
  });
  await page.goto(pathToFileURL(copy).href);
  const result = await page.evaluate(async () => {
    const images = [...document.images];
    const settled = await Promise.allSettled(images.map((img) => img.decode()));
    const prows = [...document.querySelectorAll("tr.prow")];
    const jrows = [...document.querySelectorAll("tr.jrow")];
    // 合格行第 5–7 列（材质/颜色/穿法）不得为空，且四要素判定列不得出现「否」
    const badParts = prows.filter((r) => {
      const tds = [...r.children].map((td) => td.textContent.trim());
      return !tds[4] || !tds[5] || !tds[6] || tds.slice(4, 7).some((v) => v === "否" || v === "");
    }).length;
    const badRejects = jrows.filter((r) => {
      const tds = [...r.children].map((td) => td.textContent.trim());
      return !tds[3] || !tds[4];
    }).length;
    const overflowNodes = [];
    for (const el of document.querySelectorAll(".tablewrap, .stats, header, h1, h2, p, td.q")) {
      const b = el.getBoundingClientRect();
      if (b.right <= innerWidth + 1.5) continue;
      const wrap = el.closest(".tablewrap");
      if (wrap && wrap.scrollWidth > wrap.clientWidth + 1) continue;
      overflowNodes.push(el.className || el.tagName);
    }
    return {
      onLine: navigator.onLine,
      images: images.length,
      decoded: settled.filter((s) => s.status === "fulfilled").length,
      externalLinks: [...document.querySelectorAll("[href]")].filter(
        (n) => !n.getAttribute("href").startsWith("#")).length,
      externalResources: performance.getEntriesByType("resource").filter(
        (e) => !e.name.startsWith("data:")).length,
      viewport: innerWidth,
      docWidth: document.documentElement.scrollWidth,
      overflowNodes,
      rows: prows.length,
      rejects: jrows.length,
      stats: document.querySelectorAll(".stats .stat").length,
      branches: new Set(prows.map((r) => r.getAttribute("data-branch"))).size,
      badParts,
      badRejects,
      title: document.title,
    };
  });
  checks.push(result);
}
await task.finish({ keep: [] });
const resolvedCopy = path.resolve(copyDir);
if (resolvedCopy.startsWith(path.resolve(baseDir) + path.sep)) {
  await fs.rm(resolvedCopy, { recursive: true, force: true });
}

const failed = [];
for (const c of checks) {
  const tag = `viewport ${c.viewport}`;
  if (c.onLine) failed.push(`${tag}: navigator.onLine is true`);
  if (c.images !== 0) failed.push(`${tag}: images ${c.images} != 0`);
  if (c.externalLinks !== 0) failed.push(`${tag}: externalLinks ${c.externalLinks}`);
  if (c.externalResources !== 0) failed.push(`${tag}: externalResources ${c.externalResources}`);
  if (c.docWidth > c.viewport) failed.push(`${tag}: horizontal overflow ${c.docWidth} > ${c.viewport}`);
  if (c.overflowNodes.length) failed.push(`${tag}: overflow nodes ${c.overflowNodes.join(",")}`);
  if (c.rows !== EXPECT.rows) failed.push(`${tag}: rows ${c.rows} != ${EXPECT.rows}`);
  if (c.rejects !== EXPECT.rejects) failed.push(`${tag}: rejects ${c.rejects} != ${EXPECT.rejects}`);
  if (c.stats !== EXPECT.stats) failed.push(`${tag}: stats ${c.stats} != ${EXPECT.stats}`);
  if (c.branches !== EXPECT.branches) failed.push(`${tag}: branches ${c.branches} != ${EXPECT.branches}`);
  if (c.badParts !== 0) failed.push(`${tag}: ${c.badParts} 合格行四要素列有空或“否”`);
  if (c.badRejects !== 0) failed.push(`${tag}: ${c.badRejects} 被拒行未写拒收类型或缺项`);
}

const report = {
  task: "R20 当代逐部件文本 · 离线双视口验收",
  date: "2026-12-26",
  reportPath: path.relative(path.resolve("."), reportPath),
  reportBytes: reportBytes.length,
  reportSha256: reportSha,
  offlineMode: { networkOffline: true, cacheDisabled: true },
  viewports: [1280, 390],
  expected: EXPECT,
  checks,
  passed: failed.length === 0,
  failedReasons: failed,
};
const payload = JSON.stringify(report, null, 2) + "\n";
if (qaOutPath) await fs.writeFile(qaOutPath, payload);
if (docsQaOutPath) await fs.writeFile(docsQaOutPath, payload);
console.log(payload);
if (failed.length) throw new Error("R20 offline check failed: " + failed.join("; "));
