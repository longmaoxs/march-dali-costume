// Offline dual-viewport verification for the round-11 part-level form study page.
// Run from the atlas-form-pilot workspace root:
//   /usr/bin/python3 -c 'import json; from pathlib import Path; print("const reportPath = " + json.dumps(str(Path("build/atlas-form-round11/research-page.html").resolve())) + "; const expectedImages = 290; const expectedItems = 290; const expectedStages = 290; const expectedBoxes = 417; const expectedObservations = 2030; const expectedEvidenceRows = 2030; const qaOutPath = " + json.dumps(str(Path("build/atlas-form-round11/offline-qa.json").resolve())) + "; const docsQaOutPath = " + json.dumps(str(Path("docs/atlas-form-round11/offline-qa.json").resolve())) + ";")' | cat - docs/atlas-form-round11/verify_offline.js | ego-browser nodejs
const fs = await import("node:fs/promises");
const path = await import("node:path");
const crypto = await import("node:crypto");
const { pathToFileURL } = await import("node:url");

const imagesExpected = typeof expectedImages === "undefined" ? 290 : expectedImages;
const itemsExpected = typeof expectedItems === "undefined" ? 290 : expectedItems;
const stagesExpected = typeof expectedStages === "undefined" ? 290 : expectedStages;
const boxesExpected = typeof expectedBoxes === "undefined" ? 417 : expectedBoxes;
const observationsExpected = typeof expectedObservations === "undefined" ? 2030 : expectedObservations;
const evidenceRowsExpected = typeof expectedEvidenceRows === "undefined" ? 2030 : expectedEvidenceRows;
const qaOut = typeof qaOutPath === "undefined" ? path.join(path.dirname(reportPath), "offline-qa.json") : qaOutPath;
const docsQaOut = typeof docsQaOutPath === "undefined" ? "" : docsQaOutPath;

const reportBytes = await fs.readFile(reportPath);
const reportSha = crypto.createHash("sha256").update(reportBytes).digest("hex");
const baseDir = path.dirname(reportPath);
const copyDir = await fs.mkdtemp(path.join(baseDir, "offline-"));
const copy = path.join(copyDir, "research-page.html");
await fs.copyFile(reportPath, copy);

