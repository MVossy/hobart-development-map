// Reads the public "development sites for sale" result pages on developmentready.com.au.
// The site's robots.txt allows these pages and their ?page=N pagination. Called only when the person
// clicks "Get latest listings": a handful of requests, about one a second.
const { parse } = require("node-html-parser");

const BASE = "https://www.developmentready.com.au/development-sites-for-sale/tas/hobart";
const clean = (s) => (s || "").replace(/\s+/g, " ").trim();
const text = (el, sel) => { const n = el.querySelector(sel); return n ? clean(n.text) : ""; };

/** Turns one results page into listing records. Pure: no network. */
function parseList(html) {
  const root = parse(html);
  return root.querySelectorAll(".property-item").map((card) => {
    const id = card.getAttribute("data-id");
    const url = card.getAttribute("data-href") || "";
    if (!id || !/^https:\/\/www\.developmentready\.com\.au\/properties\//.test(url)) return null;
    const loc = text(card, ".location-properties p");                 // "LENAH VALLEY, TAS 7008"
    const m = loc.match(/^(.*?),\s*TAS\s*(\d{4})?/i);
    const zoneEl = card.querySelector(".grid-info.zoning .value");
    return {
      source: "developmentready",
      sourceId: id,
      url,
      street: text(card, "a.street"),
      suburb: clean(m ? m[1] : loc),
      postcode: m && m[2] ? m[2] : "",
      permit: text(card, ".permit-status"),                           // "Development Approved" | "Development Potential"
      type: text(card, ".grid-info.types .value"),
      subType: text(card, ".grid-info.sub-type .value"),
      areaText: text(card, ".grid-info.area .value"),
      zoneText: zoneEl ? clean(zoneEl.text) : "",
      method: text(card, ".grid-info.price-listed .price"),
      price: text(card, ".grid-info.price-listed .price-view"),
      details: text(card, ".grid-info.more-info .value"),
      underOffer: /under offer/i.test(card.text),
    };
  }).filter(Boolean);
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

/** Fetches result pages until one comes back empty or repeats. `fetchText(url)` returns the page HTML. */
async function fetchAll(fetchText, { maxPages = 8, delayMs = 900 } = {}) {
  const seen = new Map();
  let pages = 0;
  for (let page = 1; page <= maxPages; page++) {
    const html = await fetchText(page === 1 ? BASE : `${BASE}?page=${page}`);
    const found = parseList(html);
    const fresh = found.filter((l) => !seen.has(l.sourceId));
    fresh.forEach((l) => seen.set(l.sourceId, l));
    if (!fresh.length) break;                                 // past the last page: the site repeats or returns nothing
    pages++;
    await sleep(delayMs);
  }
  return { listings: [...seen.values()], pages, source: BASE };
}

module.exports = { parseList, fetchAll, BASE };
