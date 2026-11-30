// Generic multi-viewport route capture for the qa-human-reviewer skill (scripts/capture.mjs).
// Copy into the frontend workspace (e.g. frontend/.audit/) so it can import the project's @playwright/test.
//
// Env:
//   APP_URL        frontend base URL            (default http://localhost:5174)
//   API_URL        API base URL                 (default = APP_URL)
//   OUT_DIR        output directory             (default audit-screens/before)
//   ROUTES         comma-separated route paths  (default "/")
//   STORAGE_STATE  path to Playwright storageState JSON for authenticated pages
//   VIEWPORTS      comma-separated name:widthxheight (default 320/414/820/1366/1800)
//   API_CAPTURE    comma-separated "file=/path" API endpoints to save as JSON into OUT_DIR
//   SETTLE_MS      extra wait after networkidle per page (default 1200)
import { chromium } from "@playwright/test";
import fs from "node:fs";

const APP = process.env.APP_URL ?? "http://localhost:5174";
const API = process.env.API_URL ?? APP;
const OUT = process.env.OUT_DIR ?? "audit-screens/before";
const SETTLE = Number(process.env.SETTLE_MS ?? 1200);
const ROUTES = (process.env.ROUTES ?? "/").split(",").filter(Boolean);
const VIEWPORTS = (process.env.VIEWPORTS ?? "320:320x640,414:414x800,820:820x1100,1366:1366x800,1800:1800x1000")
  .split(",").map((v) => { const [name, wh] = v.split(":"); const [w, h] = wh.split("x").map(Number); return { name, width: w, height: h }; });
const API_CAPTURE = (process.env.API_CAPTURE ?? "").split(",").filter(Boolean)
  .map((p) => { const [file, path] = p.split("="); return [file.trim(), path.trim()]; });

fs.mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch();
const ctx = await browser.newContext({
  viewport: { width: 1366, height: 800 },
  ...(process.env.STORAGE_STATE ? { storageState: process.env.STORAGE_STATE } : {}),
});
const page = await ctx.newPage();
const consoleErrors = [];
const failedRequests = [];
page.on("console", (m) => m.type() === "error" && consoleErrors.push(`${page.url()} :: ${m.text()}`));
page.on("response", (r) => r.status() >= 400 && failedRequests.push(`${r.status()} ${r.request().method()} ${r.url()}`));

// Optional API response snapshots (run inside the app origin so cookies/CSRF carry over).
for (const [file, path] of API_CAPTURE) {
  const res = await ctx.request.get(API + path).catch(() => null);
  const body = res ? await res.text() : "null";
  try { fs.writeFileSync(`${OUT}/${file}.json`, JSON.stringify(JSON.parse(body), null, 2)); }
  catch { fs.writeFileSync(`${OUT}/${file}.json`, body); }
}

const report = [];
for (const vp of VIEWPORTS) {
  await page.setViewportSize({ width: vp.width, height: vp.height });
  for (const route of ROUTES) {
    consoleErrors.length = 0;
    await page.goto(APP + route, { waitUntil: "networkidle" }).catch(() => {});
    await page.waitForTimeout(SETTLE);
    const o = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth }));
    const slug = route.split(/[?#]/)[0].replace(/\//g, "_") || "_root";
    await page.screenshot({ path: `${OUT}/${slug}__${vp.name}.png`, fullPage: true });
    report.push({ route, vp: vp.name, overflow: o.sw > o.cw + 1 ? `OVERFLOW ${o.sw}>${o.cw}` : "ok", url: page.url().replace(APP, ""), consoleErrors: [...consoleErrors] });
  }
}
fs.writeFileSync(`${OUT}/report.json`, JSON.stringify({ report, failedRequests }, null, 2));
console.log(JSON.stringify(report.filter((r) => r.overflow !== "ok" || r.consoleErrors.length || r.url !== r.route), null, 1));
console.log("failed requests:", failedRequests.slice(0, 20));
await browser.close();
