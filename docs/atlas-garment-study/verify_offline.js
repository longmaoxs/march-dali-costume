// Offline dual-viewport verification for the single-file garment-form study page.
// Run via:
//   (python3 -c 'import json; from pathlib import Path; print("const reportPath = " + json.dumps(str(Path("build/atlas-garment-study/research-page.html").resolve())) + "; const expectedImages = 42; const expectedBoxes = 36; const expectedChips = 18;")'; cat docs/atlas-garment-study/verify_offline.js) | ego-browser nodejs
const fs = await import("node:fs/promises");
const path = await import("node:path");
const { pathToFileURL } = await import("node:url");

const imagesExpected = typeof expectedImages === "undefined" ? 42 : expectedImages;
const boxesExpected = typeof expectedBoxes === "undefined" ? 36 : expectedBoxes;
const chipsExpected = typeof expectedChips === "undefined" ? 18 : expectedChips;
const baseDir = path.dirname(reportPath);
const copyDir = await fs.mkdtemp(path.join(baseDir, "offline-"));
const copy = path.join(copyDir, "research-page.html");
await fs.copyFile(reportPath, copy);

const task = await createTaskSpace("辅仁形制研究离线验收 " + path.basename(copyDir));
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
      const a = box.getBoundingClientRect();
      const b = stage.getBoundingClientRect();
      const ok = a.left >= b.left - 1.5 && a.top >= b.top - 1.5 &&
        a.right <= b.right + 1.5 && a.bottom <= b.bottom + 1.5;
      if (ok) boxChecks.inStage += 1;
      else boxChecks.failures.push({ cls: box.className, ann: box.dataset.ann, item: box.dataset.item });
    }
    // Toggle test on the first item: chip off -> 2 boxes hidden; all-off -> all item boxes hidden; all-on -> restored.
    const item = document.querySelector(".item");
    const itemBoxes = [...item.querySelectorAll(".ann-box")];
    const chips = [...item.querySelectorAll(".ann-chip")];
    const firstChip = chips[0];
    firstChip.click();
    const afterChip = {
      hidden: itemBoxes.filter((b) => b.classList.contains("off")).length,
      active: chips.filter((c) => c.classList.contains("active")).length,
      pressed: firstChip.getAttribute("aria-pressed"),
      dimRows: item.querySelectorAll(".obs-row.dim").length,
    };
    item.querySelector(".mini[data-action='all-off']").click();
    const afterOff = {
      hidden: itemBoxes.filter((b) => b.classList.contains("off")).length,
      active: chips.filter((c) => c.classList.contains("active")).length,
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
      toggle: { afterChip, afterOff, afterOn },
    };
  });
  checks.push(result);

}

const report = { task: task.name, copiedIntoEmptyDir: copyDir, checks };
console.log(JSON.stringify(report, null, 2));
const failed = checks.some((check) => check.onLine ||
  check.images !== imagesExpected || check.embedded !== imagesExpected ||
  check.decoded !== imagesExpected || check.externalLinks !== 0 ||
  check.externalResources !== 0 || check.viewport !== check.width ||
  check.items !== 3 || check.stages !== 6 || check.boxes !== boxesExpected ||
  check.boxChecks.inStage !== boxesExpected || check.chips !== chipsExpected ||
  check.obsRows !== 18 || check.zoomImages !== 36 || check.originalImages !== 6 ||
  check.toggle.afterChip.hidden !== 2 || check.toggle.afterChip.pressed !== "false" ||
  check.toggle.afterOff.hidden !== 12 || check.toggle.afterOff.active !== 0 ||
  check.toggle.afterOn.hidden !== 0 || check.toggle.afterOn.active !== 6 ||
  check.toggle.afterOn.dimRows !== 0);
await fs.writeFile(path.join(baseDir, "offline-qa.json"), JSON.stringify(report, null, 2) + "\n");
if (failed) throw new Error("Offline evidence report failed");
await task.finish({ keep: [] });
const resolvedCopy = path.resolve(copyDir);
if (resolvedCopy.startsWith(path.resolve(baseDir) + path.sep)) {
  await fs.rm(resolvedCopy, { recursive: true, force: true });
}
