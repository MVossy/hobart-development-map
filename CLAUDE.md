# Hobart Development Sites: notes for Claude

Martin's tool for finding properties for sale around Hobart, Tasmania that have development potential.
It began in a chat session and was moved here on 23 December 2026. This file carries what that session
learned, so read it before changing anything.

## What the project is

- A map app (`src/`) listing screened properties, each with a one-page feasibility statement (`reports/`).
- Python tools (`tools/feasibility/`) that turn LIST parcel data and planning rules into those statements.
- A build that packs everything into one HTML file, an Electron wrapper, and a release workflow.

Scope is six councils: Hobart, Glenorchy, Clarence, Kingborough, Brighton, Sorell. Martin plans to share
the app with a friend who does not use Claude, so the single HTML file and the installers must work with
nothing else installed.

## Commands

```
npm install
npm test                 # build + checks; run before every commit
npm start                # open the desktop app
npm run reports          # regenerate reports/ (python, standard library only)
python tools/feasibility/make_reports.py --check   # CI runs this: reports/ must match the generators
python tools/feasibility/make_reports.py --pdf     # PDFs in dist/reports-pdf, prints the page count of each
npm run release          # bump, tag, push; GitHub Actions builds the installers
```

## Layout

| Path | Notes |
| --- | --- |
| `src/index.html`, `app.css`, `app.js` | The app. `/*__MARKER__*/` placeholders are filled by the build. No framework, no bundler. |
| `src/data/properties.json` | `version` + `properties`. Bump `version` whenever built-in data changes: the app uses it to refresh saved copies. |
| `reports/*.html`, `manifest.json` | Generated. Never edit by hand; change the generators and run `npm run reports`. |
| `tools/feasibility/list_data.py` | Parcel rings, zones and overlays captured from the LIST, plus `PIN` (which parcel places each map pin). |
| `tools/feasibility/townhouse.py` + `sites_townhouse.py` | Layout fit test and its three sites (s1, s2, s3). `EXPECTED` pins each yield. |
| `tools/feasibility/summary.py` + `sites_summary.py` | Statements without a fitted layout (s4 to s16). |
| `scripts/build.mjs`, `check.mjs`, `release.mjs` | Build, headless checks, release helper. |
| `electron/main.js`, `preload.js` | Desktop window. Report windows (blob URLs) open in-app; web links go to the default browser. The preload exposes two calls to the page (`fetchListings`, `lookupParcel`); the main process does the fetching. |
| `electron/sources/developmentready.js` | Reads the DevelopmentReady Hobart result pages (parser + pager). Tested against `scripts/fixtures/developmentready-list.html`. |
| `electron/sources/list.js` | Address to LIST title, then zone and overlays at up to five points on it. |
| `src/screen.js` | Automatic first-pass screening of a fetched listing (zone + area rules). Shared by the app and the checks. |
| `src/data/suburbs.json` | Suburb to council for the six councils. A fetched listing outside this list is skipped. |
| `docs/planning-rules.md` | Every rule applied, its source and whether it is verified. Keep it current. |
| `docs/list-queries.md` | Exact LIST query recipes and the mistakes already made. |

Property ids `s1` to `s16` are built-in. Ids starting `u` or `i` are ones a person added or imported in
their own copy, and ids starting `dr` were fetched by "Get latest listings" (`auto: true`); all of these
live in that person's storage on their computer, never in this repository. Shortlist, "not interested",
notes, NEW and "may be sold" flags are kept apart from the property records, under
`hobartDevSites.marks`, so a data refresh never wipes them.

## Get latest listings (added 23 December 2026)

Desktop app only: a page in a browser cannot read other sites. The button reads the DevelopmentReady
Hobart result pages, skips listings already held (matched on the listing id at the end of the URL) and
suburbs outside the six councils, looks each new one up on the LIST, screens it with `src/screen.js`,
and files it under New. Held DevelopmentReady listings that no longer appear are flagged "may be sold",
never deleted. If the site returns nothing, or the LIST cannot be reached for a listing, nothing is
added for it.

The automatic result is deliberately modest: zone and area only, no shape, frontage or layout, and no
feasibility statement. Every such record says "Automatic screening, not reviewed". On 23 December 2026
the screening was run over the 12 in-scope live listings and compared with the reviewed grades: same
type on 10 of 12, and where the grade differed the automatic one was the more cautious, except
471 Cambridge Road (B against a reviewed C, because the advertised 5.76 ha was used where the reviewed
figure counted three separate 2 ha-zone titles) and Lot 8 Dylan Street (B against "unknown").
Promoting a fetched listing to a reviewed one with a statement is still manual work (see Backlog).

## Rules of the road

These came out of mistakes in the first session. Keep to them.

1. **Zone-test every footprint.** Before any housing is drawn on a parcel, query the LIST zone layer at
   each building footprint (large titles: several points). 41 Church Street had three townhouses drawn on
   Commercial land because only the lot centre had been tested.
2. **No housing concept on a non-housing zone.** Commercial, industrial, Open Space, Future Urban and
   rural zones get a statement that says so, not a design.
3. **The LIST outranks the listing.** Agents' zone and area claims were wrong or stale on four of sixteen
   properties. Record both and flag the conflict; the LIST can also lag a recent rezoning.
4. **Say what is not verified.** Each statement has a "Not checked" footer and warn rows. Do not turn
   an assumption into a tick. "Approved" always means "advertised as approved, permit not sighted".
