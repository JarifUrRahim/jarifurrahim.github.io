#!/usr/bin/env python3
"""Build offline-capable identity documents from one dated public source dataset.
No network calls, authentication, database or main-portfolio runtime is required.
"""
from pathlib import Path
import argparse
import copy
import html
import json
import re
import shutil
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / 'data/public-identity.json').read_text())
WALLET = json.loads((ROOT / 'data/credential-wallet-source-2026-12-11.json').read_text())
PERSON = DATA['personId']
DATE = DATA['updated']
ESC = lambda s: html.escape(str(s), quote=True)
STYLE = '''
:root{color-scheme:dark;--bg:#111716;--panel:#1b2825;--ink:#edf1eb;--muted:#bdccc5;--mint:#b2e4d3;--gold:#e6c690;--line:#44584f;font-family:system-ui,-apple-system,sans-serif}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);line-height:1.7}a{color:var(--mint);text-underline-offset:.22em;overflow-wrap:anywhere}a:focus-visible,summary:focus-visible{outline:3px solid var(--gold);outline-offset:5px}main,.site-nav,footer{max-width:68rem;margin:auto;padding:1.4rem clamp(1rem,4vw,2.5rem)}.site-nav{display:flex;flex-wrap:wrap;gap:1rem;border-bottom:1px solid var(--line)}h1,h2{font-family:Georgia,serif;line-height:1.17}h1{font-size:clamp(2.2rem,6vw,3.8rem);margin:.6rem 0 1rem}h2{font-size:clamp(1.6rem,4vw,2.3rem)}h3{font-size:1.06rem;line-height:1.45;margin:.4rem 0}.eyebrow{font-size:.78rem;letter-spacing:.12em;text-transform:uppercase;color:var(--gold)}.lead{font-size:1.1rem;max-width:52rem;color:var(--muted)}.identity-top{display:grid;grid-template-columns:1fr 160px;gap:2rem;align-items:start}.portrait{display:block;width:160px;height:auto;border-radius:1rem}.profiles,.record-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,17rem),1fr));gap:.8rem;list-style:none;padding:0}.profiles li,.record{padding:1rem 1.2rem;background:var(--panel);border:1px solid var(--line);border-radius:.65rem}.profiles a,.record a{display:inline-block;padding:.25rem 0}.kind,.metadata,.note{color:var(--muted);font-size:.9rem}.kind{display:block}.callout{border-left:3px solid var(--gold);padding:.2rem 1.2rem;margin:2rem 0;background:var(--panel)}section{margin-top:2.5rem}.record p{margin:.5rem 0}.count{color:var(--gold)}footer{border-top:1px solid var(--line);font-size:.88rem;color:var(--muted);margin-top:2rem}.skip{position:absolute;left:1rem;top:-100px}.skip:focus{top:1rem;background:var(--bg);padding:1rem;z-index:10}.technical{display:flex;flex-wrap:wrap;gap:1rem}.record-source{overflow-wrap:anywhere}.records-summary{font-size:.95rem;color:var(--muted)}@media(max-width:540px){.identity-top{grid-template-columns:1fr}.portrait{width:120px}.site-nav{gap:.7rem}}
'''


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(line.rstrip() for line in value.rstrip().splitlines()) + '\n', encoding='utf-8')


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2).replace('<', '\\u003c')


def person(host):
    return {
        '@type': 'Person', '@id': PERSON, 'name': DATA['name'],
        'alternateName': DATA['alternateName'], 'description': DATA['description'],
        'jobTitle': [DATA['workingTitle'], 'Founder & Lead Consultant', 'Educator', 'Technologist', 'Career Strategist', 'Spiritual Consultant'],
        'url': 'https://jarifurrahim.one/',
        'image': {'@type': 'ImageObject', 'contentUrl': host + DATA['portrait'], 'url': host + DATA['portrait'], 'width': DATA['portraitWidth'], 'height': DATA['portraitHeight'], 'caption': DATA['name'] + ' — public portrait'},
        'email': DATA['email'], 'telephone': DATA['phone'],
        'nationality': {'@type': 'Country', 'name': 'Bangladesh'},
        'address': {'@type': 'PostalAddress', 'addressLocality': 'Jashore', 'addressCountry': 'BD'},
        'identifier': {'@type': 'PropertyValue', 'propertyID': 'ORCID', 'value': '0009-0004-0763-322X', 'url': 'https://orcid.org/0009-0004-0763-322X'},
        'worksFor': {'@id': DATA['organizationId']},
        'knowsAbout': ['Human-centered AI systems', 'Prompt engineering', 'Computer science education', 'Career strategy', 'Digital systems', 'Responsible technology'],
        'sameAs': list(dict.fromkeys(p['url'] for p in DATA['profiles'] if p['sameAs']))
    }


