# Querying the LIST

The LIST publishes ArcGIS REST services at `https://services.thelist.tas.gov.au/arcgis/rest/services/Public/`.
These are the queries that produced `tools/feasibility/list_data.py`. Coordinates are GDA94 / MGA zone 55
(`28355`), in metres. LIST web service terms and attribution apply.

## Services and layers

| Service | Layer | Contents |
| --- | --- | --- |
| `CadastreAndAdministrative/MapServer` | 38 | Cadastral parcels. Fields include `PID`, `VOLUME`, `FOLIO`, `CAD_TYPE1`, `COMP_AREA`, `MEAS_AREA`, `PROP_ADD` |
| `PlanningOnline/MapServer` | 2 | Cadastral parcels (same data; use with `outFields=*`) |
| `PlanningOnline/MapServer` | 13 | Tasmanian Planning Scheme zones (`ZONE`, `ZONE_NO`, `ZONESUBGRP`, `LPS`) |
| `PlanningOnline/MapServer` | 14 | TPS code overlays (bushfire, heritage, landslip, flood, natural assets, airport) |
| `PlanningOnline/MapServer` | 15 | TPS general overlays (Specific Area Plans, Site-specific Qualifications) |
| `PlanningOnline/MapServer` | 3, 4, 5 | Kingborough Interim Planning Scheme 2015 zones and overlays |

## Recipes

Parcel boundary by address (addresses are upper case; `%25` is `%`, `%27` is `'`):

```
.../CadastreAndAdministrative/MapServer/38/query?where=PROP_ADD+LIKE+%27441+MACQUARIE+ST%25%27&outFields=*&outSR=28355&geometryPrecision=1&f=json
```

Several titles in one call: join conditions with `+OR+`, or use `PID+IN+(1,2,3)`. For large rural titles
add `&maxAllowableOffset=3` to thin the boundary.

Zone and every overlay at one point, in one call:

```
.../PlanningOnline/MapServer/identify?geometry=525425,5251010&sr=28355&layers=all:13,14,15&tolerance=0&mapExtent=0,0,9e6,9e6&imageDisplay=9,9,96&returnGeometry=false&f=json
```

Zone only at a point (used to test each townhouse footprint):

```
.../PlanningOnline/MapServer/13/query?geometry=526153.6,5252960.0&geometryType=esriGeometryPoint&inSR=28355&outFields=ZONE&returnGeometry=false&f=json
```

Is a boundary a street frontage? Query layer 2 at a point about 4 m outside the boundary. A result with
`CAD_TYPE1` of `Casement` and tenure `Local Government Authority` is a road; `Private Parcel` is a neighbour.

### Address to title, then zone at five points (used by "Get latest listings")

`electron/sources/list.js` does this for each new listing:

1. Parcel query on layer 38 with `where=PROP_ADD LIKE '<number> <STREET NAME> %<SUBURB> TAS%'`,
   `outFields=*`, `outSR=4326`. The street type is dropped because the LIST abbreviates it (ST, RD, DR).
   For "203-205" it tries the range, then the first number.
2. Up to five points inside the title (centre, then towards each corner), one identify call each on
   layers 3, 4, 5, 13, 14, 15. More than one zone across the points is reported as split zoning.
3. If no title matches, one parcel in the suburb (`resultRecordCount=1`) gives a rough pin and the
   record says so.

Run live on 23 December 2026 for 13 listings plus two test addresses: 85 requests in 27 seconds, one at
a time, no refusals. It found the known split at 41 Church Street and 93 Pass Road, and a new one at
48 McIntyre Street (Light Industrial with Landscape Conservation).

## Things that went wrong

- **Send one request at a time.** Fifteen parallel requests hit a rate limit.
- **Lists of `outFields` failed** on layer 38; `outFields=*` works.
- **A street address can be the wrong title.** `4 SPRING FARM RD` returns a 408 m2 title against 1,388 m2
  advertised, and "Lot 8, 1 Dylan St" has no title of its own yet. Compare `COMP_AREA` with the listing.
- **One point is not the whole lot.** 41 Church Street and 93 Pass Road are split across two zones.
  Test every footprint, and several points on large titles.
- **The zone layer can disagree with the listing.** 471 Cambridge Rd (Rural Living B) and 203-205 Old
  Beach Rd (Future Urban) are both advertised as General Residential. The layer may lag a rezoning;
  confirm with the council.
- **Centroid 40 m off on a small lot.** The area-weighted centroid computed on raw longitude and latitude
  lost precision and put 4 Spring Farm Road's point on the neighbouring Inner Residential land. Subtract
  the first corner before summing.
- **One point misses split zoning.** Test several points on the title, not only the centre.
