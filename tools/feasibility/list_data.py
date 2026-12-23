"""Parcel boundaries, zones and overlays captured from the LIST (Land Information System Tasmania).

Queried 10 December 2026 through the public ArcGIS services (see docs/list-queries.md).
Coordinates are GDA94 / MGA zone 55 (EPSG:28355), in metres. `comp` is the LIST computed area in m2.
Boundaries are LIST cadastre coordinates, not survey data.
"""


def _off(ring, dx, dy):
    return [(round(x + dx, 1), round(y + dy, 1)) for x, y in ring]


D = {}

# --- townhouse sites -------------------------------------------------------------------------
D["macq441"] = dict(addr="441 MACQUARIE ST SOUTH HOBART", pid=5584324, comp=1957.6, zone="Inner Residential", lps="Hobart",
    overlays=[], ring=_off([(441.3,993.8),(450.9,983.6),(466.3,967.2),(458.3,964.6),(437.3,986.9),(423.7,992.5),(421.7,993.3),(419.3,991.2),(395.0,1017.8),(388.6,1024.8),(392.8,1025.9),(396.3,1026.8),(398.4,1027.3),(416.2,1031.9),(426.8,1034.5),(452.3,1006.6),(458.5,999.6)], 525000, 5250000))
D["giblin3a"] = dict(addr="3A GIBLIN ST LENAH VALLEY", pid=9594493, comp=8455.0, meas=8484.0, zone="General Residential", lps="Hobart",
    overlays=[], ring=_off([(191.3,462.1),(184.1,407.2),(141.0,414.2),(126.0,416.6),(84.8,423.4),(25.2,433.1),(29.5,458.8),(60.0,453.4),(63.7,474.8),(66.3,490.6),(71.3,489.5),(83.9,486.6),(96.6,483.7),(127.8,476.6),(135.7,474.8),(185.3,463.4),(190.5,462.2)], 524000, 5253000))
D["church41"] = dict(addr="41 CHURCH ST NORTH HOBART", pid=9190223, comp=1449.0, zone="Inner Residential / Commercial (split)", lps="Hobart",
    overlays=["Place or precinct of archaeological potential (Local Historic Heritage Code)", "Hobart Commercial Zone Specific Area Plan"],
    ring=_off([(190.2,982.4),(142.3,932.7),(138.3,936.7),(134.4,940.4),(127.1,947.4),(146.6,968.0),(151.6,972.4),(157.2,978.0),(163.2,984.1),(175.7,996.9),(180.4,992.5),(182.5,990.3),(186.0,986.7),(186.7,985.9)], 526000, 5252000))

# --- unit / apartment sites ------------------------------------------------------------------
D["eliz234"] = dict(addr="234 ELIZABETH ST HOBART", pid=9970060, comp=1447.5, meas=1449.0, zone="Central Business", lps="Hobart",
    overlays=["Place or precinct of archaeological potential (Local Historic Heritage Code)", "Hobart Central Business Zone Specific Area Plan: Central Business Fringe Area; Central Business Heights"],
    ring=[(526140.3,5252661.5),(526158.6,5252651.8),(526155.2,5252647.9),(526116.4,5252603.2),(526111.1,5252596.9),(526110.3,5252597.6),(526101.1,5252605.9),(526095.3,5252611.2),(526097.6,5252613.8),(526099.0,5252615.4),(526110.1,5252627.8),(526124.8,5252644.1),(526134.4,5252654.8)])
D["eliz236"] = dict(addr="236-240 ELIZABETH ST", pid=3566966, comp=1146.5,
    ring=[(526140.3,5252661.5),(526134.4,5252654.8),(526124.7,5252644.2),(526110.1,5252627.8),(526099.0,5252615.4),(526097.6,5252613.8),(526095.3,5252611.2),(526089.7,5252615.5),(526080.9,5252622.4),(526084.6,5252626.2),(526084.4,5252626.7),(526102.3,5252645.4),(526104.2,5252647.2),(526113.8,5252657.0),(526124.6,5252669.0)])