def organization():
    return {'@type': 'Organization', '@id': DATA['organizationId'], 'name': 'Rashik - The Awakening', 'url': DATA['organizationUrl'], 'sameAs': [DATA['organizationUrl']], 'founder': {'@id': PERSON}, 'slogan': DATA['philosophy']}


def profile_graph(host, path):
    url = host + path
    return {'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebSite', '@id': host + '/#website', 'url': host + '/', 'name': ('G. K. M. Jarif Ur Rahim — Identity Hub' if host.startswith('https://id.') else 'Architecture of cognitive engineering'), 'inLanguage': 'en', 'about': {'@id': PERSON}},
        {'@type': 'ProfilePage', '@id': url + '#profile', 'url': url, 'name': DATA['name'] + ' — Public Identity & Sources', 'dateModified': DATE, 'inLanguage': 'en', 'mainEntity': {'@id': PERSON}, 'isPartOf': {'@id': host + '/#website'}},
        person(host), organization()
    ]}


def wallet_graph(host):
    url = host + '/credentials/'
    records = []
    for r in WALLET['records']:
        status = 'user-uploaded wallet record' if r['userUploaded'] else 'public wallet record; no user-uploaded label displayed'
        records.append({'@type': 'CreativeWork', '@id': r['sourceUrl'], 'url': r['sourceUrl'], 'name': r['name'], 'about': {'@id': PERSON}, 'description': f"Wallet-listed source record. Issuer label displayed by the wallet: {r['issuer']}. Wallet date: {r['date']}. Status: {status}. This is not automatically issuer-verified."})
    return {'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', '@id': url + '#page', 'url': url, 'name': 'Credential Wallet — Public Source Records', 'dateModified': WALLET['capturedAt'], 'about': {'@id': PERSON}, 'isPartOf': {'@id': host + '/#website'}, 'isBasedOn': WALLET['sourceUrl'], 'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(records), 'itemListElement': [{'@type': 'ListItem', 'position': n + 1, 'item': r} for n, r in enumerate(records)]}},
        person(host), organization()
    ]}


def links(profiles=None):
    return '<ul class="profiles">' + ''.join(f'<li><a href="{ESC(p["url"])}" rel="me">{ESC(p["label"])}</a><span class="kind">{ESC(p["kind"])}</span></li>' for p in (profiles or DATA['profiles'])) + '</ul>'


def community():
    c = DATA['community']
    return f'''<section aria-labelledby="community-title"><h2 id="community-title">Community context</h2><h3>{ESC(c['title'])}</h3><p>{ESC(c['description'])}</p><p><a href="{ESC(c['profile'])}">Open the Build Club Campus profile</a></p><p><a href="{ESC(c['eventUrl'])}">{ESC(c['eventLabel'])}</a></p><p class="note">{ESC(c['eventBoundary'])}</p></section>'''


def boundary():
    return f'<aside class="callout" aria-label="Evidence boundary"><p>{ESC(DATA["evidenceBoundary"])}</p></aside>'


def footer(host):
    return f'''<footer><p>Owner-maintained public record · Updated {DATE} · Timezone: Asia/Dhaka.</p><nav class="technical" aria-label="Machine-readable resources"><a href="/identity.json">Identity JSON-LD</a><a href="/credential-wallet.json">Wallet source data</a><a href="/llms.txt">llms.txt</a><a href="/llms-full.txt">llms-full.txt</a><a href="/sitemap.xml">Sitemap</a></nav><p>The canonical Person identifier is <a href="https://jarifurrahim.one/#person">{ESC(PERSON)}</a>. That identifier is a reference, not a dependency on the main host.</p></footer>'''



