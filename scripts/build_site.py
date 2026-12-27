"""Build the After Dark site and retain redirects for previous book and preview URLs."""
import hashlib
import html
import json
from pathlib import Path

from update_collections import render_promotion, update as update_discovery

ROOT = Path(__file__).resolve().parents[1]
BOOKS = json.loads((ROOT / 'data/books.json').read_text(encoding='utf-8'))
SITE = json.loads((ROOT / 'data/site.json').read_text(encoding='utf-8'))
FEATURE = next(book for book in BOOKS if book['number'] == 1)
DEVELOPMENT = [book for book in BOOKS if book['status'] == 'in_development']
BASE = SITE['base_url'].rstrip('/')
FAMILY = [('Worlds', 'https://worlds.i4seer.com/'), ('Journey', 'https://journey.i4seer.com/'), ('Frights', 'https://frights.i4seer.com/'), ('Fairies', 'https://fairies.i4seer.com/'), ('Stories', 'https://stories.i4seer.com/'), ('Warns', 'https://warns.i4seer.com/'), ('After Dark', 'https://afterdark.i4seer.com/'), ('Let It In', 'https://letitin.i4seer.com/')]


def e(text):
    return html.escape(str(text), quote=True)


def asset(name):
    raw = (ROOT / name).read_bytes()
    if name.endswith(('.css', '.js', '.svg')):
        raw = raw.replace(b'\r\n', b'\n')
    return '/' + name + '?v=' + hashlib.sha256(raw).hexdigest()[:10]


def save(name, text):
    path = ROOT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + '\n', encoding='utf-8', newline='\n')


def route(book):
    return f'/books/{book["slug"]}/'


def image(kind, priority=False):
    width, height = FEATURE[kind + '_size']
    extras = 'fetchpriority="high"' if priority else 'loading="lazy"'
    alt = FEATURE['scene_alt'] if kind == 'scene' else f'{FEATURE["title"]}, Seer After Dark Book 01, by B. Carter'
    responsive = ''
    if kind == 'scene':
        small = FEATURE['thumb_size'][0]
        responsive = f' srcset="{asset(FEATURE["thumb"])} {small}w, {asset(FEATURE["scene"])} {width}w" sizes="100vw"'
    return f'<img src="{asset(FEATURE[kind])}"{responsive} width="{width}" height="{height}" alt="{e(alt)}" {extras} decoding="async">'


def brand():
    return '<a class="brand" href="/" aria-label="Seer After Dark home"><small>Seer Press</small><strong>Seer <span>After Dark</span></strong></a>'


def chrome(current):
    family = ''.join('<a href="/" aria-current="true">After Dark</a>' if name == 'After Dark' else f'<a href="{url}">{name}</a>' for name, url in FAMILY)
    nav = []
    for label, url in [('Home', '/'), ('The books', '/books/'), ('Behind the Legend', '/#behind-the-legend'), ('The Seer', '/#the-seer'), ('About', '/#about')]:
        active = ' aria-current="page"' if url == current else ''
        nav.append(f'<a href="{url}"{active}>{label}</a>')
    return f'''<a class="skip" href="#main">Skip to content</a><div class="chrome">
<nav class="sp-family-nav" aria-label="Seer Press websites"><div class="sp-family-inner"><a class="sp-family-home" href="https://i4seer.com/">i4Seer Home</a><div class="sp-family-links">{family}</div><details class="sp-family-mobile"><summary>Collections</summary><div class="sp-family-menu">{family}</div></details></div></nav>
<header class="masthead"><div class="shell masthead-inner">{brand()}<button class="menu-button" aria-controls="primary-nav" aria-expanded="false" type="button">Menu</button><nav id="primary-nav" class="primary-nav" aria-label="Main navigation">{''.join(nav)}</nav></div></header></div>'''


def footer():
    return f'''<footer class="footer"><div class="shell"><div>{brand()}<p>Standalone adult horror by B. Carter.<br>Every legend started somewhere.</p></div><nav class="footer-links" aria-label="Publisher and contact"><a href="https://i4seer.com/series/">All Seer Press series</a><a href="https://i4seer.com/">Seer Press</a><a href="mailto:press@i4seer.com">Press &amp; rights</a><a href="mailto:authors@i4seer.com">Write to the author</a></nav></div><div class="shell footer-base">© 2026 Institute for Seer LLC · Fiction inspired by legends. Historical essays follow the stories.</div></footer>'''


def page(current, title, description, body, book=None):
    canonical = BASE + current
    social = BASE + asset(FEATURE['cover'] if book else FEATURE['scene'])
    schema = {'@context': 'https://schema.org', '@type': 'Book' if book else 'BookSeries',
              'name': book['title'] if book else SITE['name'], 'inLanguage': 'en',
              'author': {'@type': 'Person', 'name': SITE['author']}, 'genre': 'Adult folklore horror',
              'url': canonical, 'description': description, 'image': social}
    if book:
        schema.update(isPartOf={'@type': 'BookSeries', 'name': SITE['name']}, isbn=book['isbn_paperback'])
    document = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} – Seer After Dark</title><meta name="description" content="{e(description)}"><meta name="theme-color" content="#0b0e11">