D["eliz242f2"] = dict(addr="242-250 ELIZABETH ST (folio 2)", pid=3566974, comp=812.6,
    ring=[(526084.4,5252626.7),(526081.7,5252629.4),(526074.9,5252636.5),(526078.4,5252640.2),(526077.0,5252641.6),(526082.1,5252646.1),(526085.8,5252649.3),(526087.8,5252651.4),(526090.0,5252653.7),(526092.2,5252656.0),(526098.5,5252662.3),(526101.6,5252665.4),(526104.1,5252667.9),(526111.5,5252675.4),(526118.7,5252671.7),(526124.6,5252669.0),(526113.8,5252657.0),(526104.2,5252647.2),(526102.3,5252645.4)])
D["eliz242f3"] = dict(addr="242-250 ELIZABETH ST (folio 3)", pid=3566974, comp=309.1,
    ring=[(526098.5,5252662.3),(526092.2,5252656.0),(526086.4,5252661.3),(526086.8,5252662.0),(526090.4,5252670.4),(526091.6,5252673.5),(526095.8,5252682.5),(526111.5,5252675.4),(526104.1,5252667.9),(526101.6,5252665.4)])
D["eliz247"] = dict(addr="247 ELIZABETH ST HOBART", pid=5662011, comp=1416.95, zone="Central Business", lps="Hobart",
    overlays=["Local heritage precinct (Local Historic Heritage Code)", "Place or precinct of archaeological potential", "Hobart Central Business Zone Specific Area Plan: Central Business Fringe Area; Central Business Heights"],
    ring=[(526142.5,5252757.4),(526155.7,5252748.4),(526143.5,5252729.8),(526123.3,5252700.4),(526125.2,5252699.1),(526121.8,5252692.6),(526097.4,5252706.4),(526101.7,5252712.8)])
D["bay21"] = dict(addr="21 BAYFIELD ST ROSNY PARK", pid=5072636, comp=1167.3, zone="Central Business", lps="Clarence",
    overlays=["Airport obstacle limitation area (Safeguarding of Airports Code)"], overlay_note="General overlay layer not read (response truncated)",
    ring=[(530359.5,5253841.0),(530352.3,5253823.5),(530347.0,5253825.7),(530334.7,5253830.8),(530356.2,5253886.1),(530375.1,5253878.1)])
D["bay23"] = dict(addr="23 BAYFIELD ST ROSNY PARK", pid=5072628, comp=809.5, ring=[(530393.7,5253870.3),(530378.0,5253833.2),(530359.5,5253841.0),(530375.1,5253878.1)])
D["bay25"] = dict(addr="25 BAYFIELD ST ROSNY PARK", pid=5072601, comp=797.7, ring=[(530411.2,5253861.2),(530396.5,5253825.5),(530378.0,5253833.2),(530393.7,5253870.3),(530410.7,5253863.1)])
D["cam126"] = dict(addr="126 CAMBRIDGE RD BELLERIVE", pid=5076434, comp=752.7, ring=[(530396.5,5253825.5),(530389.6,5253808.3),(530352.3,5253823.5),(530359.5,5253841.0),(530378.0,5253833.2)])
D["mock81"] = dict(addr="81 MOCKRIDGE RD CLARENDON VALE", pid=5221216, comp=2022.9, zone="Local Business", lps="Clarence",
    overlays=["Airport obstacle limitation area (Safeguarding of Airports Code)"],
    ring=[(536128.9,5251567.4),(536104.1,5251536.0),(536063.0,5251564.3),(536068.0,5251572.4),(536079.7,5251587.4),(536087.6,5251595.7)])

