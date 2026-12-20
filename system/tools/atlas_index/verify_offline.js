// Set reportPath to the absolute report path before submitting to ego-browser.
// expectedImages is optional for reports other than the original continuation.
const imageCount = typeof expectedImages === "undefined" ? 27 : expectedImages;
const fs = await import("node:fs/promises");
const path = await import("node:path");
const {pathToFileURL} = await import("node:url");
const copyDir = await fs.mkdtemp(path.join(path.dirname(reportPath), "offline-"));
const copy = path.join(copyDir, "research-report.html");
await fs.copyFile(reportPath, copy);
const task = await createTaskSpace("图谱续核离线验收 " + path.basename(copyDir));
const page = task.page("p1");
await page.cdp("Network.enable");
await page.cdp("Network.setCacheDisabled", {cacheDisabled: true});
await page.cdp("Network.emulateNetworkConditions", {
  offline: true, latency: 0, downloadThroughput: 0, uploadThroughput: 0
});
const checks = [];
for (const width of [1280, 390]) {
  await page.cdp("Emulation.setDeviceMetricsOverride", {
    width, height: 900, deviceScaleFactor: 1, mobile: false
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
      viewport: innerWidth,
      width: document.documentElement.scrollWidth
    };
  }));
}
const report = {task: task.name, checks};
console.log(JSON.stringify(report));
if (checks.some(check => check.onLine || check.images !== imageCount || check.embedded !== imageCount ||
    check.decoded !== imageCount || check.externalLinks || check.externalResources ||
    check.viewport !== check.width)) throw new Error("Offline evidence report failed");
await fs.writeFile(path.join(path.dirname(reportPath), "offline-qa.json"), JSON.stringify(report, null, 2) + "\n");
