// Offline dual-viewport verification for the single-file Furen round-3e form study page.
// Run from the atlas-form-pilot workspace root via:
//   (python3 -c 'import json; from pathlib import Path; print("const reportPath = " + json.dumps(str(Path("build/atlas-furen-form-r3e/research-page.html").resolve())) + "; const expectedImages = 236; const expectedOriginals = 26; const expectedCrops = 210; const expectedBoxes = 210; const expectedObservations = 135; const expectedItems = 20; const expectedStages = 26; const expectedEvidenceRows = 281; const qaOutPath = " + json.dumps(str(Path("build/atlas-furen-form-r3e/offline-qa.json").resolve())) + "; const docsQaOutPath = " + json.dumps(str(Path("docs/atlas-furen-form-r3e/offline-qa.json").resolve())) + ";")'
//   cat docs/atlas-furen-form-r3e/verify_offline.js
// ) | ego-browser nodejs
const fs = await import("node:fs/promises");
const path = await import("node:path");
const crypto = await import("node:crypto");
const { pathToFileURL } = await import("node:url");

const imagesExpected = typeof expectedImages === "undefined" ? 236 : expectedImages;
const originalsExpected = typeof expectedOriginals === "undefined" ? 26 : expectedOriginals;
const cropsExpected = typeof expectedCrops === "undefined" ? 210 : expectedCrops;
const boxesExpected = typeof expectedBoxes === "undefined" ? 210 : expectedBoxes;
const observationsExpected = typeof expectedObservations === "undefined" ? 135 : expectedObservations;
const itemsExpected = typeof expectedItems === "undefined" ? 20 : expectedItems;
const stagesExpected = typeof expectedStages === "undefined" ? 26 : expectedStages;
const evidenceRowsExpected = typeof expectedEvidenceRows === "undefined" ? 281 : expectedEvidenceRows;
const qaOut = typeof qaOutPath === "undefined" ? path.join(path.dirname(reportPath), "offline-qa.json") : qaOutPath;
const docsQaOut = typeof docsQaOutPath === "undefined" ? "" : docsQaOutPath;

const reportBytes = await fs.readFile(reportPath);
const reportSha = crypto.createHash("sha256").update(reportBytes).digest("hex");
const baseDir = path.dirname(reportPath);
const copyDir = await fs.mkdtemp(path.join(baseDir, "offline-"));
const copy = path.join(copyDir, "research-page.html");
await fs.copyFile(reportPath, copy);

