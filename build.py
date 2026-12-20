#!/usr/bin/env python3
"""Puts the pages together.

    python3 build.py            writes the pages into public/
    python3 build.py --serve    the same, then serves public/ on http://localhost:8017

Each file in pages/ starts with a comment that says where it goes:

    <!--
    title: Offline maps
    description: One sentence for search results and link previews.
    path: /maps/
    nav: maps
    -->

The rest of the file is the inside of <main>. A few things are filled in:

    {{appstore}}                    the App Store button (says "coming soon" until site.json has the link)
    {{phone: name | alt text}}      a screenshot from public/img/screens in a phone frame
    {{regions}}                     the list of maps, from data/regions.json
    {{style_link}}                  the link that carries public/styles/ridgeline.mapspro
    {{app_schema}}                  structured data about the app and the site, for search engines
    {{email}} {{company}} {{year}}  from site.json

A page can also say when it last changed, for the sitemap:

    updated: 2026-12-20

Everything else in public/ (css, js, img, fonts, .well-known) is kept as it is.
No packages needed, only Python 3.
"""

import base64
import datetime
import html
import json
import re
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).parent
PUBLIC = ROOT / "public"
SITE = json.loads((ROOT / "site.json").read_text())


def size_text(size):
    """A size as the app writes it: 7.2 MB, 1.06 GB."""
    if size >= 1e9:
        return f"{size / 1e9:.2f} GB"
    if size >= 1e6:
        return f"{size / 1e6:.1f} MB"
    return f"{max(size / 1e3, 1):.0f} KB"


def appstore_button():
    link = SITE.get("appStoreURL", "")
    if link:
        return f'<a class="store" href="{html.escape(link)}"><small>Download on the</small> App Store</a>'
    return '<span class="store store--soon"><small>Coming soon to the</small> App Store</span>'


def phone(match):
    parts = [part.strip() for part in match.group(1).split("|")]
    name, alt = parts[0], parts[1] if len(parts) > 1 else ""
    extra = f" {parts[2]}" if len(parts) > 2 else ""
    folder = "/img/screens"
    return (
        f'<span class="phone{extra}"><img src="{folder}/{name}-420.webp" '
        f'srcset="{folder}/{name}-420.webp 420w, {folder}/{name}-720.webp 720w" '
        f'sizes="(min-width: 56em) 300px, 64vw" width="420" height="913" loading="lazy" '
        f'alt="{html.escape(alt)}"></span>'
    )


def regions_list():
    """The maps, by continent, and by country where a country is split up."""
    regions = json.loads((ROOT / "data" / "regions.json").read_text())
    continents = {}
    for region in regions:
        continents.setdefault(region["p"][0], []).append(region)

    def row(region, inside=False):
        terrain = size_text(region["t"]) if region["t"] else "none"
        name = html.escape(region["n"])
        css = ' class="sub"' if inside else ""
        return f'<tr{css}><th scope="row">{name}</th><td>{size_text(region["s"])}</td><td>{terrain}</td></tr>'

    out = []
    for continent in sorted(continents):
        maps = continents[continent]
        anchor = re.sub(r"[^a-z]+", "-", continent.lower()).strip("-")
        out.append(f'<section class="continent" id="{anchor}">')
        out.append(f'<h3>{html.escape(continent)} <span>{len(maps)} maps</span></h3>')
        out.append('<table class="regions"><thead><tr><th scope="col">Map</th><th scope="col">Download</th>'
                   '<th scope="col">Terrain pack</th></tr></thead><tbody>')
        whole = sorted((r for r in maps if len(r["p"]) == 1), key=lambda r: r["n"])
        countries = {}
        for region in maps:
            if len(region["p"]) > 1:
                countries.setdefault(region["p"][1], []).append(region)
        # A split-up country sits in the alphabet with the others, its parts below it
        entries = [(r["n"], [r]) for r in whole] + list(countries.items())
        for name, parts in sorted(entries, key=lambda entry: entry[0]):
            if name in countries:
                out.append(f'<tr class="country"><th scope="rowgroup" colspan="3">{html.escape(name)}, by region</th></tr>')
                out.extend(row(r, inside=True) for r in sorted(parts, key=lambda r: r["n"]))
            else:
                out.append(row(parts[0]))
        out.append("</tbody></table></section>")
    return "\n".join(out), len(regions)


def style_link():
    """The link the app would make for the sample style: compact JSON, raw deflate, base64url."""
    style = json.loads((PUBLIC / "styles" / "ridgeline.mapspro").read_text())
    data = json.dumps(style, sort_keys=True, separators=(",", ":")).encode()
    deflater = zlib.compressobj(9, zlib.DEFLATED, -15)
    packed = deflater.compress(data) + deflater.flush()
    return SITE["baseURL"] + "/?mapstyle=" + base64.urlsafe_b64encode(packed).decode().rstrip("=")


