"""Townhouse fit tests: one configuration per site. Each returns (file name, html, stats) through build_all()."""
import math
from list_data import D
from townhouse import build

SUB = "Townhouse feasibility statement &middot; desktop screening, 10 December 2026 &middot; Hobart City Council"
TPS = ("Planning scheme", "Tasmanian Planning Scheme, Hobart Local Provisions Schedule (state scheme applies)", "LIST zoning layer", "info")
END = " This is a screening estimate, not planning advice or a permit assessment; have a planner or building designer confirm before making an offer."
SITES = {}

# ---------------------------------------------------------------- s1: 3A Giblin Street, Lenah Valley (General Residential)
def _giblin_table(s):
    return [TPS,
        ("Zone", "General Residential. Townhouses 1, 13, 14 and 26 (the ends of both rows) each tested against the zoning layer: all General Residential.", "LIST: zone 8, schedule dated 22 Oct 2025", "ok"),
        ("Title area", "8,484 m\u00b2 measured on title (8,455 m\u00b2 computed)", "LIST parcel, PID 9594493", "info"),
        ("Street frontage", "26.1 m on the western boundary, the only boundary on a road. The lot runs about 165 m back from it.", "Existing lot; wide enough for two-way access", "ok"),
        ("Density", "26 dwellings = 326 m\u00b2 each. Minimum 325 m\u00b2 each, so 26 is the ceiling.", "Met, with 1 m\u00b2 to spare", "ok"),
        ("Front setback", "Minimum 4.5 m. Nearest townhouse is %.1f m from the frontage." % s["minf"], "Met", "ok"),
        ("Side and rear setbacks", "Two-storey walls need 3 m to stay inside the envelope (3 m high at the boundary, then 45\u00b0). Plan keeps %.1f m or more everywhere." % s["mind"], "Met as drawn", "ok"),
        ("Height", "Maximum 8.5 m. Two storeys assumed (about 7 m).", "Met by assumption", "ok"),
        ("Site coverage", "Maximum 50%%. Footprints total %.0f m\u00b2 = %.0f%%." % (s["cover"], s["pct"]), "Met", "ok"),
        ("Private open space", "60 m\u00b2 yard, 8 m deep, behind every townhouse. Standard is 60 m\u00b2 total with one area of 24 m\u00b2 at least 4 m wide.", "Met on area; yards of 1 to 13 face south", "ok"),
        ("Parking", "Double garage in each townhouse plus 7 visitor bays. Required numbers not yet checked against the parking code.", "To confirm", "warn"),
        ("Floor space ratio", "Not a control in this zone. For reference, 26 two-storey townhouses = about 3,500 m\u00b2 floor area, a ratio of 0.41.", "Not applicable", "info"),
        ("Overlays", "No code or general overlay returned at the centre of the lot. One point tested, not the whole boundary.", "Part checked", "warn")]

SITES["s1"] = dict(file="3A-Giblin-St-Feasibility", P=D["giblin3a"]["ring"], O=(524025.2, 5253433.1), u=(158.9, -25.9), front_edges=[5], sb=3.0, fs=4.5,
    rows=[dict(v0=8.3, D=9, W=7.5, yard=8, side=-1, n=13, start=4.6, stop=170), dict(v0=23.3, D=9, W=7.5, yard=8, side=1, n=13, start=33, stop=170)],
    drives=[[(-2, 17.3), (152, 17.3), (152, 23.3), (-2, 23.3)]],
    vis=[(133.5 + i * 2.6, 23.8, 2.6, 5.4) for i in range(7)],
    labels={5: "Road frontage 26.1 m", 1: "161 m \u00b7 strata units", 0: "55 m \u00b7 council land", 13: "north boundary \u00b7 private lots", 8: "38 m"},
    notes=[(70, 19.6, "shared driveway 6 m", 9.3), (142.5, 32.5, "7 visitor bays", 9.3)],
    margin=(16, 9, 9, 7), font=13, scale=20, planh=74,
    title="3A Giblin Street, Lenah Valley", sub=SUB,
    big=lambda s: "%d townhouses fit" % s["n"],
    verdict="on the density, setback, coverage and open space standards tested. That is the zone's ceiling and matches the 26 the agent advertises as approved. The approved plans were not sighted; this layout is an independent check, not the permit design.",
    facts=[("Asking", "Expressions of interest, offers over $3.5m + GST (Emily Green Property)"), ("Listing date", "Not shown on the listing"),
           ("Site", "8,484 m\u00b2; narrow 26 m road frontage opening to a block 55 to 63 m deep"), ("Test design", "Two-storey townhouses, each 7.5 &times; 9 m with a double garage")],
    table=_giblin_table,
    foot="<b>Not checked:</b> the permit itself and its expiry; title, covenants and easements; slope and levels (Lenah Valley sites are often steep); bushfire and other overlays beyond the centre point; sewer, water and stormwater capacity; sunlight to yards; traffic. <b>Sources:</b> parcel, zone and overlays from the LIST public map services, queried 10 Dec 2026. Development standards from State Planning Provisions clause 8.4 (General Residential), 2022 copy; recheck against the current text. Listing: developmentready.com.au." + END)

