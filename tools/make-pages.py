#!/usr/bin/env python3
"""
Writes the pages search engines read, from index.html:

  - index.html's title, description and share-preview tags,
  - one copy of index.html per main section (/translation/, /opportunities/calls/, ...)
    and the same in French under /fr/, each with its own title and description,
  - sitemap.xml and robots.txt.

Google ignores everything after "#" in an address, so the site's #/ links all count as
the home page. These copies give each section an address Google can list on its own;
the app opens the right section from the address (see parseHash in assets/app.js).

Run it again after changing index.html, the page list below, or the texts it uses:
    python3 tools/make-pages.py
"""
import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.borderlessfoundation.com"
NAME = "Borderless Foundation"
IMAGE = SITE + "/assets/og-image.png"

# (path, title key, description key). Title keys match the ones the app puts in the tab.
PAGES = [
    ("", "meta.title", "hero.sub"),
    ("opportunities", "nav.opportunities", "hub.sub"),
    ("opportunities/scholarships", "opp.nav.guides", "dir.sub"),
    ("opportunities/calls", "opp.nav.calls", "calls.sub"),
    ("opportunities/toolkit", "opp.nav.toolkit", "tk.sub"),
    ("opportunities/laureates", "opp.nav.laureates", "lau.sub"),
    ("opportunities/insights", "opp.nav.insights", "ins.sub"),
    ("translation", "tr.footer", "tr.sub"),
    ("services", "nav.services", "svc.sub"),
    ("growth", "nav.growth", "growth.sub"),
    ("ecosystem", "nav.ecosystem", "eco.sub"),
    ("advertise", "nav.advertise", "ads.sub"),
    ("contact", "nav.contact", "contact.sub"),
]
LANGS = ["en", "fr"]
SOCIAL = ["linkedin", "facebook", "instagram", "youtube", "whatsappChannel"]


def url(path, lang):
    parts = ([lang] if lang != "en" else []) + ([path] if path else [])
    return SITE + "/" + "".join(p + "/" for p in parts)


def head(path, title_key, desc_key, lang, text, settings):
    tx = text[lang]
    title = tx[title_key] if not path else tx[title_key] + " · " + NAME
    desc = tx[desc_key]
    if not path:
        desc = NAME + ": " + desc
    e = lambda s: html.escape(s, quote=True)
    lines = [
        "<title>" + e(title) + "</title>",
        '<meta name="description" content="' + e(desc) + '">',
        '<link rel="canonical" href="' + url(path, lang) + '">',
    ]
    lines += ['<link rel="alternate" hreflang="' + l + '" href="' + url(path, l) + '">' for l in LANGS]
    lines.append('<link rel="alternate" hreflang="x-default" href="' + url(path, "en") + '">')
    lines += [
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="' + NAME + '">',
        '<meta property="og:title" content="' + e(title) + '">',
        '<meta property="og:description" content="' + e(desc) + '">',
        '<meta property="og:url" content="' + url(path, lang) + '">',
        '<meta property="og:image" content="' + IMAGE + '">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta property="og:locale" content="' + ("fr_FR" if lang == "fr" else "en_US") + '">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]
    if not path:
        org = {
            "@context": "https://schema.org",
            "@type": "Organization",
            "name": NAME,
            "url": SITE + "/",
            "logo": SITE + "/" + settings.get("logo", "assets/logos/foundation.png"),
            "description": text["en"]["hero.sub"],
            "sameAs": [settings[k] for k in SOCIAL if settings.get(k)],
        }
        if settings.get("email"):
            org["email"] = settings["email"]
        lines.append('<script type="application/ld+json">' + json.dumps(org, ensure_ascii=False) + "</script>")
    return "\n  ".join(lines)


def main():
    template = (ROOT / "index.html").read_text()
    text = {l: json.loads((ROOT / "content/text" / (l + ".json")).read_text()) for l in LANGS}
    settings = json.loads((ROOT / "content/settings.json").read_text())
    block = re.compile(r"(<!-- seo:[^\n]*-->\n  ).*?(\n  <!-- /seo -->)", re.S)
    if not block.search(template):
        raise SystemExit("index.html is missing the <!-- seo --> block")

    written = []
    for lang in LANGS:
        for path, title_key, desc_key in PAGES:
            page = block.sub(lambda m: m.group(1) + head(path, title_key, desc_key, lang, text, settings) + m.group(2), template)
            page = page.replace('<html lang="en">', '<html lang="' + lang + '">')
            out = ROOT / (lang if lang != "en" else "") / path / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(page)
            written.append(url(path, lang))

    today = date.today().isoformat()
    entries = []
    for path, _, _ in PAGES:
        alts = "".join(
            '\n    <xhtml:link rel="alternate" hreflang="' + l + '" href="' + url(path, l) + '"/>' for l in LANGS
        )
        for lang in LANGS:
            entries.append("  <url>\n    <loc>" + url(path, lang) + "</loc>\n    <lastmod>" + today + "</lastmod>" + alts + "\n  </url>")
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(entries) + "\n</urlset>\n"
    )
    (ROOT / "robots.txt").write_text("User-agent: *\nDisallow: /admin/\n\nSitemap: " + SITE + "/sitemap.xml\n")
    print("Wrote", len(written), "pages, sitemap.xml and robots.txt")


if __name__ == "__main__":
    main()
