// 断网双视口验收（1280 / 390）：由 run_offline_qa.sh 注入 reportPath、workDir、qaPath、expected*。
const fs = await import("node:fs/promises");
const path = await import("node:path");
const { pathToFileURL } = await import("node:url");
const copyDir = await fs.mkdtemp(path.join(workDir, "offline-"));
const copy = path.join(copyDir, "tier-a-supplement-report.html");
await fs.copyFile(reportPath, copy);
const task = await createTaskSpace("atlas-tier-a-supplement 断网双视口验收 " + path.basename(copyDir));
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
    const totalCards = document.querySelectorAll(".ev-card").length;
    q.value = "杨银梅";
    q.dispatchEvent(new Event("input", { bubbles: true }));
    const searchVisible = visible(".ev-card");
    q.value = "";
    q.dispatchEvent(new Event("input", { bubbles: true }));
    const resetFromSearch = visible(".ev-card");
    const filterBtn = document.querySelector('[data-theme-filter="T3"]');
    filterBtn.click();
    const filterVisible = visible(".ev-card");
    const allBtn = document.querySelector('[data-theme-filter="ALL"]');
    allBtn.click();
    const resetVisible = visible(".ev-card");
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
      totalCards,
      searchVisible,
      resetFromSearch,
      filterVisible,
      resetVisible,
      evidenceRows: document.querySelectorAll("#evidence tbody tr.ev-row").length,
      captionRows: document.querySelectorAll("#captions tbody tr.cap-row").length,
      dedupRows: document.querySelectorAll("#dedup tbody tr.dedup-row").length,
      reviewRows: document.querySelectorAll("#review tbody tr.review-row").length,
      sourceRows: document.querySelectorAll("#sources tbody tr.source-row").length,
      literatureRows: document.querySelectorAll("#literature tbody tr.lit-row").length,
      searchLogRows: document.querySelectorAll("#searchlog tbody tr.search-row").length,
      findings: document.querySelectorAll(".finding").length,
      themeCards: document.querySelectorAll("#themes .topic-card").length,
      statCards: document.querySelectorAll(".stat").length,
      expected
    };
  }, {
    evidenceRows: expectedEvidence,
    captionRows: expectedCaptions,
    dedupRows: expectedDedup,
    reviewRows: expectedReview,
    sourceRows: expectedSources,
    literatureRows: expectedLiterature,
    searchLogRows: expectedSearchLog,
    findings: expectedFindings,
    themeCards: 4,
    images: expectedImages,
    filterVisible: expectedFilterVisible
  }));
}
const report = { task: task.name, checks };
console.log(JSON.stringify(report));
const bad = checks.some((c, idx) =>
  c.onLine || c.images !== c.expected.images || c.decoded !== c.expected.images || c.embedded !== c.expected.images ||
  c.externalLinks !== 0 || c.externalResources !== 0 ||
  c.viewport !== (idx === 0 ? 1280 : 390) || c.scrollWidth > c.viewport ||
  c.honestScrollWidth > c.viewport || c.overflowing !== 0 ||
  c.evidenceRows !== c.expected.evidenceRows ||
  c.captionRows !== c.expected.captionRows ||
  c.dedupRows !== c.expected.dedupRows ||
  c.reviewRows !== c.expected.reviewRows ||
  c.sourceRows !== c.expected.sourceRows ||
  c.literatureRows !== c.expected.literatureRows ||
  c.searchLogRows !== c.expected.searchLogRows ||
  c.findings !== c.expected.findings ||
  c.themeCards !== c.expected.themeCards ||
  c.totalCards !== c.expected.images ||
  c.searchVisible !== 1 || c.resetFromSearch !== c.expected.images ||
  c.filterVisible !== c.expected.filterVisible || c.resetVisible !== c.expected.images
);
if (bad) throw new Error("Offline supplement report failed: " + JSON.stringify(report));
await fs.writeFile(qaPath, JSON.stringify(report, null, 2) + "\n");
