"""Site summary statement: draws the title boundaries with dimensions, zone test points and notes.

Used where no fitted layout is drawn: apartment capacity estimates, land subdivision sites and
sites whose zone does not provide for housing.
"""
import math
from geometry import centroid, inside
from template import render

HATCH = "url(#hat)"     # fill meaning "no housing drawn: not a housing zone"


def build(site):
    parcels = site["parcels"]          # list of (ring, label, fill)
    allp = [p for r, _, _ in parcels for p in r]
    xs = [p[0] for p in allp]
    ys = [p[1] for p in allp]
    w = max(xs) - min(xs)
    h = max(ys) - min(ys)
    m = max(w, h) * site.get("mg", 0.16)
    minx, maxx, miny, maxy = min(xs) - m, max(xs) + m, min(ys) - m, max(ys) + m
    S = 700.0 / (maxx - minx)
    fsz = site.get("font", 19)

    def sp(p):
        return ((p[0] - minx) * S, (maxy - p[1]) * S)

    def poly(pts, **k):
        return '<polygon points="%s" %s/>' % (" ".join("%.1f,%.1f" % sp(p) for p in pts),
                                               " ".join('%s="%s"' % (kk.replace("_", "-"), vv) for kk, vv in k.items()))

    def text(p, s, size=None, anchor="middle", fill="#1f2a30", weight="400", rot=0):
        size = size or fsz
        x, y = sp(p)
        t = ' transform="rotate(%.0f %.1f %.1f)"' % (rot, x, y) if rot else ""
        return '<text x="%.1f" y="%.1f" font-size="%d" text-anchor="%s" fill="%s" font-weight="%s"%s>%s</text>' % (x, y, size, anchor, fill, weight, t, s)

    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 %.0f" font-family="Segoe UI,Arial,sans-serif">' % ((maxy - miny) * S)]
    o.append('<defs><pattern id="hat" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
             '<rect width="8" height="8" fill="#f7d9d9"/><path d="M0 0v8" stroke="#d62828" stroke-width="2"/></pattern></defs>')
    for r, lab, fill in parcels:
        o.append(poly(r, fill=fill, stroke="#1f2a30", stroke_width="2"))
    lmin = site.get("lmin", max(w, h) * 0.12)     # only label boundaries at least this long
    off = max(w, h) * 0.035
    for r, lab, fill in parcels:
        n = len(r)
        for i in range(n):
            a, b = r[i], r[(i + 1) % n]
            dx, dy = b[0] - a[0], b[1] - a[1]
            l = math.hypot(dx, dy)
            if l < lmin:
                continue
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            nx, ny = -dy / l, dx / l
            if inside((mx + nx * 0.5, my + ny * 0.5), r):
                nx, ny = -nx, -ny
            q = (mx + nx * off, my + ny * off)
            if any(inside(q, r2) for r2, _, _ in parcels):
                continue                              # internal boundary between two titles of the same site
            ang = -math.degrees(math.atan2(dy, dx))
            if ang > 90:
                ang -= 180
            if ang < -90:
                ang += 180
            o.append(text((q[0], q[1] - fsz * 0.3 / S), "%.0f m" % l if l >= 20 else "%.1f m" % l, int(fsz * 0.9), fill="#63727a", rot=ang))
        if lab:
            c = centroid(r)
            o.append(text((c[0], c[1] - fsz * 0.3 / S), lab, fsz, weight="700"))
    for (p, col, lab) in site.get("points", []):
        x, y = sp(p)
        o.append('<circle cx="%.1f" cy="%.1f" r="7" fill="%s" stroke="#1f2a30" stroke-width="1.5"/>' % (x, y, col))
        o.append(text((p[0], p[1] + (fsz * 1.1) / S), lab, int(fsz * 0.9), weight="700"))
    for (p, s_, rot, wt) in site.get("notes", []):
        o.append(text(p, s_, int(fsz * 0.95), fill="#1f2a30", rot=rot, weight=wt))
    x, y = sp((maxx - m * 0.35, maxy - m * 0.25))
    o.append('<path d="M%.1f %.1f l-7 22 l7 -5 l7 5z" fill="#1f2a30"/>' % (x, y + 14))
    o.append(text((maxx - m * 0.35, maxy - m * 0.25 - 8 / S), "N", fsz, weight="700"))
    sl = site["scale"]
    sx, sy = sp((minx + m * 0.2, miny + m * 0.3))
    o.append('<path d="M%.1f %.1f h%.1f" stroke="#1f2a30" stroke-width="3"/>' % (sx, sy, sl * S))
    o.append(text((minx + m * 0.2 + sl / 2, miny + m * 0.3 - (fsz + 4) / S), "%d m" % sl, fsz))
    o.append('</svg>')
    return render(site["title"], site["sub"], site["big"], site["verdict"], site["facts"], "\n".join(o),
                  site.get("legend", "") + " ", site["rows"], site["foot"], site.get("planh", 80), amber=site.get("amber", False))
