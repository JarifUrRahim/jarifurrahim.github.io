#!/usr/bin/env python3
"""Build only the six approved static SEO hubs from local registries.

Importing this module never builds pages. ``published_pages()`` returns registry
records for parent sitemap, navigation and AI-reader integration. No network,
runtime JavaScript, database, forms, sitemap or identity-output writes occur.
Run from any directory: python3 tools/build_seo_pages.py [--check].
"""
from pathlib import Path
import argparse
import html
import json
import re
import sys
from urllib.parse import urlsplit

# Reuse constructors, not the existing builder's CLI or document template.
if __package__:
    from .build_identity import DATA, person, organization, website, write, json_text
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from build_identity import DATA, person, organization, website, write, json_text

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / 'data/seo-pages.json'
EVIDENCE = ROOT / 'data/public-work-evidence.json'
HOST = 'https://www.jarifurrahim.one'
PERSON_ID = 'https://jarifurrahim.one/#person'
ORGANIZATION_ID = 'https://jarifurrahim.one/#organization'
COMPANY_URL = 'https://www.agihouse.org/companies/rashik-the-awakening'
INQUIRY_URL = 'https://jarifurrahim.one/appointments'
IDENTITY_URL = 'https://id.jarifurrahim.one/'
ALLOWED_PATHS = frozenset({
    '/bangladesh-ai/', '/ai-consulting-bangladesh/',
    '/ai-training/jashore/', '/ai-training/khulna/',
    '/ai-training/dhaka/', '/research/',
})
ESC = lambda value: html.escape(str(value), quote=True)


def load_registry(registry_path=None):
    """Read the exact {pages: [...]} contract without writing any output."""
    return json.loads(Path(registry_path or REGISTRY).read_text(encoding='utf-8'))


def published_pages(registry_path=None):
    """Return full records whose status is 'published'; never include drafts."""
    return [p for p in load_registry(registry_path)['pages']
            if p.get('status') == 'published']


def evidence_records():
    source = json.loads(EVIDENCE.read_text(encoding='utf-8'))
    return source, {r['id']: r for r in source['records']}


def validate_registry(registry, evidence):
    """Fail before writing if metadata, evidence or a publication gate is invalid."""
    assert registry['host'] == HOST, 'Unexpected canonical host'
    pages = registry['pages']
    assert len({p['path'] for p in pages}) == len(pages), 'Duplicate paths'
    assert {p['path'] for p in pages} == ALLOWED_PATHS, 'Only six approved paths allowed'
    for field in ('title', 'description', 'h1', 'answer'):
        assert len({p[field] for p in pages}) == len(pages), f'Duplicate {field}'
    assert DATA['personId'] == PERSON_ID
    assert DATA['organizationId'] == ORGANIZATION_ID
    assert DATA['organizationUrl'] == COMPANY_URL
    assert organization()['url'] == COMPANY_URL
    for p in pages:
        for field in ('path', 'status', 'title', 'description', 'h1', 'answer',
                      'modified', 'sources', 'sections', 'faq', 'related'):
            assert field in p, f'{p["path"]}: missing {field}'
        assert p['status'] in ('published', 'draft'), 'Invalid status'
        assert re.fullmatch(r'\d{4}-\d{2}-\d{2}', p['modified']), 'Invalid modified date'
        assert 40 <= len(p['answer'].split()) <= 60, f'{p["path"]}: answer must be 40–60 words'
        if p['status'] == 'draft':
            assert p.get('draftReason'), 'A withheld page needs draftReason'
            assert not (ROOT / p['path'].lstrip('/') / 'index.html').exists(), 'Draft has stale public output; stop for explicit removal approval'
            continue
        assert p.get('publishReason'), 'A published page needs an explicit content gate'
        assert len(p['sections']) >= 3 and len(p['faq']) >= 3, 'Insufficient unique utility'
        assert len({s['id'] for s in p['sections']}) == len(p['sections']), 'Duplicate section IDs'
        assert all(r in evidence for r in p['sources']), 'Missing evidence record'
        assert all(evidence[r].get('publishable', True) for r in p['sources']), 'Unverified lead cannot be published'
        assert 'ai-upgrade-lead' not in p['sources'], 'Unverified cohort lead must remain private to registry'
        assert all(q.get('question') and q.get('answer') for q in p['faq']), 'Empty FAQ'
        for related in p['related']:
            assert related in ALLOWED_PATHS and related != p['path'], 'Invalid contextual path'
            assert next(r for r in pages if r['path'] == related)['status'] == 'published', 'Related link targets a draft'
        for section in p['sections']:
            for link in section.get('links', []):
                path = urlsplit(link['path']).path
                if path in ALLOWED_PATHS:
                    assert next(r for r in pages if r['path'] == path)['status'] == 'published', 'Section links to draft'
        assert set(p.get('publicationIds', [])) <= set(p['sources']), 'Publication not in visible sources'
    expected = {
        'riws-preprint': ('ScholarlyArticle', '2026-03-03', 'V1', '10.5281/zenodo.18843249'),
        'ruh-preprint': ('ScholarlyArticle', '2026-03-02', 'V2', '10.5281/zenodo.18842100'),
        'riws-book-01': ('Book', '2026-08-12', 'v1', '10.5281/zenodo.21895928'),
        'riws-book-20': ('Book', '2026-08-13', '2.0', '10.5281/zenodo.21925197'),
    }
    originals = json.loads((ROOT / 'tools/identity-hub-original/identity.json').read_text())['@graph']
    original_titles = {n.get('identifier', {}).get('value'): n['name']
                       for n in originals if n.get('@type') == 'ScholarlyArticle'}
    for key, values in expected.items():
        r = evidence[key]
        assert tuple(r[f] for f in ('schemaType', 'datePublished', 'version', 'doi')) == values
        assert r['authorId'] == PERSON_ID and r['provenance'] == 'verifiedPublic'
        assert r['doiUrl'] == 'https://doi.org/' + r['doi']
        assert r['sourceUrl'] == 'https://zenodo.org/records/' + r['doi'].split('.')[-1]
        if r['doi'] in original_titles:
            assert r['title'] == original_titles[r['doi']], 'Paper title differs from immutable original'
    assert len({evidence[k]['doi'] for k in expected}) == 4, 'Distinct publications collapsed'
    assert evidence['jashore-kickoff']['scheduleVerified'] is False
    for kind in ('og', 'x'):
        assert (ROOT / DATA['socialImages']['main'][kind].lstrip('/')).is_file()
    assert (ROOT / DATA['portrait'].lstrip('/')).is_file()