def app_schema():
    """Structured data for search engines: the site, the company, and the app with its free price."""
    base = SITE["baseURL"]
    app = {
        "@type": "MobileApplication",
        "@id": base + "/#app",
        "name": SITE["appName"],
        "operatingSystem": "iOS 26 or later",
        "applicationCategory": "TravelApplication",
        "description": "Offline maps for iPhone and iPad: whole countries with trails, topo contour lines, "
                       "GPS track recording, GPX import and export, and offline search.",
        "url": base + "/",
        "image": base + "/img/icon-192.png",
        "screenshot": base + "/img/screens/hero-720.webp",
        "publisher": {"@id": base + "/#company"},
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
    }
    if SITE.get("appStoreURL"):
        app["installUrl"] = SITE["appStoreURL"]
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "@id": base + "/#site", "name": SITE["appName"], "url": base + "/",
             "publisher": {"@id": base + "/#company"}},
            {"@type": "Organization", "@id": base + "/#company", "name": SITE["company"], "url": base + "/"},
            app,
        ],
    }
    return '<script type="application/ld+json">\n' + json.dumps(graph, indent=1) + "\n</script>"


def build():
    layout = (ROOT / "partials" / "layout.html").read_text()
    regions, region_count = regions_list()
    values = {
        "appstore": appstore_button(),
        "regions": regions,
        "region_count": str(region_count),
        "style_link": style_link(),
        "email": SITE["supportEmail"],
        "company": SITE["company"],
        "year": str(datetime.date.today().year),
        "base": SITE["baseURL"],
        "app_schema": app_schema(),
    }
    app_id = SITE.get("appStoreID", "")
    values["smart_banner"] = f'<meta name="apple-itunes-app" content="app-id={app_id}">' if app_id else ""

    paths = []
    for source in sorted((ROOT / "pages").glob("*.html")):
        text = source.read_text()
        header = re.match(r"\s*<!--(.*?)-->", text, re.S)
        if not header:
            sys.exit(f"{source.name} has no header comment")
        meta = dict(line.split(":", 1) for line in header.group(1).strip().splitlines() if ":" in line)
        meta = {key.strip(): value.strip() for key, value in meta.items()}
        body = text[header.end():].strip()

        page = layout.replace("{{content}}", body)
        page = page.replace("{{title}}", html.escape(meta["title"]))
        page = page.replace("{{description}}", html.escape(meta["description"]))
        page = page.replace("{{path}}", meta["path"])
        page = page.replace("{{body_class}}", meta.get("class", ""))
        page = re.sub(r'(<a href="[^"]*" data-nav="%s")' % re.escape(meta.get("nav", "-")), r'\1 aria-current="page"', page)
        page = re.sub(r"\{\{phone:(.*?)\}\}", phone, page)
        for key, value in values.items():
            page = page.replace("{{%s}}" % key, value)
        left = re.findall(r"\{\{.*?\}\}", page)
        if left:
            sys.exit(f"{source.name}: nothing to fill in for {left[0]}")

        if meta["path"].endswith(".html"):
            target = PUBLIC / meta["path"].lstrip("/")
        else:
            target = PUBLIC / meta["path"].strip("/") / "index.html"
            paths.append((meta["path"], meta.get("updated", "")))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page)
        print("wrote", target.relative_to(ROOT))

    # The dates come from the pages' "updated:" lines, not the clock, so that building twice gives the same files
    def url(path, updated):
        lastmod = f"<lastmod>{updated}</lastmod>" if updated else ""
        return f"  <url><loc>{SITE['baseURL']}{path}</loc>{lastmod}</url>"
    urls = "\n".join(url(path, updated) for path, updated in sorted(paths))
    (PUBLIC / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    print("wrote public/sitemap.xml")


def serve(port=8017):
    import functools
    import http.server

    class Handler(http.server.SimpleHTTPRequestHandler):
        extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                          ".mapspro": "application/vnd.offlinemapspro.mapstyle+json", ".webp": "image/webp"}

        def guess_type(self, path):
            if path.endswith("apple-app-site-association"):
                return "application/json"
            return super().guess_type(path)

        def send_error(self, code, message=None, explain=None):
            if code == 404 and (PUBLIC / "404.html").exists():
                body = (PUBLIC / "404.html").read_bytes()
                self.send_response(404)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                super().send_error(code, message, explain)

    handler = functools.partial(Handler, directory=str(PUBLIC))
    print(f"http://localhost:{port}  (Ctrl-C to stop)")
    http.server.ThreadingHTTPServer(("127.0.0.1", port), handler).serve_forever()


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        serve()
