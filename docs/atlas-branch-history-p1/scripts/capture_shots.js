// p1 来源页面截图复采脚本（ego-browser nodejs stdin）。
// capture_shots.sh 会把 __OUT_DIR__ 替换为 build/atlas-branch-history-p1-shots 的绝对路径。
const fs = await import("node:fs/promises");
const outDir = __OUT_DIR__;
await fs.mkdir(outDir, { recursive: true });
const task = await createTaskSpace("bhp1-shots-capture");
const page = task.page("p1");
await page.cdp("Emulation.setDeviceMetricsOverride", { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });
const D = "https://www.yndali.gov.cn/dlsrmzf/c103383/pc/content/1981555781886119936/content_1981555781886119936.html";
const shots = [
  { id: "shot_xuzhi_tiyao", url: "https://www.shidianguji.com/mid-page/7570463412632420378", find: "鹤庆府志二十六卷" },
  { id: "shot_yitongzhi_jianchuan", url: "https://zh.wikisource.org/w/index.php?title=Page:Sibu_Congkan_Xubian280-%E7%A9%86%E5%BD%B0%E9%98%BF-%E5%98%89%E6%85%B6%E9%87%8D%E4%BF%AE%E4%B8%80%E7%B5%B1%E5%BF%97-200-182.djvu/15&action=render", find: "衣同漢制" },
  { id: "shot_tongzhi30_yn", url: "https://www.shidianguji.com/book/NLG312001084576/chapter/1ligholg1gxs6", find: "云南县志：土旷民贫" },
  { id: "shot_tongzhi30_mh", url: "https://www.shidianguji.com/book/NLG312001084576/chapter/1ligholg1gxs6", find: "其山谷群夷，男妇以青布蒙首" },
  { id: "shot_gujin1508_mh", url: "https://zh.wikisource.org/w/index.php?title=%E6%AC%BD%E5%AE%9A%E5%8F%A4%E4%BB%8A%E5%9C%96%E6%9B%B8%E9%9B%86%E6%88%90/%E6%96%B9%E8%BC%BF%E5%BD%99%E7%B7%A8/%E8%81%B7%E6%96%B9%E5%85%B8/%E7%AC%AC1508%E5%8D%B7&action=render", find: "青布蒙首" },
  { id: "shot_dalicity_duoceng", url: D, find: "多层头巾。流行于剑川三河" },
  { id: "shot_dalicity_piaodai", url: D, find: "带端呈扁矛形" },
  { id: "shot_dalibwg_kaiplanyu", url: "http://www.dlzbwg.cn/getArticle.go?genre=%e5%b1%95%e8%a7%88&key=%e6%96%b0%e5%b1%95%e9%a2%84%e5%91%8a&id=65", find: "云龙关坪女服" },
  { id: "shot_dalibwg_ezhou", url: "http://www.dlzbwg.cn/getArticle.go?genre=%e5%b1%95%e8%a7%88&key=%e6%96%b0%e5%b1%95%e9%a2%84%e5%91%8a&id=37", find: "70余件" },
  { id: "shot_yunnan_baoding2025", url: "https://m.yunnan.cn/system/2025/08/27/033610316.shtml", find: "共展出白族服饰26件（套）" },
  { id: "shot_cnki_fenghuang", url: "https://mall.cnki.net/reference/R2006050720000913.html", find: "两瓣鱼尾形" },
  { id: "shot_eryuan_fenghuang", url: "http://www.eryuan.gov.cn/eyxrmzf/c102744/pc/content/1988831137840074752/content_1988831137840074752.html", find: "由两片鱼尾形" },
  { id: "shot_zjw_eryuan_color", url: "https://www.zjw.cn/info-214885.html", find: "邓川镇、右所镇服饰色彩较为明丽" },
  { id: "shot_yndaily_nujiang", url: "https://yndaily.yunnan.cn/html/2026/20261029/20261029_006/20261029_006_02.html", find: "这套服饰来自怒江边" },
  { id: "shot_dianzhong_suoji", url: "https://www.shidianguji.com/mid-page/7697387913379102758", find: "杂用古宗么些之制" },
  { id: "shot_shizhiku_xiangyun", url: "https://shizhiku.com/p/detail/wpc8bf2c308e/", find: "少女勒箍帽" },
  { id: "shot_shizhiku_yunlong", url: "https://shizhiku.com/p/detail/wpb8614c395a/", find: "第四编 民族宗教" },
  { id: "shot_ynmuseum_beibei", url: "http://kjt.ynmuseum.org/html/ethnic/2020/2/25/1ddd934f-5751-41ba-8718-768f24def7a5.html", find: "白族绣花背被" }
];
for (const s of shots) {
  try {
    await page.goto(s.url, { waitUntil: "domcontentloaded", timeout: 45000 }).catch(()=>{});
    await page.waitForFunction((txt) => (document.body.innerText || "").includes(txt), s.find, { timeout: 12000 }).catch(()=>{});
    await page.evaluate((txt) => {
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      let n;
      while ((n = walker.nextNode())) {
        if ((n.textContent || "").includes(txt)) {
          const el = n.parentElement;
          if (el) {
            const r = el.getBoundingClientRect();
            const y = Math.max(0, r.top + document.documentElement.scrollTop - 220);
            document.documentElement.scrollTop = y;
            document.body.scrollTop = y;
            break;
          }
        }
      }
    }, s.find).catch(()=>{});
    await new Promise(r => setTimeout(r, 900));
    await page.screenshot({ path: `${outDir}/${s.id}.png` });
    console.log("OK", s.id);
  } catch (e) {
    console.log("FAIL", s.id, String(e).slice(0, 120));
  }
}
// 说明：BIFT 404/维护页、大理文旅、中国文物网、中国妇女儿童博物馆页因浏览器 ERR_BLOCKED/TIMED_OUT，
// 由 capture_shots.sh 用 curl 抓取公开 HTML 后离线渲染截图；康熙原刻與桂林展板为公共原图下载压缩。
await task.finish({ keep: [] });
