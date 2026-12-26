// Offline dual-viewport verification for the nine-branch dossier report.
// Run from the atlas-form-pilot workspace root (paths must be injected, the browser
// process starts with an empty cwd):
//   /usr/bin/python3 -c 'import json; from pathlib import Path; print("const reportPathInjected = " + json.dumps(str(Path("build/atlas-branch-dossiers/report.html").resolve())) + "; const qaOutPathInjected = " + json.dumps(str(Path("build/atlas-branch-dossiers/offline-qa.json").resolve())) + "; const docsQaOutPathInjected = " + json.dumps(str(Path("docs/atlas-branch-dossiers/offline-qa.json").resolve())) + ";")' \
//     | cat - docs/atlas-branch-dossiers/verify_offline.js | ego-browser nodejs
//
// What this proves: the single-file report opens with the network switched off, at
// 1280x900 and 390x900, with no external resource, no image, no horizontal overflow,
// and the DOM counts the dossiers claim (9 branches, 108 grid rows, 9 conflict blocks
// each carrying both sides) actually hold. It also clicks the five status filters and
// checks the visible row counts against the dossier's own tallies.
const fs = await import("node:fs/promises");
const path = await import("node:path");
const crypto = await import("node:crypto");
const { pathToFileURL } = await import("node:url");

const reportPath = typeof reportPathInjected === "undefined"
  ? path.resolve("build/atlas-branch-dossiers/report.html")
  : reportPathInjected;
const qaOutPath = typeof qaOutPathInjected === "undefined"
  ? path.resolve("build/atlas-branch-dossiers/offline-qa.json")
  : qaOutPathInjected;
const docsQaOutPath = typeof docsQaOutPathInjected === "undefined"
  ? ""
  : docsQaOutPathInjected;

