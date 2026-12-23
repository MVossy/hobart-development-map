// Checks the data, the listing fetcher, the screening rules and the built app, all without a browser or the network.
// Run after `npm run build` (or use `npm test`, which does both).
import { readFileSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
import vm from "node:vm";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(import.meta.url);
let failures = 0;
const fail = (m) => { console.error("FAIL: " + m); failures++; process.exitCode = 1; };
const eq = (got, want, what) => { if (JSON.stringify(got) !== JSON.stringify(want)) fail(`${what}: got ${JSON.stringify(got)}, expected ${JSON.stringify(want)}`); };
const readJson = (...p) => JSON.parse(readFileSync(join(root, ...p), "utf8"));
const data = readJson("src", "data", "properties.json");
const manifest = readJson("reports", "manifest.json");
const suburbs = readJson("src", "data", "suburbs.json").suburbs;
const TYPES = ["units", "townhouse", "subdivision", "other"], GRADES = ["A", "B", "C", "U"];

// ---- 1. property data --------------------------------------------------------------------------------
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
  if (!suburbs[p.suburb.toUpperCase()]) fail(`${where}: suburb "${p.suburb}" is not in src/data/suburbs.json`);
}
for (const [id, file] of Object.entries(manifest)) {
  if (!ids.has(id)) fail(`reports/manifest.json lists ${id}, which is not a property`);
  if (!existsSync(join(root, "reports", file))) fail(`reports/${file} is missing`);
  else if (!readFileSync(join(root, "reports", file), "utf8").includes("<body>")) fail(`reports/${file} has no <body> for the print bar`);
}

// ---- 2. listing fetcher (against a saved copy of the site's markup) ------------------------------------
const dr = require(join(root, "electron", "sources", "developmentready.js"));
const fixture = readFileSync(join(root, "scripts", "fixtures", "developmentready-list.html"), "utf8");
const parsed = dr.parseList(fixture);
eq(parsed.map((l) => l.sourceId), ["262132", "900001", "900002"], "parser: listing ids (non-listing cards are dropped)");
eq({ street: parsed[0].street, suburb: parsed[0].suburb, postcode: parsed[0].postcode, permit: parsed[0].permit, subType: parsed[0].subType,
     zone: parsed[0].zoneText, method: parsed[0].method, price: parsed[0].price },
   { street: "3A Giblin Street", suburb: "LENAH VALLEY", postcode: "7008", permit: "Development Approved", subType: "Townhouse Sites",
     zone: "10.0 General Residential Zone", method: "Expressions of Interest", price: "Offers over $3.5m + gst" }, "parser: first listing");
eq(parsed[1].zoneText, "'General Residential' under the Tasmanian Planning Scheme - Clarence", "parser: free-text zone");
const urlsAsked = [];
const all = await dr.fetchAll(async (u) => { urlsAsked.push(u); return urlsAsked.length === 1 ? fixture : "<html></html>"; }, { delayMs: 0 });
eq([all.listings.length, all.pages, urlsAsked[1]], [3, 1, dr.BASE + "?page=2"], "fetcher: stops at the first empty page");

