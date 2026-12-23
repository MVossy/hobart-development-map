"""Site summary statements (no fitted layout): one configuration per property id. See summary.py."""
from list_data import D
from geometry import fmt_area
from summary import build, HATCH

OK = "#f3f6f1"; RED = "#f9dcdc"; AMB = "#fdf3e1"


def sub(council):
    return "Feasibility statement &middot; desktop screening, 10 December 2026 &middot; %s" % council


SRC = "<b>Sources:</b> parcels, zones and overlays from the LIST public map services, queried 10 Dec 2026; boundary lengths are from LIST coordinates, not a survey. "
END = " This is a screening estimate, not planning advice or a permit assessment; have a planner confirm before making an offer."
LEG_OUT = '<span class="sw" style="background:#f3f6f1"></span>title boundary.'
LEG_ENV = '<span class="sw" style="background:#f9dcdc"></span>building envelope tested (whole site).'


def units_cap(site_area, cover, floors, net=0.8, avg_unit=75):
    """Indicative apartments per floor and in total: site area x share built on x usable share / average apartment."""
    per = int(site_area * cover * net / avg_unit)
    return per, per * floors


R = {}
# ---------------- s5: 234-250 Elizabeth St ----------------
ks = ["eliz234", "eliz236", "eliz242f2", "eliz242f3"]; A = sum(D[k]["comp"] for k in ks); per, tot = units_cap(A, 0.7, 5)
R["s5"] = dict(file="234-250-Elizabeth-St-Feasibility", parcels=[(D[k]["ring"], l, RED) for k, l in zip(ks, ["234", "236-240", "242-250", "242-250"])], scale=20, lmin=14,
 title="234-250 Elizabeth Street, Hobart", sub=sub("Hobart City Council"), amber=True,
 big="About %d apartments" % tot, verdict="as an indicative capacity only, on the state default height of 20 m. A Hobart area plan sets the real height limit here and is not yet applied, so the true figure may be lower or higher. The agent advertises an approval; that permit was not sighted.",
 facts=[("Asking", "Contact agent"), ("Listing date", "Not shown on the listing"), ("Site", "Four titles totalling %s (listing says 3,718 m\u00b2)" % fmt_area(A)), ("Test basis", "Shops or offices at ground level, 5 floors of apartments above")],
 legend=LEG_ENV,
 notes=[((526128, 5252684), "Elizabeth Street (frontage about 70 m)", -28, "700")],
 rows=[("Planning scheme", "Tasmanian Planning Scheme, Hobart Local Provisions Schedule (state scheme applies)", "LIST zoning layer", "info"),
 ("Zone", "Central Business. The listing says Commercial; the LIST does not agree.", "LIST: zone 16, tested at one point", "warn"),
 ("Housing allowed?", "Yes above ground floor level (permitted use). Ground-floor housing is discretionary.", "State provisions 16.2", "ok"),
 ("Height", "State default 20 m, about 6 storeys. The Hobart Central Business Zone Specific Area Plan (Fringe Area, Central Business Heights) overrides it here; its limits are not yet extracted.", "Not confirmed", "warn"),
 ("Frontage and setbacks", "About 70 m to Elizabeth Street, inferred from the lot pattern. The zone expects buildings at the street edge; no site coverage limit.", "Frontage not tested", "warn"),
 ("Capacity estimate", "70%% of the site built on, 80%% of floor area usable, 75 m\u00b2 average apartment: about %d apartments per floor, %d over 5 floors." % (per, tot), "Assumptions, not a design", "warn"),
 ("Each apartment needs", "8 m\u00b2 balcony at least 1.5 m deep and 6 m\u00b3 of secure storage.", "State provisions 16.4.6", "info"),
 ("Floor space ratio", "Not a control in this zone. The estimate above equals a ratio of about 4.2 including the ground floor.", "Not applicable", "info"),
 ("Overlays", "Place or precinct of archaeological potential. Expect an archaeological assessment before excavation.", "Constraint found", "warn")],
 foot="<b>Not checked:</b> the permit and its expiry; the Specific Area Plan height and design rules; heritage listing of existing buildings; parking; title and easements; neighbouring zones. " + SRC + "Zone rules from State Planning Provisions clause 16 (2022 copy). Listing: developmentready.com.au." + END)
