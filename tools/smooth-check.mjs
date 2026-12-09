// Walk the page in small even scroll steps and measure how much the picture
// changes per step. A smooth flight changes by a similar amount every step;
// a rough join shows up as a spike.
//   node tools/smooth-check.mjs [width] [height] [outdir]
import { chromium } from "playwright-core";
import fs from "node:fs";

const [W = 1440, H = 900, OUT = "lab/smooth"] = process.argv.slice(2);
const browser = await chromium.launch({ executablePath: "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" });
const page = await browser.newPage({ viewport: { width: +W, height: +H }, deviceScaleFactor: 1 });
await page.goto("http://localhost:4500/", { waitUntil: "load" });
await page.evaluate(() => Promise.all([...document.images].map((i) => i.decode().catch(() => {}))));
await page.waitForTimeout(600);
fs.mkdirSync(OUT, { recursive: true });

const max = await page.evaluate(() => document.scrollingElement.scrollHeight - innerHeight);
const N = 132;
const diffs = [];
let prev = null;
for (let i = 0; i <= N; i++) {
  const y = Math.round((max * i) / N);
  await page.evaluate((y) => scrollTo({ top: y, behavior: "instant" }), y);
  await page.waitForTimeout(950); // let the eased camera settle
  const buf = await page.screenshot({ type: "jpeg", quality: 70, clip: { x: 0, y: 0, width: +W, height: +H }, scale: "css" });
  const d = await page.evaluate(async ({ b64, prev }) => {
    const load = (s) => new Promise((r) => { const im = new Image(); im.onload = () => r(im); im.src = "data:image/jpeg;base64," + s; });
    const c = document.createElement("canvas"); c.width = 160; c.height = 100; const g = c.getContext("2d", { willReadFrequently: true });
    g.drawImage(await load(b64), 0, 0, 160, 100); const a = g.getImageData(0, 0, 160, 100).data;
    if (!prev) return { sig: Array.from(a) , diff: 0 };
    let s = 0; for (let k = 0; k < a.length; k += 4) s += Math.abs(a[k] - prev[k]) + Math.abs(a[k + 1] - prev[k + 1]) + Math.abs(a[k + 2] - prev[k + 2]);
    return { sig: Array.from(a), diff: s / (a.length / 4) / 3 };
  }, { b64: buf.toString("base64"), prev });
  prev = d.sig;
  const D = await page.evaluate(() => { const r = getComputedStyle(document.documentElement); return +(r.getPropertyValue("--sc-seg")) + +(r.getPropertyValue("--sc-segp")); });
  diffs.push({ i, y, seg: D.toFixed(2), diff: +d.diff.toFixed(2) });
  if (i % 11 === 0) fs.writeFileSync(`${OUT}/${String(i).padStart(3, "0")}.jpg`, buf);
}
fs.writeFileSync(`${OUT}/diffs.json`, JSON.stringify(diffs));
const vals = diffs.slice(1).map((d) => d.diff);
const med = [...vals].sort((a, b) => a - b)[vals.length >> 1];
console.log("median change per step", med.toFixed(2), " max", Math.max(...vals).toFixed(2));
const spikes = diffs.filter((d) => d.i > 0 && d.diff > med * 2.5);
console.log(spikes.length ? "spikes (> 2.5x median):\n  " + spikes.map((s) => `step ${s.i} leg~${s.seg} diff ${s.diff}`).join("\n  ") : "no spikes");
await browser.close();