# ---------------------------------------------------------------- s2: 41 Church Street, North Hobart (split Inner Residential / Commercial)
def _church_table(s):
    return [TPS,
        ("Zone", "Split. Inner Residential for the first 27.5 m from Church Street, Commercial beyond 34.5 m; the line falls somewhere between. Each townhouse footprint tested against the zoning layer: all three are Inner Residential.", "LIST: zones 9 and 17, schedule dated 22 Oct 2025", "ok"),
        ("Rear of lot", "About 730 to 870 m\u00b2 is zoned Commercial under the Hobart Commercial Zone Specific Area Plan. No housing is drawn there; its rules are not yet extracted.", "Not assessed", "warn"),
        ("Title area", "1,449 m\u00b2 computed (listing says 1,448 m\u00b2). Inner Residential part: about 580 to 730 m\u00b2.", "LIST parcel, PID 9190223", "info"),
        ("Street frontage", "21.1 m to Church Street. Lot is 69 m deep; no road at the rear.", "Met", "ok"),
        ("Density", "3 dwellings need 600 m\u00b2 of Inner Residential land at 200 m\u00b2 each. Met only if that part is at least 600 m\u00b2; otherwise 2.", "To confirm by survey", "warn"),
        ("Front setback", "Minimum 3 m. Nearest townhouse is %.1f m from the street." % s["minf"], "Met", "ok"),
        ("Side and rear setbacks", "Two-storey walls need 3 m to stay inside the 45\u00b0 envelope. Plan keeps %.1f m or more everywhere." % s["mind"], "Met as drawn", "ok"),
        ("Height", "Maximum 9.5 m in Inner Residential. Two storeys assumed.", "Met by assumption", "ok"),
        ("Site coverage", "Maximum 50%%. Footprints total %.0f m\u00b2, about 30 to 38%% of the Inner Residential part." % s["cover"], "Met", "ok"),
        ("Private open space", "31 m\u00b2 yard, 4.4 m deep, behind each townhouse. If a 50 m\u00b2 total per dwelling applies, none meets it.", "Part met; to confirm", "warn"),
        ("Parking", "Garage in each townhouse plus 1 visitor bay. Required numbers not yet checked against the parking code.", "To confirm", "warn"),
        ("Floor space ratio", "Not a control in Inner Residential. For reference, 3 two-storey townhouses = about 440 m\u00b2 floor area.", "Not applicable", "info"),
        ("Overlays", "Place or precinct of archaeological potential, returned at the centre of the lot. Expect an archaeological assessment before excavation.", "Constraint found", "warn")]