<link rel="canonical" href="{canonical}"><meta property="og:url" content="{canonical}"><meta property="og:type" content="{'book' if book else 'website'}"><meta property="og:site_name" content="Seer After Dark"><meta property="og:title" content="{e(title)} – Seer After Dark"><meta property="og:description" content="{e(description)}"><meta property="og:image" content="{e(social)}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{asset('assets/favicon.svg')}" type="image/svg+xml"><link rel="stylesheet" href="{asset('assets/site.css')}"><link rel="stylesheet" data-seer-family href="{asset('assets/seer-family.css')}">
<script src="{asset('assets/site.js')}" defer></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head>
<body>{chrome(current)}<main id="main">{body}{render_promotion(ROOT)}</main>{footer()}</body></html>'''
    save(current.strip('/') + '/index.html' if current != '/' else 'index.html', document)


def development():
    entries = []
    for book in DEVELOPMENT:
        entries.append(f'''<article id="{e(book["slug"])}" class="development-entry">
<div class="entry-meta"><span class="eyebrow">Book {book['number']:02}</span><span class="status">In development</span></div>
<h3>{e(book['title'])}</h3><p class="location">{e(book['setting'])}</p><p class="summary">{e(book['summary'])}</p></article>''')
    return f'''<section class="development section" id="in-development"><div class="shell">
<h2>The next books</h2><div class="development-grid">{''.join(entries)}</div></div></section>'''


def home():
    book = FEATURE
    body = f'''<section class="hero" id="books"><div class="hero-art">{image('scene', True)}</div>
<div class="shell hero-inner"><div class="hero-copy"><p class="eyebrow">Seer After Dark <b>·</b> Book 01</p>
<h1><span>The</span> Dogman</h1><p class="hero-tag">{e(book['tagline'])}</p><p class="byline">A novel by B. Carter</p>
<div class="actions"><a class="button" href="{route(book)}">Inside the book</a><a class="quiet-link" href="#in-development">Books in development <span aria-hidden="true">↓</span></a></div></div></div></section>'''
    body += development()
    body += f'''<section class="legend-band section" id="behind-the-legend"><div class="shell legend-layout">
<a class="jacket" href="{route(book)}" aria-label="Explore The Dogman">{image('cover')}</a>
<div><p class="eyebrow">Behind the Legend</p><h2>The Michigan Dogman</h2><p class="intro">David Mercer knows his brother’s whistle. People in the logging woods of northern Michigan have their own stories about what calls after dark.</p>
<p>After the novel, B. Carter traces the regional legend behind the orchard and the creek.</p><a class="quiet-link" href="{route(book)}#original-folklore">Read the folklore and sources <span aria-hidden="true">→</span></a></div></div></section>'''
    body += collector() + author()
    page('/', 'The Dogman and the After Dark novels', 'Adult folklore horror by B. Carter. Discover The Dogman and the next two Seer After Dark novels.',body)


def catalog():
    book = FEATURE
    body = f'''<section id="books" class="section catalog-lead"><div class="shell">
