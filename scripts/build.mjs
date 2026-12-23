// Assembles the single-file app: dist/Hobart-Development-Map.html
// Inlines Leaflet (from node_modules), the app's CSS and JS, the property data and every feasibility statement.
import { readFileSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const read = (...p) => readFileSync(join(root, ...p), "utf8");
const leafletDir = join(root, "node_modules", "leaflet", "dist");
if (!existsSync(leafletDir)) {
  console.error("Leaflet is not installed. Run `npm install` first.");
  process.exit(1);
}

// Leaflet's stylesheet points at image files; embed them so the output stays one file.
let leafletCss = readFileSync(join(leafletDir, "leaflet.css"), "utf8").replace(/url\((['"]?)images\/([\w.-]+\.png)\1\)/g, (_m, _q, name) => {
  const b64 = readFileSync(join(leafletDir, "images", name)).toString("base64");
  return `url(data:image/png;base64,${b64})`;
});
const leafletJs = readFileSync(join(leafletDir, "leaflet.js"), "utf8").replace(/\/\/# sourceMappingURL=.*$/m, "");

const data = JSON.parse(read("src", "data", "properties.json"));
const manifest = JSON.parse(read("reports", "manifest.json"));
const reports = {};
for (const [id, file] of Object.entries(manifest)) reports[id] = read("reports", file);
const pkg = JSON.parse(read("package.json"));
const suburbs = JSON.parse(read("src", "data", "suburbs.json")).suburbs;

// JSON placed inside a <script> element must not contain a closing tag or raw line separators.
const safeJson = (o) => JSON.stringify(o).replace(/</g, "\\u003c").replace(/\u2028/g, "\\u2028").replace(/\u2029/g, "\\u2029");
const safeJs = (s) => s.split("</script").join("<\\/script");

const parts = {
  "/*__LEAFLET_CSS__*/": leafletCss,
  "/*__APP_CSS__*/": read("src", "app.css"),
  "/*__LEAFLET_JS__*/": safeJs(leafletJs),
  "/*__APP_DATA__*/null": safeJson({ version: data.version, appVersion: pkg.version, properties: data.properties, reports, suburbs }),
  "/*__SCREEN_JS__*/": safeJs(read("src", "screen.js")),
  "/*__APP_JS__*/": safeJs(read("src", "app.js")),
};
let html = read("src", "index.html");
for (const [marker, content] of Object.entries(parts)) {
  if (!html.includes(marker)) throw new Error(`src/index.html is missing the marker ${marker}`);
  html = html.split(marker).join(content);      // split/join: content may contain "$" sequences
}
mkdirSync(join(root, "dist"), { recursive: true });
const out = join(root, "dist", "Hobart-Development-Map.html");
writeFileSync(out, html);
console.log(`built ${out} (${Math.round(html.length / 1024)} KB, ${data.properties.length} properties, ${Object.keys(reports).length} reports, data ${data.version})`);
