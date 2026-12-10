// 在图片搜索结果页运行（浏览器控制台 / 浏览器工具的脚本执行），返回图片直链数组。
// 用法：把整段粘进页面执行，返回值即 JSON 数组；再交给 collect_images.py --json 落库。
(() => {
  const urls = new Set();
  // Bing：结果卡片带 m 属性，里面是 JSON，含 murl
  document.querySelectorAll('a.iusc').forEach(a => {
    try { const m = JSON.parse(a.getAttribute('m') || '{}'); if (m.murl) urls.add(m.murl); } catch (e) {}
  });
  // 通用兜底：大图 img、data-src、背景图
  document.querySelectorAll('img').forEach(img => {
    const src = img.getAttribute('data-src') || img.getAttribute('src') || '';
    if (/^https?:/.test(src) && !/logo|icon|sprite|\.svg/i.test(src)) urls.add(src);
  });
  document.querySelectorAll('[style*="background-image"]').forEach(el => {
    const m = /url\(["']?(https?:\/\/[^"')]+)/.exec(el.getAttribute('style') || '');
    if (m) urls.add(m[1]);
  });
  return JSON.stringify([...urls]);
})();