const task = await createTaskSpace("辅仁第三轮馆藏部件形制研究 E 离线验收 " + path.basename(copyDir));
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
    const stages = [...document.querySelectorAll(".img-stage")];
    const boxes = [...document.querySelectorAll(".ann-box")];
    const boxChecks = { total: boxes.length, inStage: 0, failures: [] };
    for (const box of boxes) {
      const stage = box.closest(".img-stage");
      if (!stage) {
        boxChecks.failures.push({ ann: box.dataset.ann, item: box.dataset.item, reason: "no-stage" });
        continue;
      }
      const a = box.getBoundingClientRect();
      const b = stage.getBoundingClientRect();
      const ok = a.left >= b.left - 1.5 && a.top >= b.top - 1.5 &&
        a.right <= b.right + 1.5 && a.bottom <= b.bottom + 1.5 &&
        a.width > 0 && a.height > 0;
      if (ok) boxChecks.inStage += 1;
      else boxChecks.failures.push({ cls: box.className, ann: box.dataset.ann, item: box.dataset.item });
    }
    // Toggle test on the first item, expectations derived from the DOM itself.
    const item = document.querySelector(".item");
    const itemBoxes = [...item.querySelectorAll(".ann-box")];
    const chips = [...item.querySelectorAll(".ann-chip")];
    const firstChip = chips[0];
    const firstAnn = firstChip.dataset.ann;
    const firstBoxes = itemBoxes.filter((b) => b.dataset.ann === firstAnn);
    const firstRows = [...item.querySelectorAll(".obs-row")].filter((r) => r.dataset.ann === firstAnn);
    firstChip.click();
    const afterChip = {
      hidden: itemBoxes.filter((b) => b.classList.contains("off")).length,
      expectHidden: firstBoxes.length,
      active: chips.filter((c) => c.classList.contains("active")).length,
      expectActive: chips.length - 1,
      pressed: firstChip.getAttribute("aria-pressed"),
      dimRows: item.querySelectorAll(".obs-row.dim").length,
      expectDimRows: firstRows.length,
    };
    item.querySelector(".mini[data-action='all-off']").click();
    const afterOff = {
      hidden: itemBoxes.filter((b) => b.classList.contains("off")).length,
      expectHidden: itemBoxes.length,
      active: chips.filter((c) => c.classList.contains("active")).length,
    };
    item.querySelector(".mini[data-action='all-on']").click();
    const afterOn = {
      hidden: itemBoxes.filter((b) => b.classList.contains("off")).length,
      active: chips.filter((c) => c.classList.contains("active")).length,
      expectActive: chips.length,
      dimRows: item.querySelectorAll(".obs-row.dim").length,
    };
    return {
      onLine: navigator.onLine,
      images: images.length,
      embedded: images.filter((img) => img.currentSrc.startsWith("data:image/")).length,
      decoded: settled.filter((s) => s.status === "fulfilled").length,
      externalLinks: [...document.querySelectorAll("[href]")].filter(
        (node) => !node.getAttribute("href").startsWith("#")).length,
      externalAnchors: document.querySelectorAll("a").length,
      nonDataSrc: images.filter((img) => !img.getAttribute("src").startsWith("data:")).length,
      externalResources: performance.getEntriesByType("resource").filter(
        (entry) => !entry.name.startsWith("data:")).length,
      viewport: innerWidth,
      width: document.documentElement.scrollWidth,
      height: document.documentElement.scrollHeight,
      items: document.querySelectorAll(".item").length,
      stages: stages.length,
      boxes: boxes.length,
      boxChecks,
      chips: document.querySelectorAll(".ann-chip").length,
      obsRows: document.querySelectorAll(".obs-row").length,
      zoomImages: document.querySelectorAll(".zoom img").length,
      originalImages: document.querySelectorAll(".view-panel img").length,
      evidenceRows: document.querySelectorAll(".evidence-table tbody tr").length,
      firstItemBoxes: itemBoxes.length,
      firstItemChips: chips.length,
      toggle: { afterChip, afterOff, afterOn },
    };
  });
  checks.push(result);
}
await task.finish({ keep: [] });
const resolvedCopy = path.resolve(copyDir);
if (resolvedCopy.startsWith(path.resolve(baseDir) + path.sep)) {
  await fs.rm(resolvedCopy, { recursive: true, force: true });
}

