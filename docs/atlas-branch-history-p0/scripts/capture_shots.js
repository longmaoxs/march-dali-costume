// 来源页面截图复采脚本（ego-browser nodejs stdin）。
// capture_shots.sh 会把 __OUT_DIR__ 替换为 build/atlas-branch-history-p0-shots 的绝对路径。
const fs = await import("node:fs/promises");
const outDir = __OUT_DIR__;
await fs.mkdir(outDir, { recursive: true });
const task = await createTaskSpace("bhp0-shots-capture");
const page = task.page("p1");
await page.cdp("Emulation.setDeviceMetricsOverride", { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });
const D = "https://www.dali.gov.cn/dlzrmzf/c100008/pc/content/1968886760053248000/content_1968886760053248000.html";
const K = "https://www.kunming.cn/news/c/2020-06-09/12968995.shtml";
const shots = [
  { id: "shot_lanping", url: "http://xueshu.qikan.com.cn/preview/1/123/1129555", find: "一、兰坪县拉玛人的服饰艺术" },
  { id: "shot_km2020_top", url: K, find: "周城白族新娘、新郎服" },
  { id: "shot_km2020_haidong", url: K, find: "海东老年赶会服" },
  { id: "shot_km2020_raosanling", url: K, find: "白族绕三灵服装" },
  { id: "shot_km2020_laping", url: K, find: "洱源腊坪白族新娘服" },
  { id: "shot_km2020_jinhua", url: K, find: "剑川金华白族新娘服" },
  { id: "shot_km2020_diannan", url: K, find: "鹤庆甸南白族新娘服" },
  { id: "shot_km2020_binchuan", url: K, find: "宾川白族新娘服" },
  { id: "shot_km2020_daliba", url: K, find: "大理坝区金花服" },
  { id: "shot_km2020_shangguan", url: K, find: "上关鱼尾帽金花服" },
  { id: "shot_daligov_top", url: D, find: "以大理市为主要代表的洱滨区白族服饰" },
  { id: "shot_daligov_sanhe", url: D, find: "如剑川三河白族少女服" },
  { id: "shot_daligov_diannan", url: D, find: "还有饰繁多彩的鹤庆甸南新娘服" },
  { id: "shot_daligov_south", url: D, find: "以太邑、云龙、洱源为主要代表的山区白族服饰" },
  { id: "shot_ynmuseum", url: "http://manage.ynmuseum.org/detail/1369.html", find: "白族女子套装" },
  { id: "shot_gujin", url: "https://zh.wikisource.org/w/index.php?title=Page:Gujin_Tushu_Jicheng,_Volume_179_(1700-1725).djvu/76&action=render", find: "婦帽三尖帽" },
  { id: "shot_zhengde", url: "https://zh.wikisource.org/w/index.php?title=Page:SSID-12344527_%E5%A4%A9%E4%B8%80%E9%96%A3%E8%97%8F%E6%98%8E%E4%BB%A3%E6%96%B9%E5%BF%97%E9%81%B8%E5%88%8A%E7%BA%8C%E7%B7%A8-70-%E6%AD%A3%E5%BE%B7%E9%9B%B2%E5%8D%97%E5%BF%97-1.pdf/171&action=render", find: "服色" },
  { id: "shot_tongzhi30", url: "https://www.shidianguji.com/book/NLG312001084576/chapter/1ligholg1gxs6", find: "婦帽三尖" },
  { id: "shot_dengchuan", url: "https://www.shidianguji.com/book/NLG312001079902/chapter/1ljyad6bdih3j", find: "尺布片縑" },
  { id: "shot_gongtu", url: "https://www.shidianguji.com/mid-page/7554505811344588850", find: "风俗衣食悉仿齐民" },
  { id: "shot_dali_xianzhi6", url: "https://www.shidianguji.com/mid-page/7645424164601954354", find: "周城至阁洞榜" },
  { id: "shot_dali_xianzhi3", url: "https://www.shidianguji.com/mid-page/7645424164601397298", find: "女镶边衣" },
  { id: "shot_silkmuseum", url: "https://www.chinasilkmuseum.com/yg/info_13.aspx?itemid=27613", find: "杨氏启礼族谱序" },
  { id: "shot_dalibaizu", url: "https://www.dalibaizu.com/thread-1792-1-3.html", find: "鹤庆白族妇女的服装可以根据区域" },
  { id: "shot_lijiang", url: "https://www.lijiang.cn/article/9903604.html", find: "当地传统白族妇女服饰包括" }
];
for (const s of shots) {
  try {
    await page.goto(s.url, { waitUntil: "domcontentloaded", timeout: 60000 }).catch(()=>{});
    await page.waitForFunction((txt) => (document.body.innerText || "").includes(txt), s.find, { timeout: 15000 }).catch(()=>{});
    const found = await page.evaluate((txt) => {
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      let n;
      while ((n = walker.nextNode())) {
        if ((n.textContent || "").includes(txt)) {
          const el = n.parentElement;
          if (el) { el.scrollIntoView({ block: "start" }); window.scrollBy(0, -100); return true; }
        }
      }
      return false;
    }, s.find).catch(()=>false);
    await new Promise(r => setTimeout(r, 900));
    await page.screenshot({ path: `${outDir}/${s.id}.png` });
    console.log("OK", s.id, "found=" + found);
  } catch (e) {
    console.log("FAIL", s.id, String(e).slice(0, 120));
  }
}
await task.finish({ keep: [] });
