#!/usr/bin/env python3
"""Compare the Google Scholar profile with src/publications.html.

Usage:  python3 scholar_sync.py

Prints every Scholar entry whose title is not yet on the publications page,
so it can be added by hand (or by Claude). Entries listed in IGNORE are
items Scholar attributes to the profile that are not Nura's own work
(edited volumes, other authors' papers, duplicates).
"""
import html, re, sys, unicodedata, urllib.request, pathlib

PROFILE = "https://scholar.google.com/citations?hl=en&user=Id3-XR8AAAAJ&view_op=list_works&sortby=pubdate&cstart=0&pagesize=100"
ROOT = pathlib.Path(__file__).parent

IGNORE = [
    "Nano-Biomaterials in Tissue Repair and Regeneration: Surgical Aspect for Hard Tissues",
    "Nano-biomaterials in tissue repair and regeneration: materials characterization",
    "Nano-Biomaterials in Tissue Repair and Regeneration: Clinical Aspect--Soft Tissues",
    "Metal nanocomposites based electrochemical sensor platform for few emerging biomarkers",
    "Development of molecularly imprinted polymer-based FET biosensor via oxidative chemical vapor deposition",
    "Nanotechnology applications in health and environmental sciences",
    "Molecular imprinting for nanosensors and other sensing applications",
    "Gunn Effect in InGaAs Epilayer Structures",
]


def norm(t):
    t = unicodedata.normalize("NFKD", html.unescape(t)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def main():
    req = urllib.request.Request(PROFILE, headers={"User-Agent": "Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/130 Safari/537.36"})
    page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    rows = re.findall(r'<tr class="gsc_a_tr">(.*?)</tr>', page, re.S)
    if not rows:
        sys.exit("Scholar returned no rows (maybe a CAPTCHA). Open the profile in a browser instead.")
    site = norm((ROOT / "src" / "publications.html").read_text(encoding="utf-8"))
    ignore = {norm(x) for x in IGNORE}
    missing = []
    for r in rows:
        title = html.unescape(re.search(r'class="gsc_a_at">(.*?)</a>', r).group(1))
        grays = re.findall(r'<div class="gs_gray">(.*?)</div>', r)
        year = re.search(r'gsc_a_hc gs_ibl">(\d*)<', r)
        n = norm(title)
        if n in ignore or n[:60] in site:
            continue
        missing.append((year.group(1) if year else "", title,
                        html.unescape(grays[0]) if grays else "",
                        html.unescape(re.sub("<.*?>", "", grays[1])) if len(grays) > 1 else ""))
    print(f"{len(rows)} entries on Scholar; {len(missing)} not on the website.")
    for y, t, a, v in missing:
        print(f"\n[{y}] {t}\n     {a}\n     {v}")


if __name__ == "__main__":
    main()
