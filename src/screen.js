"use strict";
/* Automatic first-pass screening of a fetched listing. Turns a listing plus what the LIST says about its
   title into a property record for the map. The numbers come from docs/planning-rules.md.
   This is a desk estimate on area and zone alone: it does not test shape, frontage, slope or services. */
var Screen = (function () {
  var HA = 10000;
  var RURAL_LIVING_MIN_HA = { A: 1, B: 2, C: 5, D: 10 };
  var HOUSING = { GR: 1, IR: 1, LDR: 1, RLA: 1, RLB: 1, RLC: 1, RLD: 1, RL: 1, BUS: 1, LB: 1, VIL: 1 };   // zones where new dwellings or lots are possible

  /* "min - 8,484, max - 8,484 m2 (*approx)" -> 8484;  "5.51 hectares (*approx)" -> 55100;  unknown -> null */
  function parseArea(text) {
    var t = String(text || "").toLowerCase();
    var nums = (t.match(/\d[\d,]*(?:\.\d+)?/g) || []).map(function (n) { return parseFloat(n.replace(/,/g, "")); }).filter(isFinite);
    if (!nums.length) return null;
    var v = Math.max.apply(null, nums);
    if (/hectare|\bha\b/.test(t)) v *= HA;
    else if (/acre/.test(t)) v *= 4046.86;
    return v > 0 ? v : null;
  }
  function fmtArea(m2) {
    if (!m2) return "";
    return m2 >= HA ? (m2 / HA).toFixed(2) + " ha" : Math.round(m2).toLocaleString("en-AU") + " m\u00b2";
  }
  /* Reduce any zone wording to a rule key. */
  function zoneKey(zone, sub) {
    var z = String(zone || "").toLowerCase();
    if (/general residential/.test(z)) return "GR";
    if (/inner residential/.test(z)) return "IR";
    if (/low density residential/.test(z)) return "LDR";
    if (/rural living/.test(z)) { var m = String(sub || zone).match(/zone\s+([abcd])\b/i); return "RL" + (m ? m[1].toUpperCase() : ""); }
    if (/central business|general business|urban mixed use/.test(z)) return "BUS";
    if (/local business/.test(z)) return "LB";
    if (/village/.test(z)) return "VIL";
    if (/future urban/.test(z)) return "FU";
    if (/commercial|industrial|port|utilities|recreation|open space|environmental|rural|agriculture|landscape|community purpose|particular purpose/.test(z)) return "NONE";
    return "";
  }
  function typeFromListing(l) {
    var s = (l.subType + " " + l.type).toLowerCase();
    if (/townhouse/.test(s)) return "townhouse";
    if (/apartment|unit|mixed/.test(s)) return "units";
    if (/commercial|industrial|retail|office|medical|hotel/.test(s)) return "other";
    if (/land|residential|subdivision/.test(s)) return "subdivision";
    return "other";
  }

  /* listing: a record from the fetcher. list: the LIST lookup result (may be { found:false }). */
  function screen(listing, list, council, today) {
    list = list || {};
    var adArea = parseArea(listing.areaText), listArea = list.found ? list.area : null;
    var notes = [], zone, zoneSource;
    if (list.found && list.zone) { zone = list.zone + (list.zoneSub ? " (" + list.zoneSub + ")" : ""); zoneSource = "LIST"; }
    else { zone = listing.zoneText.replace(/^[\d.]+\s*/, ""); zoneSource = "listing"; }
    var key = zoneKey(list.found && list.zone ? list.zone : listing.zoneText, list.zoneSub);
    // Split zoning: the share of the title in each zone is not measured, so no yield can be given.
    var split = list.found && list.zones && list.zones.length > 1 ? list.zones : null;
    var splitHousing = split ? split.filter(function (z) { return HOUSING[zoneKey(z, z)]; }) : [];
    if (split) zone = split.join(" + ");

    // Which area to trust: the LIST title, unless the sale clearly covers more than that one title.
    var area = listArea || adArea;
    if (listArea && adArea && Math.abs(listArea - adArea) / adArea > 0.15) {
      area = adArea;
      notes.push("The LIST title found is " + fmtArea(listArea) + " against " + fmtArea(adArea) + " advertised, so " +
        (listArea > adArea ? "the lot for sale looks like part of a larger title" : "the sale probably covers more titles than the one found") + "; the advertised area is used.");
    }
    if (list.found && list.zone && listing.zoneText && zoneKey(listing.zoneText) && zoneKey(listing.zoneText) !== zoneKey(list.zone, list.zoneSub)) {
      notes.push("The listing gives the zone as \"" + listing.zoneText + "\"; the LIST does not agree.");
    }

    var hint = typeFromListing(listing), type = hint, grade = "U", verdict;
    if (split) {
      if (splitHousing.length) {
        var k0 = zoneKey(splitHousing[0], splitHousing[0]);
        type = k0 === "BUS" || k0 === "LB" ? "units" : (hint === "townhouse" ? "townhouse" : "subdivision"); grade = "C";
        verdict = "Split zoning: the LIST shows " + split.join(" and ") + " on this title. Only the " + splitHousing.join(" and ") + " part can take housing, and how much of the title that is has not been measured, so no yield is given.";
      } else { type = "other"; verdict = "Split zoning: the LIST shows " + split.join(" and ") + " on this title. Neither is a housing zone, so no housing yield is estimated."; }
    }
    else if (!area) verdict = "No land area on the listing, so no yield could be estimated.";
    else if (key === "GR") {
      var dw = Math.floor(area / 325);
      if (area >= 4000 && hint !== "townhouse") { type = "subdivision"; grade = "B"; verdict = "General Residential: after 25% for roads, 450 m\u00b2 lots give a ceiling of about " + Math.floor(area * 0.75 / 450) + " lots (or up to " + dw + " dwellings at 325 m\u00b2 each)."; }
      else if (dw >= 2) { type = "townhouse"; grade = "B"; verdict = "General Residential: area supports up to " + dw + " dwellings at 325 m\u00b2 each."; }
      else verdict = "General Residential, but the area supports one dwelling only.";
    } else if (key === "IR") {
      var d2 = Math.floor(area / 200);
      if (d2 >= 2) { type = "townhouse"; grade = "B"; verdict = "Inner Residential: area supports up to " + d2 + " dwellings at 200 m\u00b2 each."; }
      else verdict = "Inner Residential, but the area supports one dwelling only.";
    } else if (key === "LDR") {
      type = "subdivision";
      if (Math.floor(area / 1500) >= 2) { grade = "B"; verdict = "Low Density Residential: area supports " + Math.floor(area / 1500) + " lots at 1,500 m\u00b2."; }
      else if (Math.floor(area / 1200) >= 2) { grade = "C"; verdict = "Low Density Residential: 2 lots only at the 1,200 m\u00b2 discretionary floor."; }
      else verdict = "Low Density Residential, too small to split.";
    } else if (key.indexOf("RL") === 0) {
      type = "subdivision";
      var min = RURAL_LIVING_MIN_HA[key.slice(2)];
      if (!min) verdict = "Rural Living, but the LIST did not say which sub-zone (A to D), so the minimum lot is unknown.";
      else if (Math.floor(area / (min * HA)) >= 2) { grade = "B"; verdict = "Rural Living " + key.slice(2) + ": area supports " + Math.floor(area / (min * HA)) + " lots at " + min + " ha."; }
      else if (Math.floor(area / (min * HA * 0.8)) >= 2) { grade = "C"; verdict = "Rural Living " + key.slice(2) + ": 2 lots only at the discretionary floor of " + (min * 0.8) + " ha."; }
      else verdict = "Rural Living " + key.slice(2) + " (" + min + " ha minimum lot): no extra lots under the current zone.";
    } else if (key === "BUS") {
      type = "units"; grade = "C";
      verdict = zone.replace(/ \(.*/, "") + ": housing above ground floor. About " + Math.floor(area * 0.7 * 0.8 / 75) + " apartments per floor on rough assumptions; the height limit decides how many floors.";
    } else if (key === "LB") {
      type = "units"; grade = "C";
      verdict = "Local Business: housing above shops is at the council's discretion, 9 m height. About " + Math.floor(area * 0.6 * 0.8 / 75) + " apartments per upper floor on rough assumptions.";
    } else if (key === "VIL") { grade = "U"; verdict = "Village zone: its lot and dwelling standards are not in the rule set yet."; }
    else if (key === "FU") { type = "subdivision"; grade = "C"; verdict = "Future Urban, a holding zone: no housing lots until it is rezoned. If rezoned General Residential, about " + Math.floor(area * 0.75 / 450) + " lots."; }
    else if (key === "NONE") { type = "other"; verdict = zone + " is not a housing zone, so no housing yield is estimated."; }
    else verdict = "Zone not recognised (\"" + (zone || "none given") + "\"), so no yield could be estimated.";

    if (!list.found) notes.push(list.approxPin ? "The title was not found on the LIST by its address: the zone is the agent's wording and the pin is only somewhere in the suburb." : "The title was not found on the LIST by its address: the zone is the agent's wording.");
    else if (!split) notes.push("Zone tested at " + (list.points > 1 ? list.points + " points on the title." : "one point on the title."));
    if (list.interim) notes.push("Kingborough still uses its 2015 interim scheme; state numbers are used as a guide.");
    var ov = list.overlays || [];
    if (ov.length) notes.push("Overlays: " + ov.slice(0, 6).join("; ") + (ov.length > 6 ? "; and " + (ov.length - 6) + " more" : "") + ".");
    if (/heritage (place|precinct)/i.test(ov.join(" ")) && grade === "B") grade = "C";
    // "Approved" lifts the grade only where the listing is plainly a housing site in a housing zone:
    // the results page does not say what was approved (it may be a child care centre or a warehouse).
    if (/approved/i.test(listing.permit)) {
      var housingListing = /residential/i.test(listing.type) && !/commercial|industrial|medical/i.test(listing.type);
      if (housingListing && grade !== "U" && (!split || splitHousing.length)) { grade = "A"; notes.unshift("Advertised as development approved for a residential site; the permit was not sighted."); }
      else notes.unshift("Advertised as development approved, but the results page does not say for what, so the grade is not raised.");
    }
    if (listing.underOffer) notes.push("Shown as under offer.");

    return {
      id: "dr" + listing.sourceId, source: listing.source, sourceId: listing.sourceId, auto: true,
      address: listing.street || "(address withheld)", suburb: titleCase(listing.suburb), council: council || "",
      type: type, grade: grade,
      price: listing.price && !/^contact agent$/i.test(listing.price) ? listing.price : (listing.method ? listing.method + (listing.price ? ", " + listing.price.toLowerCase() : "") : "Contact agent"),
      listed: "First seen " + today, area: fmtArea(area) || listing.areaText, zone: zone ? zone + " (" + zoneSource + ")" : "Not stated",
      url: listing.url, why: "Automatic screening, not reviewed. " + verdict + " " + notes.join(" "),
      lat: list.lat == null ? null : list.lat, lng: list.lng == null ? null : list.lng
    };
  }
  function titleCase(s) { return String(s || "").toLowerCase().replace(/\b[a-z]/g, function (c) { return c.toUpperCase(); }); }

  return { screen: screen, parseArea: parseArea, zoneKey: zoneKey, fmtArea: fmtArea };
})();
if (typeof module !== "undefined") module.exports = Screen;