# ---------------- s6: 247 Elizabeth St ----------------
A = D["eliz247"]["comp"]; per, tot = units_cap(A, 0.7, 5)
R["s6"] = dict(file="247-Elizabeth-St-Feasibility", parcels=[(D["eliz247"]["ring"], "247", RED)], scale=10, lmin=10,
 title="247 Elizabeth Street, Hobart", sub=sub("Hobart City Council"), amber=True,
 big="Up to about %d apartments" % tot, verdict="as an indicative ceiling on the state default height of 20 m. The site is in a local heritage precinct and under a Hobart area plan that sets its own height limit, so expect less. No permit is advertised.",
 facts=[("Asking", "Offers in excess of $4,950,000"), ("Listing date", "Not shown on the listing"), ("Site", "%s on one title (listing says 1,389 m\u00b2)" % fmt_area(A)), ("Test basis", "Shops or offices at ground level, 5 floors of apartments above")],
 legend=LEG_ENV,
 notes=[((526104, 5252694), "Elizabeth Street (frontage 28 m)", -29, "700")],
 rows=[("Planning scheme", "Tasmanian Planning Scheme, Hobart Local Provisions Schedule (state scheme applies)", "LIST zoning layer", "info"),
 ("Zone", "Central Business", "LIST: zone 16, tested at one point", "ok"),
 ("Housing allowed?", "Yes above ground floor level (permitted use). Ground-floor housing is discretionary.", "State provisions 16.2", "ok"),
 ("Height", "State default 20 m, about 6 storeys. The Hobart Central Business Zone Specific Area Plan (Fringe Area, Central Business Heights) overrides it here; its limits are not yet extracted.", "Not confirmed", "warn"),
 ("Heritage", "Local heritage precinct. Demolition and new building are assessed against the heritage code, which commonly limits height and bulk.", "Constraint found", "warn"),
 ("Frontage", "28 m to Elizabeth Street, inferred from the lot pattern; lot is about 58 m deep.", "Frontage not tested", "warn"),
 ("Capacity estimate", "70%% of the site built on, 80%% of floor area usable, 75 m\u00b2 average apartment: about %d apartments per floor, %d over 5 floors." % (per, tot), "Assumptions, not a design", "warn"),
 ("Each apartment needs", "8 m\u00b2 balcony at least 1.5 m deep and 6 m\u00b3 of secure storage.", "State provisions 16.4.6", "info"),
 ("Overlays", "Place or precinct of archaeological potential, in addition to the heritage precinct.", "Constraint found", "warn")],
 foot="<b>Not checked:</b> the Specific Area Plan height and design rules; what the heritage precinct requires; existing buildings and leases; parking; title and easements. " + SRC + "Zone rules from State Planning Provisions clause 16 (2022 copy). Listing: realcommercial.com.au." + END)
