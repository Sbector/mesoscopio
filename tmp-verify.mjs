import { chromium } from "playwright";

const BASE = process.env.BASE_URL || "http://127.0.0.1:4331";
const EDGE = "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe";

const browser = await chromium.launch({
  executablePath: EDGE,
  headless: true,
  args: [
    "--no-sandbox",
    "--disable-gpu-sandbox",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--ignore-gpu-blocklist",
  ],
});

async function run(name, viewport, points) {
  const context = await browser.newContext({ viewport, deviceScaleFactor: 1 });
  const page = await context.newPage();
  const logs = [];
  page.on("console", (m) => {
    if (m.type() === "error" || m.type() === "warning") logs.push(`${m.type()}: ${m.text()}`);
  });
  page.on("pageerror", (e) => logs.push(`pageerror: ${e.message}`));
  page.on("requestfailed", (r) => logs.push(`reqfailed: ${r.url()} ${r.failure()?.errorText}`));

  await page.goto(`${BASE}/?debug=1`, { waitUntil: "networkidle", timeout: 60000 });
  try {
    await page.waitForFunction(
      () => document.querySelector('[aria-live="polite"]')?.getAttribute("aria-hidden") === "true",
      { timeout: 60000 }
    );
  } catch (e) {
    logs.push(`wait-ready timeout: ${e.message}`);
  }
  await page.waitForTimeout(500);
  console.log(name, "canvas count", await page.locator("canvas").count());
  console.log(name, "metrics", await page.evaluate(() => {
    const scroller = document.querySelector(".overflow-y-auto");
    const section = document.querySelector("section[aria-label]");
    const stage = section?.firstElementChild;
    const canvas = document.querySelector("canvas");
    return {
      scrollerH: scroller?.clientHeight,
      scrollerSH: scroller?.scrollHeight,
      sectionH: section?.offsetHeight,
      stageH: stage?.offsetHeight,
      canvas: canvas ? [canvas.width, canvas.height] : null,
    };
  }));

  for (const p of points) {
    await page.evaluate((p) => {
      const scroller = document.querySelector(".overflow-y-auto");
      const section = document.querySelector("section[aria-label]");
      const travel = section.offsetHeight - scroller.clientHeight;
      scroller.scrollTop = p * travel;
    }, p);
    await page.waitForTimeout(900);
    const info = await page.evaluate(() => {
      const hud = document.querySelector('[aria-hidden="false"].z-30');
      const active = document.querySelector('article[aria-hidden="false"] h2');
      const dbg = [...document.querySelectorAll("div")].find((d) => d.textContent?.startsWith("cam:"));
      return {
        title: active?.textContent?.trim(),
        dbg: dbg?.textContent?.replace(/\s+/g, " ").trim(),
        scrollTop: document.querySelector(".overflow-y-auto")?.scrollTop,
      };
    });
    console.log(name, "p", p, info);
    await page.screenshot({ path: `tmp-verify-${name}-${String(Math.round(p * 100)).padStart(3, "0")}.png` });
  }

  // scroll back to top to test reverse
  await page.evaluate(() => {
    document.querySelector(".overflow-y-auto").scrollTop = 0;
  });
  await page.waitForTimeout(1200);
  console.log(name, "back top", await page.evaluate(() => {
    const active = document.querySelector('article[aria-hidden="false"] h2');
    const dbg = [...document.querySelectorAll("div")].find((d) => d.textContent?.startsWith("cam:"));
    return { title: active?.textContent?.trim(), dbg: dbg?.textContent?.replace(/\s+/g, " ").trim() };
  }));
  console.log(name, "LOGS:", logs.slice(0, 30));
  await context.close();
}

await run("desktop", { width: 1440, height: 900 }, [0, 0.09, 0.16, 0.28, 0.45, 0.68, 0.9, 1]);
await run("mobile", { width: 390, height: 844 }, [0, 0.16, 0.45, 0.68, 1]);

await browser.close();