def paragraph(text):
    return '<p>' + ESC(text) + '</p>'


def render_section(section):
    content = ''.join(paragraph(t) for t in section.get('paragraphs', []))
    if section.get('list'):
        content += '<ul>' + ''.join('<li>' + ESC(t) + '</li>' for t in section['list']) + '</ul>'
    if section.get('table'):
        table = section['table']
        head = ''.join('<th scope="col">' + ESC(t) + '</th>' for t in table['headers'])
        rows = ''.join('<tr>' + ''.join(
            ('<th scope="row">' if i == 0 else '<td>') + ESC(t) +
            ('</th>' if i == 0 else '</td>') for i, t in enumerate(row)) + '</tr>'
            for row in table['rows'])
        content += '<div class="hub-table-scroll" tabindex="0" role="region" aria-label="' + ESC(table['caption']) + '"><table><caption>' + ESC(table['caption']) + '</caption><thead><tr>' + head + '</tr></thead><tbody>' + rows + '</tbody></table></div>'
    content += ''.join(paragraph(t) for t in section.get('paragraphsAfter', []))
    if section.get('links'):
        content += '<ul class="hub-context-links">' + ''.join(
            '<li><a href="' + ESC(link['path']) + '">' + ESC(link['label']) + '</a></li>'
            for link in section['links']) + '</ul>'
    return '<section class="hub-panel" aria-labelledby="' + ESC(section['id']) + '"><h2 id="' + ESC(section['id']) + '">' + ESC(section['heading']) + '</h2>' + content + '</section>'


def publication_node(record):
    node = {
        '@type': record['schemaType'], '@id': record['doiUrl'],
        'url': record['sourceUrl'], 'name': record['title'],
        'author': {'@id': PERSON_ID}, 'datePublished': record['datePublished'],
        'version': record['version'], 'inLanguage': 'en',
        'identifier': {'@type': 'PropertyValue', 'propertyID': 'DOI', 'value': record['doi']},
        'genre': record['publicationStatus'], 'description': record['summary'],
    }
    if record['schemaType'] == 'Book':
        node['bookEdition'] = record['edition']
    return node