# --- land subdivision sites ------------------------------------------------------------------
D["pass93"] = dict(addr="93 PASS RD ROKEBY", pid=9541585, comp=240303.3, lps="Clarence",
    zone_pts=[((536450,5252280),"Open Space"),((536300,5252150),"General Residential"),((536700,5252300),"General Residential"),((536200,5252300),"Open Space")],
    overlays=["Paranville Specific Area Plan","Bushfire-prone areas","Priority vegetation area (Natural Assets Code)","Low landslip hazard band","Airport obstacle limitation area"],
    ring=[(536805,5252186),(536610,5252153),(536613,5252130),(536580,5252130),(536572,5252123),(536548,5252117),(536536,5252144),(536520,5252158),(536517,5252145),(536506,5252136),(536461,5252107),(536450,5252110),(536438,5252070),(536415,5252054),(536278,5252021),(536262,5252029),(536257,5252037),(536255,5252032),(536237,5252032),(536071,5252302),(536124,5252400),(536837,5252491),(536837,5252191)])
D["cam471"] = dict(addr="471 CAMBRIDGE RD MORNINGTON", pid=9617971, comp=19986.8, zone="Rural Living Zone B", lps="Clarence", zone_pt=(533700,5254880),
    overlays=["Bushfire-prone areas","Airport obstacle limitation area"],
    ring=[(533681,5254800),(533603,5254772),(533610,5254797),(533617,5254822),(533627,5254860),(533631,5254873),(533634,5254887),(533647,5254933),(533733,5254973),(533745,5254972),(533761,5254962),(533780,5254938),(533798,5254907)])
D["pass540"] = dict(addr="540 PASS RD CAMBRIDGE", pid=9143841, comp=19985.6, zone="Rural Living Zone B", lps="Clarence", zone_pt=(533700,5254780),
    overlays=["Bushfire-prone areas","Airport obstacle limitation area"],
    ring=[(533666,5254713),(533582,5254692),(533587,5254711),(533590,5254724),(533591,5254730),(533597,5254749),(533603,5254772),(533681,5254800),(533798,5254907),(533835,5254821)])
D["pass528"] = dict(addr="528 PASS RD CAMBRIDGE", pid=9154361, comp=17530.6, zone="Rural Living Zone B", lps="Clarence", zone_pt=(533700,5254690),
    overlays=["Bushfire-prone areas","Airport obstacle limitation area"],
    ring=[(533844,5254746),(533652,5254632),(533609,5254655),(533577,5254670),(533578,5254673),(533582,5254692),(533666,5254713),(533835,5254821),(533847,5254806),(533849,5254803),(533819,5254773)])
D["ob205"] = dict(addr="205 OLD BEACH RD OLD BEACH", pid=9740082, comp=30227.8, zone="Future Urban", lps="Brighton", zone_pt=(522560,5266240),
    overlays=["Bushfire-prone areas","Waterway and coastal protection area (Natural Assets Code)","Priority vegetation area (Natural Assets Code)"],
    ring=[(522672,5266325),(522675,5266276),(522678,5266232),(522681,5266181),(522614,5266183),(522560,5266184),(522473,5266133),(522456,5266179),(522430,5266274),(522453,5266276),(522456,5266280),(522461,5266275),(522467,5266273),(522469,5266279),(522469,5266286),(522464,5266299),(522508,5266305),(522509,5266301),(522532,5266304),(522531,5266308),(522592,5266315),(522595,5266306),(522607,5266284),(522626,5266280),(522637,5266284),(522647,5266290),(522646,5266301),(522647,5266306),(522658,5266310),(522657,5266323)])
D["ob203"] = dict(addr="203 OLD BEACH RD OLD BEACH", pid=9580524, comp=36579.9, zone="Future Urban", lps="Brighton", zone_pt=(522800,5266280),
    overlays=["Bushfire-prone areas"],
    ring=[(522736,5266366),(522757,5266353),(522767,5266360),(522768,5266343),(522863,5266356),(522867,5266356),(522868,5266352),(522917,5266136),(522921,5266069),(522919,5266056),(522886,5266083),(522843,5266155),(522793,5266217),(522756,5266231),(522678,5266232),(522675,5266276),(522672,5266325),(522670,5266355),(522687,5266330),(522697,5266340),(522701,5266352),(522703,5266360)])
