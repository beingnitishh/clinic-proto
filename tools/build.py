#!/usr/bin/env python3
"""
Rebuild the Akshar Clinic replica (https://aksharclinic.vercel.app/).

It downloads the live page's HTML verbatim and rewrites only the asset
references, so the replica is byte-for-byte identical to the original markup
except for the parts that have to change to make the site self-contained
(hot-linked / dead third-party images -> locally saved copies, Google Fonts ->
self-hosted copy, mirror path fixes).

Usage:  python3 tools/build.py [--offline]
"""
import os
import re
import sys
import shutil
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = ROOT   # the repo root *is* the site root
BASE = "https://aksharclinic.vercel.app/"

# ---------------------------------------------------------------- rewrites --
# key   : string found in the ORIGINAL page markup
# value : replacement used by the local replica
REWRITES = {
    # ---- Google Fonts -> self-hosted (css/fonts.css + fonts/*.ttf) ----
    '<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:ital,wght@0,200..800;1,200..800&display=swap"\n        rel="stylesheet">':
        '<link href="css/fonts.css" rel="stylesheet">',

    # ---- hero / content images that were hot-linked off-site ----
    'src="https://eugenixhairsciences.com/wp-content/uploads/2025/05/female-hair-transplantation-in-mumbai.jpg"':
        'src="images/ext/female-hair-transplant.jpg"',
    'src="https://www.ahrsindia.org/blog/img/womens.jpg"':
        'src="images/ext/womens-badge.jpg"',
    'src="https://www.cozmoderm.com/wp-content/uploads/2023/02/hair-transplant.jpg"':
        'src="images/ext/hero-male.jpg"',
    'src="https://t4.ftcdn.net/jpg/03/59/24/19/360_F_359241967_5VMhaCNovKf9CMlfhuoiNzhGCLaIOJ0J.jpg"':
        'src="images/ext/male-hair-icon.jpg"',
    'src="https://5.imimg.com/data5/SELLER/Default/2023/11/360190597/BH/HJ/HB/202739107/best-hair-transplant-clinic-in-hyderabad-near-by-best-hair-transplant-no-1-hair-transplant.jpg"':
        'src="images/ext/about-us.jpg"',
    'src="https://hairfreehairgrow.com/wp-content/uploads/2024/09/Implantation-of-Hair-Grafts.webp"':
        'src="images/ext/implanter-grafts.webp"',
    'src="https:// aksharclinic.com/wp-content/uploads/2025/10/Untitleddesign.jpeg"':
        'src="images/ext/high-density.jpg"',
    'src="https://travelmedi.com/wp-content/uploads/2023/02/FUE-hair-transplant.jpg"':
        'src="images/ext/fue.jpg"',
    'src="https://www.forhair.com/wp-content/uploads/2020/06/3d3b7d5d68132cc424920deb43e754bb.jpg"':
        'src="images/ext/hairline.jpg"',
    'src="https://blog.subhashgoyal.in/wp-content/uploads/2024/03/Scalp.jpg"':
        'src="images/ext/scalp.jpg"',
    'src="https://neofollics.com/cdn/shop/articles/haaruitval-mannen_98c577ae-3cf2-4512-be8c-6189d7e40984.webp?v=1764344778"':
        'src="images/ext/news-hairloss.jpg"',
}

# Images whose original hot-link is dead on the source site too (404 / blocked).
# Replaced with a visually similar stock photo so the replica is not a page of
# broken-image icons.  `None` = keep the original URL untouched.
SUBSTITUTED = [
    "womens-badge.jpg", "hero-male.jpg", "high-density.jpg",
    "news-hairloss.jpg", "fue.jpg", "hairline.jpg", "about-us.jpg",
    "scalp.jpg", "male-hair-icon.jpg", "female-hair-transplant.jpg",
    "implanter-grafts.webp",
]

ASSET_DIRS = ("css", "js", "images", "webfonts", "fonts")


def download(url: str, dest: str) -> bool:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r, open(dest, "wb") as f:
            shutil.copyfileobj(r, f)
        return True
    except Exception as exc:                                  # noqa: BLE001
        print(f"  ! {url} -> {exc}")
        return False


def fetch_assets() -> None:
    """Mirror every local asset (css/js/images/webfonts) the page needs."""
    html = open(os.path.join(OUT, "index.html"), encoding="utf-8").read()
    refs = set(re.findall(r'(?:src|href)="([^"]+)"', html))
    for ref in sorted(refs):
        if ref.startswith(("http", "#", "mailto", "tel", "data:")):
            continue
        path = ref.split("?")[0].split("#")[0]
        local = os.path.join(OUT, path)
        if os.path.exists(local):
            continue
        os.makedirs(os.path.dirname(local), exist_ok=True)
        print(f"  + {path}")
        download(BASE + path, local)


def build_font_css() -> None:
    """Turn the downloaded Google Fonts stylesheet into a local @font-face file."""
    cache = os.path.join(ROOT, "tools", ".gfonts.css")
    url = ("https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:"
           "ital,wght@0,200..800;1,200..800&display=swap")
    if not os.path.exists(cache):
        headers = {"User-Agent": ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                                  "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")}
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as r:
            open(cache, "wb").write(r.read())
    css = open(cache, encoding="utf-8").read()

    os.makedirs(os.path.join(OUT, "fonts"), exist_ok=True)
    urls = sorted(set(re.findall(r"url\((https://fonts\.gstatic\.com/[^)]+)\)", css)))
    for u in urls:
        name = os.path.basename(u)
        dest = os.path.join(OUT, "fonts", name)
        if not os.path.exists(dest):
            download(u, dest)
        css = css.replace(u, f"../fonts/{name}")
    css = re.sub(r"/\* [a-z-]+ \*/", "", css)          # drop subset comments
    open(os.path.join(OUT, "css", "fonts.css"), "w", encoding="utf-8").write(css)
    print(f"  = fonts.css ({len(urls)} faces)")


def main() -> int:
    offline = "--offline" in sys.argv
    os.makedirs(OUT, exist_ok=True)

    # 1. HTML --------------------------------------------------------------
    index = os.path.join(OUT, "index.html")
    if offline and os.path.exists(index):
        html = open(index, encoding="utf-8").read()
    else:
        print("downloading page ...")
        download(BASE, "/tmp/akshar.html")
        html = open("/tmp/akshar.html", encoding="utf-8").read()
        for a, b in REWRITES.items():
            if a not in html:
                print(f"  ! pattern not present (site changed?): {a[:70]}")
            html = html.replace(a, b)
        open(index, "w", encoding="utf-8").write(html)

    # 2. css / js / images / webfonts --------------------------------------
    print("downloading assets ...")
    os.makedirs(os.path.join(OUT, "css"), exist_ok=True)
    fetch_assets()

    # 3. fonts -------------------------------------------------------------
    if not offline:
        print("self-hosting fonts ...")
        try:
            build_font_css()
        except Exception as exc:                            # noqa: BLE001
            print(f"  ! fonts skipped: {exc}")

    # 4. sanity check ------------------------------------------------------
    html = open(index, encoding="utf-8").read()
    missing = [r for r in set(re.findall(r'(?:src|href)="([^"]+)"', html))
               if not r.startswith(("http", "#", "mailto", "tel", "data:"))
               and not os.path.exists(os.path.join(OUT, r.split("?")[0].split("#")[0]))]
    print("missing local files:", missing or "none")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