SITES["s2"] = dict(file="41-Church-St-Feasibility", P=D["church41"]["ring"], O=(526142.3, 5252932.7), u=(47.9, 49.7), front_edges=[1, 2, 3], sb=3.0, fs=3.0,
    rows=[dict(v0=5.5, D=10.5, W=7.0, yard=4.4, side=1, n=3, start=3.0, stop=27.5)],
    drives=[[(-1, 0), (27.5, 0), (27.5, 5.5), (-1, 5.5)]],
    # zone line lies between 27.5 m and 34.5 m from the street (LIST point tests); beyond 34.5 m is Commercial
    shade=[([(27.5, -2), (34.5, -2), (34.5, 24), (27.5, 24)], "#f6e7c8"), ([(34.5, -2), (72, -2), (72, 24), (34.5, 24)], "#f0c9a8")],
    vis=[(24.6, 6.5, 2.6, 5.4)],
    labels={2: "Church St frontage 21.1 m", 0: "69 m \u00b7 private lots", 6: "69 m \u00b7 private lots", 9: "20.5 m \u00b7 private lot"},
    notes=[(13, 2.2, "driveway 5.5 m", -46), (52, 9.5, "Commercial zone", -46), (52, 13.5, "not assessed", -46), (31, 10.5, "zone line", 44)],
    margin=(14, 10, 7, 5), font=15, scale=10, planh=60, label_off=4.0,
    legend='<span class="sw" style="background:#f0c9a8"></span>Commercial zone<span class="sw" style="background:#f6e7c8"></span>zone line falls in this band. ',
    title="41 Church Street, North Hobart", sub=SUB,
    big=lambda s: "%d townhouses fit" % s["n"],
    verdict="on the Inner Residential part at the Church Street end, and possibly only 2 on density. The rear half of the lot is zoned Commercial and carries no housing in this test. The agent advertises approval for 7 dwellings across the whole lot; that permit was not sighted.",
    facts=[("Asking", "Expressions of interest (RWC Tasmania)"), ("Listing date", "Not shown; not confirmed as still for sale"),
           ("Site", "1,449 m\u00b2, about 21 m wide and 69 m deep, in two zones"), ("Test design", "Two-storey townhouses, each 7 &times; 10.5 m, off a side driveway")],
    table=_church_table,
    foot="<b>Not checked:</b> the permit itself and its expiry; what the Commercial zone and Specific Area Plan allow on the rear; the exact zone line; heritage listing; title, covenants and easements; slope; services; sunlight to yards (they face north-west); traffic. <b>Sources:</b> parcel, zones and overlays from the LIST public map services, queried 10 Dec 2026. Inner Residential standards from Glenorchy City Council's published summary, not yet verified against State Planning Provisions clause 9.4. Listing: rwctasmania.com." + END)

# ---------------------------------------------------------------- s3: 441 Macquarie Street, South Hobart (Inner Residential, battleaxe lot)
def _macq_table(s):
    return [TPS,
        ("Zone", "Inner Residential. Townhouses 1, 5, 6 and 8 (the ends of both rows) each tested against the zoning layer: all Inner Residential.", "LIST: zone 9, schedule dated 22 Oct 2025", "ok"),
        ("Title area", "1,958 m\u00b2 computed (listing says 1,951 m\u00b2)", "LIST parcel, PID 5584324", "info"),
        ("Street frontage", "8.4 m to Macquarie St, at the end of a 34 m access strip. Internal (battleaxe) lot.", "3.6 m minimum access width: met", "ok"),
        ("Density", "8 dwellings = 245 m\u00b2 each. Minimum 200 m\u00b2 each, so 9 is the ceiling.", "Met", "ok"),
        ("Front setback", "Minimum 3 m. Nearest townhouse is about %.0f m from the street." % s["minf"], "Met", "ok"),
        ("Side and rear setbacks", "Minimum 1.5 m side, 3 m rear; two-storey walls need 3 m to stay inside the 45\u00b0 envelope. Plan keeps %.1f m or more everywhere, 4.5 m from the rear of the street-front lot." % s["mind"], "Met as drawn", "ok"),
        ("Height", "Maximum 9.5 m. Two storeys assumed (about 7 m).", "Met by assumption", "ok"),
        ("Site coverage", "Maximum 50%%. Footprints total %.0f m\u00b2 = %.0f%%." % (s["cover"], s["pct"]), "Met", "ok"),
        ("Private open space", "24 m\u00b2 yard, 4 m deep, for each of 1 to 5; 36 m\u00b2 for 6 to 8. If a 50 m\u00b2 total per dwelling applies, none of the 8 meets it.", "Part met; to confirm", "warn"),
        ("Parking", "Two spaces inside each townhouse (tandem or double garage) plus 2 visitor bays. Required numbers not yet checked against the parking code.", "To confirm", "warn"),
        ("Floor space ratio", "Not a control in this zone. For reference, 8 two-storey townhouses = about 1,090 m\u00b2 floor area, a ratio of 0.56.", "Not applicable", "info"),
        ("Overlays", "No code or general overlay returned at the centre of the lot. One point tested, not the whole boundary.", "Part checked", "warn")]

