// 用 ego-browser 的 CDP 设备度量拍 1280 / 390 两档整页截图（Chrome headless 在 macOS
// 会把窗口宽度钳到 ~500，390 档用 --window-size 拍出来是裁切而非重排，不可用于验收）。
const fs = await import("node:fs/promises");
const path = await import("node:path");
const { pathToFileURL } = await import("node:url");

const reportPath = reportPathInjected;
const outDir = outDirInjected;

const task = await createTaskSpace("R20 截图 " + Date.now());
const page = task.page("p1");
await page.cdp("Network.enable");
await page.cdp("Network.setCacheDisabled", { cacheDisabled: true });
await page.cdp("Network.emulateNetworkConditions", {
  offline: true, latency: 0, downloadThroughput: 0, uploadThroughput: 0,
});

for (const width of [1280, 390]) {
  await page.cdp("Emulation.setDeviceMetricsOverride", {
    width, height: 900, deviceScaleFactor: 1, mobile: width < 520,
  });
  await page.goto(pathToFileURL(reportPath).href);
  const metrics = await page.cdp("Page.getLayoutMetrics");
  const h = Math.min(Math.ceil(metrics.cssContentSize.height), 6000);
  await page.cdp("Emulation.setDeviceMetricsOverride", {
    width, height: h, deviceScaleFactor: 1, mobile: width < 520,
  });
  await page.goto(pathToFileURL(reportPath).href);
  const shot = await page.cdp("Page.captureScreenshot", {
    format: "png", captureBeyondViewport: true,
    clip: { x: 0, y: 0, width, height: h, scale: 1 },
  });
  const file = path.join(outDir, `shot-${width}.png`);
  await fs.writeFile(file, Buffer.from(shot.data, "base64"));
  console.log(file, "height", h);
}
await task.finish({ keep: [] });