<p class="eyebrow">Seer After Dark · B. Carter</p><h1>The books</h1>
<article class="catalog-feature"><a class="jacket" href="{route(book)}" aria-label="Explore The Dogman">{image('cover', True)}</a>
<div><p class="eyebrow">Book 01 · {e(book['setting'])}</p><h2><a href="{route(book)}">{e(book['title'])}</a></h2>
<p class="intro">{e(book['tagline'])}</p><p>{e(book['blurb'].splitlines()[0])}</p>
<a class="button" href="{route(book)}">Inside the book</a></div></article></div></section>''' + development()
    page('/books/', 'The books', 'The Dogman, followed by development summaries for The Van Meter Visitor and The Mothman.',body)


def collector():
    return '''<section class="section collector-section" id="the-seer"><div class="shell collector-grid"><div><p class="eyebrow">The Seer</p><h2>She keeps<br>the first account.</h2></div><div class="collector-copy"><p class="lede">An older woman collects the stories people are willing to give her.</p><p>She can be a passenger, a volunteer, a borrower or a neighbor. She listens. She preserves the account, even when the earliest version is the one its teller would rather change.</p><p>The Seer connects the collection quietly. She does not solve the danger, and you do not need to recognize her to read any book.</p></div></div></section>'''


def author():
    return '''<section class="section" id="about"><div class="shell author-grid"><div class="quote-block"><p class="eyebrow">B. Carter · Seer Press</p><blockquote>“I write the kind of books I enjoy — full of wonder, big questions, and just enough answers to keep the pages turning.”</blockquote><a class="text-link" href="https://i4seer.com/about/">About the author</a></div><div class="prose"><p class="eyebrow">The collection</p><h2>Familiar places.<br>Lasting fear.</h2><p>Seer After Dark takes legends and strange encounters into the lives of people with families, work and good reasons to keep listening when they should leave.</p><p>Each novel has its own narrator, setting and complete story. The books are written for adult readers and include supernatural danger, psychological horror and consequential violence.</p><a class="text-link" href="mailto:press@i4seer.com">Contact Seer Press</a></div></div></section>'''


def folklore_section(folklore):
    paragraphs = ''.join(f'<p>{e(p)}</p>' for p in folklore['paragraphs'])
    sources = ''.join(
        f'<p><a href="{e(source["url"])}"><strong>{e(source["label"])}</strong></a>'
        f'<br>{e(source["note"])}</p>'
        for source in folklore['sources']
    )
    return f"""<section class="section" id="original-folklore" aria-labelledby="folklore-title">
<div class="shell author-grid">
<div class="prose"><p class="eyebrow">Original folklore</p>
<h2 id="folklore-title">{e(folklore['title'])}</h2>{paragraphs}</div>
<div class="collector-copy"><h3 class="eyebrow">{e(folklore.get('sources_heading', 'Listen and read'))}</h3>{sources}</div>
</div></section>"""


def book_page(book):
    detail = route(book)
    edition_links = ''.join(f'<a class="button" href="{e(book[k])}" target="_blank" rel="noopener">{label}</a>'
                            for k,label in [('kindle','Kindle'),('paperback','Paperback')] if book.get(k) and book['status']=='published')
    blurb = ''.join(f'<p>{e(p)}</p>' for p in book['blurb'].split('\n\n'))
    body = f'''<section class="section detail"><div class="shell detail-layout">
<div class="book-media"><a class="jacket" href="{asset(book['full_cover'])}" aria-label="View full cover of The Dogman">{image('cover', True)}</a></div>
<article class="detail-copy"><a class="back-link" href="/books/">← The books</a><p class="eyebrow">Seer After Dark · Book {book['number']:02}</p>
<h1>{e(book['title'])}</h1><p class="intro">{e(book['tagline'])}</p><p class="byline">By B. Carter</p>
<p class="hook">{'<br>'.join(e(line) for line in book['hook'].splitlines())}</p>
<p class="eyebrow">{e(book['kicker'])}</p><div class="book-blurb">{blurb}</div><p class="closing">{e(book['closing'])}</p>
<dl class="book-facts"><div><dt>Setting</dt><dd>{e(book['setting'])}</dd></div><div><dt>Paperback ISBN</dt><dd>{e(book['isbn_paperback'])}</dd></div></dl>
{edition_links or '<p class="edition-note">Publication details to be announced.</p>'}</article></div></section>
<figure class="scene-panel">{image('scene')}<figcaption>{e(book['setting'])} · The orchard footbridge</figcaption></figure>'''
    body += folklore_section(book['folklore'])
    page(detail,book['title'],book['tagline'],body,book)


def redirect(path, target, keep_hash=False):
    base, separator, anchor = target.partition('#')
    suffix = json.dumps(separator + anchor) if separator or not keep_hash else 'location.hash'
    save(path, f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Seer After Dark</title>
<meta name="robots" content="noindex,follow"><link rel="canonical" href="{BASE + base}"><script>location.replace({json.dumps(base)} + location.search + {suffix});</script>
<noscript><meta http-equiv="refresh" content="0;url={e(target)}"></noscript></head><body><p><a href="{e(target)}">Continue to Seer After Dark</a></p></body></html>''')


def build():
    home()
    catalog()
    book_page(FEATURE)
    options = ['the-night-road', 'collected-accounts', 'the-last-light']
    for option in options:
        redirect(f'options/{option}/index.html', '/')
    for book in [*BOOKS, *SITE['retired_routes']]:
        detailed = book['slug'] == FEATURE['slug']
        target = route(book) if detailed else '/books/'
        if book.get('status') == 'in_development':
            target += '#' + book['slug']
        if not detailed:
            redirect(f'books/{book["slug"]}/index.html', target)
        redirect(f'books/{book["legacy_slug"]}/index.html',target,keep_hash=detailed)
        for option in options:
            redirect(f'options/{option}/books/{book["legacy_slug"]}.html',target,keep_hash=detailed)
    entries = ''.join(f'<url><loc>{BASE + path}</loc></url>' for path in ['/', '/books/', route(FEATURE)])
    save('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + entries + '</urlset>')
    save('robots.txt', 'User-agent: *\nAllow: /\nDisallow: /options/\nSitemap: ' + BASE + '/sitemap.xml')
    update_discovery(ROOT)


if __name__ == '__main__':
    build()
