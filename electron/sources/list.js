// Looks a street address up on the LIST (Land Information System Tasmania) public map services:
// the title's area and position, then the planning zone and overlays at up to five points on it.
// See docs/list-queries.md. One request at a time; the caller spaces them out.
const ROOT = "https://services.thelist.tas.gov.au/arcgis/rest/services/Public/";
const PARCELS = ROOT + "CadastreAndAdministrative/MapServer/38/query";
const IDENTIFY = ROOT + "PlanningOnline/MapServer/identify";
const val = (v) => (v == null || v === "Null" || String(v).trim() === "" ? "" : String(v).trim());
const sql = (s) => s.toUpperCase().replace(/'/g, "''").replace(/[%_]/g, " ");

/** "471 Cambridge Road & 528-540 Pass Road" -> { number: "471", name: "CAMBRIDGE" }. Null when there is no street number. */
function parseStreet(street) {
  const s = String(street || "").replace(/^\s*lot\s+\w+\s*,?\s*/i, "").trim();        // "Lot 8, 1 Dylan Street" -> "1 Dylan Street"
  // first street number (or range), any further numbers ("21, 23 & 25"), then the street words up to the next separator
  const m = s.match(/^(\d+[A-Za-z]?(?:\s*-\s*\d+[A-Za-z]?)?)(?:\s*(?:,|&|and)\s*\d+[A-Za-z]?(?:\s*-\s*\d+[A-Za-z]?)?)*\s+([A-Za-z][A-Za-z' .-]*?)\s*(?:&|,|\band\b|$)/);
  if (!m) return null;
  const words = m[2].trim().split(/\s+/);
  if (words.length > 1) words.pop();                                           // drop the street type: LIST abbreviates it (ST, RD, DR)
  return { number: m[1].replace(/\s+/g, ""), name: words.join(" ") };
}

function centroid(ring) {
  // Work relative to the first corner. Longitudes near 147 and latitudes near -42 differ only in their last
  // digits across one title, and the area formula on the raw values loses those digits: a 400 m2 lot came out
  // 40 m off, far enough to read the neighbour's zone.
  const [ox, oy] = ring[0];
  let a = 0, cx = 0, cy = 0;
  for (let i = 0; i < ring.length; i++) {
    const x1 = ring[i][0] - ox, y1 = ring[i][1] - oy;
    const j = (i + 1) % ring.length, x2 = ring[j][0] - ox, y2 = ring[j][1] - oy;
    const c = x1 * y2 - x2 * y1;
    a += c; cx += (x1 + x2) * c; cy += (y1 + y2) * c;
  }
  if (!a) return [ox, oy];
  return [ox + cx / (3 * a), oy + cy / (3 * a)];
}

function inside(pt, ring) {
  let hit = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, yi] = ring[i], [xj, yj] = ring[j];
    if ((yi > pt[1]) !== (yj > pt[1]) && pt[0] < ((xj - xi) * (pt[1] - yi)) / (yj - yi) + xi) hit = !hit;
  }
  return hit;
}

/** Up to five points inside a title: its centre first, then points towards each corner. A title can carry
    two zones (41 Church Street is part Inner Residential, part Commercial), and one point would miss that. */
function samplePoints(ring) {
  const xs = ring.map((p) => p[0]), ys = ring.map((p) => p[1]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const at = (fx, fy) => [x0 + (x1 - x0) * fx, y0 + (y1 - y0) * fy];
  const pts = [centroid(ring), at(0.25, 0.25), at(0.75, 0.75), at(0.25, 0.75), at(0.75, 0.25), at(0.5, 0.2), at(0.5, 0.8), at(0.2, 0.5), at(0.8, 0.5)];
  const out = pts.filter((p) => inside(p, ring)).slice(0, 5);
  return out.length ? out : [ring[0]];
}

async function queryParcels(fetchJson, where, extra = "") {
  const url = `${PARCELS}?where=${encodeURIComponent(where)}&outFields=*&outSR=4326&geometryPrecision=6${extra}&f=json`;
  const data = await fetchJson(url);
  if (data.error) throw new Error("LIST: " + (data.error.message || "query failed"));
  return data.features || [];
}

/** Planning zone and overlays at a point (longitude, latitude). */
async function planningAt(fetchJson, lng, lat) {
  const url = `${IDENTIFY}?geometry=${lng},${lat}&sr=4326&layers=all:3,4,5,13,14,15&tolerance=0&mapExtent=146,-44,149,-41&imageDisplay=9,9,96&returnGeometry=false&f=json`;
  const data = await fetchJson(url);
  if (data.error) throw new Error("LIST: " + (data.error.message || "identify failed"));
  const out = { zone: "", zoneSub: "", scheme: "", overlays: [] };
  for (const r of data.results || []) {
    const a = r.attributes || {};
    if (r.layerId === 13) {                                   // Tasmanian Planning Scheme zone
      out.zone = val(a["Zone"]); out.zoneSub = val(a["Zone Subgroup"]);
      out.scheme = "Tasmanian Planning Scheme, " + val(a["Local Provision Schedule"]);
    } else if (r.layerId === 4) {                             // Kingborough interim scheme zone, e.g. "20.0 Local Business"
      out.zone = val(a["Zone"]).replace(/^[\d.]+\s*/, ""); out.scheme = val(a["Planning Scheme"]); out.interim = true;
    } else if (r.layerId === 14 || r.layerId === 15 || r.layerId === 3 || r.layerId === 5) {
      const name = val(a["Overlay Name"]), cat = val(a["Overlay Category"]);
      const label = cat && !/^\d+$/.test(cat) && !name.toLowerCase().includes(cat.toLowerCase()) ? `${name}: ${cat}` : name;   // not "Low landslip hazard band: Low"
      if (label && !out.overlays.includes(label)) out.overlays.push(label);
    }
  }
  return out;
}

/**
 * Finds the title for a listing and what the planning maps say on it.
 * Returns { found, approxPin, address, pid, area, titles, lat, lng, zone, zoneSub, scheme, interim, overlays, points, zones }.
 * `zones` lists every zone found on the title, the main one first; more than one means split zoning.
 * `found:false` with `approxPin:true` means the pin is only somewhere in the suburb.
 */
async function lookup(fetchJson, { street, suburb }) {
  const sub = sql(suburb || "");
  const st = parseStreet(street);
  let feats = [];
  if (st && sub) {
    const tries = [st.number];
    if (st.number.includes("-")) tries.push(st.number.split("-")[0]);         // "203-205" may be held as two titles
    for (const num of tries) {
      feats = await queryParcels(fetchJson, `PROP_ADD LIKE '${sql(num)} ${sql(st.name)} %${sub} TAS%'`);
      if (feats.length) break;
    }
  }
  if (feats.length) {
    const f = feats[0], ring = f.geometry.rings[0];
    const pts = samplePoints(ring);
    const tally = new Map(), overlays = [];
    let first = null;
    for (const [x, y] of pts) {
      const plan = await planningAt(fetchJson, x.toFixed(6), y.toFixed(6));
      if (!first) first = plan;
      for (const o of plan.overlays) if (!overlays.includes(o)) overlays.push(o);
      if (!plan.zone) continue;
      const k = plan.zone + "|" + plan.zoneSub;
      if (!tally.has(k)) tally.set(k, { ...plan, n: 0 });
      tally.get(k).n++;
    }
    // the zone covering most of the sampled points; a tie goes to the one found first (the centre)
    const ranked = [...tally.values()].sort((a, b) => b.n - a.n);
    const main = ranked[0] || first;
    const [lng, lat] = pts[0];
    return { found: true, approxPin: false, address: f.attributes.PROP_ADD, pid: f.attributes.PID,
      area: f.attributes.MEAS_AREA || f.attributes.COMP_AREA, titles: feats.length,
      lat: +lat.toFixed(5), lng: +lng.toFixed(5),
      zone: main.zone, zoneSub: main.zoneSub, scheme: main.scheme, interim: !!main.interim, overlays,
      points: pts.length, zones: ranked.map((z) => z.zone + (z.zoneSub ? " (" + z.zoneSub + ")" : "")) };
  }
  // No title matched: place the pin on any title in the suburb so the property still shows on the map.
  if (sub) {
    const any = await queryParcels(fetchJson, `PROP_ADD LIKE '% ${sub} TAS%'`, "&resultRecordCount=1");
    if (any.length) {
      const [lng, lat] = centroid(any[0].geometry.rings[0]);
      return { found: false, approxPin: true, lat: +lat.toFixed(5), lng: +lng.toFixed(5), zone: "", zoneSub: "", scheme: "", overlays: [] };
    }
  }
  return { found: false, approxPin: false, lat: null, lng: null, zone: "", zoneSub: "", scheme: "", overlays: [] };
}

module.exports = { lookup, planningAt, parseStreet, centroid, samplePoints, inside };
