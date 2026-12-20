// 断网双视口验收（1280 / 390）：由 run_offline_qa.sh 注入 reportPath、workDir、qaPath、expected*。
const fs = await import("node:fs/promises");
const path = await import("node:path");
const { pathToFileURL } = await import("node:url");
const copyDir = await fs.mkdtemp(path.join(workDir, "offline-"));
const copy = path.join(copyDir, "attribution-report.html");
await fs.copyFile(reportPath, copy);
const task = await createTaskSpace("atlas-attribution-fix 断网双视口验收 " + path.basename(copyDir));
const page = task.page("p1");
await page.cdp("Network.enable");
await page.cdp("Network.setCacheDisabled", { cacheDisabled: true });
await page.cdp("Network.emulateNetworkConditions", {
  offline: true, latency: 0, downloadThroughput: 0, uploadThroughput: 0
});
const checks = [];
for (const width of [1280, 390]) {
  await page.cdp("Emulation.setDeviceMetricsOverride", {
    width, height: 900, deviceScaleFactor: 1, mobile: false
  });
  await page.goto(pathToFileURL(copy).href);
  checks.push(await page.evaluate(async (expected) => {
    const images = [...document.images];
    const settled = await Promise.allSettled(images.map((image) => image.decode()));
    const visible = (sel) => [...document.querySelectorAll(sel)].filter((el) => getComputedStyle(el).display !== "none").length;
    const q = document.getElementById("q");
    const html = document.documentElement, body = document.body;
    html.style.overflowX = "visible"; body.style.overflowX = "visible";
    const honestScrollWidth = Math.max(html.scrollWidth, body.scrollWidth);
    const overflowing = [...document.querySelectorAll("body *")].filter((el) => {
      const r = el.getBoundingClientRect();
      return r.right > innerWidth + 1 && !el.closest(".tablewrap");
    }).length;
    html.style.overflowX = ""; body.style.overflowX = "";
    const corrTotal = document.querySelectorAll("#corrections tbody tr.corr-row").length;
    const searchTerm = "上关";
    q.value = searchTerm;
    q.dispatchEvent(new Event("input", { bubbles: true }));
    const searchVisible = visible("#corrections tbody tr.corr-row");
    q.value = "";
    q.dispatchEvent(new Event("input", { bubbles: true }));
    const filterBtn = document.querySelector('[data-filter-action="更正"]');
    filterBtn.click();
    const filterVisible = visible("#corrections tbody tr.corr-row");
    const allBtn = document.querySelector('[data-filter-action="ALL"]');
    allBtn.click();
    const resetVisible = visible("#corrections tbody tr.corr-row");
    return {
      onLine: navigator.onLine,
      images: images.length,
      embedded: images.filter((i) => i.currentSrc.startsWith("data:image/")).length,
      decoded: settled.filter((s) => s.status === "fulfilled").length,
      externalLinks: [...document.querySelectorAll("[href]")].filter((n) => !n.getAttribute("href").startsWith("#")).length,
      externalResources: performance.getEntriesByType("resource").filter((e) => !e.name.startsWith("data:")).length,
      viewport: innerWidth,
      scrollWidth: document.documentElement.scrollWidth,
      honestScrollWidth,
      overflowing,
      correctionRows: corrTotal,
      evidenceRows: document.querySelectorAll("#evidence tbody tr.ev-row").length,
      reviewRows: document.querySelectorAll("#review tbody tr.review-row").length,
      sourceRows: document.querySelectorAll("#sources tbody tr.source-row").length,
      dedupRows: document.querySelectorAll("#dedup tbody tr.dedup-row").length,
      searchLogRows: document.querySelectorAll("#searchlog tbody tr.search-row").length,
      topicCards: document.querySelectorAll(".topic-card").length,
      findings: document.querySelectorAll(".finding").length,
      searchVisible,
      filterVisible,
      resetVisible,
      expected
    };
  }, {
    correctionRows: expectedCorrections,
    evidenceRows: expectedEvidence,
    reviewRows: expectedReview,
    sourceRows: expectedSources,
    dedupRows: expectedDedup,
    searchLogRows: expectedSearchLog,
    findings: expectedFindings
  }));
}
const report = { task: task.name, checks };
console.log(JSON.stringify(report));
const bad = checks.some((c) =>
  c.onLine || c.images !== 0 || c.decoded !== 0 || c.externalLinks !== 0 || c.externalResources !== 0 ||
  c.viewport !== (c === checks[0] ? 1280 : 390) || c.scrollWidth > c.viewport ||
  c.honestScrollWidth > c.viewport || c.overflowing !== 0 ||
  c.correctionRows !== c.expected.correctionRows ||
  c.evidenceRows !== c.expected.evidenceRows ||
  c.reviewRows !== c.expected.reviewRows ||
  c.sourceRows !== c.expected.sourceRows ||
  c.dedupRows !== c.expected.dedupRows ||
  c.searchLogRows !== c.expected.searchLogRows ||
  c.topicCards < 10 || c.findings !== c.expected.findings ||
  c.searchVisible <= 0 || c.searchVisible >= c.expected.correctionRows ||
  c.filterVisible <= 0 || c.filterVisible >= c.expected.correctionRows ||
  c.resetVisible !== c.expected.correctionRows);
if (bad) throw new Error("Offline attribution report failed: " + JSON.stringify(report));
await fs.writeFile(qaPath, JSON.stringify(report, null, 2) + "\n");