def social_metadata(src, host, path, title, description, kind=None):
    kind = kind or ('identity' if host.startswith('https://id.') else 'experience' if path == '/' else 'main')
    image = host + DATA['socialImages'][kind]['og']
    twitter = host + DATA['socialImages'][kind]['x']
    alt = {'main': 'G.K.M. Jarif Ur Rahim — Cognitive System Architect; Founder of Rashik - The Awakening; City Lead, Build Club Khulna. Original public portrait.', 'identity': 'Identity & Sources — G.K.M. Jarif Ur Rahim; connected public profiles and credential source records.', 'experience': 'Cognitive Engineering — an interactive field test. Move ideas and explore the system.'}[kind]
    site = 'JarifUrRahim.One — Identity Hub' if host.startswith('https://id.') else 'Cognitive Engineering Field Test'
    values = [('name','description',description),('property','og:type','website' if path == '/credentials/' or kind == 'experience' else 'profile'),('property','og:title',title),('property','og:description',description),('property','og:url',host+path),('property','og:site_name',site),('property','og:image',image),('property','og:image:secure_url',image),('property','og:image:type','image/jpeg'),('property','og:image:width','1200'),('property','og:image:height','630'),('property','og:image:alt',alt),('name','twitter:card','summary_large_image'),('name','twitter:title',title),('name','twitter:description',description),('name','twitter:url',host+path),('name','twitter:image',twitter),('name','twitter:image:alt',alt)]
    for attribute,key,value in values:
        pattern = r'\s*<meta\b(?=[^>]*\b(?:property|name)=["\']' + re.escape(key) + r'["\'])[^>]*>'
        src = re.sub(pattern, '', src)
    tags = '\n'.join(f'<meta {a}="{ESC(k)}" content="{ESC(v)}">' for a,k,v in values)
    return src.replace('</head>', tags+'\n</head>', 1)