def page_graph(page, evidence):
    url = HOST + page['path']
    publications = [publication_node(evidence[k]) for k in page.get('publicationIds', [])]
    node = {
        '@type': 'WebPage', '@id': url + '#page', 'url': url,
        'name': page['title'], 'description': page['description'],
        'abstract': page['answer'], 'dateModified': page['modified'], 'inLanguage': 'en',
        'author': {'@id': PERSON_ID}, 'about': {'@id': PERSON_ID},
        'isPartOf': {'@id': HOST + '/#website'},
        'breadcrumb': {'@id': url + '#breadcrumb'},
        'citation': [evidence[k]['sourceUrl'] for k in page['sources'] if evidence[k].get('sourceUrl')],
        'hasPart': [{'@id': url + '#faq'}],
    }
    if publications:
        node['mainEntity'] = {'@type': 'ItemList', 'numberOfItems': len(publications),
                              'itemListElement': [{'@type': 'ListItem', 'position': i + 1,
                                                   'item': {'@id': p['@id']}}
                                                  for i, p in enumerate(publications)]}
    faq = {'@type': 'FAQPage', '@id': url + '#faq', 'isPartOf': {'@id': url + '#page'},
           'mainEntity': [{'@type': 'Question', 'name': q['question'],
                          'acceptedAnswer': {'@type': 'Answer', 'text': q['answer']}}
                         for q in page['faq']]}
    crumbs = [{'@type': 'ListItem', 'position': 1, 'name': 'Cognitive Engineering', 'item': HOST + '/'}]
    if page['path'].startswith('/ai-training/'):
        crumbs.append({'@type': 'ListItem', 'position': 2, 'name': 'Bangladesh AI', 'item': HOST + '/bangladesh-ai/'})
    crumbs.append({'@type': 'ListItem', 'position': len(crumbs) + 1, 'name': page['h1'], 'item': url})
    return {'@context': 'https://schema.org', '@graph': [
        website(HOST), person(HOST), organization(), node,
        {'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': crumbs}, faq,
        *publications,
    ]}


def render_source(record, labels):
    label = labels[record['provenance']]
    title = '<h3>' + ESC(record['title']) + '</h3>'
    if record['kind'] == 'publication':
        # This single selectable citation carries exact title/date/version/creator.
        body = '<p class="hub-citation">' + ESC(record['author']) + '. (' + ESC(record['datePublished']) + '). <cite>' + ESC(record['title']) + '</cite>. ' + ESC(record.get('edition', 'Preprint')) + '; version ' + ESC(record['version']) + '. Zenodo. <a href="' + ESC(record['doiUrl']) + '">' + ESC(record['doi']) + '</a>.</p>'
        # Avoid duplicating the long title above its exact citation.
        title = '<h3>' + ESC(record.get('edition', 'Preprint ' + record['version'])) + '</h3>'
        body += paragraph(record['summary'])
        body += '<p class="hub-note">' + ESC(record['publicationStatus']) + ' · <a href="' + ESC(record['sourceUrl']) + '">Original record</a>'
        if record.get('readingUrl'):
            body += ' · <a href="' + ESC(record['readingUrl']) + '">Read on iqra</a>'
        body += '</p>'
    else:
        boundaries = {
            'verifiedPublic': 'Source record only; no attendance, completion or endorsement inferred.',
            'ownerReported': 'Owner-reported context; not independently verified delivery, outcome or endorsement.',
            'unverifiedProposal': 'Proposal only; definition and validation pending.',
        }
        body = '<p class="hub-note">' + ESC(boundaries[record['provenance']]) + '</p>'
        if record.get('sourceUrl'):
            body += '<p><a href="' + ESC(record['sourceUrl']) + '">Inspect the source record</a></p>'
    return '<article class="hub-source"><p class="hub-source-label">' + ESC(label) + '</p>' + title + body + '</article>'