_b = math.radians(318)      # the long boundaries bear 318 degrees; u runs north-west along them, v to the north-east
_AISLE_V = 12.3             # shared driveway occupies v 12.3 to 18.3, continuing the access strip
SITES["s3"] = dict(file="441-Macquarie-St-Feasibility", P=D["macq441"]["ring"], O=(525419.3, 5250991.2), u=(math.sin(_b), math.cos(_b)), flip=True,
    front_edges=[2], sb=3.0, fs=3.0, extra_setbacks=[([16], 4.5)],
    rows=[dict(v0=_AISLE_V + 6.0, D=11.0, W=6.0, yard=4.0, side=1, n=9, start=-20, stop=50),     # row A: tandem garage, yard to the north-east
          dict(v0=_AISLE_V - 8.0, D=8.0, W=9.0, yard=4.0, side=-1, n=3, start=0, stop=50)],      # row B: double garage, yard to the south-west
    drives=[[(-52, 12.6), (-13, 12.3), (31.5, _AISLE_V), (31.5, _AISLE_V + 6.0), (-13, _AISLE_V + 6.0), (-52, 18.1)]],
    vis=[(30.75 + i * 2.6, _AISLE_V - 5.4, 2.6, 5.4) for i in range(2)],
    labels={2: "Macquarie St frontage 8.4 m", 7: "45.5 m \u00b7 school land", 12: "39.4 m \u00b7 school land", 14: "47.2 m \u00b7 private lot", 16: "18.2 m"},
    label_offs={7: 7.0, 2: 4.5},
    notes=[(-30, 15, "access strip 8.4 m wide", 48), (12, 15.3, "shared driveway 6 m", 48), (33.4, 4.7, "2 visitor bays", 48)],
    margin=(13, 17, 12, 6), font=17, scale=10, planh=80,
    title="441 Macquarie Street, South Hobart", sub=SUB,
    big=lambda s: "%d townhouses fit" % s["n"],
    verdict="on the setback, density and coverage standards tested. The zone's density allows 9; the lot shape and garaged parking bring it to 8. Open space, parking numbers and overlays still need confirming, so this is not yet a confirmed complying scheme.",
    facts=[("Asking", "Expressions of interest, contact agent (RWC Tasmania)"), ("Listing date", "Not shown on the listing"),
           ("Site", "1,958 m&sup2; internal lot, old industrial use; school land on two sides"), ("Test design", "Two-storey townhouses: 1 to 5 are 6 &times; 11 m, 6 to 8 are 9 &times; 8 m")],
    table=_macq_table,
    foot="<b>Not checked:</b> title, covenants and easements; contamination from the former industrial use; heritage listing; slope and levels; sewer, water and stormwater capacity; sunlight to yards (those of 6 to 8 face south-west); traffic and waste collection. <b>Sources:</b> parcel, zone and overlays from the LIST public map services, queried 10 Dec 2026. Development standards from Glenorchy City Council's published summary of multiple-dwelling rules and are not yet verified against the current State Planning Provisions clause 9.4. Listing: developmentready.com.au." + END)

# Expected yields: the build fails if a code change alters a layout without this table being updated on purpose.
EXPECTED = {"s1": 26, "s2": 3, "s3": 8}


def build_all():
    out = {}
    for pid, site in SITES.items():
        html, stats = build(site)
        if stats["n"] != EXPECTED[pid]:
            raise SystemExit("%s: layout gives %d townhouses, expected %d" % (pid, stats["n"], EXPECTED[pid]))
        if not stats["visok"]:
            raise SystemExit("%s: a visitor bay falls outside the lot" % pid)
        out[pid] = (site["file"], html, stats)
    return out


if __name__ == "__main__":
    for pid, (name, html, stats) in build_all().items():
        print(pid, name, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in stats.items() if k != "centres"})
