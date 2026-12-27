"""Check clean public URLs, static link targets, canonical URLs and sitemap."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json
import os
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = json.loads((ROOT / 'data/site.json').read_text(encoding='utf-8'))['base_url'].rstrip('/')
HOST = urlsplit(BASE).netloc


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.refs = []
        self.canonicals = []
        self.social_urls = []
        self.structured = []
        self.redirect = False
        self.in_json = False
        self.chunk = ''

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get('id'):
            self.ids.add(attrs['id'])
        for key in ['href', 'src']:
            if attrs.get(key):
                self.refs.append(attrs[key])
        if tag == 'link' and attrs.get('rel') == 'canonical':
            self.canonicals.append(attrs['href'])
        if tag == 'meta' and attrs.get('http-equiv', '').lower() == 'refresh':
            self.redirect = True
        if tag == 'meta' and attrs.get('property') == 'og:url':
            self.social_urls.append(attrs['content'])
        if tag == 'script' and attrs.get('type') == 'application/ld+json':
            self.in_json = True
            self.chunk = ''

    def handle_data(self, text):
        if self.in_json:
            self.chunk += text

    def handle_endtag(self, tag):
        if tag == 'script' and self.in_json:
            self.structured.append(json.loads(self.chunk))
            self.in_json = False


pages = {}
for folder, directories, names in os.walk(ROOT):
    directories[:] = [name for name in directories if not name.startswith('.') and name not in {'__pycache__', 'node_modules'}]
    for name in names:
        if name.endswith('.html'):
            path = Path(folder) / name
            page = Page()
            page.feed(path.read_text(encoding='utf-8'))
            pages[path] = page

errors = []
for path, page in pages.items():
    for ref in page.refs:
        url = urlsplit(ref)
        if url.scheme and (url.scheme not in {'http', 'https'} or url.netloc != HOST):
            continue
        if url.netloc and url.netloc != HOST:
            continue
        if url.path.endswith('/index.html') or url.path == 'index.html':
            errors.append(f'{path}: explicit index filename in {ref}')
        if url.path.startswith('/'):
            target = ROOT / unquote(url.path).lstrip('/')
        elif url.path:
            target = path.parent / unquote(url.path)
        else:
            target = path
        if target.is_dir():
            target /= 'index.html'
        if not target.is_file():
            errors.append(f'{path}: missing {ref}')
        elif url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
            errors.append(f'{path}: missing anchor {ref}')

public = {path: page for path, page in pages.items() if not page.redirect}
books = json.loads((ROOT / 'data/books.json').read_text(encoding='utf-8'))
for book in books:
    slug = book['slug']
    route = f'/books/{slug}/'
    detail = ROOT / 'books' / slug / 'index.html'
    summary = book.get('status') == 'in_development'
    target = '/books/#' + slug if summary else route
    if summary:
        if (detail not in pages or not pages[detail].redirect or target not in pages[detail].refs
                or slug not in pages[ROOT / 'books/index.html'].ids):
            errors.append(f'{slug}: development route must lead to its catalog summary')
    elif detail not in public:
        errors.append(f'{slug}: missing featured book page')
    if book.get('legacy_slug'):
        old = ROOT / 'books' / book['legacy_slug'] / 'index.html'
        if old not in pages or not pages[old].redirect or target not in pages[old].refs:
            errors.append(f'{slug}: former book URL must redirect to {target}')
    if book.get('folklore') and route + '#original-folklore' not in pages[ROOT / 'index.html'].refs:
        errors.append(f'{slug}: missing direct folklore link on homepage')

for book in json.loads((ROOT / 'data/site.json').read_text(encoding='utf-8'))['retired_routes']:
    for slug in (book['slug'], book['legacy_slug']):
        old = ROOT / 'books' / slug / 'index.html'
        if old not in pages or not pages[old].redirect or '/books/' not in pages[old].refs:
            errors.append(f'{slug}: retired book must lead to the catalog')

expected = set()
for path, page in public.items():
    relative = path.relative_to(ROOT).as_posix()
    route = '/' + relative[:-len('index.html')]
    canonical = BASE + route
    expected.add(canonical)
    if page.canonicals != [canonical] or page.social_urls != [canonical]:
        errors.append(f'{relative}: canonical or social URL mismatch')
    if not page.structured or page.structured[0].get('url') != canonical:
        errors.append(f'{relative}: structured URL mismatch')

sitemap = ET.fromstring((ROOT / 'sitemap.xml').read_text(encoding='utf-8'))
entries = [element.text for element in sitemap.iter() if element.tag.endswith('loc')]
if len(entries) != len(expected) or set(entries) != expected:
    errors.append('Sitemap does not match the clean public routes.')
if errors:
    raise SystemExit('\n'.join(errors))
print(f'PASS: {len(public)} clean public routes, {len(pages) - len(public)} redirects, all local targets, canonical/social/structured URLs and sitemap entries.')
