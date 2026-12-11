# Architecture of cognitive engineering

An experience-first, interactive field test by **G. K. M. Jarif Ur Rahim**, published with GitHub Pages and intended for `https://www.jarifurrahim.one/`.

## Experience

The page leads with an interactive, six-part model—question, signal, model, interface, feedback, and impact—then lets visitors test orientation, clarity, and agency lenses, move through a working pattern, and inspect selected project records. It keeps the architect's biography secondary to the visitor journey.

The visual model uses Three.js when WebGL is available and falls back to a 2D canvas. Labeled controls provide an accessible alternative to dragging; reduced-motion preferences are respected. There is no autoplay audio, sign-in requirement, or analytics tracking script.

Visitors can pause/resume ambient motion, reset the initial view and Question selection, or rotate with four named native buttons. Dragging and six-stage exploration remain available while paused. Reduced motion starts paused and never automatically resumes after a preference change. The new controls have 44×44px minimum targets and keyboard focus; no-JavaScript visitors keep the core experience and static source records.

### The living field

The local experiment lets visitors change signal noise, reconnect human feedback, revisit the six stages and choose Quiet or Explore. Its bundled rules show a reversible next step, a clarification loop or an unresolved route. These are authored illustrative outcomes, not AI predictions or assessments of a visitor. The existing model remains the only WebGL scene. Focus view expands it within the page; Escape leaves that view without locking scrolling.

State is held in browser memory. A downloadable SVG contains the current six-stage trace and bounded settings. A replay URL fragment contains only scene number, noise, feedback, mode and stage, not personal data or visit history. No API, database, analytics, account, upload, browser AI model or autoplay sound is added. Quiet and reduced motion suppress decorative flow while keeping direct controls available. The static example is readable without JavaScript.

`assets/field-lab.js` and `assets/field-lab.css` own the experiment and scoped styling. `tools/check_living_field.cjs` exercises desktop, mobile, reduced-motion, forced 2D and no-JavaScript paths, including SVG download, replay and reset. Run it against a local static server with `PLAYWRIGHT_PATH` pointing to an installed Playwright package and `CHROMIUM_PATH` to Chromium. CI installs its own test runtime; these dependencies are not shipped to visitors.

The perspective exercise uses a transparent photographic cutout and a stylized portrait supplied by the architect, with native expandable notes that also work without JavaScript. Supported browsers add a small scroll-linked positioning effect to the cutout; opening the other portrait's note gently brings that image into focus. Both remain static under reduced motion, and the cutout remains static where scroll timelines are unavailable. Responsive image files are hosted at the site root; the original `favicon.ico` remains in use.

## Status and source links

- **AgentOS:** public Python prototype / open-source repository: <https://github.com/JarifUrRahim/AgentOS>
- **Fluent Learner:** documented client delivery: <https://jarifurrahim.one/projects/fluent-learner>
- **Daily News Bagerhat:** client project case study: <https://jarifurrahim.one/projects/dailynewsbagerhat>

The site intentionally distinguishes a prototype from a documented client delivery. Project summaries are pointers to their own public sources, not independent verification of every claim.

## Search and agent-readable metadata

The repository includes a canonical URL, Open Graph/Twitter card fields, Schema.org JSON-LD, `robots.txt`, `sitemap.xml`, `llms.txt`, and `llms-full.txt`. These help describe and discover the page; they do not guarantee search ranking or AI citations.

## Publishing

GitHub Pages publishes the `main` branch from the repository root. The requested custom host is `www.jarifurrahim.one`; the apex `jarifurrahim.one` remains a separate site and will be left unchanged.

## Independent identity continuity — December 11, 2026

The field-test experience remains distinct from the main portfolio. An always-visible author/source section links `/identity/`, `/credentials/` and `/identity.json`. These static pages do not require the main Manus host, its database, login or JavaScript. The canonical entity identifier is `https://jarifurrahim.one/#person`; each distinct page keeps its own `www` canonical URL. The same Person ID is a semantic reference, not a request to fetch the main server.

`data/public-identity.json` is the dated identity source. `data/credential-wallet-source-2026-12-11.json` freezes the previously verified 37 public wallet source records, 13 issuer labels and 35 user-uploaded labels. Exact titles, issuer labels, wallet dates, distinct URLs and source boundaries are retained. Google review destinations are actions, not Person `sameAs` aliases. Visible public content, JSON-LD and both llms files use the same source. They do not guarantee indexing, rankings, Knowledge Panel availability or AI citations.