D["dylan1"] = dict(addr="1 DYLAN ST BRIGHTON", pid=2598990, comp=10181.3, zone="General Residential", lps="Brighton",
    overlays=["South Brighton Specific Area Plan","Bushfire-prone areas"],
    ring=[(520506,5272061),(520518,5272127),(520519,5272130),(520522,5272132),(520525,5272132),(520632,5272112),(520622,5272013)])

# --- commercial / industrial sites -----------------------------------------------------------
D["spring4"] = dict(addr="4 SPRING FARM RD KINGSTON", pid=9781692, comp=407.9, zone="20.0 Local Business (Kingborough Interim Planning Scheme 2015)", lps="Kingborough (interim scheme)",
    overlays=["Bushfire Prone Areas (interim scheme overlay)"], note="LIST title at this address is 408 m2; listing says 1,388 m2 - listing may refer to a different title",
    ring=[(523435.7,5241279.9),(523414.3,5241265.8),(523410.4,5241271.4),(523404.9,5241278.3),(523427.0,5241293.0)])
D["mc48"] = dict(addr="48 MCINTYRE ST MORNINGTON", pid=2303259, comp=9543.2, zone="Light Industrial", lps="Clarence",
    overlays=["Bushfire-prone areas","Road or railway attenuation area","Low landslip hazard band","Airport obstacle limitation area"],
    ring=[(532219,5254424),(532229,5254425),(532292,5254425),(532138,5254247),(532157,5254379),(532183,5254375),(532215,5254425)])
D["mc44"] = dict(addr="44 MCINTYRE ST MORNINGTON", pid=2303208, comp=1950.8, zone="Light Industrial", lps="Clarence",
    overlays=["Bushfire-prone areas","Road or railway attenuation area (South Arm Highway)","Airport obstacle limitation area"],
    ring=[(532215,5254425),(532183,5254375),(532157,5254379),(532159,5254396),(532164,5254428),(532202,5254423),(532207,5254431),(532211,5254428)])
D["green14"] = dict(addr="14 GREENBANKS RD BRIDGEWATER", pid=9638584, comp=3950.0, zone="General Industrial", lps="Brighton",
    overlays=["Brighton Industrial Hub Specific Area Plan","Bridgewater Quarry Specific Area Plan","Attenuation area (Bridgewater Quarry)","Bushfire-prone areas"],
    ring=[(518937,5269694),(518873,5269686),(518857,5269728),(518940,5269756)])
D["blue44"] = dict(addr="44 BLUEMETAL DR BRIDGEWATER", pid=5035763, comp=80943.7, zone="General Industrial", lps="Brighton",
    overlays=["Brighton Industrial Hub Specific Area Plan","Bridgewater Quarry Specific Area Plan","Attenuation area (Bridgewater Quarry)","Bushfire-prone areas"],
    ring=[(519831,5270066),(519795,5269919),(519488,5269983),(519462,5269988),(519459,5270016),(519463,5270050),(519526,5270037),(519532,5270067),(519535,5270082),(519638,5270060),(519645,5270090),(519690,5270307),(519865,5270270),(519860,5270225),(519846,5270156)])

# Which parcel gives each app property its map pin (centroid of the ring).
PIN = {"s1":"giblin3a","s2":"church41","s3":"macq441","s4":"dylan1","s5":"eliz236","s6":"eliz247","s7":"bay23","s8":"mock81","s9":"pass93",
       "s10":"pass540","s11":"ob203","s12":"spring4","s13":"mc48","s14":"mc44","s15":"green14","s16":"blue44"}