// ---- 3. LIST lookup (canned responses in the shape the service returns) ------------------------------
const list = require(join(root, "electron", "sources", "list.js"));
eq(list.parseStreet("21, 23 & 25 Bayfield Street & 126 Cambridge Road"), { number: "21", name: "Bayfield" }, "address: several numbers");
eq(list.parseStreet("Lot 8, 1 Dylan Street"), { number: "1", name: "Dylan" }, "address: lot prefix");
eq(list.parseStreet("203-205 Old Beach Road"), { number: "203-205", name: "Old Beach" }, "address: range");
eq(list.parseStreet("Bayfield Street"), null, "address: no number");
const lot = [[147.287650, -42.980850], [147.287900, -42.980850], [147.287900, -42.981030], [147.287650, -42.981030]];   // about 20 m x 20 m
const cLot = list.centroid(lot);
if (Math.abs(cLot[0] - 147.287775) > 1e-7 || Math.abs(cLot[1] - -42.98094) > 1e-7) fail("LIST lookup: centre of a small lot is off: " + cLot);
const square = [[147.4, -42.87], [147.401, -42.87], [147.401, -42.871], [147.4, -42.871], [147.4, -42.87]];
const identifyReply = { results: [
  { layerId: 13, attributes: { "Zone": "Rural Living", "Zone Subgroup": "Rural Living Zone B", "Local Provision Schedule": "Clarence Local Provisions Schedule" } },
  { layerId: 14, attributes: { "Overlay Name": "Bushfire-prone areas", "Overlay Category": "Null" } },
  { layerId: 14, attributes: { "Overlay Name": "Airport obstacle limitation area", "Overlay Category": "147" } },
  { layerId: 15, attributes: { "Overlay Name": "Some Specific Area Plan", "Overlay Category": "Precinct A" } } ] };
const asked = [];
const fakeList = (parcels) => async (url) => {
  asked.push(decodeURIComponent(url));
  if (url.includes("/identify?")) return identifyReply;
  return { features: parcels(decodeURIComponent(url)) };
};
const hit = await list.lookup(fakeList((u) => (u.includes("'12 EXAMPLE %HOWRAH TAS%'") ? [{ attributes: { PROP_ADD: "12 EXAMPLE RD HOWRAH TAS 7018", PID: 1, COMP_AREA: 1398.2, MEAS_AREA: 1400 }, geometry: { rings: [square] } }] : [])),
  { street: "12 Example Road", suburb: "HOWRAH" });
eq([hit.found, hit.area, hit.zone, hit.zoneSub, +hit.lat.toFixed(4), +hit.lng.toFixed(4)], [true, 1400, "Rural Living", "Rural Living Zone B", -42.8705, 147.4005], "LIST lookup: title found, pin at its centre");
eq(hit.overlays, ["Bushfire-prone areas", "Airport obstacle limitation area", "Some Specific Area Plan: Precinct A"], "LIST lookup: overlays");
eq([hit.points, hit.zones], [5, ["Rural Living (Rural Living Zone B)"]], "LIST lookup: five points tested, one zone");
let nth = 0;
const split = await list.lookup(async (url) => (url.includes("/identify?")
    ? { results: [{ layerId: 13, attributes: { "Zone": ++nth <= 3 ? "Inner Residential" : "Commercial", "Zone Subgroup": "Null", "Local Provision Schedule": "Hobart" } }] }
    : { features: [{ attributes: { PROP_ADD: "41 CHURCH ST NORTH HOBART TAS 7000", MEAS_AREA: 1000 }, geometry: { rings: [square] } }] }),
  { street: "41 Church Street", suburb: "NORTH HOBART" });
eq([split.zone, split.zones], ["Inner Residential", ["Inner Residential", "Commercial"]], "LIST lookup: split zoning is reported");
const miss = await list.lookup(fakeList((u) => (u.includes("resultRecordCount=1") ? [{ attributes: {}, geometry: { rings: [square] } }] : [])), { street: "99 Nowhere Lane", suburb: "HOWRAH" });
eq([miss.found, miss.approxPin, typeof miss.lat], [false, true, "number"], "LIST lookup: falls back to a pin in the suburb");
if (!asked.every((u) => u.startsWith("https://services.thelist.tas.gov.au/"))) fail("LIST lookup asked a host other than the LIST");

