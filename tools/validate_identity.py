#!/usr/bin/env python3
"""Validate generated independent identity sites, including every wallet tuple."""
import argparse
import json
from pathlib import Path
import re
import tempfile
import unittest
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
from PIL import Image
import build_identity as build

ROOT = build.ROOT
DATA = build.DATA
SOURCE = build.WALLET
ID_OUTPUT = None


def soup(path):
    return BeautifulSoup(path.read_text(), 'html.parser')


def graphs(page):
    return [json.loads(tag.string or tag.get_text()) for tag in soup(page).select('script[type="application/ld+json"]')]


def people(page):
    return [n for g in graphs(page) for n in g.get('@graph', []) if n.get('@type') == 'Person']


class IdentityRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sites = [(ROOT, 'https://www.jarifurrahim.one', ['/','/identity/','/credentials/']), (ID_OUTPUT, 'https://id.jarifurrahim.one', ['/','/bn/','/credentials/'])]
        cls.pages = [(directory / ('index.html' if path == '/' else path.lstrip('/') + 'index.html'), host, path) for directory, host, paths in cls.sites for path in paths]

    def test_01_all_page_canonicals(self):
        for page, host, path in self.pages:
            with self.subTest(page=page):
                self.assertEqual(soup(page).select_one('link[rel="canonical"]')['href'], host + path)
                self.assertEqual(len(soup(page).select('h1')), 1)

    def test_02_person_id_consistency(self):
        for page, host, path in self.pages:
            with self.subTest(page=page):
                ps = people(page); self.assertEqual(len(ps), 1)
                self.assertEqual(ps[0]['@id'], DATA['personId'])
                self.assertEqual(ps[0]['url'], 'https://jarifurrahim.one/')
                self.assertEqual(ps[0]['worksFor']['@id'], DATA['organizationId'])

    def test_03_json_ld_files(self):
        for directory, host, paths in self.sites:
            g = json.loads((directory / 'identity.json').read_text())
            self.assertEqual(g['@context'], 'https://schema.org')
            p = [n for n in g['@graph'] if n.get('@type') == 'Person'][0]
            self.assertEqual(p['@id'], DATA['personId'])
            self.assertEqual(p['image']['url'], host + DATA['portrait'])

    def test_04_profile_links_are_visible(self):
        for directory, host, paths in self.sites:
            page = directory / ('identity/index.html' if host.startswith('https://www.') else 'index.html')
            hrefs = {x.get('href') for x in soup(page).select('a[href]')}
            for p in DATA['profiles']:
                with self.subTest(site=host, profile=p['label']): self.assertIn(p['url'], hrefs)

    def test_05_review_is_action_not_same_as(self):
        review = 'https://g.page/r/CUuiNcpHuEUoEBM/'
        for page, host, path in self.pages:
            for p in people(page): self.assertNotIn(review, p['sameAs'])
        self.assertIn(review, (ROOT / 'identity/index.html').read_text())

    def test_06_exact_source_snapshot(self):
        self.assertEqual(len(SOURCE['records']), 37)
        self.assertEqual(len({r['issuer'] for r in SOURCE['records']}), 13)
        self.assertEqual(sum(r['userUploaded'] for r in SOURCE['records']), 35)
        self.assertEqual(len({r['sourceUrl'] for r in SOURCE['records']}), 37)
        for directory, host, paths in self.sites:
            self.assertEqual(json.loads((directory / 'credential-wallet.json').read_text()), SOURCE)

    def test_07_every_visible_wallet_tuple(self):
        for directory, host, paths in self.sites:
            cards = soup(directory / 'credentials/index.html').select('article.record')
            self.assertEqual(len(cards), 37)
            for card, expected in zip(cards, SOURCE['records']):
                with self.subTest(host=host, record=expected['name'], url=expected['sourceUrl']):
                    self.assertEqual(card.select_one('h2').get_text(), expected['name'])
                    self.assertIn(expected['issuer'], card.get_text())
                    self.assertEqual(card.select_one('time')['datetime'], expected['date'])
                    self.assertEqual(card.select_one('a.record-source')['href'], expected['sourceUrl'])
                    self.assertIn('User-uploaded wallet record' if expected['userUploaded'] else 'no user-uploaded label displayed', card.get_text())

    def test_08_every_schema_wallet_tuple(self):
        for directory, host, paths in self.sites:
            g = graphs(directory / 'credentials/index.html')[0]
            c = [x for x in g['@graph'] if x.get('@type') == 'CollectionPage'][0]
            self.assertEqual(c['isBasedOn'], SOURCE['sourceUrl'])
            self.assertEqual(c['mainEntity']['numberOfItems'], 37)
            for n, (item, r) in enumerate(zip(c['mainEntity']['itemListElement'], SOURCE['records']), 1):
                self.assertEqual(item['position'], n)
                self.assertEqual(item['item']['@type'], 'CreativeWork')
                self.assertEqual(item['item']['url'], r['sourceUrl'])
                self.assertEqual(item['item']['name'], r['name'])
                self.assertIn(r['issuer'], item['item']['description'])
                self.assertIn(r['date'], item['item']['description'])
                self.assertNotIn('recognizedBy', item['item'])

    def test_09_all_llms_records_and_provenance(self):
        for directory, host, paths in self.sites:
            for name in ['llms.txt', 'llms-full.txt']:
                content = (directory / name).read_text()
                self.assertIn(DATA['personId'], content)
                self.assertIn(SOURCE['sourceUrl'], content)
                self.assertIn(SOURCE['capturedAt'], content)
                for r in SOURCE['records']:
                    for field in ['name', 'issuer', 'date', 'sourceUrl']:
                        with self.subTest(site=host, file=name, url=r['sourceUrl'], field=field): self.assertIn(r[field], content)

    def test_10_no_stale_developer_or_person_alias(self):
        for page, host, path in self.pages:
            content = page.read_text()
            self.assertNotIn('https://g.dev/Gkmjarifurrahim', content)
            self.assertNotIn('https://www.jarifurrahim.one/#architect', content)
            for p in people(page): self.assertNotIn('Rashik', p['alternateName'])

    def test_11_identity_and_wallet_need_no_script(self):
        for directory, host, paths in self.sites:
            for name in ['credentials/index.html', 'identity/index.html' if directory == ROOT else 'index.html']:
                scripts = soup(directory / name).select('script')
                self.assertTrue(all(x.get('type') == 'application/ld+json' for x in scripts))

    def test_12_assets_are_local_and_exist(self):
        for page, host, path in self.pages:
            directory = ROOT if host.startswith('https://www.') else ID_OUTPUT
            for element in soup(page).select('img[src],script[src],link[rel="icon"],link[rel="apple-touch-icon"]'):
                src = element.get('src') or element.get('href')
                self.assertFalse(src.startswith('http'), (page, src))
                self.assertTrue((directory / urlsplit(src).path.lstrip('/')).is_file(), (page, src))

    def test_13_sitemap_only_real_same_host_pages(self):
        ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        for directory, host, paths in self.sites:
            xml = ET.parse(directory / 'sitemap.xml')
            self.assertEqual({x.text for x in xml.findall('.//s:loc', ns)}, {host + path for path in paths})
            self.assertTrue(all(x.text == DATA['updated'] for x in xml.findall('.//s:lastmod', ns)))
            self.assertIn(host + '/sitemap.xml', (directory / 'robots.txt').read_text())

    def test_14_preserves_field_test_and_distinct_host(self):
        root = soup(ROOT / 'index.html')
        for ident in ['orientation', 'journey', 'work', 'experience-model', 'systemCanvas']:
            self.assertIsNotNone(root.find(id=ident))
        self.assertEqual(root.select_one('title').get_text(), 'Architecture of cognitive engineering')
        self.assertIsNone(root.select_one('#identity-reference').find_parent('details'))
        self.assertNotIn('reveal', root.select_one('#identity-reference').get('class', []))
        self.assertEqual(len(root.select('#identity-reference')), 1)
        self.assertEqual((ROOT / 'CNAME').read_text().strip(), 'www.jarifurrahim.one')

    def test_15_local_pinned_three_and_fallback(self):
        content = (ROOT / 'index.html').read_text()
        self.assertIn("import('/assets/three.module-0.170.0.js')", content)
        self.assertNotIn('https://cdn.jsdelivr.net', content)
        self.assertTrue((ROOT / 'assets/three-LICENSE.txt').is_file())
        self.assertIn('const replacement = canvas.cloneNode(false)', content)
        self.assertIn('const observer = new ResizeObserver(resize)', content)
        self.assertIn('cleanup.push(() => observer.disconnect())', content)
        self.assertNotIn("if (typeof window.ResizeObserver === 'function') observeResize(resize)", content)
        self.assertEqual(content.count('function createRenderScheduler('), 1)
        self.assertIn("listen(document, 'visibilitychange', visibilityChanged", content)
        self.assertIn('function cancel()', content)
        self.assertIn("'webglcontextlost'", content)

    def test_16_social_metadata_and_image_sizes(self):
        for page, host, path in self.pages:
            s = soup(page)
            for prop in ['og:title', 'og:description', 'og:url', 'og:image', 'og:image:width', 'og:image:height', 'og:image:alt']:
                self.assertIsNotNone(s.select_one(f'meta[property="{prop}"]'), (page, prop))
            self.assertIsNotNone(s.select_one('meta[name="twitter:card"]'))
            self.assertEqual(s.select_one('meta[property="og:url"]')['content'], host + path)

    def test_17_source_boundaries_and_no_public_booking(self):
        for directory, host, paths in self.sites:
            content = (directory / 'credentials/index.html').read_text()
            self.assertIn('not automatically mean issuer-verified', content)
            self.assertIn('two Gemini Certified Educator records', content)
            self.assertNotIn('hasCredential', content)
            self.assertNotIn('recognizedBy', content)
            self.assertNotIn('"offers"', content)
            page = directory / ('identity/index.html' if directory == ROOT else 'index.html')
            self.assertEqual(len(soup(page).select('form')), 0)

    def test_18_current_organization_reference_is_separate(self):
        for page, host, path in self.pages:
            graph = graphs(page)[0]
            orgs = [x for x in graph['@graph'] if x.get('@type') == 'Organization']
            self.assertEqual(orgs[0]['@id'], DATA['organizationId'])
            self.assertEqual(orgs[0]['url'], DATA['organizationUrl'])
            self.assertIn(DATA['organizationUrl'], orgs[0]['sameAs'])
            for p in people(page): self.assertNotIn(DATA['organizationUrl'], p['sameAs'])
        for directory, host, paths in self.sites:
            page = directory / ('identity/index.html' if directory == ROOT else 'index.html')
            self.assertIn(DATA['organizationUrl'], {a.get('href') for a in soup(page).select('a[href]')})
            for name in ['llms.txt', 'llms-full.txt']:
                self.assertIn(DATA['organizationUrl'], (directory/name).read_text())

    def test_19_unique_social_tags_and_exact_assets(self):
        for page, host, path in self.pages:
            s = soup(page)
            directory = ROOT if host.startswith('https://www.') else ID_OUTPUT
            for selector, dims in [('meta[property="og:image"]',(1200,630)), ('meta[name="twitter:image"]',(1200,600))]:
                tags = s.select(selector); self.assertEqual(len(tags), 1)
                src = tags[0]['content']; self.assertTrue(src.startswith(host+'/assets/'))
                asset = directory/urlsplit(src).path.lstrip('/')
                self.assertTrue(asset.is_file())
                self.assertEqual(Image.open(asset).size, dims)
                self.assertLess(asset.stat().st_size, 1024*1024)
            self.assertEqual(s.select_one('meta[property="og:image:type"]')['content'], 'image/jpeg')
            self.assertEqual(s.select_one('meta[name="twitter:card"]')['content'], 'summary_large_image')

    def test_20_compact_experience_identity_and_controls(self):
        s = soup(ROOT/'index.html')
        strip = s.select_one('#identity-reference')
        self.assertLess(len(strip.get_text()), 260)
        self.assertEqual(strip.select_one('a[href="'+DATA['organizationUrl']+'"] ').get_text(), 'Rashik - The Awakening')
        self.assertIn('experience-og-', s.select_one('meta[property="og:image"]')['content'])
        for ident in ['orientation', 'journey', 'experience-model', 'systemCanvas']:
            self.assertIsNotNone(s.find(id=ident))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--id-output', type=Path)
    args = parser.parse_args()
    temporary = tempfile.TemporaryDirectory(prefix='identity-regression-') if not args.id_output else None
    ID_OUTPUT = args.id_output.resolve() if args.id_output else Path(temporary.name)
    if temporary: build.build_id(ID_OUTPUT)
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(IdentityRegression))
    if temporary: temporary.cleanup()
    raise SystemExit(0 if result.wasSuccessful() else 1)
