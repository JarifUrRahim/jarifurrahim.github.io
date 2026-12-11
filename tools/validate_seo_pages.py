#!/usr/bin/env python3
"""Persistent checks for the source-backed static companion release. No network."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from urllib.parse import urljoin, urlsplit, unquote
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
import build_identity as identity

ROOT = identity.ROOT
HOST = 'https://www.jarifurrahim.one'
EXPECTED = {'/bangladesh-ai/', '/research/', '/ai-consulting-bangladesh/', '/ai-training/jashore/', '/ai-training/khulna/', '/ai-training/dhaka/'}
REGISTRY = json.loads((ROOT / 'data/seo-pages.json').read_text())
PAGES = identity.published_seo_pages()


def parse(path):
    return BeautifulSoup(path.read_text(), 'html.parser')


def page_file(path):
    return ROOT / path.lstrip('/') / 'index.html'


def nodes(soup):
    return [n for s in soup.select('script[type="application/ld+json"]') for n in json.loads(s.get_text()).get('@graph', [])]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class CompanionRegression(unittest.TestCase):
    def test_01_registry_release_gates(self):
        self.assertEqual({p['path'] for p in REGISTRY['pages']}, EXPECTED)
        self.assertEqual(len(REGISTRY['pages']), 6)
        for p in REGISTRY['pages']:
            self.assertIn(p['status'], ['published', 'draft'])
            self.assertEqual(p['modified'], identity.DATE)
            self.assertFalse('//' in p['path'])
            if p['status'] == 'draft':
                self.assertFalse(page_file(p['path']).exists(), p['path'])
            else:
                self.assertTrue(page_file(p['path']).is_file())

    def test_02_unique_initial_metadata_and_body(self):
        titles, descriptions, headings = [], [], []
        for p in PAGES:
            s = parse(page_file(p['path']))
            self.assertEqual(s.html['lang'], 'en')
            self.assertEqual(s.select_one('link[rel="canonical"]')['href'], HOST + p['path'])
            self.assertEqual(len(s.select('h1')), 1)
            self.assertIsNotNone(s.select_one('main'))
            self.assertGreater(len(s.select_one('main').get_text().split()), 300)
            titles.append(s.title.get_text())
            descriptions.append(s.select_one('meta[name="description"]')['content'])
            headings.append(s.h1.get_text())
            self.assertGreater(len(s.select('h2')), 3)
            self.assertTrue(all(x.get('type') == 'application/ld+json' for x in s.select('script')))
        for values in [titles, descriptions, headings]:
            self.assertEqual(len(values), len(set(values)))

    def test_03_social_metadata_local_assets(self):
        for p in PAGES:
            s = parse(page_file(p['path']))
            for key in ['og:title', 'og:description', 'og:url', 'og:site_name', 'og:image', 'og:image:alt', 'og:image:width', 'og:image:height']:
                self.assertIsNotNone(s.select_one(f'meta[property="{key}"]'), (p['path'], key))
            self.assertEqual(s.select_one('meta[property="og:url"]')['content'], HOST + p['path'])
            self.assertEqual(s.select_one('meta[name="twitter:card"]')['content'], 'summary_large_image')
            for x in s.select('img[src],link[rel="stylesheet"],link[rel="icon"]'):
                target = x.get('src') or x['href']
                self.assertFalse(target.startswith('http'))
                self.assertTrue((ROOT / urlsplit(target).path.lstrip('/')).is_file(), target)

    def test_04_stable_entities_and_no_unsupported_offers(self):
        for p in PAGES:
            s = parse(page_file(p['path']))
            graph = nodes(s)
            ids = [n['@id'] for n in graph if '@id' in n]
            self.assertEqual(len(ids), len(set(ids)))
            people = [n for n in graph if n.get('@type') == 'Person']
            self.assertEqual(len(people), 1)
            self.assertEqual(people[0]['@id'], identity.PERSON)
            orgs = [n for n in graph if n.get('@type') == 'Organization']
            self.assertEqual(orgs[0]['url'], identity.DATA['organizationUrl'])
            self.assertNotIn(identity.DATA['organizationUrl'], people[0]['sameAs'])
            serialized = json.dumps(graph)
            for forbidden in ['"Offer"', '"AggregateRating"', '"Course"', '"Event"']:
                self.assertNotIn(forbidden, serialized)
            self.assertFalse(s.select('form,input,select,iframe'))

    def test_05_visible_faq_and_citations(self):
        for p in PAGES:
            s = parse(page_file(p['path']))
            text = s.get_text(' ', strip=True)
            faq = [n for n in nodes(s) if n.get('@type') == 'FAQPage']
            self.assertEqual(len(faq), 1)
            for q in faq[0]['mainEntity']:
                self.assertIn(q['name'], text)
                self.assertIn(q['acceptedAnswer']['text'], text)
            self.assertIn('Press, Research & Reference', text)
            self.assertIn(HOST + p['path'], text)
            hrefs = {a['href'] for a in s.select('a[href]')}
            self.assertIn('https://id.jarifurrahim.one/', hrefs)
            self.assertTrue(any('/appointments' in x or x.startswith('https://wa.me/') for x in hrefs))

    def test_06_real_internal_targets(self):
        for p in PAGES:
            file = page_file(p['path'])
            s = parse(file)
            for a in s.select('a[href]'):
                url = urlsplit(urljoin(HOST + p['path'], a['href']))
                if url.netloc != 'www.jarifurrahim.one':
                    continue
                path = ROOT / unquote(url.path).lstrip('/')
                if path.is_dir():
                    path = path / 'index.html'
                self.assertTrue(path.is_file(), (p['path'], a['href']))
                if url.fragment and path.suffix == '.html':
                    self.assertIsNotNone(parse(path).find(id=unquote(url.fragment)), a['href'])
            self.assertFalse(any('rashik.org' in a['href'] for a in s.select('a[href]')))

    def test_07_sitemap_and_discovery_agree(self):
        xml = ET.parse(ROOT / 'sitemap.xml')
        urls = [x.text for x in xml.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
        self.assertEqual(set(urls), {HOST + p for p in ['/', '/identity/', '/credentials/']} | {HOST + p['path'] for p in PAGES})
        self.assertEqual(len(urls), len(set(urls)))
        for p in PAGES:
            for name in ['llms.txt', 'llms-full.txt']:
                self.assertIn(HOST + p['path'], (ROOT / name).read_text())
        home = parse(ROOT / 'index.html')
        for p in ['/bangladesh-ai/', '/research/', '/ai-consulting-bangladesh/']:
            self.assertIsNotNone(home.select_one(f'a[href="{p}"]'))

    def test_08_publication_records_are_distinct(self):
        research = parse(page_file('/research/'))
        graph = nodes(research)
        books = [n for n in graph if n.get('@type') == 'Book']
        papers = [n for n in graph if n.get('@type') == 'ScholarlyArticle']
        self.assertEqual(len(books), 2)
        self.assertEqual(len(papers), 2)
        content = research.get_text(' ', strip=True)
        for record, date in [('21895928', '2026-08-12'), ('21925197', '2026-08-13'), ('18843249', '2026-03-03'), ('18842100', '2026-03-02')]:
            match = [n for n in books + papers if record in json.dumps(n)]
            self.assertEqual(len(match), 1, record)
            self.assertEqual(match[0]['datePublished'], date)
            self.assertIn('10.5281/zenodo.' + record, content)
            self.assertIn(match[0].get('name', match[0].get('headline')), content)
        self.assertIn('not peer reviewed', content.lower())

    def test_09_protected_experience_and_wallet(self):
        for name in ['assets/field-lab.js', 'assets/field-lab.css', 'data/credential-wallet-source-2026-12-11.json']:
            baseline = subprocess.check_output(['git', 'show', '778e646415959ed5cff1fcfc98815b36a1b1c0ae:' + name], cwd=ROOT)
            self.assertEqual((ROOT / name).read_bytes(), baseline)
        baseline = BeautifulSoup(subprocess.check_output(['git', 'show', '778e646415959ed5cff1fcfc98815b36a1b1c0ae:index.html'], cwd=ROOT), 'html.parser')
        current = parse(ROOT / 'index.html')
        for selector in ['.hero', '#living-field']:
            self.assertEqual(str(current.select_one(selector)), str(baseline.select_one(selector)))
        oldjs = [s.get_text() for s in baseline.select('script') if s.get('type') != 'application/ld+json']
        newjs = [s.get_text() for s in current.select('script') if s.get('type') != 'application/ld+json']
        self.assertEqual(oldjs, newjs)

    def test_10_deterministic_both_build_orders(self):
        tracked = [ROOT / n for n in ['index.html', 'identity/index.html', 'credentials/index.html', 'identity.json', 'credential-wallet.json', 'sitemap.xml', 'robots.txt', 'llms.txt', 'llms-full.txt']]
        tracked += [page_file(p['path']) for p in PAGES]
        before = {str(p): digest(p) for p in tracked}
        subprocess.run(['python3', 'tools/build_seo_pages.py'], cwd=ROOT, check=True)
        identity.update_www()
        self.assertEqual(before, {str(p): digest(p) for p in tracked})
        identity.update_www()
        subprocess.run(['python3', 'tools/build_seo_pages.py'], cwd=ROOT, check=True)
        self.assertEqual(before, {str(p): digest(p) for p in tracked})
        with tempfile.TemporaryDirectory() as temp:
            identity.build_id(Path(temp))
            files = list(Path(temp).rglob('*'))
            snapshots = {str(p): digest(p) for p in files if p.is_file()}
            identity.build_id(Path(temp))
            self.assertEqual(snapshots, {str(p): digest(p) for p in files if p.is_file()})
            self.assertTrue((Path(temp) / '404.html').exists())
            self.assertEqual(digest(Path(temp) / 'credential-wallet.json'), digest(ROOT / 'credential-wallet.json'))


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(CompanionRegression))
    raise SystemExit(0 if result.wasSuccessful() else 1)
