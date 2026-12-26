// Offline dual-viewport verification for the v2 nine-branch dossier report.
// Run from the atlas-form-pilot workspace root (paths must be injected, the browser
// process starts with an empty cwd):
//   python3 docs/atlas-branch-dossiers-v2/inject_verify.py \
//     | cat - docs/atlas-branch-dossiers-v2/verify_offline.js | ego-browser nodejs
//
// What this proves: the single-file report opens with the network switched off, at
// 1280x900 and 390x900, with no external resource, no image, no external link, no
// horizontal overflow, and the DOM counts the CSVs claim (9 branches, 108 part rows,
// 20 conflict blocks each carrying both sides and a ruling) actually hold. It also
// clicks all seven status filters and checks the visible row count against the chip.
const fs = await import("node:fs/promises");
const path = await import("node:path");
const crypto = await import("node:crypto");
const { pathToFileURL } = await import("node:url");

const reportPath = typeof reportPathInjected === "undefined"
  ? path.resolve("build/atlas-branch-dossiers-v2/report.html")
  : reportPathInjected;
const qaOutPath = typeof qaOutPathInjected === "undefined"
  ? path.resolve("build/atlas-branch-dossiers-v2/offline-qa.json")
  : qaOutPathInjected;
const docsQaOutPath = typeof docsQaOutPathInjected === "undefined" ? "" : docsQaOutPathInjected;

const EXPECT = {
  branches: 9,
  navLinks: 13,
  rows: 108,
  partRows: 80,
  structuralRows: 18,
  conflicts: 20,
  conflictSides: 40,
  filters: 7,
  maturityRows: 9,
  villageRows: 26,
  auditRows: 315,
  visible: {
    confirmed: 0, suspected: 25, text_only: 11, conflict: 7, missing: 31, gap: 34, all: 108,
  },
};

let reportBytes;
try {
  reportBytes = await fs.readFile(reportPath);
} catch (err) {
  throw new Error("cannot read report at " + reportPath +
    " (inject reportPathInjected as shown in the header; the browser process cwd is empty)");
}
const reportSha = crypto.createHash("sha256").update(reportBytes).digest("hex");
const baseDir = path.dirname(reportPath);
const copyDir = await fs.mkdtemp(path.join(baseDir, "offline-"));
const copy = path.join(copyDir, "report.html");
await fs.copyFile(reportPath, copy);

const task = await createTaskSpace("九支系形制档案 v2 离线验收 " + path.basename(copyDir));
const page = task.page("p1");
await page.cdp("Network.enable");
await page.cdp("Network.setCacheDisabled", { cacheDisabled: true });
await page.cdp("Network.emulateNetworkConditions", {
  offline: true, latency: 0, downloadThroughput: 0, uploadThroughput: 0,
});

const checks = [];
for (const width of [1280, 390]) {
  await page.cdp("Emulation.setDeviceMetricsOverride", {
    width, height: 900, deviceScaleFactor: 1, mobile: false,
  });
  await page.goto(pathToFileURL(copy).href);
  const result = await page.evaluate(async () => {
    const images = [...document.images];
    const settled = await Promise.allSettled(images.map((img) => img.decode()));
    const rows = [...document.querySelectorAll(".comp-row")];
    const details = [...document.querySelectorAll(".conflict-item")];
    const detailsWithBothSides = details.filter(
      (d) => d.querySelectorAll(".side").length === 2).length;
    const detailsWithRuling = details.filter((d) => !!d.querySelector(".ruling")).length;
    const structural = rows.filter((r) => {
      const html = r.children[1] ? r.children[1].innerHTML : "";
      return html.includes("STRUCTURE") || html.includes("BRANCH");
    }).length;
    const spec = rows.filter((r) => r.getAttribute("data-slot") === "部件").length;

    const counts = {};
    for (const r of rows) {
      const st = r.getAttribute("data-status");
      counts[st] = (counts[st] || 0) + 1;
    }

    const shown = () => rows.filter((r) => r.style.display !== "none").length;
    const filterLog = {};
    const btn = (name) => [...document.querySelectorAll(".filter button")].find(
      (b) => b.getAttribute("data-filter") === name);
    const chip = () => document.querySelector("#filter-count").textContent.trim();
    for (const name of ["confirmed", "suspected", "text_only", "conflict", "missing", "gap", "all"]) {
      btn(name).click();
      const pressed = [...document.querySelectorAll(".filter button")].filter(
        (b) => b.getAttribute("aria-pressed") === "true").length;
      filterLog[name] = { shown: shown(), chip: chip(), pressed };
    }

    // No block element may stick out past the viewport. Tables are allowed to be wider
    // than the screen only inside a .tablewrap that scrolls horizontally on its own.
    const overflowNodes = [];
    const scrollingTables = [];
    for (const el of document.querySelectorAll(".tablewrap, .stats, nav, header, h1, h3, p, .conflict-item")) {
      const b = el.getBoundingClientRect();
      if (b.right <= innerWidth + 1.5) continue;
      const wrap = el.closest(".tablewrap");
      if (wrap && wrap.scrollWidth > wrap.clientWidth + 1) {
        if (el.classList.contains("tablewrap")) continue;
        scrollingTables.push(el.tagName);
        continue;
      }
      overflowNodes.push(el.className || el.tagName);
    }

    return {
      onLine: navigator.onLine,
      statItems: document.querySelectorAll(".stats .stat").length,
      navLinks: document.querySelectorAll("nav a").length,
      images: images.length,
      decoded: settled.filter((s) => s.status === "fulfilled").length,
      externalLinks: [...document.querySelectorAll("[href]")].filter(
        (n) => !n.getAttribute("href").startsWith("#")).length,
      externalResources: performance.getEntriesByType("resource").filter(
        (e) => !e.name.startsWith("data:")).length,
      viewport: innerWidth,
      docWidth: document.documentElement.scrollWidth,
      overflowNodes,
      scrollingTables: scrollingTables.length,
      branches: document.querySelectorAll("h3[id^='b-']").length,
      rows: rows.length,
      specRows: spec,
      structural,
      conflicts: details.length,
      conflictSides: details.reduce((n, d) => n + d.querySelectorAll(".side").length, 0),
      detailsWithBothSides,
      detailsWithRuling,
      filters: document.querySelectorAll(".filter button").length,
      maturityRows: document.querySelectorAll("#maturity tbody tr").length,
      villageRows: document.querySelectorAll("#village tbody tr").length,
      auditRows: document.querySelectorAll("#audit tbody tr").length,
      counts,
      filterLog,
      clickable: typeof document.querySelector(".filter button").click === "function",
    };
  });
  checks.push(result);
}
await task.finish({ keep: [] });
const resolvedCopy = path.resolve(copyDir);
if (resolvedCopy.startsWith(path.resolve(baseDir) + path.sep)) {
  await fs.rm(resolvedCopy, { recursive: true, force: true });
}