# ---------------- s7: Bayfield St ----------------
ks = ["bay21", "bay23", "bay25", "cam126"]; A = sum(D[k]["comp"] for k in ks); per, tot = units_cap(A, 0.7, 5)
R["s7"] = dict(file="Bayfield-St-Rosny-Park-Feasibility", parcels=[(D[k]["ring"], l, RED) for k, l in zip(ks, ["21", "23", "25", "126 Cambridge Rd"])], scale=20, lmin=15,
 title="21, 23 & 25 Bayfield Street and 126 Cambridge Road, Rosny Park", sub=sub("Clarence City Council"), amber=True,
 big="About %d apartments" % tot, verdict="as an indicative capacity on the zone's 20 m height limit. The height drops to 8.5 or 9.5 m within 10 m of residential zones, which was not tested, and no permit is advertised.",
 facts=[("Asking", "Expressions of interest closing 17 Dec 2026, 4pm"), ("Listing date", "Not shown on the listing"), ("Site", "Four titles totalling %s (listing says 3,596 m\u00b2)" % fmt_area(A)), ("Test basis", "Shops or offices at ground level, 5 floors of apartments above")],
 legend=LEG_ENV,
 rows=[("Planning scheme", "Tasmanian Planning Scheme, Clarence Local Provisions Schedule (state scheme applies)", "LIST zoning layer", "info"),
 ("Zone", "Central Business, as the listing states", "LIST: zone 16, tested at one point", "ok"),
 ("Housing allowed?", "Yes above ground floor level (permitted use). Ground-floor housing is discretionary.", "State provisions 16.2", "ok"),
 ("Height", "20 m, about 6 storeys. Not more than 8.5 m within 10 m of a General Residential zone, or 9.5 m within 10 m of Inner Residential.", "State provisions 16.4.1; neighbours' zones not tested", "warn"),
 ("Frontage and setbacks", "Street boundaries on Bayfield Street and Cambridge Road not identified. Buildings are expected at the street edge; 6 m or half the wall height from any residential zone.", "Frontage not tested", "warn"),
 ("Capacity estimate", "70%% of the site built on, 80%% of floor area usable, 75 m\u00b2 average apartment: about %d apartments per floor, %d over 5 floors." % (per, tot), "Assumptions, not a design", "warn"),
 ("Each apartment needs", "8 m\u00b2 balcony at least 1.5 m deep and 6 m\u00b3 of secure storage.", "State provisions 16.4.6", "info"),
 ("Floor space ratio", "Not a control in this zone. The estimate equals a ratio of about 4.2 including the ground floor.", "Not applicable", "info"),
 ("Overlays", "Airport obstacle limitation area (a height ceiling far above 20 m in most of Rosny). Local area plans were not read for this site.", "Part checked", "warn")],
 foot="<b>Not checked:</b> zones of neighbouring land; any Clarence Specific Area Plan; existing buildings and leases; parking; title and easements. " + SRC + "Zone rules from State Planning Provisions clause 16 (2022 copy). Listing: developmentready.com.au." + END)
# ---------------- s8: 81 Mockridge Rd ----------------
A = D["mock81"]["comp"]; per = int(A * 0.6 * 0.8 / 75)
R["s8"] = dict(file="81-Mockridge-Rd-Feasibility", parcels=[(D["mock81"]["ring"], "81", RED)], scale=10, lmin=9,
 title="81 Mockridge Road, Clarendon Vale", sub=sub("Clarence City Council"), amber=True,
 big="%d to %d apartments" % (per, 2 * per), verdict="as an indicative capacity above ground-floor shops, within the zone's 9 m height limit. Housing here is at the council's discretion. The agent advertises an approved commercial and residential project; that permit was not sighted.",
 facts=[("Asking", "Offers in excess of $1,000,000"), ("Listing date", "Not shown on the listing"), ("Site", "%s on one title (listing says 2,024 m\u00b2)" % fmt_area(A)), ("Test basis", "Shops at ground level, one or two floors of apartments above")],
 legend=LEG_ENV,
 rows=[("Planning scheme", "Tasmanian Planning Scheme, Clarence Local Provisions Schedule (state scheme applies)", "LIST zoning layer", "info"),
 ("Zone", "Local Business, as the listing states", "LIST: zone 14, tested at one point", "ok"),
 ("Housing allowed?", "Discretionary, above ground floor level or to the rear of premises. The council can refuse it.", "State provisions 14.2", "warn"),
 ("Height", "9 m: ground floor plus one upper floor comfortably, two only with low ceilings.", "State provisions 14.4.1", "ok"),
 ("Frontage and setbacks", "Street boundary not identified. Buildings are expected at the street edge; 4 m or half the wall height from any residential zone.", "Frontage not tested", "warn"),
 ("Capacity estimate", "60%% of the site built on, 80%% of floor area usable, 75 m\u00b2 average apartment: about %d apartments per upper floor." % per, "Assumptions, not a design", "warn"),
 ("Each apartment needs", "8 m\u00b2 balcony at least 1.5 m deep and 6 m\u00b3 of secure storage.", "State provisions 14.4.6", "info"),
 ("Floor space ratio", "Not a control in this zone.", "Not applicable", "info"),
 ("Overlays", "Airport obstacle limitation area only, at the point tested.", "Part checked", "warn")],
 foot="<b>Not checked:</b> the permit, what it approves and its expiry; zones of neighbouring land; parking; title and easements. " + SRC + "Zone rules from State Planning Provisions clause 14 (2022 copy). Listing: developmentready.com.au." + END)
