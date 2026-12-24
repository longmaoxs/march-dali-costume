// 断网双视口（1280 / 390）离线验收脚本。
// 运行前由 run_offline_qa.sh 注入常量：
//   const baseDir = "<docs/atlas-branch-history-p0 绝对路径>";
//   const qaDir   = "<build/atlas-branch-history-p0-qa 绝对路径>";
//   const outJson = "<offline-qa.json 绝对路径>";
const fs = await import("node:fs/promises");
const path = await import("node:path");
const { pathToFileURL } = await import("node:url");

const reportPath = path.join(baseDir, "offline-report.html");
const html = await fs.readFile(reportPath, "utf8");
const expectedEntries = (html.match(/class="entry"/g) || []).length;
const copyDir = await fs.mkdtemp(path.join(qaDir, "offline-"));
const copy = path.join(copyDir, "offline-report.html");
await fs.copyFile(reportPath, copy);

const task = await createTaskSpace("atlas-branch-history-p1 离线验收");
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
  // wait until JS injected screenshot data URIs and images decoded
  await page.waitForFunction(() => {
    const imgs = [...document.images];
    return imgs.length > 0 && imgs.every((i) => i.src.startsWith("data:image/") && i.complete && i.naturalWidth > 0);
  }, undefined, { timeout: 12000 }).catch(() => {});
  checks.push(await page.evaluate(async () => {
    const cards = [...document.querySelectorAll(".entry")];
    const hrefNodes = [...document.querySelectorAll("[href]")];
    const externalLinks = hrefNodes.filter(n => !(n.getAttribute("href") || "").startsWith("#"));
    const resources = performance.getEntriesByType("resource").filter(e => !e.name.startsWith("data:"));
    let jsonOk = false, jsonEntries = 0, shotsOk = false, shotsCount = 0;
    try {
      const node = document.getElementById("ledger-data");
      const parsed = JSON.parse(node.textContent.replace(/<\\\//g, "</"));
      jsonEntries = (parsed.entries || []).length;
      jsonOk = true;
    } catch (e) { jsonOk = false; }
    try {
      const snode = document.getElementById("shots-data");
      const sparsed = JSON.parse(snode.textContent.replace(/<\\\//g, "</"));
      const vals = Object.values(sparsed);
      shotsCount = vals.length;
      shotsOk = vals.length > 0 && vals.every(v => typeof v === "string" && v.startsWith("data:image/"));
    } catch (e) { shotsOk = false; }
    const imgs = [...document.images];
    const dataImages = imgs.filter(i => i.src.startsWith("data:image/"));
    const brokenImages = imgs.filter(i => !i.src.startsWith("data:image/") || !i.complete || i.naturalWidth === 0);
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
      images: imgs.length,
      dataImages: dataImages.length,
      brokenImages: brokenImages.length,
      links: document.querySelectorAll("link").length,
      scripts: document.scripts.length,
      scriptSrc: [...document.scripts].filter(s => s.getAttribute("src")).length,
      iframes: document.querySelectorAll("iframe").length,
      embeddedJsonOk: jsonOk,
      embeddedJsonEntries: jsonEntries,
      shotsJsonOk: shotsOk,
      shotsJsonCount: shotsCount,
      title: document.title,
      visibleCountText: (document.getElementById("visible-count") || {}).textContent || "",
    };
  }));

  let p = path.join(qaDir, `offline-${width}-top.png`);
  await page.screenshot({ path: p });
  screenshots.push(p);

  // single-entry screenshot with embedded evidence screenshot: 康熙《鹤庆府志》原刻 BHP1-001
  const focusId = "entry-BHP1-001";
  await page.evaluate((id) => {
    const el = document.getElementById(id);
    if (el) el.scrollIntoView({ block: "start" });
  }, focusId);
  await page.waitForFunction((id) => {
    const el = document.getElementById(id);
    if (!el) return false;
    const r = el.getBoundingClientRect();
    return r.top >= -2 && r.top < 160;
  }, focusId, { timeout: 5000 }).catch(() => {});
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
  tier.value = "史料"; fire(tier, "input");
  out.tierShiLiao = count();
  out.tierAllMatch = [...document.querySelectorAll(".entry")].filter(e => !e.hidden)
    .every(e => (e.getAttribute("data-tier") || "") === "史料");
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

const failures = [];
for (const c of checks) {
  if (c.onLine !== false) failures.push(`viewport ${c.viewport}: navigator.onLine not false`);
  if (c.entries !== expectedEntries) failures.push(`viewport ${c.viewport}: entries ${c.entries} != ${expectedEntries}`);
  if (c.visibleEntries !== expectedEntries) failures.push(`viewport ${c.viewport}: visible ${c.visibleEntries} != ${expectedEntries}`);
  if (c.externalLinks !== 0) failures.push(`viewport ${c.viewport}: externalLinks ${c.externalLinks}`);
  if (c.externalResources !== 0) failures.push(`viewport ${c.viewport}: externalResources ${c.externalResources}`);
  if (c.overflow) failures.push(`viewport ${c.viewport}: horizontal overflow ${c.docScrollWidth} > ${c.viewport}`);
  if (!c.embeddedJsonOk || c.embeddedJsonEntries !== expectedEntries) failures.push(`viewport ${c.viewport}: embedded JSON problem`);
  if (!c.shotsJsonOk) failures.push(`viewport ${c.viewport}: shots JSON problem`);
  if (c.images <= 0) failures.push(`viewport ${c.viewport}: no embedded images`);
  if (c.brokenImages !== 0) failures.push(`viewport ${c.viewport}: broken images ${c.brokenImages}`);
  if (c.links !== 0) failures.push(`viewport ${c.viewport}: link tags ${c.links}`);
  if (c.scriptSrc !== 0) failures.push(`viewport ${c.viewport}: external script src ${c.scriptSrc}`);
  if (c.iframes !== 0) failures.push(`viewport ${c.viewport}: iframes ${c.iframes}`);
}
if (interaction.total !== expectedEntries) failures.push(`interaction total ${interaction.total} != ${expectedEntries}`);
if (interaction.tierShiLiao <= 0 || !interaction.tierAllMatch) failures.push(`interaction tier filter failed`);
if (interaction.branchZhoucheng <= 0 || !interaction.branchAllMatch) failures.push(`interaction branch filter failed`);
if (interaction.queryFenghuang <= 0 || !interaction.queryAllMatch) failures.push(`interaction search failed`);
if (interaction.afterReset !== expectedEntries) failures.push(`interaction reset failed`);
if (!interaction.emptyHidden) failures.push(`interaction empty state not hidden`);

const result = {
  ok: failures.length === 0,
  failures,
  checks,
  interaction,
  screenshots,
  report: reportPath,
  qa_dir: qaDir,
  notes: "离线（offline:true / onLine:false）、缓存禁用、文件复制到临时空目录；双视口 1280/390；来源页面截图以 data URI 内嵌，无外部资源。",
  checked_on: "2026-12-20",
};
await fs.writeFile(outJson, JSON.stringify(result, null, 2) + "\n", "utf8");
await task.finish({ keep: [] });
