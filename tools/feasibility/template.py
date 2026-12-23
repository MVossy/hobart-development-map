"""One-page A4 feasibility statement template shared by both report builders."""

TEMPLATE = '''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Feasibility statement - @@TITLE@@</title>
<style>
@page{size:A4;margin:11mm}
*{box-sizing:border-box}body{font-family:"Segoe UI",Arial,Helvetica,sans-serif;color:#1f2a30;margin:0;font-size:8.8pt;line-height:1.28}
.page{max-width:188mm;margin:0 auto}
h1{font-size:16pt;margin:0}.sub{color:#63727a;margin:1px 0 6px}
.top{display:flex;gap:10px;align-items:stretch}
.verdict{flex:1;background:@@VBG@@;border:1px solid @@VBORDER@@;border-radius:6px;padding:7px 10px}
.verdict b.big{font-size:20pt;color:@@VCOLOR@@;display:block;line-height:1.05}
.facts{flex:1.25;border:1px solid #dfe5e8;border-radius:6px;padding:7px 10px}
.facts td{padding:0 8px 1px 0;vertical-align:top}.facts td:first-child{color:#63727a;white-space:nowrap}
.plan{border:1px solid #dfe5e8;border-radius:6px;margin:7px 0;padding:2px;text-align:center}
.plan svg{width:100%;height:@@H@@mm}
.legend{font-size:8pt;color:#4a565c;margin:-2px 0 3px}
.sw{display:inline-block;width:10px;height:10px;vertical-align:-1px;margin:0 3px 0 10px;border:1px solid #777}
table.c{width:100%;border-collapse:collapse}
table.c td{border-top:1px solid #e6eaec;padding:2.2px 6px 2.2px 0;vertical-align:top}
td.k{font-weight:600;white-space:nowrap;width:24mm}td.r{width:44mm;color:#4a565c}
.b{display:inline-block;width:13px;height:13px;border-radius:7px;color:#fff;text-align:center;font-size:8pt;line-height:13px;font-weight:700;background:#7f8c8d}
tr.ok .b{background:#1d8348}tr.warn .b{background:#c27c0e}
.foot{font-size:7.6pt;color:#63727a;margin-top:5px;border-top:1px solid #dfe5e8;padding-top:4px}
</style></head><body><div class="page">
<h1>@@TITLE@@</h1>
<div class="sub">@@SUB@@</div>
<div class="top"><div class="verdict"><b class="big">@@BIG@@</b>@@VERDICT@@</div>
<div class="facts"><table>@@FACTS@@</table></div></div>
<div class="plan">@@SVG@@</div>
<div class="legend">@@LEG@@Boundary lengths and shape from LIST parcel coordinates (not a survey).</div>
<table class="c">@@ROWS@@</table>
<div class="foot">@@FOOT@@</div>
</div></body></html>'''

MARKS = {"ok": "\u2713", "warn": "?", "info": "\u2022"}
TOWNHOUSE_LEGEND = ('<span class="sw" style="background:#2a9d4a"></span>townhouse footprint'
                    '<span class="sw" style="background:#cfe8c9"></span>private yard'
                    '<span class="sw" style="background:#d9dde0"></span>driveway'
                    '<span class="sw" style="background:#fff"></span>visitor bay. ')


def render(title, sub, big, verdict, facts, svg, legend, rows, foot, plan_height=80, amber=False):
    tr = "".join('<tr class="%s"><td class="k">%s</td><td>%s</td><td class="r"><span class="b">%s</span> %s</td></tr>'
                 % (c, k, v, MARKS[c], r) for k, v, r, c in rows)
    fx = "".join("<tr><td>%s</td><td>%s</td></tr>" % f for f in facts)
    colours = ("#fdf3e1", "#e3c88f", "#a8650a") if amber else ("#eaf5ec", "#9fcfa9", "#1d8348")
    out = TEMPLATE
    for key, val in (("@@TITLE@@", title), ("@@SUB@@", sub), ("@@BIG@@", big), ("@@VERDICT@@", verdict), ("@@FACTS@@", fx),
                     ("@@SVG@@", svg), ("@@ROWS@@", tr), ("@@FOOT@@", foot), ("@@H@@", str(plan_height)), ("@@LEG@@", legend),
                     ("@@VBG@@", colours[0]), ("@@VBORDER@@", colours[1]), ("@@VCOLOR@@", colours[2])):
        out = out.replace(key, val)
    return out
