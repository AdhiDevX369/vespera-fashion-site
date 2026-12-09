#!/usr/bin/env node
// Generate or edit an image with an OpenRouter image model.
//   node or-image.mjs "<prompt>" out.png [--ref in.png] [--ar 16:9] [--size 2K] [--model id]
// The key is read from OPENROUTER_API_KEY or the nearest .env walking up.
import fs from "node:fs";
import path from "node:path";

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); if (i < 0) return d; const v = args[i + 1]; args.splice(i, 2); return v; };
const refs = []; let r; while ((r = opt("--ref", null))) refs.push(r);
const ar = opt("--ar", "16:9");
const size = opt("--size", "2K");
const model = opt("--model", "google/gemini-nano-banana-3");
const [prompt, out] = args;
if (!prompt || !out) { console.error("usage: or-image.mjs <prompt> <out.png> [--ref img] [--ar 16:9] [--size 2K]"); process.exit(2); }

function key() {
  if (process.env.OPENROUTER_API_KEY) return process.env.OPENROUTER_API_KEY;
  let d = process.cwd();
  for (;;) {
    const f = path.join(d, ".env");
    if (fs.existsSync(f)) { const m = fs.readFileSync(f, "utf8").match(/^OPENROUTER_API_KEY=(.+)$/m); if (m) return m[1].trim(); }
    const up = path.dirname(d); if (up === d) break; d = up;
  }
  throw new Error("OPENROUTER_API_KEY not found");
}

const content = [{ type: "text", text: prompt }];
for (const f of refs) content.push({ type: "image_url", image_url: { url: `data:image/png;base64,${fs.readFileSync(f).toString("base64")}` } });

const res = await fetch("https://openrouter.ai/api/v1/chat/completions", {
  method: "POST",
  headers: { Authorization: `Bearer ${key()}`, "Content-Type": "application/json" },
  body: JSON.stringify({ model, modalities: ["image", "text"], messages: [{ role: "user", content }], image_config: { aspect_ratio: ar, image_size: size }, usage: { include: true } }),
});
const j = await res.json();
if (!res.ok) { console.error(JSON.stringify(j).slice(0, 800)); process.exit(1); }
const img = j.choices?.[0]?.message?.images?.[0]?.image_url?.url;
if (!img) { console.error("no image:", JSON.stringify(j).slice(0, 800)); process.exit(1); }
fs.mkdirSync(path.dirname(out), { recursive: true });
fs.writeFileSync(out, Buffer.from(img.split(",")[1], "base64"));
console.log(out, "cost $" + (j.usage?.cost ?? "?"));
