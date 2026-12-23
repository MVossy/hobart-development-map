#!/usr/bin/env python3
"""Regenerate every feasibility statement into reports/ and write reports/manifest.json.

    python tools/feasibility/make_reports.py            # write reports/*.html
    python tools/feasibility/make_reports.py --check    # fail if the committed reports differ from a fresh build
    python tools/feasibility/make_reports.py --pdf      # also write dist/reports-pdf/*.pdf (needs Chrome or Edge)

Standard library only. Output is deterministic, so CI can verify that reports/ matches the generators.
"""
import json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import sites_townhouse, sites_summary  # noqa: E402


def collect():
    out = {}
    for pid, (name, html, _stats) in sites_townhouse.build_all().items():
        out[pid] = (name + ".html", html)
    for pid, (name, html) in sites_summary.build_all().items():
        out[pid] = (name + ".html", html)
    return dict(sorted(out.items(), key=lambda kv: int(kv[0][1:])))


def find_browser():
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge"):
        p = shutil.which(name)
        if p:
            return p
    for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if os.path.exists(p):
            return p
    return None


def main():
    reports = collect()
    rdir = os.path.join(ROOT, "reports")
    manifest = {pid: name for pid, (name, _) in reports.items()}
    files = {name: html for _, (name, html) in reports.items()}
    files["manifest.json"] = json.dumps(manifest, indent=2) + "\n"
    if "--check" in sys.argv:
        bad = [n for n, body in files.items() if not os.path.exists(os.path.join(rdir, n)) or open(os.path.join(rdir, n), encoding="utf-8").read() != body]
        stale = [n for n in os.listdir(rdir) if n not in files]
        if bad or stale:
            sys.exit("reports/ is out of date. Run: python tools/feasibility/make_reports.py\n  differs: %s\n  not generated: %s" % (bad, stale))
        print("reports/ matches the generators (%d statements)" % len(reports))
        return
    os.makedirs(rdir, exist_ok=True)
    for n, body in files.items():
        with open(os.path.join(rdir, n), "w", encoding="utf-8", newline="\n") as f:
            f.write(body)
    print("wrote %d statements to reports/" % len(reports))
    if "--pdf" in sys.argv:
        browser = find_browser()
        if not browser:
            sys.exit("--pdf needs Chrome, Chromium or Edge on this machine")
        pdir = os.path.join(ROOT, "dist", "reports-pdf")
        os.makedirs(pdir, exist_ok=True)
        for name in manifest.values():
            pdf = os.path.join(pdir, name[:-5] + ".pdf")
            subprocess.run([browser, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=" + pdf,
                            os.path.join(rdir, name)], capture_output=True)
            pages = len(re.findall(rb"/Type\s*/Page[^s]", open(pdf, "rb").read()))
            print("  %-45s %d page%s%s" % (os.path.basename(pdf), pages, "" if pages == 1 else "s", "" if pages == 1 else "  <-- should be one page"))


if __name__ == "__main__":
    main()
