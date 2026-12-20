// 断网双视口（1280 / 390）离线验收脚本。
// 运行前由 run_offline_qa.sh 注入两个常量：
//   const baseDir = "<docs/atlas-branch-history 绝对路径>";
//   const qaDir   = "<build/atlas-branch-history-qa 绝对路径>";
const fs = await import("node:fs/promises");
const path = await import("node:path");
const { pathToFileURL } = await import("node:url");

const reportPath = path.join(baseDir, "offline-report.html");
const html = await fs.readFile(reportPath, "utf8");
const expectedEntries = (html.match(/class="entry"/g) || []).length;
const copyDir = await fs.mkdtemp(path.join(qaDir, "offline-"));
const copy = path.join(copyDir, "offline-report.html");
await fs.copyFile(reportPath, copy);

const task = await createTaskSpace("atlas-branch-history 离线验收");
const page = task.page("p1");
await page.cdp("Network.enable");
await page.cdp("Network.setCacheDisabled", { cacheDisabled: true });
await page.cdp("Network.emulateNetworkConditions", {
  offline: true, latency: 0, downloadThroughput: 0, uploadThroughput: 0,
});

const checks = [];
const screenshots = [];
for (const width of [1280, 390]) {
  const height = width === 1280 ? 900 : 844;
  await page.cdp("Emulation.setDeviceMetricsOverride", {
    width, height, deviceScaleFactor: 1, mobile: width === 390,
  });
  await page.goto(pathToFileURL(copy).href);
  checks.push(await page.evaluate(async () => {
    const cards = [...document.querySelectorAll(".entry")];
    const hrefNodes = [...document.querySelectorAll("[href]")];
    const externalLinks = hrefNodes.filter(n => !(n.getAttribute("href") || "").startsWith("#"));
    const resources = performance.getEntriesByType("resource").filter(e => !e.name.startsWith("data:"));
    let jsonOk = false, jsonEntries = 0;
    try {
      const node = document.getElementById("ledger-data");
      const parsed = JSON.parse(node.textContent.replace(/<\\\//g, "</"));
      jsonEntries = (parsed.entries || []).length;
      jsonOk = true;
    } catch (e) { jsonOk = false; }
    const de = document.documentElement;
    return {
      onLine: navigator.onLine,
      viewport: innerWidth,
      docScrollWidth: de.scrollWidth,
      bodyScrollWidth: document.body.scrollWidth,
      overflow: de.scrollWidth > innerWidth + 1,
      entries: cards.length,
      visibleEntries: cards.filter(c => !c.hidden).length,
      hrefTotal: hrefNodes.length,
      externalLinks: externalLinks.length,
      externalResources: resources.length,
      resourceNames: resources.map(r => r.name).slice(0, 5),
      images: document.images.length,
      links: document.querySelectorAll("link").length,
      scripts: document.scripts.length,
      scriptSrc: [...document.scripts].filter(s => s.getAttribute("src")).length,
      iframes: document.querySelectorAll("iframe").length,
      embeddedJsonOk: jsonOk,
      embeddedJsonEntries: jsonEntries,
      title: document.title,
      visibleCountText: (document.getElementById("visible-count") || {}).textContent || "",
    };
  }));

  // top screenshot
  let p = path.join(qaDir, `offline-${width}-top.png`);
  await page.screenshot({ path: p });
  screenshots.push(p);

  // single-entry screenshot (screenshot-friendly excerpt card)
  const focusId = width === 1280 ? "entry-MUS-12" : "entry-FOL-01";
  await page.evaluate((id) => {
    const el = document.getElementById(id);
    if (el) el.scrollIntoView({ block: "start" });
  }, focusId);
  await page.waitForFunction((id) => {
    const el = document.getElementById(id);
    if (!el) return false;
    const r = el.getBoundingClientRect();
    return r.top >= -2 && r.top < 120;
  }, focusId, { timeout: 5000 });
  p = path.join(qaDir, `offline-${width}-${focusId}.png`);
  await page.screenshot({ path: p });
  screenshots.push(p);
}

// interaction checks at 1280
await page.cdp("Emulation.setDeviceMetricsOverride", {
  width: 1280, height: 900, deviceScaleFactor: 1, mobile: false,
});
await page.goto(pathToFileURL(copy).href);
const interaction = await page.evaluate(() => {
  const out = {};
  const q = document.getElementById("q");
  const tier = document.getElementById("tier");
  const branch = document.getElementById("branch");
  const reset = document.getElementById("reset");
  const count = () => [...document.querySelectorAll(".entry")].filter(e => !e.hidden).length;
  const fire = (el, type) => el.dispatchEvent(new Event(type, { bubbles: true }));
  out.total = count();
  tier.value = "史料"; fire(tier, "input"); out.tierShiLiao = count();
  tier.value = ""; fire(tier, "input");
  branch.value = "dali-zhoucheng"; fire(branch, "input");
  const visB = [...document.querySelectorAll(".entry")].filter(e => !e.hidden);
  out.branchZhoucheng = visB.length;
  out.branchAllMatch = visB.every(e => (e.getAttribute("data-branches") || "").split(" ").includes("dali-zhoucheng"));
  branch.value = ""; fire(branch, "input");
  q.value = "凤凰帽"; fire(q, "input");
  const visQ = [...document.querySelectorAll(".entry")].filter(e => !e.hidden);
  out.queryFenghuang = visQ.length;
  out.queryAllMatch = visQ.every(e => (e.getAttribute("data-search") || "").includes("凤凰帽"));
  reset.click();
  out.afterReset = count();
  out.visibleCountText = (document.getElementById("visible-count") || {}).textContent || "";
  out.emptyHidden = document.getElementById("empty").hidden;
  return out;
});

const report = {
  task: task.name,
  offline: true,
  cacheDisabled: true,
  viewports: [1280, 390],
  reportPath,
  copyPath: copy,
  expectedEntries,
  checks,
  interaction,
  screenshots,
};
console.log(JSON.stringify(report, null, 2));

const failed = [];
for (const c of checks) {
  if (c.onLine) failed.push(`${c.viewport}: navigator.onLine is true`);
  if (c.overflow) failed.push(`${c.viewport}: horizontal overflow (${c.docScrollWidth} > ${c.viewport})`);
  if (c.entries !== expectedEntries) failed.push(`${c.viewport}: entry cards ${c.entries} != ${expectedEntries}`);
  if (c.visibleEntries !== expectedEntries) failed.push(`${c.viewport}: visible entries ${c.visibleEntries} != ${expectedEntries}`);
  if (c.externalLinks !== 0) failed.push(`${c.viewport}: external links ${c.externalLinks}`);
  if (c.externalResources !== 0) failed.push(`${c.viewport}: external resources ${c.externalResources}`);
  if (c.images !== 0 || c.links !== 0 || c.iframes !== 0 || c.scriptSrc !== 0) failed.push(`${c.viewport}: unexpected external-capable elements`);
  if (!c.embeddedJsonOk || c.embeddedJsonEntries !== expectedEntries) failed.push(`${c.viewport}: embedded JSON mismatch`);
}
if (interaction.total !== expectedEntries) failed.push(`interaction total ${interaction.total} != ${expectedEntries}`);
if (interaction.tierShiLiao < 1) failed.push("tier filter returned 0");
if (!interaction.branchAllMatch || interaction.branchZhoucheng < 1) failed.push("branch filter failed");
if (!interaction.queryAllMatch || interaction.queryFenghuang < 1) failed.push("query filter failed");
if (interaction.afterReset !== expectedEntries) failed.push("reset failed");

await fs.writeFile(path.join(baseDir, "offline-qa.json"), JSON.stringify({ ...report, ok: failed.length === 0, failures: failed }, null, 2) + "\n");
if (failed.length) {
  console.error("OFFLINE QA FAILED:\n" + failed.join("\n"));
}
await task.finish({ keep: [] });