# ---------------- s9: 93 Pass Rd ----------------
A = D["pass93"]["comp"]
R["s9"] = dict(file="93-Pass-Rd-Feasibility", parcels=[(D["pass93"]["ring"], "", OK)], scale=100, lmin=120, amber=True,
 points=[(p, "#2a9d4a" if z.startswith("General") else "#8e6bbf", "GR" if z.startswith("General") else "Open Space") for p, z in D["pass93"]["zone_pts"]],
 title="93 Pass Road, Rokeby", sub=sub("Clarence City Council"),
 big="83 lots, by the agent's account", verdict="This yield could not be confirmed independently. The LIST shows the title split between General Residential and Open Space under the Paranville Specific Area Plan, and where the zone lines run was not mapped.",
 facts=[("Asking", "Expressions of interest, closing 10 December"), ("Listing date", "Not shown on the listing"), ("Site", "%s on one title (listing says 24.06 ha)" % fmt_area(A)), ("Test basis", "Zone sampled at four points across the title")],
 legend='<span class="sw" style="background:#2a9d4a"></span>point tested General Residential<span class="sw" style="background:#8e6bbf"></span>point tested Open Space.',
 rows=[("Planning scheme", "Tasmanian Planning Scheme, Clarence Local Provisions Schedule (state scheme applies)", "LIST zoning layer", "info"),
 ("Zone", "Mixed. Two of four points tested are General Residential (south-west and east), two are Open Space (centre and north-west). The listing gives no zone.", "LIST, four points", "warn"),
 ("Local overrides", "Paranville Specific Area Plan. It can change lot sizes and layout rules; not yet extracted.", "Not assessed", "warn"),
 ("Housing lots allowed?", "Yes on the General Residential part: 450 m\u00b2 minimum lot, 12 m frontage. Not on the Open Space part.", "State provisions 8.6.1", "ok"),
 ("Yield", "83 lots across 24 ha is about 3.5 lots per hectare, far below what General Residential allows, which fits a site where much of the land is open space.", "Agent's figure; plausible", "info"),
 ("Overlays", "Bushfire-prone area; priority vegetation area; low landslip hazard band; airport obstacle limitation area. All at the centre point.", "Constraints found", "warn"),
 ("Timing", "Expressions of interest close on the date of this statement.", "Check with agent", "warn")],
 foot="<b>Not checked:</b> the subdivision permit, its staging and expiry; the zone boundary lines; the Specific Area Plan; services and road access; title and easements. " + SRC + "Zone rules from State Planning Provisions clause 8 (2022 copy). Listing: developmentready.com.au." + END)
