// 第七批小红书笔记详情读取：从 queue.txt 取当前 note id（可带 token），只读不互动。
const fs = await import('node:fs/promises');
const BASE = '/Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot/build/jinhua-branch/batch-07-social';
const qi = Number((await fs.readFile(BASE + '/qidx.txt', 'utf8')).trim());
const lines = (await fs.readFile(BASE + '/queue.txt', 'utf8')).trim().split('\n');
const [nid, tokenHref] = lines[qi].split('\t');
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
const target = tokenHref && tokenHref.startsWith('http')
  ? tokenHref.replace('/search_result/', '/explore/')
  : 'https://www.xiaohongshu.com/explore/' + nid;
await page.goto(target, { timeout: 45000, waitUntil: 'domcontentloaded' });
await page.waitForTimeout(6000);

const data = await page.evaluate(() => {
  const q = (s) => document.querySelector(s)?.textContent?.replace(/\s+/g, ' ').trim() || '';
  const wall = /扫码登录|打开小红书.*扫码|验证码/.test(document.body.innerText);
  const title = q('#detail-title') || q('.title') || q('meta[property="og:title"]');
  const desc = q('#detail-desc') || q('.desc') || q('.note-text') || '';
  const author = q('.author-wrapper .username, .username, .author .name');
  const date = q('.date, .bottom-container .date');
  const likes = q('.like-wrapper .count, .engage-bar-style .count');
  const loc = [...document.querySelectorAll('.location, .location-container, a[href*="search_result"]')]
    .map((e) => e.textContent.replace(/\s+/g, ' ').trim()).filter(Boolean).slice(0, 5);
  const tags = [...document.querySelectorAll('a[href*="search_result"], .tag, #detail-desc a')]
    .map((e) => e.textContent.replace(/\s+/g, ' ').trim()).filter((t) => t.startsWith('#')).slice(0, 20);
  const comments = [...document.querySelectorAll('.comment-item, .parent-comment')].slice(0, 20).map((c) =>
    (c.querySelector('.name')?.textContent || '') + ': ' + (c.querySelector('.note-text, .content')?.textContent || '').replace(/\s+/g, ' ').trim());
  const imgs = [...document.querySelectorAll('.media-container img, .swiper-slide img, .note-image img')]
    .map((i) => ({ src: i.src, w: i.naturalWidth, h: i.naturalHeight, alt: i.alt }));
  const video = !!document.querySelector('.player-container, video');
  return { wall, url: location.href, title, desc: desc.slice(0, 3000), author, date, likes, loc, tags, comments, imgs, video, bodyHead: document.body.innerText.replace(/\s+/g, ' ').slice(0, 300) };
});

const shot = await page.screenshot({ path: BASE + '/note-' + nid + '.png' });
await fs.writeFile(BASE + '/note-' + nid + '.json', JSON.stringify({ nid, ...data, shot }, null, 1));
console.log(JSON.stringify({ nid, wall: data.wall, title: data.title, author: data.author, date: data.date, video: data.video, nImg: data.imgs.length, nComment: data.comments.length, loc: data.loc, descHead: data.desc.slice(0, 120) }));