The pinned Three.js 0.170.0 module and MIT license are vendored under `assets/`. The model no longer requires a third-party CDN. New identity and credential pages contain no executable JavaScript; the existing field test remains progressively enhanced.

### Rebuilding and testing

```sh
python3 tools/build_identity.py --www
python3 tools/validate_identity.py
```

The regression tests include exact source tuples, metadata/image dimensions, compact source navigation, observer safety and a single fallback animation clock. Identity builds preserve the source-controlled interactive renderer rather than applying legacy JavaScript substitutions. Repeated builds must leave the generated files unchanged; CI checks committed source/output parity.

The same public dataset builds a portable package for the existing identity subdomain:

```sh
python3 tools/build_identity.py --id-output /absolute/path/to/identity-static-site
python3 tools/validate_identity.py --id-output /absolute/path/to/identity-static-site
```

Install `beautifulsoup4` and `Pillow` for the validator. The builder itself uses only Python's standard library. `tools/identity-hub-original/` retains the public December 11 identity-site snapshot for recovery; it is excluded from crawling and the sitemap. The portable package preserves the existing bilingual narrative and publication references, while adding language-aware English/Bengali source boundaries. The credentials destination remains English and is labelled from the Bengali page. No apex DNS, main portfolio backend, consultation flow, pricing, payments, customer data or article content is changed.

An independent static site can keep identity evidence discoverable during another host's outage. It cannot preserve the main site's individual URL indexing or rankings by itself. GitHub Pages has documented usage limits; free hosting is not an uptime SLA. The separate identity hub is now confirmed as the existing `jarifurrahim-identity` Cloudflare Pages project, with active `id.jarifurrahim.one` custom domain. Source generation and actual production publication are verified separately; no DNS or provider migration is required.

## Current organization and social previews

Founder and current organization links use the public company profile <https://www.agihouse.org/companies/rashik-the-awakening>. The organization entity ID remains stable and the company URL is not a Person alias. Historical project/evidence links remain historical.

The author/source strip is compact so that the homepage remains an interactive experiment. Each site has a distinct preview identity. Approved local JPEG assets use 1200×630 Open Graph images and separate 1200×600 X large-card images with dated content hashes, type, dimensions and alt text. The complete generated artwork and original portrait are preserved without generative face changes. Social platforms control rendering and cached shares; a square publishing asset is not an automatically selected URL card.

The identity hub's Pages `_headers` includes response-level `Cache-Control: no-transform`, preventing Cloudflare from injecting an email decoder into otherwise script-free HTML. This does not change zone-wide security, other hostnames, DNS, or the main portfolio.

## Phase 1 static hygiene — December 11, 2026

The builder publishes baZar.rashik as an archived project reference without an active retired-domain link. Recovery templates under `tools/identity-hub-original/` remain immutable. The identity WebSite declares English and Bengali consistently, and its English ProfilePage uses `/#profile-en` in HTML and JSON. Current AI-reader prefixes distinguish the review date from the historical narrative capture; both short and full files retain every exact wallet tuple, note and record order for compatibility. Counts are derived from the frozen wallet, whose original JSON bytes are copied unchanged.

Both www AI-reader prefixes describe the bounded browser-local Living Field experiment without modifying its hero, markup, CSS, JavaScript, export or replay behavior. The id builder emits a script-free, `noindex,follow` top-level `404.html`, outside the sitemap. A static bundle cannot prove the provider's missing-path status: verify a real HTTP 404 after publication. The identity `_headers` no-transform, security and MIME rules remain unchanged; managed edge robots policy is a separate provider check.

## Source-backed Bangladesh and research companions

Six static companion routes are built from `data/seo-pages.json` and `data/public-work-evidence.json`, with per-page publication gates. They remain separate from the homepage Living Field and from the bilingual identity directory. Published records alone enter the shared sitemap and both AI-reader summaries. No runtime backend, forms, payments, calendar, new analytics or external rendering assets are added.

```sh
python3 tools/build_seo_pages.py
python3 tools/build_identity.py --www --id-output /home/ubuntu/identity-static-site
python3 tools/validate_identity.py --id-output /home/ubuntu/identity-static-site
python3 tools/validate_seo_pages.py
python3 tools/build_seo_pages.py --check
```

CI verifies source/output parity, the exact 37-record wallet, protected experience assets, both build orders, 93 Living Field browser checks and 12 JavaScript-disabled desktop/mobile companion scenarios. `BACKLINK_PLAYBOOK.md` is an execution plan, not a record of acquired links or completed external outreach. Original DOI records, owner-reported regional context and proposed methodology remain explicitly distinct. Live release verification is separate from local generation and tests.