# ---------------- s10: 471 Cambridge Rd, 528 & 540 Pass Rd ----------------
ks = ["cam471", "pass540", "pass528"]; A = sum(D[k]["comp"] for k in ks)
R["s10"] = dict(file="471-Cambridge-Rd-Feasibility", parcels=[(D[k]["ring"], l, AMB) for k, l in zip(ks, ["471 Cambridge Rd  2.00 ha", "540 Pass Rd  2.00 ha", "528 Pass Rd  1.75 ha"])], scale=50, lmin=60, amber=True,
 points=[(D[k]["zone_pt"], "#c27c0e", "") for k in ks],
 title="471 Cambridge Road and 528 & 540 Pass Road, Mornington", sub=sub("Clarence City Council"),
 big="No extra lots today", verdict="The listing says General Residential, but the LIST shows all three titles as Rural Living Zone B, where the minimum lot is 2 ha. Each title is already at or under that size. Any yield depends on a rezoning.",
 facts=[("Asking", "Expressions of interest / private treaty"), ("Listing date", "Not shown on the listing"), ("Site", "Three titles totalling %s (listing says 5.76 ha)" % fmt_area(A)), ("Test basis", "Zone tested at one point on each title")],
 legend='<span class="sw" style="background:#fdf3e1"></span>Rural Living Zone B<span class="sw" style="background:#c27c0e"></span>point tested.',
 rows=[("Planning scheme", "Tasmanian Planning Scheme, Clarence Local Provisions Schedule (state scheme applies)", "LIST zoning layer", "info"),
 ("Zone", "Rural Living Zone B on all three titles. The listing says General Residential; the LIST does not agree.", "LIST, three points", "warn"),
 ("Minimum lot", "2 ha, or 1.6 ha at the council's discretion; 40 m frontage.", "State provisions 11.5.1", "info"),
 ("Yield under current zone", "None. The titles are 2.00, 2.00 and 1.75 ha; splitting any one would need 3.2 ha at the discretionary floor.", "No potential", "warn"),
 ("If rezoned General Residential", "After 25% for roads, 5.75 ha at 450 m\u00b2 gives a ceiling of about 96 lots. A rezoning is decided by the Tasmanian Planning Commission and can take years.", "Speculative", "warn"),
 ("What to ask", "Whether a rezoning has been approved or lodged. The LIST zoning could lag a recent amendment.", "Ask the council", "warn"),
 ("Overlays", "Bushfire-prone area; airport obstacle limitation area.", "Constraints found", "warn")],
 foot="<b>Not checked:</b> any current rezoning application; the Urban Growth Boundary; services; slope; title and easements. " + SRC + "Zone rules from State Planning Provisions clauses 8 and 11 (2022 copies). Listing: developmentready.com.au." + END)
# ---------------- s11: 203-205 Old Beach Rd ----------------
ks = ["ob205", "ob203"]; A = sum(D[k]["comp"] for k in ks)
R["s11"] = dict(file="203-205-Old-Beach-Rd-Feasibility", parcels=[(D[k]["ring"], l, AMB) for k, l in zip(ks, ["205  3.02 ha", "203  3.66 ha"])], scale=50, lmin=70, amber=True,
 points=[(D[k]["zone_pt"], "#c27c0e", "") for k in ks],
 title="203-205 Old Beach Road, Old Beach", sub=sub("Brighton Council"),
 big="No lots until rezoned", verdict="The listing says General Residential, but the LIST shows both titles as Future Urban, a holding zone that keeps land unsubdivided until it is rezoned. The lot yield below is what a rezoning could unlock, not what can be approved now.",
 facts=[("Asking", "Contact agent"), ("Listing date", "About 7 Dec 2026"), ("Site", "Two titles totalling %s (listing says 5.51 ha)" % fmt_area(A)), ("Test basis", "Zone tested at one point on each title")],
 legend='<span class="sw" style="background:#fdf3e1"></span>Future Urban zone<span class="sw" style="background:#c27c0e"></span>point tested.',
 rows=[("Planning scheme", "Tasmanian Planning Scheme, Brighton Local Provisions Schedule (state scheme applies)", "LIST zoning layer", "info"),
 ("Zone", "Future Urban on both titles. The listing says General Residential; the LIST does not agree.", "LIST, two points", "warn"),
 ("Housing lots allowed?", "Not as a residential subdivision while the zone stands. This reading of the Future Urban zone is from general knowledge; its text was not opened.", "To confirm", "warn"),
 ("Area", "LIST totals 6.68 ha against 5.51 ha advertised. Part of one title may be excluded from the sale.", "Ask the agent", "warn"),
 ("If rezoned General Residential", "After 25% for roads, 450 m\u00b2 lots give a ceiling of about 91 lots on 5.51 ha, or 111 on 6.68 ha.", "Speculative", "warn"),
 ("What to ask", "Whether a rezoning or structure plan has been approved. The LIST zoning could lag a recent amendment.", "Ask the council", "warn"),
 ("Overlays", "Bushfire-prone area on both; waterway protection area and priority vegetation area on number 205.", "Constraints found", "warn")],
 foot="<b>Not checked:</b> any current rezoning application; sewer and water capacity; road access; slope; title and easements. " + SRC + "Zone rules from State Planning Provisions clause 8 (2022 copy). Listing: developmentready.com.au." + END)