5. **There is no FSR control** in the Tasmanian residential or business zones used here. Martin asked for
   FSR; statements show a ratio for reference and say it is not a control.
6. **Do not scrape realestate.com.au or domain.com.au.** Both refuse automated access. The fetcher reads
   only pages DevelopmentReady's robots.txt allows (result pages and `?page=`), one request at a time with
   a pause. Do not add a source without reading its robots.txt and terms first. Listings so far
   came from developmentready.com.au, realcommercial.com.au (partly blocked) and agency sites. Options
   discussed with Martin and not yet chosen: saved-search email alerts, saved result pages in a folder,
   a licensed feed.
7. **One page per statement.** `--pdf` prints page counts; fix any that spill.
8. **Screening, not advice.** Keep the disclaimer in the app and on every statement.
9. **Compute centroids relative to a corner.** The area-weighted centroid formula on raw longitude and
   latitude (or MGA metres) loses precision: a 408 m2 lot came out 40 m off and read the neighbour's zone.
   `list.js` and `geometry.py` both subtract the first corner before the sums.
10. **An approval is not a housing approval.** The result pages say "Development Approved" without saying
    for what (child care, warehouse). The automatic grade is raised to A only for plainly residential
    listings in a housing zone.

## How the townhouse fit test works

`townhouse.py` works in a local grid per site: origin `O`, `u` along a chosen boundary, `v` at right
angles. Rows of rectangles (`W` along `u`, `D` along `v`) are stepped along `u` in 0.25 m moves and kept
when every perimeter sample is inside the lot, at least `sb` from every boundary, at least `fs` from the
frontage edges, and the private yard behind it is inside the lot. `extra_setbacks` adds rules such as
4.5 m from the rear boundary of a street-front lot. Driveways, visitor bays and labels are placed by hand
in the site config. It does not check slope, sunlight, parking numbers, services or overlays, and it is
not a design.

Yards must not sit exactly on a boundary line (the point-in-polygon test is unreliable there): offset
them by 0.3 m, as the Giblin Street rows do.

## State of the 16 properties (23 December 2026)

| Id | Site | Result | Main open point |
| --- | --- | --- | --- |
| s1 | 3A Giblin St, Lenah Valley | 26 townhouses fit (zone ceiling) | Permit not sighted; slope |
| s2 | 41 Church St, North Hobart | 3 fit on the Inner Residential part | Exact zone line; Commercial rear not assessed |
| s3 | 441 Macquarie St, South Hobart | 8 fit; battleaxe lot | Inner Residential standards unverified; open space; contamination |
| s4 | Lot 8, 1 Dylan St, Brighton | No plan possible | Lot 8 is not a title on the LIST; listing probably expired |
| s5 | 234-250 Elizabeth St, Hobart | About 135 apartments, indicative | Hobart SAP heights not extracted |
| s6 | 247 Elizabeth St, Hobart | Up to about 50 apartments | Heritage precinct; SAP heights |
| s7 | Bayfield St, Rosny Park | About 130 apartments, indicative | Neighbouring zones not tested |
| s8 | 81 Mockridge Rd, Clarendon Vale | 12 to 24 apartments | Housing is discretionary |
| s9 | 93 Pass Rd, Rokeby | Agent says 83 lots approved | Split General Residential / Open Space; Paranville SAP |
| s10 | 471 Cambridge Rd + 528, 540 Pass Rd | No extra lots | LIST says Rural Living B, listing says General Residential |
| s11 | 203-205 Old Beach Rd | No lots until rezoned | LIST says Future Urban, listing says General Residential |
| s12 | 4 Spring Farm Rd, Kingston | No housing concept | LIST title is 408 m2 vs 1,388 m2 advertised; interim scheme |
| s13 to s16 | McIntyre St x2, Greenbanks Rd, Bluemetal Dr | No housing concept | Industrial zones; 48 McIntyre St is part Landscape Conservation (found 23 Dec) |

Listing dates are unknown for 15 of 16 (the sources did not show them). Several listings had offer
deadlines in December 2026 or earlier and may be gone.

## Backlog Martin has asked about or agreed is next

- A listing source for ordinary residential stock (see rule 6). This is the largest gap.
- Verify Inner Residential standards against SPP clause 9.4, and extract the Hobart Specific Area Plans.
- Parking code numbers.
- Frontage tests for the unit and subdivision sites (only s1 to s3 had boundaries tested for roads).
- Concept lot layouts for subdivisions, once a site is confirmed as General Residential.
- More sources for "Get latest listings" (only DevelopmentReady so far), and a way to turn a fetched
  listing into a reviewed one with a feasibility statement without hand-editing the generators.
- Measure the share of a split-zoned title in each zone (the five-point test only detects the split).
- Multi-title sales: only the first title found is zone-tested; the advertised area is used for yield.

## Conventions

- Plain language in the app and statements; Martin is not a planner and neither is his friend.
- Australian spelling. Areas in m2 or ha, lengths in metres.
- JavaScript in `src/` is plain browser script with no dependencies beyond Leaflet (inlined at build time); `getLatest()` is the one async function. The desktop side has one dependency, `node-html-parser`.
- Python is standard library only so it runs anywhere without setup.
- The installers are unsigned. macOS builds are produced but have never been run on a Mac.