def render_page(page, registry, source, evidence):
    url = HOST + page['path']
    graph = page_graph(page, evidence)
    records = {p['path']: p for p in registry['pages'] if p['status'] == 'published'}
    nav = '<a href="/">Living Field &amp; experience</a><a href="/bangladesh-ai/"' + (' aria-current="page"' if page['path'] == '/bangladesh-ai/' else '') + '>Bangladesh AI</a><a href="/research/"' + (' aria-current="page"' if page['path'] == '/research/' else '') + '>Research</a><a href="/identity/">Identity &amp; sources</a>'
    sections = ''.join(render_section(s) for s in page['sections'])
    faqs = ''.join('<article><h3>' + ESC(q['question']) + '</h3>' + paragraph(q['answer']) + '</article>' for q in page['faq'])
    citations = ''.join(render_source(evidence[k], source['provenanceLabels']) for k in page['sources'])
    related = ''.join('<li><a href="' + ESC(p) + '">' + ESC(records[p]['h1']) + '</a></li>' for p in page['related'])
    og = HOST + DATA['socialImages']['main']['og']
    twitter = HOST + DATA['socialImages']['main']['x']
    attribution = 'G.K.M. Jarif Ur Rahim — author and maintainer of this page.'
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{ESC(page['title'])}</title>
<meta name="description" content="{ESC(page['description'])}">
<meta name="author" content="G.K.M. Jarif Ur Rahim">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.ico">
<link rel="stylesheet" href="/assets/seo-hubs.css">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Cognitive Engineering — Bangladesh AI &amp; Research">
<meta property="og:title" content="{ESC(page['title'])}">
<meta property="og:description" content="{ESC(page['description'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="G.K.M. Jarif Ur Rahim — original public portrait and professional identity">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{ESC(page['title'])}">
<meta name="twitter:description" content="{ESC(page['description'])}">
<meta name="twitter:url" content="{url}">
<meta name="twitter:image" content="{twitter}">
<meta name="twitter:image:alt" content="G.K.M. Jarif Ur Rahim — original public portrait and professional identity">
<script type="application/ld+json">{json_text(graph)}</script>
</head>
<body class="seo-hub">
<a class="hub-skip" href="#main">Skip to page content</a>
<nav class="hub-nav" aria-label="Site navigation">{nav}</nav>
<main id="main" class="hub-main">
<nav class="hub-breadcrumb" aria-label="Breadcrumb"><a href="/">Cognitive Engineering</a> / {('<a href="/bangladesh-ai/">Bangladesh AI</a> / ' if page['path'].startswith('/ai-training/') else '')}<span aria-current="page">{ESC(page['h1'])}</span></nav>
<header class="hub-hero">
<div><p class="hub-eyebrow">Human-centered systems · Bangladesh</p><h1>{ESC(page['h1'])}</h1><p class="hub-answer">{ESC(page['answer'])}</p><p class="hub-byline">By <a href="{IDENTITY_URL}">G.K.M. Jarif Ur Rahim</a> · Reviewed <time datetime="{page['modified']}">{page['modified']}</time></p></div>
<img class="hub-portrait" src="{ESC(DATA['portrait'])}" width="{DATA['portraitWidth']}" height="{DATA['portraitHeight']}" alt="G.K.M. Jarif Ur Rahim — public portrait">
</header>
{sections}
<section class="hub-panel hub-light" aria-labelledby="faq"><h2 id="faq">Questions about this page</h2><div class="hub-faq">{faqs}</div></section>
<section class="hub-panel" aria-labelledby="press-reference"><h2 id="press-reference">Press, Research &amp; Reference</h2>
<p>{attribution} <a href="{IDENTITY_URL}">Public identity record</a> · Founder of <a href="{COMPANY_URL}">Rashik - The Awakening</a>.</p>
<p class="hub-citation"><strong>Page citation:</strong> G.K.M. Jarif Ur Rahim. “{ESC(page['h1'])}.” Reviewed {page['modified']}. <a href="{url}">{url}</a></p>
<p class="hub-note">Cite original DOI or organizer records for source claims, not this owner-maintained summary as independent verification.</p>
<div class="hub-sources">{citations}</div>
</section>
<section class="hub-panel hub-inquiry" aria-labelledby="next-step"><h2 id="next-step">Share your situation</h2><p>Describe one task without private records. Start a conversation, not a confirmed booking.</p><p class="hub-actions"><a class="hub-cta" href="{INQUIRY_URL}">Share your situation</a><a href="https://wa.me/8801973843752">WhatsApp</a></p></section>
<nav class="hub-panel" aria-label="Related reading"><h2>Related reading</h2><ul class="hub-related">{related}</ul><p><a href="{IDENTITY_URL}">Inspect the identity and evidence directory</a> · <a href="https://jarifurrahim.one/">Main portfolio</a></p></nav>
</main>
<footer class="hub-footer"><p>Owner-maintained static page · Public records and proposals are labelled. No claim of guaranteed ranking, AI citation or institutional endorsement.</p><p>Stable identity: <a href="{PERSON_ID}">{PERSON_ID}</a> · <a href="/credentials/">Credential source records</a></p></footer>
</body>
</html>'''


def build(check=False):
    registry = load_registry()
    source, evidence = evidence_records()
    validate_registry(registry, evidence)
    outputs = [(ROOT / p['path'].lstrip('/') / 'index.html', render_page(p, registry, source, evidence))
               for p in registry['pages'] if p['status'] == 'published']
    # Resolve every target before any write; symlinks cannot escape the six paths.
    allowed = {(ROOT / p.lstrip('/') / 'index.html').absolute() for p in ALLOWED_PATHS}
    for target, _ in outputs:
        assert target.absolute() in allowed and target.resolve() == target.absolute(), 'Unsafe output path'
    if check:
        for target, value in outputs:
            expected = '\n'.join(line.rstrip() for line in value.rstrip().splitlines()) + '\n'
            assert target.is_file() and target.read_text() == expected, f'Build mismatch: {target}'
    else:
        for target, value in outputs:
            write(target, value)
    for target, _ in outputs:
        print(('Checked ' if check else 'Generated ') + str(target.relative_to(ROOT)))
    print(f'{len(outputs)} published pages; no identity, sitemap, navigation or AI-reader files written.')
    return [target for target, _ in outputs]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Check deterministic outputs without writing')
    build(check=parser.parse_args().check)