const task = await createTaskSpace("白族服饰局部形制研究 R11 离线验收 " + path.basename(copyDir));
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
        boxChecks.failures.push({ ann: box.dataset.ann, obs: box.dataset.obs, reason: "no-stage" });
        continue;
      }
      const a = box.getBoundingClientRect();
      const b = stage.getBoundingClientRect();
      const ok = a.left >= b.left - 1.5 && a.top >= b.top - 1.5 &&
        a.right <= b.right + 1.5 && a.bottom <= b.bottom + 1.5 &&
        a.width > 0 && a.height > 0;
      if (ok) boxChecks.inStage += 1;
      else boxChecks.failures.push({ obs: box.dataset.obs, ann: box.dataset.ann });
    }
    const item = [...document.querySelectorAll(".item")].sort(
      (a, b) => b.querySelectorAll(".ann-box").length - a.querySelectorAll(".ann-box").length)[0];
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
      expectActive: 1,
      pressed: firstChip.getAttribute("aria-pressed"),
      dimRows: item.querySelectorAll(".obs-row.dim").length,
      expectDimRows: firstRows.length,
    };
    firstChip.click();
    const afterUntoggle = {
      hidden: itemBoxes.filter((b) => b.classList.contains("off")).length,
      active: chips.filter((c) => c.classList.contains("active")).length,
      pressed: firstChip.getAttribute("aria-pressed"),
    };
    item.querySelector(".mini[data-action='all-off']").click();
    const afterOff = {
      hidden: itemBoxes.filter((b) => b.classList.contains("off")).length,
      expectHidden: itemBoxes.length,
      active: chips.filter((c) => c.classList.contains("active")).length,
      expectActive: chips.length,
    };
    item.querySelector(".mini[data-action='all-on']").click();
    const afterOn = {
      hidden: itemBoxes.filter((b) => b.classList.contains("off")).length,
      active: chips.filter((c) => c.classList.contains("active")).length,
      dimRows: item.querySelectorAll(".obs-row.dim").length,
    };
    return {
      onLine: navigator.onLine,
      images: images.length,
      embedded: images.filter((img) => img.currentSrc.startsWith("data:image/")).length,
      decoded: settled.filter((s) => s.status === "fulfilled").length,
      externalLinks: [...document.querySelectorAll("[href]")].filter(
        (node) => !node.getAttribute("href").startsWith("#")).length,
      anchors: document.querySelectorAll("a").length,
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
      evidenceRows: document.querySelectorAll(".obs-row").length,
      firstItemBoxes: itemBoxes.length,
      firstItemChips: chips.length,
      toggle: { afterChip, afterUntoggle, afterOff, afterOn },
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
  if (c.anchors !== 0) failedReasons.push(`${tag}: anchors ${c.anchors}`);
  if (c.externalResources !== 0) failedReasons.push(`${tag}: externalResources ${c.externalResources}`);
  if (c.width > c.viewport) failedReasons.push(`${tag}: horizontal overflow ${c.width} > ${c.viewport}`);
  if (c.items !== itemsExpected) failedReasons.push(`${tag}: items ${c.items} != ${itemsExpected}`);
  if (c.stages !== stagesExpected) failedReasons.push(`${tag}: stages ${c.stages} != ${stagesExpected}`);
  if (c.boxes !== boxesExpected) failedReasons.push(`${tag}: boxes ${c.boxes} != ${boxesExpected}`);
  if (c.boxChecks.inStage !== boxesExpected) failedReasons.push(`${tag}: boxes in stage ${c.boxChecks.inStage} != ${boxesExpected}`);
  if (c.chips !== observationsExpected) failedReasons.push(`${tag}: chips ${c.chips} != ${observationsExpected}`);
  if (c.obsRows !== observationsExpected) failedReasons.push(`${tag}: obsRows ${c.obsRows} != ${observationsExpected}`);
  if (c.evidenceRows !== evidenceRowsExpected) failedReasons.push(`${tag}: rows ${c.evidenceRows} != ${evidenceRowsExpected}`);
  const t = c.toggle;
  if (t.afterChip.hidden !== t.afterChip.expectHidden) failedReasons.push(`${tag}: chip hidden ${t.afterChip.hidden} != ${t.afterChip.expectHidden}`);
  if (t.afterChip.active !== t.afterChip.expectActive) failedReasons.push(`${tag}: chip active ${t.afterChip.active} != ${t.afterChip.expectActive}`);
  if (t.afterChip.pressed !== "true") failedReasons.push(`${tag}: chip aria-pressed ${t.afterChip.pressed}`);
  if (t.afterChip.dimRows !== t.afterChip.expectDimRows) failedReasons.push(`${tag}: chip dimRows ${t.afterChip.dimRows} != ${t.afterChip.expectDimRows}`);
  if (t.afterUntoggle.hidden !== 0) failedReasons.push(`${tag}: untoggle hidden ${t.afterUntoggle.hidden}`);
  if (t.afterUntoggle.active !== 0) failedReasons.push(`${tag}: untoggle active ${t.afterUntoggle.active}`);
  if (t.afterOff.hidden !== t.afterOff.expectHidden) failedReasons.push(`${tag}: all-off hidden ${t.afterOff.hidden} != ${t.afterOff.expectHidden}`);
  if (t.afterOff.active !== t.afterOff.expectActive) failedReasons.push(`${tag}: all-off active ${t.afterOff.active} != ${t.afterOff.expectActive}`);
  if (t.afterOn.hidden !== 0) failedReasons.push(`${tag}: all-on hidden ${t.afterOn.hidden}`);
  if (t.afterOn.active !== 0) failedReasons.push(`${tag}: all-on active ${t.afterOn.active}`);
  if (t.afterOn.dimRows !== 0) failedReasons.push(`${tag}: all-on dimRows ${t.afterOn.dimRows}`);
}

const report = {
  task: "白族服饰局部形制研究 R11 离线验收（空目录副本）",
  date: "2026-12-24",
  reportPath: "build/atlas-form-round11/research-page.html",
  reportBytes: reportBytes.length,
  reportSha256: reportSha,
  copiedIntoEmptyDir: "空目录副本（位于 build/atlas-form-round11/offline-*；验收后清理）",
  offlineMode: { networkOffline: true, cacheDisabled: true },
  expected: {
    images: imagesExpected, items: itemsExpected, stages: stagesExpected,
    boxes: boxesExpected, observations: observationsExpected, rows: evidenceRowsExpected,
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
