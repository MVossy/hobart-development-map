"""Townhouse fit test: places townhouse footprints on a parcel against setback rules and draws the plan.

A site is described in a local grid: origin `O`, `u` axis along a chosen boundary, `v` axis at right angles
(to the left of `u`, or to the right when `flip` is set). Rows of townhouses run along `u`.
The placement is a geometric screening test, not a design: see CLAUDE.md for what it does and does not check.
"""
import math
from geometry import inside as _inside, dist_to_segment
from template import render, TOWNHOUSE_LEGEND


def build(site):
    P = site["P"]
    n = len(P)
    O = site["O"]
    ux, uy = site["u"]
    L = math.hypot(ux, uy)
    ux, uy = ux / L, uy / L
    vx, vy = -uy, ux
    if site.get("flip"):
        vx, vy = -vx, -vy

    def uv(p):
        dx, dy = p[0] - O[0], p[1] - O[1]
        return (dx * ux + dy * uy, dx * vx + dy * vy)

    def xy(u, v):
        return (O[0] + u * ux + v * vx, O[1] + u * uy + v * vy)

    Q = [uv(p) for p in P]

    def inside(pt):
        return _inside(pt, Q)

    def dist(pt):
        return min(dist_to_segment(pt, Q[i], Q[(i + 1) % n]) for i in range(n))

    def dist_edges(pt, edges):
        return min(dist_to_segment(pt, Q[i], Q[(i + 1) % n]) for i in edges)

    fe = site["front_edges"]
    extra = site.get("extra_setbacks", [])        # [(edge indices, metres)] e.g. 4.5 m from the rear of a street-front lot
    units = []
    for r in site["rows"]:
        u = r["start"]
        k = 0
        while u + r["W"] <= r["stop"] and k < r["n"]:
            pts = [(u + r["W"] * i / 6, r["v0"] + r["D"] * j / 6) for i in range(7) for j in range(7) if i in (0, 6) or j in (0, 6)]
            ok = all(inside(p) and dist(p) >= site["sb"] - 1e-6 and dist_edges(p, fe) >= site["fs"] - 1e-6 for p in pts)
            ok = ok and all(dist_edges(p, e) >= d - 1e-6 for e, d in extra for p in pts)
            ry = r["v0"] - r["yard"] if r["side"] < 0 else r["v0"] + r["D"]
            # the private yard behind the unit must lie inside the lot (keep yards off the exact boundary line)
            ok = ok and all(inside((u + r["W"] * i / 4, ry + r["yard"] * j / 4)) for i in range(5) for j in range(5))
            if ok:
                units.append((u, r["v0"], r["W"], r["D"], ry, r["yard"]))
                u += r["W"]
                k += 1
            else:
                u += 0.25
    grid = [(i, j) for i in range(7) for j in range(7)]
    mind = min(dist((u[0] + u[2] * i / 6, u[1] + u[3] * j / 6)) for u in units for i, j in grid)
    minf = min(dist_edges((u[0] + u[2] * i / 6, u[1] + u[3] * j / 6), fe) for u in units for i, j in grid)
    A = abs(sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))) / 2
    cover = sum(u[2] * u[3] for u in units)
    vis = site.get("vis", [])
    stats = dict(n=len(units), mind=mind, minf=minf, area=A, cover=cover, pct=100 * cover / A,
                 visok=all(inside((x + w * i / 2, y + h * j / 2)) for x, y, w, h in vis for i in range(3) for j in range(3)),
                 centres=[xy(u[0] + u[2] / 2, u[1] + u[3] / 2) for u in units])

    # ---- drawing (north up) ----
    xs = [p[0] for p in P]
    ys = [p[1] for p in P]
    mg = site.get("margin", (9, 9, 7, 7))
    minx, maxx, miny, maxy = min(xs) - mg[0], max(xs) + mg[1], min(ys) - mg[2], max(ys) + mg[3]
    S = 700.0 / (maxx - minx)
    fsz = site.get("font", 17)

    def sp(p):
        return ((p[0] - minx) * S, (maxy - p[1]) * S)

    def poly(pts, **k):
        return '<polygon points="%s" %s/>' % (" ".join("%.1f,%.1f" % sp(p) for p in pts),
                                               " ".join('%s="%s"' % (kk.replace("_", "-"), vv) for kk, vv in k.items()))

    def ruv(u, v, w, d):
        return [xy(u, v), xy(u + w, v), xy(u + w, v + d), xy(u, v + d)]

    def text(p, s, size=None, anchor="middle", fill="#1f2a30", weight="400", rot=0):
        size = size or fsz
        x, y = sp(p)
        t = ' transform="rotate(%.0f %.1f %.1f)"' % (rot, x, y) if rot else ""
        return '<text x="%.1f" y="%.1f" font-size="%d" text-anchor="%s" fill="%s" font-weight="%s"%s>%s</text>' % (x, y, size, anchor, fill, weight, t, s)

    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 %.0f" font-family="Segoe UI,Arial,sans-serif">' % ((maxy - miny) * S)]
    o.append(poly(P, fill="#f3f6f1", stroke="none"))
    o.append('<clipPath id="site">' + poly(P) + '</clipPath><g clip-path="url(#site)">')
    for d in site["drives"]:
        o.append(poly([xy(*q) for q in d], fill="#d9dde0", stroke="#9aa4aa", stroke_width="1"))
    for pts, fill in site.get("shade", []):
        o.append(poly([xy(*q) for q in pts], fill=fill, stroke="none"))
    o.append('</g>')
    o.append(poly(P, fill="none", stroke="#1f2a30", stroke_width="2"))
    for i, u in enumerate(units):
        o.append(poly(ruv(u[0], u[4], u[2], u[5]), fill="#cfe8c9", stroke="#7fb074", stroke_width="1", stroke_dasharray="4 3"))
        o.append(poly(ruv(u[0], u[1], u[2], u[3]), fill="#2a9d4a", stroke="#14532d", stroke_width="1.5"))
        c = xy(u[0] + u[2] / 2, u[1] + u[3] / 2)
        o.append(text((c[0], c[1] - fsz * 0.36 / S), str(i + 1), int(fsz * 1.15), fill="#fff", weight="700"))
    for x, y, w, h in vis:
        o.append(poly(ruv(x, y, w, h), fill="#fff", stroke="#63727a", stroke_width="1"))
    cx = sum(xs) / n
    cy = sum(ys) / n
    for i, lab in site["labels"].items():
        a, b = P[i], P[(i + 1) % n]
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy)
        nx, ny = -dy / l, dx / l
        if (mx + nx - cx) ** 2 + (my + ny - cy) ** 2 < (mx - nx - cx) ** 2 + (my - ny - cy) ** 2:
            nx, ny = -nx, -ny
        off = site.get("label_offs", {}).get(i, site.get("label_off", 3.2))
        ang = -math.degrees(math.atan2(dy, dx))
        if ang > 90:
            ang -= 180
        if ang < -90:
            ang += 180
        bold = i in fe
        o.append(text((mx + nx * off, my + ny * off - fsz * 0.3 / S), lab, weight="700" if bold else "400",
                      fill="#1f2a30" if bold else "#63727a", rot=ang))
    for (u, v, s, rot) in site.get("notes", []):
        o.append(text(xy(u, v), s, int(fsz * 0.9), fill="#4a565c", rot=rot))
    x, y = sp((maxx - 4, maxy - 6))
    o.append('<path d="M%.1f %.1f l-7 22 l7 -5 l7 5z" fill="#1f2a30"/>' % (x, y - 22))
    o.append(text((maxx - 4, maxy - 6 - 22 / S), "N", fsz, weight="700"))
    sl = site.get("scale", 10)
    sx, sy = sp((minx + 3, miny + 2.5))
    o.append('<path d="M%.1f %.1f h%.1f" stroke="#1f2a30" stroke-width="3"/>' % (sx, sy, sl * S))
    o.append(text((minx + 3 + sl / 2, miny + 2.5 + 8 / S), "%d m" % sl, fsz))
    o.append('</svg>')

    html = render(site["title"], site["sub"], site["big"](stats), site["verdict"], site["facts"], "\n".join(o),
                  TOWNHOUSE_LEGEND + site.get("legend", ""), site["table"](stats), site["foot"], site.get("planh", 80))
    return html, stats