const failedReasons = [];
for (const c of checks) {
  const tag = `viewport ${c.viewport}`;
  if (c.onLine) failedReasons.push(`${tag}: navigator.onLine is true`);
  if (c.images !== imagesExpected) failedReasons.push(`${tag}: images ${c.images} != ${imagesExpected}`);
  if (c.embedded !== imagesExpected) failedReasons.push(`${tag}: embedded ${c.embedded} != ${imagesExpected}`);
  if (c.decoded !== imagesExpected) failedReasons.push(`${tag}: decoded ${c.decoded} != ${imagesExpected}`);
  if (c.nonDataSrc !== 0) failedReasons.push(`${tag}: nonDataSrc ${c.nonDataSrc}`);
  if (c.externalLinks !== 0) failedReasons.push(`${tag}: externalLinks ${c.externalLinks}`);
  if (c.externalAnchors !== 0) failedReasons.push(`${tag}: externalAnchors ${c.externalAnchors}`);
  if (c.externalResources !== 0) failedReasons.push(`${tag}: externalResources ${c.externalResources}`);
  if (c.viewport !== c.width) failedReasons.push(`${tag}: overflow ${c.width} > ${c.viewport}`);
  if (c.items !== itemsExpected) failedReasons.push(`${tag}: items ${c.items} != ${itemsExpected}`);
  if (c.stages !== stagesExpected) failedReasons.push(`${tag}: stages ${c.stages} != ${stagesExpected}`);
  if (c.boxes !== boxesExpected) failedReasons.push(`${tag}: boxes ${c.boxes} != ${boxesExpected}`);
  if (c.boxChecks.inStage !== boxesExpected) failedReasons.push(`${tag}: boxes in stage ${c.boxChecks.inStage} != ${boxesExpected}`);
  if (c.chips !== observationsExpected) failedReasons.push(`${tag}: chips ${c.chips} != ${observationsExpected}`);
  if (c.obsRows !== observationsExpected) failedReasons.push(`${tag}: obsRows ${c.obsRows} != ${observationsExpected}`);
  if (c.zoomImages !== cropsExpected) failedReasons.push(`${tag}: zoomImages ${c.zoomImages} != ${cropsExpected}`);
  if (c.originalImages !== originalsExpected) failedReasons.push(`${tag}: originalImages ${c.originalImages} != ${originalsExpected}`);
  if (c.evidenceRows !== evidenceRowsExpected) failedReasons.push(`${tag}: evidenceRows ${c.evidenceRows} != ${evidenceRowsExpected}`);
  const t = c.toggle;
  if (t.afterChip.hidden !== t.afterChip.expectHidden) failedReasons.push(`${tag}: chip hidden ${t.afterChip.hidden} != ${t.afterChip.expectHidden}`);
  if (t.afterChip.active !== t.afterChip.expectActive) failedReasons.push(`${tag}: chip active ${t.afterChip.active} != ${t.afterChip.expectActive}`);
  if (t.afterChip.pressed !== "false") failedReasons.push(`${tag}: chip aria-pressed ${t.afterChip.pressed}`);
  if (t.afterChip.dimRows !== t.afterChip.expectDimRows) failedReasons.push(`${tag}: chip dimRows ${t.afterChip.dimRows} != ${t.afterChip.expectDimRows}`);
  if (t.afterOff.hidden !== t.afterOff.expectHidden) failedReasons.push(`${tag}: all-off hidden ${t.afterOff.hidden} != ${t.afterOff.expectHidden}`);
  if (t.afterOff.active !== 0) failedReasons.push(`${tag}: all-off active ${t.afterOff.active}`);
  if (t.afterOn.hidden !== 0) failedReasons.push(`${tag}: all-on hidden ${t.afterOn.hidden}`);
  if (t.afterOn.active !== t.afterOn.expectActive) failedReasons.push(`${tag}: all-on active ${t.afterOn.active} != ${t.afterOn.expectActive}`);
  if (t.afterOn.dimRows !== 0) failedReasons.push(`${tag}: all-on dimRows ${t.afterOn.dimRows}`);
}

const report = {
  task: "辅仁第三轮馆藏部件形制研究 E 离线验收（空目录副本）",
  date: "2026-12-20",
  reportPath: "build/atlas-furen-form-r3e/research-page.html",
  reportBytes: reportBytes.length,
  reportSha256: reportSha,
  copiedIntoEmptyDir: "空目录副本（位于 build/atlas-furen-form-r3e/offline-*；验收后清理）",
  offlineMode: { networkOffline: true, cacheDisabled: true },
  expected: {
    images: imagesExpected, originals: originalsExpected, crops: cropsExpected,
    boxes: boxesExpected, observations: observationsExpected, items: itemsExpected,
    stages: stagesExpected, evidenceRows: evidenceRowsExpected,
  },
  checks,
  passed: failedReasons.length === 0,
  failedReasons,
};
const payload = JSON.stringify(report, null, 2) + "\n";
if (qaOut) await fs.writeFile(qaOut, payload);
if (docsQaOut) await fs.writeFile(docsQaOut, payload);
console.log(payload);
if (failedReasons.length) throw new Error("Offline evidence report failed: " + failedReasons.join("; "));