const EXPECT = {
  branches: 9,
  rows: 108,
  partRows: 99,
  structuralRows: 9,
  conflicts: 9,
  conflictSides: 18,
  filters: 6,
  summaryRows: 9,
  visible: { confirmed: 0, suspected: 24, text_only: 9, conflict: 7, missing: 68, all: 108 },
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

const task = await createTaskSpace("九支系形制档案离线验收 " + path.basename(copyDir));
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
      (d) => d.querySelectorAll(".side.a").length === 1 && d.querySelectorAll(".side.b").length === 1).length;
    const detailsWithRuling = details.filter((d) => !!d.querySelector(".ruling")).length;
    const structural = rows.filter((r) => r.querySelector("td br + .sub, td .sub") &&
      r.firstElementChild && r.firstElementChild.innerHTML.includes("结构行")).length;
    const summaryRows = document.querySelectorAll("#summary ~ .tablewrap table tbody tr, .tablewrap table tbody tr").length;

    const counts = {};
    for (const r of rows) {
      const st = r.getAttribute("data-status");
      counts[st] = (counts[st] || 0) + 1;
    }

    const visible = (st) => rows.filter((r) => r.style.display !== "none" && r.getAttribute("data-status") === st).length;
    const shown = () => rows.filter((r) => r.style.display !== "none").length;
    const filterLog = {};
    const btn = (name) => [...document.querySelectorAll(".filter button")].find(
      (b) => b.getAttribute("data-filter") === name);
    const chip = () => document.querySelector("#filter-count").textContent.trim();
    for (const name of ["confirmed", "suspected", "text_only", "conflict", "missing", "all"]) {
      btn(name).click();
      const pressed = [...document.querySelectorAll(".filter button")].filter(
        (b) => b.getAttribute("aria-pressed") === "true").length;
      filterLog[name] = { shown: shown(), chip: chip(), pressed };
    }

    // No block element may stick out past the viewport. Tables are allowed to be wider
    // than the screen only inside a .tablewrap that scrolls horizontally on its own;
    // anything else, or a table whose wrapper itself overflows, is a real layout failure.
    const overflowNodes = [];
    const scrollingTables = [];
    for (const el of document.querySelectorAll("table, .tablewrap, .branch, .branch-section, .stats, nav, header")) {
      const b = el.getBoundingClientRect();
      if (b.right <= innerWidth + 1.5) continue;
      const wrap = el.closest(".tablewrap");
      if (wrap && wrap.scrollWidth > wrap.clientWidth + 1) {
        if (el.tagName === "TABLE") { scrollingTables.push(el.parentElement.closest("section") ? (el.closest("section").id || "summary") : "summary"); continue; }
        if (el.classList.contains("tablewrap")) continue;
      }
      overflowNodes.push(el.className || el.tagName);
    }

    const rowCount = (sel) => {
      const tops = new Set();
      for (const el of document.querySelectorAll(sel)) tops.add(Math.round(el.getBoundingClientRect().top));
      return tops.size;
    };
    return {
      onLine: navigator.onLine,
      statsRows: rowCount(".stats .stat"),
      statItems: document.querySelectorAll(".stats .stat").length,
      navRows: rowCount("nav a"),
      openDetails: [...document.querySelectorAll(".conflict-item")].filter((d) => d.hasAttribute("open")).length,
      tableWraps: document.querySelectorAll(".tablewrap").length,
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
      scrollingWhich: [...new Set(scrollingTables)],
      branches: document.querySelectorAll(".branch-section").length,
      rows: rows.length,
      structural,
      conflicts: details.length,
      conflictSides: details.reduce((n, d) => n + d.querySelectorAll(".side").length, 0),
      detailsWithBothSides,
      detailsWithRuling,
      filters: document.querySelectorAll(".filter button").length,
      counts,
      navLinks: document.querySelectorAll("nav a").length,
      summaryRows,
      filterLog,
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
  if (c.structural !== EXPECT.structuralRows) failed.push(`${tag}: structural rows ${c.structural} != ${EXPECT.structuralRows}`);
  if (c.conflicts !== EXPECT.conflicts) failed.push(`${tag}: conflict blocks ${c.conflicts} != ${EXPECT.conflicts}`);
  if (c.conflictSides !== EXPECT.conflictSides) failed.push(`${tag}: conflict sides ${c.conflictSides} != ${EXPECT.conflictSides}`);
  if (c.detailsWithBothSides !== EXPECT.conflicts) failed.push(`${tag}: blocks with both sides ${c.detailsWithBothSides} != ${EXPECT.conflicts}`);
  if (c.detailsWithRuling !== EXPECT.conflicts) failed.push(`${tag}: blocks with ruling ${c.detailsWithRuling} != ${EXPECT.conflicts}`);
  if (c.filters !== EXPECT.filters) failed.push(`${tag}: filter buttons ${c.filters} != ${EXPECT.filters}`);
  if (c.navLinks !== 11) failed.push(`${tag}: nav links ${c.navLinks} != 11`);
  for (const st of ["confirmed", "suspected", "text_only", "conflict", "missing", "all"]) {
    const got = c.filterLog[st];
    if (!got) { failed.push(`${tag}: filter ${st} missing`); continue; }
    if (got.shown !== EXPECT.visible[st]) failed.push(`${tag}: filter ${st} shown ${got.shown} != ${EXPECT.visible[st]}`);
    if (got.pressed !== 1) failed.push(`${tag}: filter ${st} pressed ${got.pressed} != 1`);
    const expectChip = `${EXPECT.visible[st]} / ${EXPECT.rows} 行`;
    if (got.chip !== expectChip) failed.push(`${tag}: filter ${st} chip "${got.chip}" != "${expectChip}"`);
  }
}

const report = {
  task: "九支系形制档案离线验收（空目录副本）",
  date: "2026-12-25",
  reportPath: path.relative(path.resolve("."), reportPath),
  reportBytes: reportBytes.length,
  reportSha256: reportSha,
  copiedIntoEmptyDir: "空目录副本（位于 build/atlas-branch-dossiers/offline-*；验收后清理）",
  offlineMode: { networkOffline: true, cacheDisabled: true },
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