// ---- 4. screening rules ------------------------------------------------------------------------------
const Screen = require(join(root, "src", "screen.js"));
eq([Screen.parseArea("min - 8,484, max - 8,484 m² (*approx)"), Screen.parseArea("5.51 hectares (*approx)"), Screen.parseArea("Contact Agent")], [8484, 55100, null], "parseArea");
const L = (over) => ({ source: "developmentready", sourceId: "1", url: "https://www.developmentready.com.au/properties/x-1", street: "1 Test St", suburb: "HOWRAH", permit: "Development Potential",
  type: "Residential", subType: "Residential", areaText: "1,400 sqm", zoneText: "General Residential", method: "For Sale", price: "Contact Agent", details: "", ...over });
const found = (zone, extra = {}) => ({ found: true, area: 1400, zone, zoneSub: "", overlays: [], lat: -42.87, lng: 147.4, ...extra });
const s = (l, f) => Screen.screen(l, f, "Clarence", "23 Dec 2026");
let r = s(L(), found("General Residential"));
eq([r.type, r.grade, /up to 4 dwellings/.test(r.why), r.auto, r.id], ["townhouse", "B", true, true, "dr1"], "screen: General Residential, 1,400 m2");
r = s(L({ areaText: "2.0 hectares" }), found("General Residential", { area: 20000 }));
eq([r.type, r.grade, /about 33 lots/.test(r.why)], ["subdivision", "B", true], "screen: General Residential, 2 ha");
r = s(L({ areaText: "5.75 hectares" }), found("Rural Living", { area: 57500, zoneSub: "Rural Living Zone B" }));
eq([r.type, r.grade, /2 lots at 2 ha/.test(r.why), /does not agree/.test(r.why)], ["subdivision", "B", true, true], "screen: Rural Living B, and a zone that contradicts the listing");
r = s(L({ areaText: "2.0 hectares" }), found("Rural Living", { area: 20000, zoneSub: "Rural Living Zone B" }));
eq([r.grade, /no extra lots/.test(r.why)], ["U", true], "screen: Rural Living B title already at the minimum");
r = s(L(), found("Inner Residential", { zones: ["Inner Residential", "Commercial"], points: 5 }));
eq([r.type, r.grade, /Only the Inner Residential part/.test(r.why), /dwellings at/.test(r.why)], ["subdivision", "C", true, false], "screen: split zoning gives no yield");
r = s(L(), found("Open Space", { zones: ["Open Space", "General Residential"], points: 5 }));
eq([r.type, r.grade, /Only the General Residential part/.test(r.why)], ["subdivision", "C", true], "screen: split zoning uses the housing zone even when it is the smaller part");
r = s(L({ permit: "Development Approved", type: "Industrial" }), found("Light Industrial", { zones: ["Light Industrial", "Landscape Conservation"], points: 5 }));
eq([r.type, r.grade, /Neither is a housing zone/.test(r.why)], ["other", "U", true], "screen: split zoning with no housing zone");
r = s(L({ subType: "Townhouse Sites", areaText: "8,484 m2" }), found("General Residential", { area: 8484 }));
eq([r.type, /up to 26 dwellings/.test(r.why)], ["townhouse", true], "screen: a large site advertised for townhouses stays a townhouse site");
r = s(L(), found("Light Industrial"));
eq([r.type, r.grade, /not a housing zone/.test(r.why)], ["other", "U", true], "screen: industrial land gets no housing yield");
r = s(L({ areaText: "2.0 hectares" }), found("Future Urban", { area: 20000 }));
eq([r.grade, /until it is rezoned/.test(r.why)], ["C", true], "screen: Future Urban");
r = s(L(), found("General Residential", { overlays: ["Local heritage precinct"] }));
eq(r.grade, "C", "screen: heritage precinct lowers the grade");
r = s(L({ permit: "Development Approved" }), found("General Residential"));
eq([r.grade, /permit was not sighted/.test(r.why)], ["A", true], "screen: advertised approval on a residential listing");
r = s(L({ permit: "Development Approved", type: "Health/Medical", subType: "Child Care" }), found("General Residential"));
eq([r.grade, /grade is not raised/.test(r.why)], ["B", true], "screen: an approval for something else does not raise the grade");
r = s(L({ areaText: "3,560 m2" }), found("General Residential", { area: 10190 }));
eq(/part of a larger title/.test(r.why), true, "screen: lot smaller than the title found");
r = s(L(), { found: false, approxPin: true, lat: -42.87, lng: 147.4, overlays: [] });
eq([r.grade, /agent's wording/.test(r.why), /\(listing\)/.test(r.zone)], ["B", true, true], "screen: title not found, zone from the listing");
r = s(L({ areaText: "3,596 sqm" }), found("Central Business", { area: 1167 }));
eq([r.type, r.grade, /advertised area is used/.test(r.why)], ["units", "C", true], "screen: several titles, advertised area used");

// ---- 5. built file -------------------------------------------------------------------------------------
const outPath = join(root, "dist", "Hobart-Development-Map.html");
if (!existsSync(outPath)) { fail("dist/Hobart-Development-Map.html not found; run `npm run build`"); process.exit(1); }
const html = readFileSync(outPath, "utf8");
if (/\/\*__[A-Z_]+__\*\//.test(html)) fail("built file still contains an unfilled /*__MARKER__*/");
if (/unpkg\.com/.test(html)) fail("built file references a CDN; Leaflet should be inlined");
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
if (scripts.length !== 4) fail(`expected 4 inline scripts (Leaflet, data, screening, app), found ${scripts.length}`);

// ---- 6. run the app's own scripts against a minimal page (no Leaflet, so the no-map path is exercised) --
const els = {};
const mk = () => ({ style: {}, classList: { add() {}, remove() {} }, children: [], appendChild(c) { this.children.push(c); }, addEventListener() {},
  showModal() { this.open = true; }, close() { this.open = false; }, click() {}, reset() {},
  set innerHTML(v) { this._h = v; this.children = []; }, get innerHTML() { return this._h || ""; }, value: "", textContent: "" });
let click, opened = null;
const blobs = [];
const store = {};
const sandbox = {
  document: { getElementById: (id) => els[id] || (els[id] = mk()), createElement: mk, querySelectorAll: () => [], addEventListener: (t, f) => { if (t === "click") click = f; } },
  localStorage: { getItem: (k) => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); }, removeItem: (k) => { delete store[k]; } },
  URL: { createObjectURL: (b) => { blobs.push(b); return "blob:test/" + b.size; } }, Blob, console, JSON, Date, Math, Promise, setTimeout, parseFloat, isFinite, isNaN, encodeURIComponent, String, Object, Array, Error, RegExp,
};
sandbox.window = sandbox;
sandbox.open = (u) => { opened = u; return {}; };
vm.createContext(sandbox);
const marksNow = () => JSON.parse(store["hobartDevSites.marks"] || "{}");
const propsNow = () => JSON.parse(store["hobartDevSites.v1"]);
const press = (attr, id) => click({ target: { getAttribute: (a) => (a === attr ? id : null) }, preventDefault() {}, stopPropagation() {} });
try {
  vm.runInContext(scripts[1], sandbox);                // window.APP_DATA
  // pretend an older saved list exists: one stale built-in record and one the user added, with a shortlist mark
  store["hobartDevSites.v1"] = JSON.stringify([{ id: "s1", address: "stale", type: "townhouse", grade: "U", lat: -42.8, lng: 147.3 },
    { id: "u1", address: "User added", suburb: "X", type: "units", grade: "U", lat: -42.8, lng: 147.3 }]);
  store["hobartDevSites.version"] = "old";
  store["hobartDevSites.marks"] = JSON.stringify({ u1: { s: "shortlist", note: "ring the agent" } });
  vm.runInContext(scripts[2], sandbox);                // screening rules
  vm.runInContext(scripts[3], sandbox);                // app.js
  const n = data.properties.length;
  eq(els.list.children.length, n + 1, "app: cards shown (built-ins refreshed plus the user's own)");
  if (propsNow().find((p) => p.id === "s1").address === "stale") fail("app: a stale built-in property was not refreshed on a data version change");
  eq(marksNow().u1, { s: "shortlist", note: "ring the agent" }, "app: marks survive a data version change");
  eq(els.list.children.filter((c) => c.innerHTML.includes("data-report")).length, Object.keys(manifest).length, "app: cards linking a report");
  press("data-report", "s3");
  if (!opened || !opened.startsWith("blob:")) fail("app: clicking a report link did not open a report");

  // shortlist and not interested
  press("data-star", "s2");
  eq(marksNow().s2.s, "shortlist", "app: star adds to the shortlist");
  press("data-reject", "s16");
  eq(els.list.children.length, n, "app: a property marked not interested leaves the All view");
  press("data-star", "s2");
  eq(marksNow().s2, undefined, "app: starring again removes it from the shortlist");
  press("data-star", "s2");
  blobs.length = 0;
  els.shortBtn.onclick();
  const csv = await blobs[0].text();
  eq([csv.split("\r\n").length, csv.includes("41 Church Street"), csv.includes("ring the agent")], [3, true, true], "app: shortlist export (header + 2 rows)");

  // get latest listings: in a browser it explains itself; in the desktop app it adds, screens and flags
  await els.fetchBtn.onclick();
  eq(els.msgTitle.textContent, "This needs the desktop app", "app: Get latest in a browser");
  const lookups = [];
  sandbox.desktop = { isDesktop: true, fetchListings: async () => ({ listings: parsed, pages: 2 }),
    lookupParcel: async (q) => { lookups.push(q.street); return { found: true, area: 1400, zone: "General Residential", zoneSub: "", overlays: ["Bushfire-prone areas"], lat: -42.87, lng: 147.4 }; } };
  await els.fetchBtn.onclick();
  const added = propsNow().filter((p) => p.auto);
  eq([added.length, added[0] && added[0].id, added[0] && added[0].council, lookups], [1, "dr900001", "Clarence", ["12 Example Road"]],
     "app: Get latest adds only the new in-scope listing (3A Giblin St is already held; New Norfolk is out of scope)");
  eq([marksNow().dr900001.isNew, !!marksNow().s1, marksNow().s3 && marksNow().s3.gone, marksNow().s6], [true, false, true, undefined],
     "app: new listing flagged new; held listing still on the site untouched; held listing absent from the site flagged; other sources left alone");
  eq(els.msgTitle.textContent, "1 new listing added", "app: summary after Get latest");
  await els.fetchBtn.onclick();
  eq(propsNow().filter((p) => p.auto).length, 1, "app: running Get latest twice does not add duplicates");
  // LIST unreachable: the new listing is left out, not added without a zone
  sandbox.desktop.fetchListings = async () => ({ listings: [...parsed, { ...parsed[1], sourceId: "900009", street: "14 Example Road" }], pages: 1 });
  sandbox.desktop.lookupParcel = async () => { throw new Error("LIST: timeout"); };
  await els.fetchBtn.onclick();
  eq([propsNow().filter((p) => p.auto).length, /could not be checked because the LIST did not answer/.test(els.msgBody.textContent)], [1, true], "app: a listing is left out when the LIST cannot be reached");
  sandbox.desktop.fetchListings = async () => ({ listings: [], pages: 1 });
  const before = store["hobartDevSites.marks"];
  await els.fetchBtn.onclick();
  eq([els.msgTitle.textContent, store["hobartDevSites.marks"] === before], ["Could not get the latest listings", true], "app: an empty reply from the site changes nothing");
} catch (e) { fail("app script threw: " + e.stack); }

if (!failures) console.log(`ok: ${data.properties.length} properties, ${Object.keys(manifest).length} reports, fetcher, LIST lookup, screening rules and app flows; built file ${Math.round(html.length / 1024)} KB`);
