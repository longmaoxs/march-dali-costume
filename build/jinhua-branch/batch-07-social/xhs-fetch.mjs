// 第七批：在浏览器上下文内下载已公开显示的笔记图（page.fetch，仅 GET 公开图）。
const fs = await import('node:fs/promises');
const BASE = '/Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot/build/jinhua-branch/batch-07-social';
const nid = (await fs.readFile(BASE + '/fetch-id.txt', 'utf8')).trim();
const doc = JSON.parse(await fs.readFile(BASE + '/note-' + nid + '.json', 'utf8'));
const seen = new Set();
const urls = [];
for (const im of doc.imgs || []) {
  if (im.src && !seen.has(im.src)) { seen.add(im.src); urls.push(im.src); }
}
const dir = BASE + '/imgs/' + nid;
await fs.mkdir(dir, { recursive: true });
async function getPage() {
  const entry = (await listTaskSpaces()).find((s) => s.id === 11);
  if (entry && entry.ownership === 'agentDelegatedToUser') {
    await takeOverTaskSpace(11);
  } else if (entry && entry.ownership !== 'agent') {
    await claimTaskSpace(11);
  }
  const task = await taskSpace(11);
  let page = (await task.pages())[0];
  if (!page) {
    const tabs = await task.tabs();
    page = await task.adopt(tabs[0].page);
  }
  return { task, page };
}

const { task, page } = await getPage();
const manifest = [];
for (let i = 0; i < urls.length; i++) {
  const ext = urls[i].includes('webp') ? 'webp' : 'jpg';
  const fp = dir + '/' + String(i).padStart(2, '0') + '.' + ext;
  try {
    await page.fetch(urls[i], { saveAs: fp });
    const st = await fs.stat(fp);
    manifest.push({ i, fp, bytes: st.size, url: urls[i] });
  } catch (e) {
    manifest.push({ i, error: String(e).slice(0, 160), url: urls[i] });
  }
}
await fs.writeFile(dir + '/manifest.json', JSON.stringify(manifest, null, 1));
const ok = manifest.filter((m) => m.bytes > 0).length;
console.log(JSON.stringify({ nid, total: urls.length, downloaded: ok }));