# ---------------- s4: Lot 8, 1 Dylan St ----------------
A = D["dylan1"]["comp"]
R["s4"] = dict(file="Lot-8-Dylan-St-Feasibility", parcels=[(D["dylan1"]["ring"], "1 Dylan St (parent title)", OK)], scale=20, lmin=20, amber=True,
 title="Lot 8, 1 Dylan Street, Brighton", sub=sub("Brighton Council"),
 big="No plan possible yet", verdict="Lot 8 is not on the LIST as its own title, so its boundary, frontage and shape are unknown. The parent title is General Residential. If Lot 8 is 3,560 m\u00b2 as advertised, density would allow up to 10 dwellings.",
 facts=[("Asking", "Expressions of interest; the closing date shown was 9 July 2026"), ("Listing date", "Not shown on the listing"), ("Site", "Lot 8 advertised at 3,560 m\u00b2, within a parent title of %s" % fmt_area(A)), ("Test basis", "Zone tested at one point on the parent title")],
 legend=LEG_OUT,
 rows=[("Planning scheme", "Tasmanian Planning Scheme, Brighton Local Provisions Schedule (state scheme applies)", "LIST zoning layer", "info"),
 ("Zone", "General Residential on the parent title, as the listing states", "LIST: zone 8, one point", "ok"),
 ("Local overrides", "South Brighton Specific Area Plan. It can change lot and dwelling rules; not yet extracted.", "Not assessed", "warn"),
 ("Lot 8 boundary", "Not on the LIST. Where Lot 8 sits within the parent title is unknown, so no layout is drawn.", "Needs the plan of subdivision", "warn"),
 ("Density, if housing", "3,560 m\u00b2 at 325 m\u00b2 per dwelling gives a ceiling of 10 dwellings.", "State provisions 8.4.1", "info"),
 ("Approved use", "Childcare centre, by the agent's account. Housing would need a new application.", "Not sighted", "warn"),
 ("Listing status", "The expression of interest date has passed; it may be sold.", "Check with agent", "warn"),
 ("Overlays", "Bushfire-prone area.", "Constraint found", "warn")],
 foot="<b>Not checked:</b> the plan of subdivision; the childcare permit; the Specific Area Plan; services; title and easements. " + SRC + "Zone rules from State Planning Provisions clause 8 (2022 copy). Listing: developmentready.com.au." + END)


# ---------------- sites whose zone does not provide for housing ----------------
def nonres(pid, key, file, title, council, lab, zone, scheme, asking, listed_area, approved, extra_rows, scale, overlays, src):
    A = D[key]["comp"]
    R[pid] = dict(file=file, parcels=[(D[key]["ring"], lab, HATCH)], scale=scale, amber=True,
     title=title, sub=sub(council), big="No housing concept",
     verdict="The land is zoned %s, which is not a housing zone, so no residential design is drawn. %s" % (zone, approved),
     facts=[("Asking", asking), ("Listing date", "Not shown on the listing"), ("Site", "%s on the LIST (listing says %s)" % (fmt_area(A), listed_area)), ("Test basis", "Zone tested at one point on the title")],
     legend='<span class="sw" style="background:#f7d9d9"></span>no housing drawn: not a housing zone.',
     rows=[("Planning scheme", scheme, "LIST zoning layer", "info"), ("Zone", zone, "LIST, one point", "ok"),
      ("Housing allowed?", "No residential concept is drawn on this zone. The zone's use table was not opened; treat housing as not available.", "Zone test applied", "info")] + extra_rows + [("Overlays", overlays, "Constraints found", "warn")],
     foot="<b>Not checked:</b> the permit, if any, and its expiry; the zone's use table and standards; services; title and easements. " + SRC + "Listing: " + src + "." + END)


