// 断网双视口验收（1280 / 390）：由 run_offline_qa.sh 注入 reportPath、qaPath、expectedChecks、expectedSources、expectedReviews
const fs = await import("node:fs/promises");
const path = await import("node:path");
const { pathToFileURL } = await import("node:url");
const copyDir = await fs.mkdtemp(path.join(workDir, "offline-"));
const copy = path.join(copyDir, "geography-report.html");
await fs.copyFile(reportPath, copy);
const task = await createTaskSpace("atlas-geography-check 断网双视口验收 " + path.basename(copyDir));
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
    const cards = [...document.querySelectorAll("#ledger .card")];
    const visible = () => cards.filter((c) => !c.classList.contains("hidden")).length;
    const q = document.getElementById("q");
    // honest overflow check: temporarily reveal overflow-x hidden to catch clipped content
    const html = document.documentElement, body = document.body;
    html.style.overflowX = "visible"; body.style.overflowX = "visible";
    const honestScrollWidth = Math.max(html.scrollWidth, body.scrollWidth);
    const overflowing = [...document.querySelectorAll("body *")].filter((el) => {
      const r = el.getBoundingClientRect();
      return r.right > innerWidth + 1 && !el.closest(".tablewrap");
    }).length;
    html.style.overflowX = ""; body.style.overflowX = "";
    const allBtn = document.querySelector('[data-filter-res="ALL"]');
    const doubtBtn = document.querySelector('[data-filter-res="存疑"]');
    // filter interaction: search term
    q.value = "甸南";
    q.dispatchEvent(new Event("input", { bubbles: true }));
    const searchVisible = visible();
    q.value = "";
    q.dispatchEvent(new Event("input", { bubbles: true }));
    // filter interaction: resolution
    doubtBtn.click();
    const doubtVisible = visible();
    allBtn.click();
    const resetVisible = visible();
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
      checkCards: cards.length,
      reviewRows: document.querySelectorAll("#review tbody tr").length,
      sourceRows: document.querySelectorAll("#sources tbody tr").length,
      findings: document.querySelectorAll(".finding").length,
      searchVisible,
      doubtVisible,
      resetVisible,
      expected
    };
  }, { checkCards: expectedChecks, sourceRows: expectedSources, reviewRows: expectedReviews }));
}
const report = { task: task.name, checks };
console.log(JSON.stringify(report));
const bad = checks.some((c) =>
  c.onLine || c.images !== 0 || c.decoded !== 0 || c.externalLinks !== 0 || c.externalResources !== 0 ||
  c.viewport !== (c === checks[0] ? 1280 : 390) || c.scrollWidth > c.viewport ||
  c.honestScrollWidth > c.viewport || c.overflowing !== 0 ||
  c.checkCards !== c.expected.checkCards || c.sourceRows !== c.expected.sourceRows ||
  c.reviewRows !== c.expected.reviewRows || c.findings < 10 ||
  c.searchVisible <= 0 || c.doubtVisible <= 0 || c.resetVisible !== c.expected.checkCards);
if (bad) throw new Error("Offline geography report failed: " + JSON.stringify(report));
await fs.writeFile(qaPath, JSON.stringify(report, null, 2) + "\n");
