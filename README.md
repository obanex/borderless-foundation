# Borderless Foundation website

Bilingual (English / French) website for the Borderless Foundation and its flagship entity, Borderless Opportunities.

- **Live site:** https://www.borderlessfoundation.com/
- **Admin:** https://www.borderlessfoundation.com/admin/ (see [ADMIN-GUIDE.md](ADMIN-GUIDE.md))

## How it works

It is a static site with no build step, hosted on GitHub Pages.

```
index.html            the website (single page, hash routes like #/opportunities)
assets/load.js        loads content/*.json, then starts the app
assets/app.js         core + Foundation pages (home, growth, services, ecosystem, advertise, contact)
assets/opportunities.js  Borderless Opportunities (hub, scholarship guides, open calls, toolkit, laureates, insights, search)
assets/translation.js  translation & notarization service, with the document upload form
assets/styles.css     design
assets/logos/         Foundation and entity logos, favicon
content/              ALL editable content, as JSON (edited from /admin)
  settings.json       links, default language, form service
  text/en.json, fr.json  interface text
  scholarships.json, calls.json, toolkit.json, laureates.json, articles.json, downloads.json, foundation.json, translation.json
uploads/              files uploaded from the admin
admin/                the admin app (config.js, schema.js, admin.js, admin.css)
```

Translation requests (with their documents) go to `translationEndpoint` in settings.json, falling back to `formEndpoint`. A FormSubmit.co address is posted as a normal multipart form (it e-mails the files as attachments); any other address receives a multipart `fetch`. With neither set, the visitor's e-mail app opens and they attach the files themselves.

The admin signs in with a GitHub fine-grained access key (Contents: read and write on this repository). Each save commits the changed JSON file through the GitHub API, and GitHub Pages redeploys the site automatically.

- To add an editable field, add it to the content JSON and describe it in `admin/schema.js`.
- If the repository is renamed or moved, update `admin/config.js`.

## Domain

The site is served at www.borderlessfoundation.com (the `CNAME` file and the repository's Pages settings). DNS is on Cloudflare: four `A` records on the root (`185.199.108.153`–`185.199.111.153`) and `www` as a `CNAME` to `obanex.github.io`, all **DNS only** (grey cloud) so GitHub can renew the HTTPS certificate. The Zoho Mail records (MX, SPF, DKIM, DMARC) are separate and must be kept.

## Search engines

Google ignores everything after `#` in an address, so every `#/…` link counts as the home page. To give each main section its own address in search results, `tools/make-pages.py` writes a copy of `index.html` per section (`/translation/`, `/opportunities/calls/`, …) and the same in French under `/fr/`, each with its own title, description and link-preview image (`assets/og-image.png`). It also writes `sitemap.xml` and `robots.txt`. The app opens the right section from the address when there is no `#`.

Run it again after changing `index.html`, the page list at the top of the script, or the section titles and intros it reads from `content/text/`:

```bash
python3 tools/make-pages.py
```

The site is registered in Google Search Console as a Domain property; the sitemap is submitted there.

## Run it locally

The content is loaded with `fetch`, so the site must be served over http:

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Content notes

- Laureate portraits shipped with the site are **example profiles** (fictional, tagged on the site). Replace them with real laureates who agreed to be featured.
- Open calls are sample listings. Scholarship guides describe real programmes in general terms; check the official pages each season.
