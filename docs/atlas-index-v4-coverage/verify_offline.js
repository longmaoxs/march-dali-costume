// 断网双视口验收：1280 / 390。Set reportPath and expectedImages before submitting to ego-browser.
const fs = await import("node:fs/promises");
const path = await import("node:path");
const {pathToFileURL} = await import("node:url");
const copyDir = await fs.mkdtemp(path.join(path.dirname(reportPath), "offline-"));
const copy = path.join(copyDir, "report.html");
await fs.copyFile(reportPath, copy);
const task = await createTaskSpace("图谱六维覆盖矩阵 v4 离线验收 " + path.basename(copyDir));
const page = task.page("p1");
await page.cdp("Network.enable");
await page.cdp("Network.setCacheDisabled", {cacheDisabled: true});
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
      rows: document.querySelectorAll(".grid tr, table tr").length
    };
  }));
}
const report = {task: task.name, expectedImages, checks};
console.log(JSON.stringify(report));
if (checks.some(check => check.onLine || check.images !== expectedImages ||
    check.embedded !== expectedImages || check.decoded !== expectedImages ||
    check.externalLinks || check.externalResources || check.scripts || check.links ||
    check.viewport !== check.width || check.width > check.viewport ||
    check.bodyWidth > check.viewport)) {
  throw new Error("Offline evidence report failed");
}
await fs.writeFile(path.join(path.dirname(reportPath), "offline-qa.json"), JSON.stringify(report, null, 2) + "\n");