TPSC = "Tasmanian Planning Scheme, Clarence Local Provisions Schedule (state scheme applies)"
TPSB = "Tasmanian Planning Scheme, Brighton Local Provisions Schedule (state scheme applies)"
nonres("s12", "spring4", "4-Spring-Farm-Rd-Feasibility", "4 Spring Farm Road, Kingston", "Kingborough Council", "4", "Local Business", "Kingborough Interim Planning Scheme 2015. Kingborough is not yet under the state scheme; its new schedule is in hearings.", "Offers in excess of $800,000", "1,388 m\u00b2", "The agent advertises an approved medical centre.",
 [("Title mismatch", "The LIST title at this address is 408 m\u00b2; the listing says 1,388 m\u00b2. The sale may cover adjoining titles or a different lot.", "Ask the agent", "warn"), ("Rules that apply", "Interim scheme zone 20.0 Local Business. Its standards differ from the state zone of the same name and were not extracted.", "Not assessed", "warn")], 10, "Bushfire-prone area (interim scheme overlay).", "developmentready.com.au")
nonres("s13", "mc48", "48-McIntyre-St-Feasibility", "48 McIntyre Street, Mornington", "Clarence City Council", "48", "Light Industrial", TPSC, "For sale by offer", "9,548 m\u00b2", "The agent advertises an approved light industrial development.",
 [("Shape", "Triangular title of about 0.95 ha.", "LIST parcel", "info"),
  ("Split zoning", "Part of the title is zoned Landscape Conservation, not Light Industrial (five-point test, 23 Dec 2026). The zone line is not yet mapped.", "LIST zoning", "warn")],
 50, "Bushfire-prone area; road or railway attenuation area; low landslip hazard band; priority vegetation area; airport obstacle limitation area.", "developmentready.com.au")
nonres("s14", "mc44", "44-McIntyre-St-Feasibility", "44 McIntyre Street, Mornington", "Clarence City Council", "44", "Light Industrial", TPSC, "Offers in excess of $925,000 + GST", "1,951 m\u00b2", "The agent advertises it as an approved industrial site.",
 [("Area", "LIST and listing agree at 1,951 m\u00b2.", "LIST parcel", "ok")], 10, "Bushfire-prone area; road or railway attenuation area (South Arm Highway); airport obstacle limitation area.", "developmentready.com.au")
nonres("s15", "green14", "14-Greenbanks-Rd-Feasibility", "14 Greenbanks Road, Bridgewater", "Brighton Council", "14", "General Industrial", TPSB, "Offers in excess of $850,000", "3,950 m\u00b2", "No permit is advertised.",
 [("Local overrides", "Brighton Industrial Hub and Bridgewater Quarry Specific Area Plans. Not yet extracted.", "Not assessed", "warn")], 20, "Attenuation area (Bridgewater Quarry); bushfire-prone area.", "developmentready.com.au")
nonres("s16", "blue44", "44-Bluemetal-Dr-Feasibility", "44 Bluemetal Drive, Bridgewater", "Brighton Council", "44", "General Industrial", TPSB, "By offer", "8.10 ha", "No permit is advertised. Industrial lot subdivision is the likely play; its lot standards were not extracted.",
 [("Local overrides", "Brighton Industrial Hub and Bridgewater Quarry Specific Area Plans. Not yet extracted.", "Not assessed", "warn")], 100, "Attenuation area (Bridgewater Quarry); bushfire-prone area.", "developmentready.com.au")


def build_all():
    return {pid: (site["file"], build(site)) for pid, site in R.items()}
