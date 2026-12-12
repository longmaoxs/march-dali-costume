// 第七批小红书登录态搜索：读 keywords.json + idx.txt，滚动加载，卡片落盘。仅浏览零互动。
const fs = await import('node:fs/promises');
const BASE = '/Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot/build/jinhua-branch/batch-07-social';
const idx = Number((await fs.readFile(BASE + '/idx.txt', 'utf8')).trim());
const { keywords } = JSON.parse(await fs.readFile(BASE + '/keywords.json', 'utf8'));
const kw = keywords[idx];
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
const url = 'https://www.xiaohongshu.com/search_result?keyword=' + encodeURIComponent(kw) + '&source=web_search_result_notes';
await page.goto(url, { timeout: 45000, waitUntil: 'domcontentloaded' });
await page.waitForTimeout(6000);

for (let i = 0; i < 5; i++) {
  await page.mouse.wheel(0, 1800, { label: 'scroll search results' });
  await page.waitForTimeout(2200);
}
await page.waitForTimeout(1500);

const data = await page.evaluate(() => {
  const seen = new Map();
  document.querySelectorAll('section.note-item').forEach((el) => {
    const a = el.querySelector('a.cover[href*="/search_result/"], a[href*="/explore/"]');
    if (!a) return;
    const m = a.href.match(/(?:explore|search_result)\/([0-9a-f]+)/);
    if (!m) return;
    const id = m[1];
    const title = (el.querySelector('.title, a.title span, .footer .title')?.textContent || '').replace(/\s+/g, ' ').trim();
    const author = (el.querySelector('.author .name, .name')?.textContent || '').trim();
    const like = (el.querySelector('.like-wrapper .count, span.count')?.textContent || '').trim();
    const tokenHref = [...el.querySelectorAll('a')].map((x) => x.href).find((h) => h.includes('xsec_token')) || '';
    if (!seen.has(id)) seen.set(id, { id, title, author, like, href: a.href, tokenHref });
  });
  const wall = /扫码登录|打开小红书.*扫码/.test(document.body.innerText);
  return { wall, cards: [...seen.values()] };
});

const out = { keyword: kw, url, observedAt: new Date().toISOString(), wall: data.wall, n: data.cards.length, cards: data.cards };
await fs.writeFile(BASE + '/search-' + String(idx).padStart(2, '0') + '.json', JSON.stringify(out, null, 1));
console.log(JSON.stringify({ keyword: kw, wall: data.wall, n: data.cards.length }));