def document(host, path, title, description, body, graph):
    url = host + path
    src = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{ESC(title)}</title><meta name="description" content="{ESC(description)}"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{url}"><link rel="icon" href="/favicon.ico"><link rel="alternate" type="application/ld+json" href="/identity.json" title="Public identity graph"><meta property="og:type" content="profile"><meta property="og:title" content="{ESC(title)}"><meta property="og:description" content="{ESC(description)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{host + DATA['portrait']}"><meta property="og:image:width" content="640"><meta property="og:image:height" content="993"><meta property="og:image:alt" content="{ESC(DATA['name'])} — public portrait"><meta name="twitter:card" content="summary"><meta name="twitter:title" content="{ESC(title)}"><meta name="twitter:description" content="{ESC(description)}"><meta name="twitter:image" content="{host + DATA['portrait']}"><meta name="twitter:image:alt" content="{ESC(DATA['name'])} — public portrait"><style>{STYLE}</style><script type="application/ld+json">{json_text(graph)}</script></head>
<body><a class="skip" href="#main">Skip to the identity record</a><nav class="site-nav" aria-label="Site navigation"><a href="/">{'Identity Hub' if host.startswith('https://id.') else 'Cognitive Engineering field test'}</a><a href="{'/' if host.startswith('https://id.') else '/identity/'}">Identity &amp; sources</a><a href="/credentials/">Credential source records</a><a href="https://jarifurrahim.one/">Main portfolio</a></nav><main id="main">{body}</main>{footer(host)}</body></html>'''
    return social_metadata(src, host, path, title, description)


def profile_body():
    return f'''<header class="identity-top"><div><p class="eyebrow">Public identity · Primary sources</p><h1>{ESC(DATA['name'])}</h1><p class="lead">{ESC(DATA['description'])}</p><p><strong>{ESC(DATA['workingTitle'])}</strong> · Human-centered AI, learning and digital systems.</p><p>Founder &amp; Lead Consultant of <a href="{DATA['organizationUrl']}">Rashik - The Awakening</a> · Educator · Technologist · Career Strategist · Spiritual Consultant.</p><p class="eyebrow">{ESC(DATA['philosophy'])}</p><p>Public contact: <a href="mailto:{ESC(DATA['email'])}">{ESC(DATA['email'])}</a> · <a href="https://wa.me/8801973843752">WhatsApp</a>.</p></div><img class="portrait" src="{DATA['portrait']}" width="640" height="993" alt="{ESC(DATA['name'])} — public portrait"></header>
<aside class="callout"><p>This independent static directory keeps identity references and dated source records readable without the main portfolio, its database, account login or JavaScript. It is not a replacement for the main portfolio, and it does not guarantee indexing, ranking or preservation of other website URLs during an outage.</p></aside>
<section aria-labelledby="profiles-title"><h2 id="profiles-title">Identity links and public profiles</h2>{links()}</section>
<section aria-labelledby="credentials-title"><h2 id="credentials-title">Credential wallet, with provenance</h2><p>The public wallet snapshot dated {WALLET['capturedAt']} contains <strong>37 source records</strong>, <strong>13 issuer labels</strong> and <strong>35 user-uploaded labels</strong>. Records with repeated titles and distinct URLs are retained without being counted as separate qualifications.</p><p><a href="/credentials/">Read all 37 source records with titles, issuer labels, dates and direct links</a> · <a href="{WALLET['sourceUrl']}">Open the original public wallet</a>.</p></section>
{community()}
<section aria-labelledby="related-title"><h2 id="related-title">Organization, projects and actions</h2><ul>{''.join(f'<li><a href="{ESC(r["url"])}">{ESC(r["label"])}</a> — {ESC(r["kind"])}</li>' for r in DATA['relatedReferences'])}</ul><p>Google controls the content and availability of its public identity displays. A Google review link is an action destination, not an identity identifier or endorsement.</p></section>{boundary()}'''


def wallet_body():
    cards = []
    for index, r in enumerate(WALLET['records'], 1):
        status = 'User-uploaded wallet record' if r['userUploaded'] else 'Public wallet record — no user-uploaded label displayed'
        cards.append(f'''<article class="record" id="record-{index}"><span class="eyebrow">Source record {index:02d} · {ESC(r['category'])}</span><h2 style="font-family:system-ui,sans-serif;font-size:1.1rem;line-height:1.4">{ESC(r['name'])}</h2><p class="metadata"><strong>Issuer label:</strong> {ESC(r['issuer'])}<br><strong>Wallet date:</strong> <time datetime="{ESC(r['date'])}">{ESC(r['date'])}</time><br><strong>Status:</strong> Wallet-listed · {ESC(status)}</p>{f'<p class="note">{ESC(r["note"])}</p>' if r.get('note') else ''}<a class="record-source" href="{ESC(r['sourceUrl'])}" aria-label="Open source record {index}: {ESC(r['name'])}">Open the direct wallet source</a></article>''')
    return f'''<header><p class="eyebrow">Public learning record · Dated source index</p><h1>Credential Wallet</h1><p class="lead">Public source records for {ESC(DATA['name'])}, preserved with their exact wallet titles, issuer labels, dates and direct URLs.</p><p class="count">37 source records · 13 issuer labels · 35 user-uploaded labels · Snapshot: {WALLET['capturedAt']}</p><p><a href="{WALLET['sourceUrl']}">Open the original Credential.net wallet</a> · <a href="/credential-wallet.json">Download the source data</a></p></header><aside class="callout"><p>Wallet-listed does not automatically mean issuer-verified. User-uploaded labels are explicitly preserved. A wallet date is not independently asserted as an issue date, expiry date or current credential validity. The two Gemini Certified Educator records have distinct source URLs; this is not a claim of two qualifications. Each linked source controls its own current record.</p></aside><div class="record-grid">{''.join(cards)}</div>{boundary()}'''


def llms_section(host):
    return f'''\n## Independent identity continuity
- Owner: {DATA['name']}
- Canonical Person identifier: {PERSON}
- Identity directory: {host + ('/' if host.startswith('https://id.') else '/identity/')}
- Machine-readable identity: {host}/identity.json
- Source record index: {host}/credentials/
- Wallet JSON snapshot: {host}/credential-wallet.json
- Contact: {DATA['email']}; WhatsApp https://wa.me/8801973843752
- Working title: {DATA['workingTitle']} — owner-described professional positioning.
- Organization: Rashik - The Awakening — {DATA['organizationUrl']} — public company profile
- Philosophy: {DATA['philosophy']}
- Updated: {DATE}
This static site does not need the main Manus portfolio, its database or login to render identity facts. It is not a full portfolio mirror and does not guarantee indexing, rankings, AI citations or preservation of the main site's URLs during outages.
\n## Public identity references
''' + '\n'.join(f'- {r["label"]}: {r["url"]} — {r["kind"]}' for r in DATA['profiles']) + '\n\n## Community source context\n' + DATA['community']['description'] + '\n- Campus: ' + DATA['community']['profile'] + '\n- Published event record: ' + DATA['community']['eventUrl'] + '\n- ' + DATA['community']['eventLabel'] + '\n' + DATA['community']['eventBoundary'] + '\n\n## Related organization and action references\n' + '\n'.join(f'- {r["label"]}: {r["url"]} — {r["kind"]}' for r in DATA['relatedReferences']) + '\n\n' + DATA['evidenceBoundary'] + '\n'


def wallet_text():
    return f'''\n## Credential.net wallet source records
- Original public wallet: {WALLET['sourceUrl']}
- Snapshot date: {WALLET['capturedAt']}
- Source method: {WALLET['method']}
- Source records: 37; issuer labels: 13; user-uploaded labels: 35
Wallet-listed is not automatically issuer-verified. Repeated titles with distinct source URLs are not counted as separate qualifications. Wallet dates are preserved as wallet dates, not inferred issue/expiry dates.
''' + '\n'.join(f'- {r["name"]} — {r["issuer"]} — {r["date"]} — {r["sourceUrl"]} — wallet-listed; {"user-uploaded" if r["userUploaded"] else "no user-uploaded label displayed"}' + ('; ' + r['note'] if r.get('note') else '') for r in WALLET['records']) + '\n'


def common(output, host):
    write(output / 'identity.json', json_text(profile_graph(host, '/' if host.startswith('https://id.') else '/identity/')))
    write(output / 'credential-wallet.json', json_text(WALLET))
    write(output / 'credentials/index.html', document(host, '/credentials/', 'Credential Wallet | G. K. M. Jarif Ur Rahim', 'A dated index of all 37 public Credential.net source records, with exact titles, issuer labels, dates and individual source links.', wallet_body(), wallet_graph(host)))
    (output / 'assets').mkdir(parents=True, exist_ok=True)
    if output != ROOT:
        shutil.copy2(ROOT / DATA['portrait'].lstrip('/'), output / DATA['portrait'].lstrip('/'))
        shutil.copy2(ROOT / 'favicon.ico', output / 'favicon.ico')
        for kind in ['og', 'x']:
            asset = DATA['socialImages']['identity'][kind].lstrip('/')
            shutil.copy2(ROOT / asset, output / asset)
    paths = ['/', '/credentials/'] + (['/identity/'] if host.startswith('https://www.') else ['/bn/'])
    write(output / 'sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(f'  <url><loc>{xml_escape(host + p)}</loc><lastmod>{DATE}</lastmod></url>' for p in paths) + '\n</urlset>')
    write(output / 'robots.txt', f'User-agent: *\nAllow: /\nDisallow: /tools/\nDisallow: /data/\nSitemap: {host}/sitemap.xml')
    write(output / '.nojekyll', '')


def update_www():
    host = 'https://www.jarifurrahim.one'
    common(ROOT, host)
    write(ROOT / 'identity/index.html', document(host, '/identity/', DATA['name'] + ' | Identity & Sources', DATA['description'], profile_body(), profile_graph(host, '/identity/')))
    src = (ROOT / 'index.html').read_text()
    src = src.replace('https://www.jarifurrahim.one/#architect', PERSON).replace('https://g.dev/Gkmjarifurrahim', 'https://g.dev/cognitivearchitect').replace('https://www.youtube.com/@cognitivesystem', 'https://www.youtube.com/@cognitiveSystem')
    graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', src, re.S)[1])
    graph['@graph'] = [person(host) if g.get('@type') == 'Person' else organization() if g.get('@type') == 'Organization' else g for g in graph['@graph']]
    for node in graph['@graph']:
        if node.get('@type') == 'WebSite': node['about'] = {'@id': PERSON}
        if node.get('@type') == 'WebPage': node['dateModified'] = DATE
    src = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m[1] + '\n' + json_text(graph) + '\n' + m[2], src, count=1, flags=re.S)
    block = '<section class="identity-strip" id="identity-reference" aria-labelledby="identity-reference-title"><div class="page identity-compact"><div><h2 id="identity-reference-title">Author &amp; source record</h2><p>' + ESC(DATA['name']) + ' · Founder of <a href="' + DATA['organizationUrl'] + '">Rashik - The Awakening</a>.</p></div><nav class="identity-reference-links" aria-label="Public identity sources"><a href="/identity/">Identity &amp; sources</a><a href="/credentials/">37 wallet records</a><a href="/identity.json">Identity JSON-LD</a></nav></div></section>'
    if '<section class="identity-strip"' in src:
        src = re.sub(r'[ \t]*<section class="identity-strip".*?</section>', '    ' + block, src, flags=re.S)
    else:
        src = src.replace('    <section class="section orientation"', '    ' + block + '\n\n    <section class="section orientation"', 1)
    css = '\n.identity-strip{padding:16px 0;background:#1b2825;color:#edf1eb;border-top:1px solid #44584f}.identity-compact{display:flex;align-items:center;justify-content:space-between;gap:12px 24px;flex-wrap:wrap}.identity-strip h2{font:600 13px/1.4 var(--sans);margin:0 0 4px;color:#e6c690}.identity-strip p{font-size:13px;margin:0;color:#d2ded7}.identity-strip a{color:#b2e4d3}.identity-reference-links{display:flex;flex-wrap:wrap;gap:8px 20px}.identity-reference-links a{padding:6px 0;font-size:13px}.identity-strip a:focus-visible{outline:3px solid #e6c690;outline-offset:5px}.site-footer,.site-footer p{color:#bdccc5}\n'
    src = re.sub(r'\s*\.identity-strip\{padding:[^\n]*\n', '', src)
    src = src.replace('</style>', css + '</style>', 1)
    src = re.sub(r'\s*<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>', '', src)
    src = src.replace("import('https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js')", "import('/assets/three.module-0.170.0.js')")
    src = src.replace('const canvas = document.getElementById', 'let canvas = document.getElementById')
    # The field-test renderer is source-controlled in index.html. Identity builds
    # must not rewrite its observer helpers, motion controls or animation clocks.
    src = src.replace('<a href="/llms.txt">llms.txt</a>', '<a href="/identity/">Identity &amp; sources</a>\n        <a href="/credentials/">Credential records</a>\n        <a href="/identity.json">Identity JSON-LD</a>\n        <a href="/llms.txt">llms.txt</a>') if '<a href="/identity/">Identity &amp; sources</a>' not in src else src
    src = social_metadata(src, host, '/', 'Cognitive Engineering — Interactive Field Test', 'Move ideas, explore the interactive model and test how purpose, cognition and digital systems connect. An independent field test by G.K.M. Jarif Ur Rahim.')
    write(ROOT / 'index.html', src)
    for name in ['llms.txt', 'llms-full.txt']:
        old = (ROOT / name).read_text().split('\n## Independent identity continuity')[0]
        old = old.replace('https://g.dev/Gkmjarifurrahim', 'https://g.dev/cognitivearchitect').replace('https://www.youtube.com/@JarifUrRahim', 'https://www.youtube.com/@cognitiveSystem')
        write(ROOT / name, old + llms_section(host) + wallet_text())


def build_id(output):
    host = 'https://id.jarifurrahim.one'
    original = ROOT / 'tools/identity-hub-original'
    output.mkdir(parents=True, exist_ok=True)
    common(output, host)
    for filename, language in [('index.html', 'en'), ('bn/index.html', 'bn')]:
        src = (original / filename).read_text()
        src = src.replace('https://g.dev/Gkmjarifurrahim', 'https://g.dev/cognitivearchitect').replace('https://www.rashik.org/', DATA['organizationUrl'])
        src = src.replace('Rashik - The Awakening</a> site.', 'Rashik - The Awakening</a> public company profile.')
        # Use the same identity record in existing language variants; retain their narrative.
        oldgraph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', src, re.S)[1])
        for idx, node in enumerate(oldgraph['@graph']):
            if node.get('@type') == 'Person': oldgraph['@graph'][idx] = person(host)
            elif node.get('@type') == 'Organization': oldgraph['@graph'][idx] = organization()
            elif node.get('@type') == 'ProfilePage': node['dateModified'] = DATE
        src = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m[1] + '\n' + json_text(oldgraph) + '\n' + m[2], src, count=1, flags=re.S)
        src = re.sub(r'<script data-cfasync="false"[^>]*>.*?</script>', '', src, flags=re.S)
        src = re.sub(r'<a href="/cdn-cgi/l/email-protection[^>]*>.*?</a>', f'<a href="mailto:{DATA["email"]}">{DATA["email"]}</a>', src, flags=re.S)
        # Preserve existing dated biography rather than reasserting disputed date ranges.
        if language == 'en':
            src = src.replace('A few dated milestones give context to the work. They are here as a short record, not as the whole story.', 'These owner-described milestones provide biographical context. They are not independent employment, attendance or degree-completion verification.')
        more = '<section class="durable-identity" aria-labelledby="durable-title"><h2 id="durable-title">Public identity &amp; source continuity</h2><p>This owner-maintained static hub preserves public identity links without the main portfolio or its database. It cannot guarantee search rankings or preservation of the main portfolio URLs during an outage.</p>' + links() + '<p><a href="/credentials/">All 37 public wallet source records — exact titles, issuer labels, dates and direct links</a> · <a href="/credential-wallet.json">Wallet snapshot JSON</a></p><p>Snapshot: 2026-12-11 · 37 source records · 13 issuer labels · 35 user-uploaded labels. A repeated title with distinct source URLs is not counted as two qualifications.</p>' + boundary() + '</section>'
        src = src.replace('    </main>', more + community() + '\n    </main>', 1)
        src = src.replace('</style>', '\n.durable-identity .profiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,15rem),1fr));gap:1rem;list-style:none;padding:0}.durable-identity .profiles li{padding:1rem;border:1px solid var(--line);border-radius:.6rem}.kind{display:block;color:var(--muted);font-size:.86rem}.callout{border-left:3px solid var(--accent);padding:.1rem 1rem;margin:1.5rem 0}a:focus-visible,summary:focus-visible{outline:3px solid var(--accent);outline-offset:4px}\n</style>', 1)
        page_title = html.unescape(re.search(r'<title>(.*?)</title>', src, re.S)[1])
        page_description = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', src)[1])
        src = src.replace('</head>', '<meta name="robots" content="index,follow,max-image-preview:large">\n</head>')
        social_title = 'Identity & Sources | G.K.M. Jarif Ur Rahim' if language == 'en' else page_title
        social_description = 'Independent public identity links, source records and work references for G.K.M. Jarif Ur Rahim, founder of Rashik - The Awakening.' if language == 'en' else page_description
        src = social_metadata(src, host, '/' if language == 'en' else '/bn/', social_title, social_description)
        write(output / filename, src)
    # identity.json includes existing public work records as well as the same Person graph.
    base = profile_graph(host, '/')
    existing = json.loads((original / 'identity.json').read_text())
    base['@graph'].extend(n for n in existing['@graph'] if n.get('@type') in ['Book', 'ScholarlyArticle'])
    write(output / 'identity.json', json_text(base))
    for name in ['llms.txt', 'llms-full.txt']:
        old = (original / name).read_text().replace('https://g.dev/Gkmjarifurrahim', 'https://g.dev/cognitivearchitect').replace('https://www.rashik.org/', DATA['organizationUrl'])
        write(output / name, old + llms_section(host) + wallet_text())
    for name in ['favicon-32x32.png', 'favicon-48x48.png', 'apple-touch-icon.png']:
        shutil.copy2(original / name, output / name)
    write(output / '_headers', '/*\n  Cache-Control: no-transform\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: DENY\n/identity.json\n  Content-Type: application/ld+json; charset=utf-8\n/credential-wallet.json\n  Content-Type: application/json; charset=utf-8\n/llms.txt\n  Content-Type: text/plain; charset=utf-8\n/llms-full.txt\n  Content-Type: text/plain; charset=utf-8')
    write(output / 'README.md', '# Independent Identity Hub\n\nStatic deploy bundle for the existing https://id.jarifurrahim.one host. No backend, functions, database, Manus login or external rendering asset is required. Preserve the current custom domain and provider; do not alter apex DNS. Source and builder: https://github.com/JarifUrRahim/jarifurrahim.github.io/tree/main/tools. Updated 2026-12-11. This reproducible bundle targets the existing jarifurrahim-identity Cloudflare Pages project; live deployment is verified separately.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--id-output', type=Path)
    parser.add_argument('--www', action='store_true')
    args = parser.parse_args()
    if args.www: update_www(); print('Generated independent www identity directory, wallet and metadata.')
    if args.id_output: build_id(args.id_output.resolve()); print('Generated static id deployment bundle:', args.id_output.resolve())
