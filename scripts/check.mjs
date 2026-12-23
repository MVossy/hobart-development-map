// Checks the data and the built app without a browser. Run after `npm run build`.
import { readFileSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const fail = (m) => { console.error("FAIL: " + m); process.exitCode = 1; };
const data = JSON.parse(readFileSync(join(root, "src", "data", "properties.json"), "utf8"));
const manifest = JSON.parse(readFileSync(join(root, "reports", "manifest.json"), "utf8"));
const TYPES = ["units", "townhouse", "subdivision", "other"], GRADES = ["A", "B", "C", "U"];

// 1. property data
const ids = new Set();
for (const p of data.properties) {
  const where = `property ${p.id || "(no id)"}`;
  if (!p.id || ids.has(p.id)) fail(`${where}: missing or duplicate id`);
  ids.add(p.id);
  for (const k of ["address", "suburb", "council", "price", "listed", "why"]) if (!p[k]) fail(`${where}: missing ${k}`);
  if (!TYPES.includes(p.type)) fail(`${where}: type "${p.type}" is not one of ${TYPES}`);
  if (!GRADES.includes(p.grade)) fail(`${where}: grade "${p.grade}" is not one of ${GRADES}`);
  if (p.url && !/^https?:\/\//.test(p.url)) fail(`${where}: url must start with http(s)://`);
  // greater Hobart bounding box: catches swapped or mistyped coordinates
  if (!(p.lat < -42.4 && p.lat > -43.3 && p.lng > 146.9 && p.lng < 147.9)) fail(`${where}: lat/lng ${p.lat}, ${p.lng} is outside greater Hobart`);
  if (!manifest[p.id]) fail(`${where}: no feasibility statement in reports/manifest.json`);
}
for (const [id, file] of Object.entries(manifest)) {
  if (!ids.has(id)) fail(`reports/manifest.json lists ${id}, which is not a property`);
  if (!existsSync(join(root, "reports", file))) fail(`reports/${file} is missing`);
  else if (!readFileSync(join(root, "reports", file), "utf8").includes("<body>")) fail(`reports/${file} has no <body> for the print bar`);
}

// 2. built file
const outPath = join(root, "dist", "Hobart-Development-Map.html");
if (!existsSync(outPath)) { fail("dist/Hobart-Development-Map.html not found; run `npm run build`"); process.exit(1); }
const html = readFileSync(outPath, "utf8");
if (/\/\*__[A-Z_]+__\*\//.test(html)) fail("built file still contains an unfilled /*__MARKER__*/");
if (/unpkg\.com|cdn\./.test(html.replace(/https:\/\/[^"' ]*cdn[^"' ]*\.png/g, ""))) fail("built file references a CDN; Leaflet should be inlined");
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
if (scripts.length !== 3) fail(`expected 3 inline scripts, found ${scripts.length}`);

// 3. run the app's own script against a minimal page (no Leaflet, so the no-map path is exercised)
const els = {};
const mk = () => ({ style: {}, classList: { add() {}, remove() {} }, children: [], appendChild(c) { this.children.push(c); }, addEventListener() {},
  set innerHTML(v) { this._h = v; this.children = []; }, get innerHTML() { return this._h || ""; }, value: "", textContent: "" });
let click, opened = null;
const store = {};
const sandbox = {
  document: { getElementById: (id) => els[id] || (els[id] = mk()), createElement: mk, querySelectorAll: () => [], addEventListener: (t, f) => { if (t === "click") click = f; } },
  localStorage: { getItem: (k) => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); }, removeItem: (k) => { delete store[k]; } },
  URL: { createObjectURL: (b) => "blob:test/" + b.size }, Blob, console, JSON, Date, Math, parseFloat, isFinite, isNaN, encodeURIComponent, String, Object, Array,
};
sandbox.window = sandbox;
sandbox.open = (u) => { opened = u; return {}; };
vm.createContext(sandbox);
try {
  vm.runInContext(scripts[1], sandbox);                // window.APP_DATA
  // pretend an older saved list exists: one stale built-in record and one the user added
  store["hobartDevSites.v1"] = JSON.stringify([{ id: "s1", address: "stale", type: "townhouse", grade: "U", lat: -42.8, lng: 147.3 },
    { id: "u1", address: "User added", suburb: "X", type: "units", grade: "U", lat: -42.8, lng: 147.3 }]);
  store["hobartDevSites.version"] = "old";
  vm.runInContext(scripts[2], sandbox);                // app.js
  const cards = els.list.children.length;
  if (cards !== data.properties.length + 1) fail(`list shows ${cards} cards, expected ${data.properties.length + 1} (built-ins refreshed plus the user's own)`);
  const saved = JSON.parse(store["hobartDevSites.v1"]);
  if (saved.find((p) => p.id === "s1").address === "stale") fail("a stale built-in property was not refreshed on a data version change");
  if (!saved.find((p) => p.id === "u1")) fail("a user-added property was lost on a data version change");
  const withReport = els.list.children.filter((c) => c.innerHTML.includes("data-report")).length;
  if (withReport !== Object.keys(manifest).length) fail(`${withReport} cards link a report, expected ${Object.keys(manifest).length}`);
  click({ target: { getAttribute: (a) => (a === "data-report" ? "s3" : null) }, preventDefault() {}, stopPropagation() {} });
  if (!opened || !opened.startsWith("blob:")) fail("clicking a report link did not open a report");
} catch (e) { fail("app script threw: " + e.stack); }

if (!process.exitCode) console.log(`ok: ${data.properties.length} properties, ${Object.keys(manifest).length} reports, built file ${Math.round(html.length / 1024)} KB`);
