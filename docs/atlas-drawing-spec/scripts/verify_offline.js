// 离线验收：断网 + 禁缓存 + 1280/390 双视口。由 run_offline.sh 注入 reportPath / expectedImages。
const fs = await import("node:fs/promises");
const path = await import("node:path");
const {pathToFileURL} = await import("node:url");

const copyDir = await fs.mkdtemp("/tmp/spec-offline-");
const copy = path.join(copyDir, "report.html");
await fs.copyFile(reportPath, copy);

const task = await createTaskSpace("A档25格绘图任务书离线验收 " + path.basename(copyDir));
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
  checks.push({viewportRequested: width, ...(await page.evaluate(async () => {
    const images = [...document.images];
    const result = await Promise.allSettled(images.map(image => image.decode()));
    const titles = document.querySelectorAll("h1").length;
    const cards = document.querySelectorAll(".card").length;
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
      iframes: document.querySelectorAll("iframe").length,
      imgs: document.querySelectorAll("img").length,
      h1: titles,
      cards: cards,
      viewport: innerWidth,
      width: document.documentElement.scrollWidth,
      title: document.title
    };
  }))});
}

const report = {task: task.name, expectedImages, checks};
console.log(JSON.stringify(report));

const bad = checks.some(c =>
  c.onLine || c.images !== expectedImages || c.embedded !== expectedImages ||
  c.decoded !== expectedImages || c.imgs !== expectedImages || c.externalLinks ||
  c.externalResources || c.scripts || c.links || c.iframes ||
  c.viewport !== c.width || c.viewport !== c.viewportRequested);
if (bad) throw new Error("Offline evidence report failed");

await fs.writeFile(path.join(path.dirname(reportPath), "offline-qa.json"),
  JSON.stringify(report, null, 2) + "\n");
await fs.rm(copyDir, {recursive: true, force: true});
