"use strict";
/* Hobart Development Sites: map and list of screened properties.
   Data arrives as window.APP_DATA = { version, properties: [...], reports: { id: html } }, injected by scripts/build.mjs. */
var DATA = window.APP_DATA || { version: "dev", properties: [], reports: {} };
var DATA_VERSION = DATA.version;
var SEED = DATA.properties;
var REPORTS = DATA.reports || {};

var TYPES = {
  units:       {label:"Units / apartments", color:"#d62828"},
  townhouse:   {label:"Townhouses",         color:"#2a9d4a"},
  subdivision: {label:"Land subdivision",   color:"#2f6fb7"},
  other:       {label:"Commercial / other", color:"#6b7780"}
};
var GRADES = {A:"Approved / meets rules", B:"Likely, discretionary", C:"Speculative", U:"Ungraded"};
var FIELDS = ["address","suburb","council","type","grade","price","listed","area","zone","url","why"];

function icon(type) {
  var c = TYPES[type].color, s = 'stroke="#1f2a30" stroke-width="1.4" stroke-linejoin="round"';
  if (type === "units")   // board-game style hotel: long block, pitched roof
    return '<svg viewBox="0 0 36 36"><path d="M3 31V15L18 6l15 9v16z" fill="'+c+'" '+s+'/><path d="M1.5 15.5 18 5.5l16.5 10" fill="none" '+s+'/><g fill="#fff" opacity=".9"><rect x="8" y="18" width="4" height="4"/><rect x="16" y="18" width="4" height="4"/><rect x="24" y="18" width="4" height="4"/><rect x="8" y="25" width="4" height="4"/><rect x="24" y="25" width="4" height="4"/><rect x="16" y="25" width="4" height="6"/></g></svg>';
  if (type === "townhouse") // board-game style house
    return '<svg viewBox="0 0 36 36"><path d="M8 31V17l10-9 10 9v14z" fill="'+c+'" '+s+'/><path d="M5.5 18 18 6.5 30.5 18" fill="none" '+s+'/><rect x="15.5" y="23" width="5" height="8" fill="#fff" opacity=".9"/></svg>';
  if (type === "subdivision")
    return '<svg viewBox="0 0 36 36"><rect x="5" y="8" width="26" height="22" rx="2" fill="'+c+'" '+s+'/><path d="M18 8v22M5 19h26" stroke="#fff" stroke-width="1.6" stroke-dasharray="3 2"/></svg>';
  return '<svg viewBox="0 0 36 36"><path d="M5 31V14l8 5v-5l8 5v-5l10 6v11z" fill="'+c+'" '+s+'/><rect x="9" y="24" width="4" height="4" fill="#fff" opacity=".9"/><rect x="17" y="24" width="4" height="4" fill="#fff" opacity=".9"/></svg>';
}
function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function(ch){ return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]; }); }
function safeUrl(u) { return /^https?:\/\//i.test(u || "") ? u : ""; }
function clone(o) { return JSON.parse(JSON.stringify(o)); }

var KEY = "hobartDevSites.v1", VKEY = "hobartDevSites.version";
function load() {
  try {
    var raw = localStorage.getItem(KEY);
    if (raw) {
      var d = JSON.parse(raw);
      if (Array.isArray(d) && d.length) {
        if (localStorage.getItem(VKEY) !== DATA_VERSION) {
          // New built-in data: refresh every built-in property, add new ones, keep the user's own additions.
          var builtIn = {};
          SEED.forEach(function(p){ builtIn[p.id] = true; });
          d = clone(SEED).concat(d.filter(function(p){ return !builtIn[p.id]; }));
          localStorage.setItem(KEY, JSON.stringify(d));
          localStorage.setItem(VKEY, DATA_VERSION);
        }
        return d;
      }
    }
  } catch (e) {}
  return clone(SEED);
}
function save() { try { localStorage.setItem(KEY, JSON.stringify(props)); localStorage.setItem(VKEY, DATA_VERSION); } catch (e) {} }

var props = load(), active = {units:true, townhouse:true, subdivision:true, other:true}, selId = null;
var map = null, markers = {}, picking = false, editing = null;
var $ = function(id){ return document.getElementById(id); };

if (window.L) {
  map = L.map("map").setView([-42.86, 147.33], 11);
  var esri = "https://server.arcgisonline.com/ArcGIS/rest/services/";
  var bases = {
    "Street map": L.tileLayer(esri + "World_Street_Map/MapServer/tile/{z}/{y}/{x}", { maxZoom: 19, attribution: "Tiles &copy; Esri and its data providers" }),
    "Satellite": L.tileLayer(esri + "World_Imagery/MapServer/tile/{z}/{y}/{x}", { maxZoom: 19, attribution: "Imagery &copy; Esri, Maxar, Earthstar Geographics" }),
    "OpenStreetMap": L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' })
  };
  var names = Object.keys(bases), current = 0, errors = 0, loaded = 0;
  names.forEach(function(n) {
    bases[n].on("tileload", function(){ loaded++; });
    bases[n].on("tileerror", function() {
      // if the chosen map source refuses to serve tiles, move to the next one automatically
      if (loaded === 0 && ++errors >= 4 && map.hasLayer(bases[names[current]]) && current < names.length - 1) {
        map.removeLayer(bases[names[current]]); current++; errors = 0; bases[names[current]].addTo(map);
      }
    });
  });
  bases[names[0]].addTo(map);
  map.on("baselayerchange", function(e){ current = names.indexOf(e.name); errors = 0; loaded = 0; });
  L.control.layers(bases, null, { position: "topright" }).addTo(map);
  map.on("click", function(e) {
    if (!picking) return;
    picking = false; $("banner").style.display = "none";
    $("form").lat.value = e.latlng.lat.toFixed(5); $("form").lng.value = e.latlng.lng.toFixed(5);
    $("dlg").showModal();
  });
} else {
  $("map").style.display = "none"; $("nomap").style.display = "block";
}

function popupHtml(p) {
  var u = safeUrl(p.url), g = p.grade || "U";
  var gm = "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(p.address + ", " + (p.suburb || "") + " TAS");
  return '<div class="pop"><h3>' + esc(p.address) + '</h3><div>' + esc(p.suburb) + (p.council ? " &middot; " + esc(p.council) + " council" : "") + '</div>' +
    '<table><tr><td>Project type</td><td>' + esc(TYPES[p.type].label) + '<span class="grade g' + g + '">' + g + '</span></td></tr>' +
    '<tr><td>Asking price</td><td><b>' + esc(p.price || "Not stated") + '</b></td></tr>' +
    '<tr><td>Listing date</td><td>' + esc(p.listed || "Not recorded") + '</td></tr>' +
    '<tr><td>Land area</td><td>' + esc(p.area || "-") + '</td></tr>' +
    '<tr><td>Zone</td><td>' + esc(p.zone || "-") + '</td></tr></table>' +
    (p.why ? '<div class="why">' + esc(p.why) + '</div>' : "") +
    (u ? '<a class="link" href="' + esc(u) + '" target="_blank" rel="noopener">Property details</a>' : "") +
    (REPORTS[p.id] ? '<a class="link" href="#" data-report="' + esc(p.id) + '">Feasibility report</a>' : "") +
    '<a class="link" href="' + esc(gm) + '" target="_blank" rel="noopener">Google Maps</a>' +
    '<a class="link" href="#" data-edit="' + esc(p.id) + '">Edit</a></div>';
}

function visible() {
  var q = $("q").value.trim().toLowerCase();
  return props.filter(function(p) {
    if (!active[p.type]) return false;
    if (!q) return true;
    return [p.address, p.suburb, p.council, p.zone, p.why, p.price].join(" ").toLowerCase().indexOf(q) >= 0;
  });
}

function render() {
  var f = $("filters"); f.innerHTML = "";
  Object.keys(TYPES).forEach(function(t) {
    var n = props.filter(function(p){ return p.type === t; }).length;
    var el = document.createElement("div");
    el.className = "chip" + (active[t] ? "" : " off");
    el.innerHTML = icon(t) + esc(TYPES[t].label) + " (" + n + ")";
    el.onclick = function(){ active[t] = !active[t]; render(); };
    f.appendChild(el);
  });
  var vis = visible(), order = {A:0, B:1, C:2, U:3};
  vis.sort(function(a, b){ return (order[a.grade] - order[b.grade]) || String(a.suburb).localeCompare(String(b.suburb)); });
  $("count").textContent = vis.length + " of " + props.length + " properties shown \u00b7 data compiled " + DATA_VERSION;
  var list = $("list"); list.innerHTML = "";
  vis.forEach(function(p) {
    var g = p.grade || "U", el = document.createElement("div");
    el.className = "card" + (p.id === selId ? " sel" : "");
    el.innerHTML = icon(p.type) + '<div><h3>' + esc(p.address) + '<span class="grade g' + g + '" title="' + esc(GRADES[g]) + '">' + g + '</span></h3>' +
      '<div class="meta">' + esc(p.suburb) + " \u00b7 " + esc(p.area || "") + " \u00b7 " + esc(p.zone || "") + '</div>' +
      '<div class="price">' + esc(p.price || "Price not stated") + '</div>' +
      '<div class="meta">Listed: ' + esc(p.listed || "not recorded") + '</div>' +
      (REPORTS[p.id] ? '<a class="rep" href="#" data-report="' + esc(p.id) + '">Feasibility report</a>' : "") + '</div>';
    el.onclick = function(){ select(p.id, true); };
    list.appendChild(el);
  });
  if (!vis.length) list.innerHTML = '<div class="meta" style="padding:14px">No properties match. Clear the search or turn a category back on.</div>';
  if (map) {
    Object.keys(markers).forEach(function(id){ map.removeLayer(markers[id]); });
    markers = {};
    vis.forEach(function(p) {
      var m = L.marker([p.lat, p.lng], { title: p.address,
        icon: L.divIcon({ className: "pin", html: icon(p.type), iconSize: [36, 36], iconAnchor: [18, 32], popupAnchor: [0, -28] }) });
      m.bindPopup(popupHtml(p), { maxWidth: 340 });
      m.on("click", function(){ select(p.id, false); });
      m.addTo(map); markers[p.id] = m;
    });
  }
}

function select(id, fly) {
  selId = id;
  var p = props.filter(function(x){ return x.id === id; })[0];
  if (!p) return;
  render();
  if (map && markers[id]) {
    if (fly) map.setView([p.lat, p.lng], Math.max(map.getZoom(), 15));
    markers[id].openPopup();
  } else if (!map) { openForm(p); }
}

function openReport(id) {
  // Reports are complete one-page HTML documents; add a print bar and open in a new window or tab.
  var bar = '<div class="noprint" style="position:sticky;top:0;background:#1f2a30;color:#fff;padding:8px 14px;font:13px Segoe UI,Arial,sans-serif;margin-bottom:10px">Feasibility statement <button onclick="window.print()" style="margin-left:12px;padding:4px 10px;cursor:pointer">Print or save as PDF</button></div><style>@media print{.noprint{display:none}}</style>';
  var url = URL.createObjectURL(new Blob([REPORTS[id].replace("<body>", "<body>" + bar)], { type: "text/html" }));
  if (!window.open(url, "_blank")) location.href = url;
}

function openForm(p) {
  editing = p || null;
  var f = $("form"); f.reset();
  $("dlgTitle").textContent = p ? "Edit property" : "Add property";
  $("delBtn").style.visibility = p ? "visible" : "hidden";
  if (p) FIELDS.concat(["lat","lng"]).forEach(function(k){ f[k].value = p[k] == null ? "" : p[k]; });
  else if (map) { var c = map.getCenter(); f.lat.value = c.lat.toFixed(5); f.lng.value = c.lng.toFixed(5); }
  $("dlg").showModal();
}

document.addEventListener("click", function(e) {
  var t = e.target, rid = t && t.getAttribute && t.getAttribute("data-report");
  if (rid && REPORTS[rid]) { e.preventDefault(); e.stopPropagation(); openReport(rid); return; }
  var id = t && t.getAttribute && t.getAttribute("data-edit");
  if (id) { e.preventDefault(); openForm(props.filter(function(x){ return x.id === id; })[0]); }
});
$("addBtn").onclick = function(){ openForm(null); };
$("cancelBtn").onclick = function(){ $("dlg").close("cancel"); };
$("pickBtn").onclick = function() {
  if (!map) { alert("The map is not available. Type the latitude and longitude instead."); return; }
  picking = true; $("dlg").close("pick"); $("banner").style.display = "block";
};
$("delBtn").onclick = function() {
  if (editing && confirm("Delete " + editing.address + "?")) {
    props = props.filter(function(x){ return x.id !== editing.id; }); save(); $("dlg").close("del"); render();
  }
};
$("dlg").addEventListener("close", function() {
  if ($("dlg").returnValue !== "ok") return;
  var f = $("form"), o = editing || { id: "u" + Date.now() };
  FIELDS.forEach(function(k){ o[k] = f[k].value.trim(); });
  o.lat = parseFloat(f.lat.value); o.lng = parseFloat(f.lng.value);
  if (isNaN(o.lat) || isNaN(o.lng)) return;
  if (!editing) props.push(o);
  save(); selId = o.id; render();
  if (map && markers[o.id]) { map.setView([o.lat, o.lng], Math.max(map.getZoom(), 14)); markers[o.id].openPopup(); }
});
$("q").oninput = render;
$("exportBtn").onclick = function() {
  var a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([JSON.stringify(props, null, 2)], { type: "application/json" }));
  a.download = "hobart-development-sites.json"; a.click();
};
$("importBtn").onclick = function(){ $("file").click(); };
$("file").onchange = function(e) {
  var file = e.target.files[0]; if (!file) return;
  var r = new FileReader();
  r.onload = function() {
    try {
      var d = JSON.parse(r.result);
      if (d && Array.isArray(d.properties)) d = d.properties;      // also accept the repository's properties.json
      if (!Array.isArray(d)) throw new Error("not a list");
      d = d.filter(function(p){ return p && p.address && TYPES[p.type] && isFinite(p.lat) && isFinite(p.lng); });
      if (!d.length) throw new Error("no valid properties");
      d.forEach(function(p, i){ if (!p.id) p.id = "i" + Date.now() + i; if (!GRADES[p.grade]) p.grade = "U"; });
      if (confirm("Replace the current list with " + d.length + " imported properties?")) { props = d; save(); render(); }
    } catch (err) { alert("That file could not be read as a property list."); }
    e.target.value = "";
  };
  r.readAsText(file);
};
$("resetBtn").onclick = function() {
  if (confirm("Discard all your changes and reload the built-in list?")) { try { localStorage.removeItem(KEY); localStorage.removeItem(VKEY); } catch (e) {} props = load(); render(); }
};
render();