const failed = [];
for (const c of checks) {
  const tag = `viewport ${c.viewport}`;
  if (c.onLine) failed.push(`${tag}: navigator.onLine is true`);
  if (c.images !== 0) failed.push(`${tag}: images ${c.images} != 0`);
  if (c.externalLinks !== 0) failed.push(`${tag}: externalLinks ${c.externalLinks}`);
  if (c.externalResources !== 0) failed.push(`${tag}: externalResources ${c.externalResources}`);
  if (c.docWidth > c.viewport) failed.push(`${tag}: horizontal overflow ${c.docWidth} > ${c.viewport}`);
  if (c.overflowNodes.length) failed.push(`${tag}: overflow nodes ${c.overflowNodes.join(",")}`);
  if (c.branches !== EXPECT.branches) failed.push(`${tag}: branch sections ${c.branches} != ${EXPECT.branches}`);
  if (c.rows !== EXPECT.rows) failed.push(`${tag}: comp rows ${c.rows} != ${EXPECT.rows}`);
  if (c.specRows !== EXPECT.partRows) failed.push(`${tag}: part rows ${c.specRows} != ${EXPECT.partRows}`);
  if (c.structural !== EXPECT.structuralRows) failed.push(`${tag}: structural rows ${c.structural} != ${EXPECT.structuralRows}`);
  if (c.conflicts !== EXPECT.conflicts) failed.push(`${tag}: conflict blocks ${c.conflicts} != ${EXPECT.conflicts}`);
  if (c.conflictSides !== EXPECT.conflictSides) failed.push(`${tag}: conflict sides ${c.conflictSides} != ${EXPECT.conflictSides}`);
  if (c.detailsWithBothSides !== EXPECT.conflicts) failed.push(`${tag}: blocks with both sides ${c.detailsWithBothSides} != ${EXPECT.conflicts}`);
  if (c.detailsWithRuling !== EXPECT.conflicts) failed.push(`${tag}: blocks with ruling ${c.detailsWithRuling} != ${EXPECT.conflicts}`);
  if (c.filters !== EXPECT.filters) failed.push(`${tag}: filter buttons ${c.filters} != ${EXPECT.filters}`);
  if (c.navLinks !== EXPECT.navLinks) failed.push(`${tag}: nav links ${c.navLinks} != ${EXPECT.navLinks}`);
  if (c.maturityRows !== EXPECT.maturityRows) failed.push(`${tag}: maturity rows ${c.maturityRows} != ${EXPECT.maturityRows}`);
  if (c.villageRows !== EXPECT.villageRows) failed.push(`${tag}: village rows ${c.villageRows} != ${EXPECT.villageRows}`);
  if (c.auditRows !== EXPECT.auditRows) failed.push(`${tag}: audit rows ${c.auditRows} != ${EXPECT.auditRows}`);
  for (const st of Object.keys(EXPECT.visible)) {
    const got = c.filterLog[st];
    if (!got) { failed.push(`${tag}: filter ${st} missing`); continue; }
    if (got.shown !== EXPECT.visible[st]) failed.push(`${tag}: filter ${st} shown ${got.shown} != ${EXPECT.visible[st]}`);
    if (got.pressed !== 1) failed.push(`${tag}: filter ${st} pressed ${got.pressed} != 1`);
    const expectChip = `${EXPECT.visible[st]} / ${EXPECT.rows} 行`;
    if (got.chip !== expectChip) failed.push(`${tag}: filter ${st} chip "${got.chip}" != "${expectChip}"`);
  }
}

const report = {
  task: "九支系形制档案 v2 离线验收（空目录副本）",
  date: "2026-12-26",
  reportPath: path.relative(path.resolve("."), reportPath),
  reportBytes: reportBytes.length,
  reportSha256: reportSha,
  copiedIntoEmptyDir: "空目录副本（位于 build/atlas-branch-dossiers-v2/offline-*；验收后清理）",
  offlineMode: { networkOffline: true, cacheDisabled: true },
  viewports: [1280, 390],
  expected: EXPECT,
  checks,
  passed: failed.length === 0,
  failedReasons: failed,
};
const payload = JSON.stringify(report, null, 2) + "\n";
if (qaOutPath) await fs.writeFile(qaOutPath, payload);
if (docsQaOutPath) await fs.writeFile(docsQaOutPath, payload);
console.log(payload);
if (failed.length) throw new Error("Offline dossier report failed: " + failed.join("; "));
