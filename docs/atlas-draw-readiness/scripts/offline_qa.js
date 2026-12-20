// 断网双视口验收（1280 / 390）：由 run_offline_qa.sh 注入 reportPath/workDir/qaPath 与 expected 常量
const fs = await import("node:fs/promises");
const path = await import("node:path");
const { pathToFileURL } = await import("node:url");
const copyDir = await fs.mkdtemp(path.join(workDir, "offline-"));
const copy = path.join(copyDir, "draw-readiness-report.html");
await fs.copyFile(reportPath, copy);
const task = await createTaskSpace("atlas-draw-readiness 断网双视口验收 " + path.basename(copyDir));
const page = task.page("p1");
await page.cdp("Network.enable");
await page.cdp("Network.setCacheDisabled", { cacheDisabled: true });
await page.cdp("Network.emulateNetworkConditions", {
  offline: true, latency: 0, downloadThroughput: 0, uploadThroughput: 0
});
const checks = [];
for (const width of [1280, 390]) {
  await page.cdp("Emulation.setDeviceMetricsOverride", {
    width, height: 900, deviceScaleFactor: 1, mobile: false
  });
  await page.goto(pathToFileURL(copy).href);
  checks.push(await page.evaluate(async (expected) => {
    const images = [...document.images];
    const settled = await Promise.allSettled(images.map((image) => image.decode()));
    const getVisible = () => [...document.querySelectorAll("#matrix tbody tr.matrix-row")].filter((tr) => !tr.classList.contains("hidden")).length;
    const html = document.documentElement, body = document.body;
    html.style.overflowX = "visible"; body.style.overflowX = "visible";
    const honestScrollWidth = Math.max(html.scrollWidth, body.scrollWidth);
    const overflowing = [...document.querySelectorAll("body *")].filter((el) => {
      const r = el.getBoundingClientRect();
      return r.right > innerWidth + 1 && !el.closest(".tablewrap");
    }).map((el) => el.tagName + "." + (el.className || "")).slice(0, 10);
    html.style.overflowX = ""; body.style.overflowX = "";
    const initialVisible = getVisible();
    // search
    const q = document.getElementById("q");
    q.value = "新娘";
    q.dispatchEvent(new Event("input", { bubbles: true }));
    const searchVisible = getVisible();
    q.value = "";
    q.dispatchEvent(new Event("input", { bubbles: true }));
    // tier filters
    const btnA = document.querySelector('[data-tier-filter="A"]');
    const btnB = document.querySelector('[data-tier-filter="B"]');
    const btnC = document.querySelector('[data-tier-filter="C"]');
    const btnALL = document.querySelector('[data-tier-filter="ALL"]');
    btnA.click(); const visA = getVisible();
    btnB.click(); const visB = getVisible();
    btnC.click(); const visC = getVisible();
    btnALL.click(); const resetVisible = getVisible();
    // branch filter
    const brSel = document.getElementById("branchFilter");
    brSel.value = "dali-zhoucheng";
    brSel.dispatchEvent(new Event("change", { bubbles: true }));
    const branchVisible = getVisible();
    brSel.value = "";
    brSel.dispatchEvent(new Event("change", { bubbles: true }));
    const branchReset = getVisible();
    // part filter
    const ptSel = document.getElementById("partFilter");
    ptSel.value = "head";
    ptSel.dispatchEvent(new Event("change", { bubbles: true }));
    const partVisible = getVisible();
    ptSel.value = "";
    ptSel.dispatchEvent(new Event("change", { bubbles: true }));
    const partReset = getVisible();
    const tierNums = [...document.querySelectorAll(".tier-card .big")].map((el) => parseInt(el.textContent, 10));
    return {
      onLine: navigator.onLine,
      images: images.length,
      embedded: images.filter((i) => i.currentSrc.startsWith("data:image/")).length,
      decoded: settled.filter((s) => s.status === "fulfilled").length,
      externalLinks: [...document.querySelectorAll("[href]")].filter((n) => !n.getAttribute("href").startsWith("#")).length,
      externalResources: performance.getEntriesByType("resource").filter((e) => !e.name.startsWith("data:")).length,
      viewport: innerWidth,
      scrollWidth: document.documentElement.scrollWidth,
      honestScrollWidth,
      overflowing,
      matrixRows: document.querySelectorAll("#matrix tbody tr.matrix-row").length,
      initialVisible,
      searchVisible,
      visA, visB, visC,
      resetVisible,
      branchVisible,
      branchReset,
      partVisible,
      partReset,
      tierNums,
      aTableRows: document.querySelectorAll("#a-evidence tbody tr").length,
      branchRows: document.querySelectorAll("#branch-summary tbody tr").length,
      sourceRows: document.querySelectorAll("#sources tbody tr").length,
      formPartRows: document.querySelectorAll("#form-parts tbody tr").length,
      formItemRows: document.querySelectorAll("#form-items tbody tr").length,
      findings: document.querySelectorAll(".finding").length,
      pilotCards: document.querySelectorAll(".pilot-card").length,
      priorityRows: document.querySelectorAll("#priorities tbody tr").length,
      dimRows: document.querySelectorAll("#dims tbody tr").length,
      ratioRows: document.querySelectorAll("#ratios tbody tr").length,
      pbRows: document.querySelectorAll("#pb-measures tbody tr").length,
      expected
    };
  }, {
    rows: expectedRows, a: expectedA, b: expectedB, c: expectedC,
    aEvidence: expectedAevidence, branchRows: expectedBranchRows, sources: expectedSources,
    formParts: expectedFormParts, formItems: expectedFormItems,
    findings: expectedFindings, pilots: expectedPilots, priorities: expectedPriorities,
    branchZhoucheng: expectedBranchZhoucheng, partHead: expectedPartHead
  }));
}
const report = { task: task.name, checks };
const bad = checks.some((c) =>
  c.onLine || c.images !== 0 || c.embedded !== 0 || c.decoded !== 0 || c.externalLinks !== 0 || c.externalResources !== 0 ||
  c.viewport !== (c === checks[0] ? 1280 : 390) || c.scrollWidth > c.viewport ||
  c.honestScrollWidth > c.viewport || c.overflowing.length !== 0 ||
  c.matrixRows !== c.expected.rows || c.initialVisible !== c.expected.rows ||
  c.searchVisible <= 0 || c.searchVisible >= c.expected.rows ||
  c.visA !== c.expected.a || c.visB !== c.expected.b || c.visC !== c.expected.c || c.resetVisible !== c.expected.rows ||
  c.branchVisible !== c.expected.branchZhoucheng || c.branchReset !== c.expected.rows ||
  c.partVisible !== c.expected.partHead || c.partReset !== c.expected.rows ||
  c.tierNums[0] !== c.expected.a || c.tierNums[1] !== c.expected.b || c.tierNums[2] !== c.expected.c ||
  c.aTableRows !== c.expected.aEvidence || c.branchRows !== c.expected.branchRows ||
  c.sourceRows !== c.expected.sources || c.formPartRows !== c.expected.formParts || c.formItemRows !== c.expected.formItems ||
  c.findings !== c.expected.findings || c.pilotCards !== c.expected.pilots || c.priorityRows !== c.expected.priorities);
if (bad) throw new Error("Offline readiness report failed: " + JSON.stringify(report));
report.passed = true;
report.failedReasons = [];
await fs.writeFile(qaPath, JSON.stringify(report, null, 2) + "\n");
