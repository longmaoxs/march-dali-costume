// 断网双视口验收：1280 / 390。先设 reportPath 再交给 ego-browser nodejs。
// 判据沿用 v5：可断网打开、无外链、无脚本、无外链资源、两个视口都不横向溢出，h2 ≥ 5。
// 落两张截图到 qa/report-1280.png、qa/report-390.png，结果写 offline-qa.json。
const fs = await import("node:fs/promises");
const path = await import("node:path");
const { pathToFileURL } = await import("node:url");

const outDir = path.dirname(reportPath);
const shotDir = path.join(outDir, "qa");
await fs.mkdir(shotDir, { recursive: true });

const copyDir = await fs.mkdtemp(path.join(path.dirname(reportPath), "offline-"));
const copy = path.join(copyDir, "report.html");
await fs.copyFile(reportPath, copy);

const task = await createTaskSpace("v5 缺口关格判定 离线验收 " + path.basename(copyDir));
const page = task.page("p1");
await page.cdp("Network.enable");
await page.cdp("Network.setCacheDisabled", { cacheDisabled: true });
await page.cdp("Network.emulateNetworkConditions", {
  offline: true, latency: 0, downloadThroughput: 0, uploadThroughput: 0
});

const checks = [];
for (const width of [1280, 390]) {
  await page.cdp("Emulation.setDeviceMetricsOverride", {
    width, height: 1000, deviceScaleFactor: 1, mobile: false
  });
  await page.goto(pathToFileURL(copy).href);
  checks.push(await page.evaluate(async () => {
    const images = [...document.images];
    const result = await Promise.allSettled(images.map(image => image.decode()));
    return {
      onLine: navigator.onLine,
      images: images.length,
      embedded: images.filter(image => image.currentSrc.startsWith("data:image/")).length,
      decoded: result.filter(status => status.status === "fulfilled").length,
      externalLinks: [...document.querySelectorAll("[href]")].filter(
        node => !node.getAttribute("href").startsWith("#")).length,
      externalResources: performance.getEntriesByType("resource").filter(
        entry => !entry.name.startsWith("data:")).length,
      scripts: document.querySelectorAll("script").length,
      links: document.querySelectorAll("link").length,
      viewport: innerWidth,
      width: document.documentElement.scrollWidth,
      bodyWidth: document.body.scrollWidth,
      tables: document.querySelectorAll("table").length,
      rows: document.querySelectorAll("table tr").length,
      h2: document.querySelectorAll("h2").length
    };
  }));
  try {
    await page.screenshot({ path: path.join(shotDir, "report-" + width + ".png"), fullPage: false });
  } catch (err) {
    console.error("screenshot failed for " + width + ": " + err);
  }
}

const report = { task: task.name, expectedImages: 0, checks };
console.log(JSON.stringify(report));
if (checks.some(check => check.onLine || check.images !== 0 ||
    check.externalLinks || check.externalResources || check.scripts || check.links ||
    check.viewport !== check.width || check.width > check.viewport ||
    check.bodyWidth > check.viewport || check.h2 < 5)) {
  throw new Error("Offline evidence report failed");
}
await fs.writeFile(path.join(outDir, "offline-qa.json"), JSON.stringify(report, null, 2) + "\n");
