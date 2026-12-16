"""Build the selected Collected Accounts website. Standard Python only.

Writes local static pages; does not deploy or change the book project.
"""
from pathlib import Path
from update_collections import render_promotion, update as update_discovery
import hashlib
import html
import json

ROOT = Path(__file__).resolve().parents[1]
BOOKS = json.loads((ROOT / 'data/books.json').read_text(encoding='utf-8'))
SITE = json.loads((ROOT / 'data/site.json').read_text(encoding='utf-8'))
DESIGN = {'class': 'archive', 'name': 'Collected Accounts'}
FAMILY = [('Worlds', 'https://worlds.i4seer.com/'), ('Journey', 'https://journey.i4seer.com/'), ('Frights', 'https://frights.i4seer.com/'), ('Fairies', 'https://fairies.i4seer.com/'), ('Stories', 'https://stories.i4seer.com/'), ('Warns', 'https://warns.i4seer.com/'), ('After Dark', 'https://afterdark.i4seer.com/'), ('Let It In', 'https://letitin.i4seer.com/')]
e = lambda value: html.escape(str(value), quote=True)


def book_path(option, book):
    return f'books/{book["slug"]}/index.html'


def home_path(option):
    return 'index.html'


def catalog_path():
    return 'books/index.html'


def chrome(current, option):
    home = link(current, home_path(option))
    books = link(current, catalog_path())
    family_links = ''.join(f'<a href="{home}" aria-current="true">After Dark</a>' if name == 'After Dark' else f'<a href="{url}">{name}</a>' for name, url in FAMILY)
    home_current = ' aria-current="page"' if current == 'index.html' else ''
    books_current = ' aria-current="page"' if current == catalog_path() else ''
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="chrome"><nav class="sp-family-nav" aria-label="Seer Press websites"><div class="sp-family-inner"><a class="sp-family-home" href="https://i4seer.com/">i4Seer Home</a><div class="sp-family-links">{family_links}</div><details class="sp-family-mobile"><summary>Collections</summary><div class="sp-family-menu">{family_links}</div></details></div></nav>
<header class="shell masthead">{brand(current, option)}<button class="menu-button" aria-controls="primary-nav" aria-expanded="false" type="button">Menu</button><nav class="primary-nav" id="primary-nav" aria-label="Main navigation"><a href="{home}"{home_current}>Home</a><a href="{books}"{books_current}>The books</a><a href="{home}#behind-the-legend">Behind the Legend</a><a href="{home}#the-seer">The Seer</a><a href="{home}#about">About</a></nav></header></div>'''


def page(current, option, title, body, book=None):
    description = book['tagline'] if book else 'Standalone adult horror novels by B. Carter. Every legend started somewhere. Discover the Seer After Dark collection.'
    base = SITE.get('base_url', '').rstrip('/')
    canonical = base + web_path(current) if base else ''
    metadata = f'<link rel="canonical" href="{e(canonical)}"><meta property="og:url" content="{e(canonical)}">' if canonical else ''
    if base:
        cover = book['cover'] if book else BOOKS[0]['cover']
        metadata += f'<meta property="og:image" content="{e(base + "/" + cover)}"><meta name="twitter:card" content="summary_large_image">'
    schema = {'@context': 'https://schema.org', '@type': 'Book' if book else 'BookSeries',
              'name': book['title'] if book else SITE['name'],
              'author': {'@type': 'Person', 'name': SITE['author']},
              'inLanguage': 'en', 'genre': 'Adult supernatural and psychological horror',
              'description': description}
    if book:
        schema['isPartOf'] = {'@type': 'BookSeries', 'name': SITE['name']}
    if canonical:
        schema['url'] = canonical
    structured = json.dumps(schema, ensure_ascii=False).replace('</', '<\\/')
    style = f' style="--book-accent:{book["accent"]}"' if book else ''
    index_css = ''
    if current == home_path(option):
        index_css = f'<link rel="stylesheet" href="{asset(current, "assets/folklore-index.css")}">'
    save(current, f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{e(description)}"><meta name="theme-color" content="#eee9db"><meta property="og:title" content="{e(title)} — Seer After Dark"><meta property="og:description" content="{e(description)}"><meta property="og:type" content="website">{metadata}<title>{e(title)} — Seer After Dark</title><link rel="icon" href="{link(current, 'assets/favicon.svg')}" type="image/svg+xml"><link rel="stylesheet" href="{asset(current, 'assets/site.css')}"><link rel="stylesheet" data-seer-family href="{asset(current, 'assets/seer-family.css')}">{index_css}<script src="{asset(current, 'assets/site.js')}" defer></script><script type="application/ld+json">{structured}</script></head><body class="archive"{style}>{chrome(current, option)}<main id="main">{body}{render_promotion(ROOT)}</main>{footer(current, option)}</body></html>''')


def catalog(current, option):
    published = [book for book in BOOKS if book.get('status') == 'published']
    if not published:
        note = 'Publication details to be announced.'
    elif len(published) == len(BOOKS):
        note = 'All books are published. Explore each title for its available editions.'
    else:
        note = f'{len(published)} published. More stories are in development.'
    return f'''<section class="section catalog-section" id="books"><div class="shell"><div class="section-heading"><div><p class="eyebrow">The Seer After Dark collection</p><h2>The collected accounts.</h2></div><p class="publication-note">Standalone adult horror novels. Read in any order.<br>{e(note)}</p></div><div class="archive-list">{''.join(book_card(current, option, book, archive=True) for book in BOOKS)}</div></div></section>'''


def home(option):
    current = home_path(option)
    body = f'''<div class="shell archive-hero"><div class="hero-copy"><p class="eyebrow">Seer After Dark · B. Carter</p><h1>The stories<br>they kept.</h1><p class="lede">Every legend started somewhere. Each of these accounts belongs to a person who had to live through it.</p><div class="actions"><a class="button" href="{link(current, catalog_path())}">Open the collection</a><a class="text-link" href="#the-seer">Meet the collector</a></div><p class="hero-meta">Standalone adult horror novels.<br>History follows the fiction.</p></div><div class="archive-covers" aria-label="Covers from the Seer After Dark collection">{img(current, BOOKS[0], eager=True)}{img(current, BOOKS[4], eager=True)}{img(current, BOOKS[3], eager=True)}</div></div>'''
    body += '<div class="reading-note"><div class="shell"><p>Standalone adult horror</p><p>Real legends. Invented nightmares.</p><p>A historical essay after every novel</p></div></div>'
    body += catalog(current, option) + legend(current, option) + collector() + author()
    page(current, option, 'Every legend started somewhere', body)


def catalog_page(option):
    current = catalog_path()
    body = '''<section class="section catalog-intro"><div class="shell"><p class="eyebrow">Seer After Dark · B. Carter</p><h1>Every legend<br>has a witness.</h1><p class="lede">Choose a place, a voice, a story. Each novel stands alone, with a separate Behind the Legend essay after the fiction.</p></div></section>'''
    body += catalog(current, option)
    page(current, option, 'The books', body)


def legacy_redirect(current, target):
    destination = link(current, target)
    save(current, f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><script>window.location.replace({json.dumps(destination)} + window.location.search + window.location.hash);</script><noscript><meta http-equiv="refresh" content="0;url={e(destination)}"></noscript><title>Seer After Dark</title></head><body><p><a href="{e(destination)}">Continue to Seer After Dark</a></p></body></html>''')


def save(path, text):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + '\n', encoding='utf-8')


def link(current, target):
    return web_path(target)


def web_path(target):
    """Convert an output filename to its public, root-relative website URL."""
    path = Path(target).as_posix().lstrip('/')
    if path == 'index.html':
        return '/'
    if path.endswith('/index.html'):
        return '/' + path[:-len('index.html')]
    return '/' + path


def asset(current, target):
    return link(current, target) + '?v=' + hashlib.sha256((ROOT / target).read_bytes()).hexdigest()[:10]


def img(current, book, kind='cover', eager=False, cls=''):
    dimensions = ' width="900" height="1440"' if kind == 'cover' else ''
    alt = f'{book["title"]} — Seer After Dark cover' if kind == 'cover' else f'Original cover scene for {book["title"]}'
    loading = ' fetchpriority="high"' if eager else ' loading="lazy"'
    return f'<img src="{asset(current, book[kind])}" alt="{e(alt)}"{dimensions}{loading} decoding="async"' + (f' class="{cls}"' if cls else '') + '>'


def brand(current, option):
    return f'<a class="brand" href="{link(current, home_path(option))}" aria-label="Seer After Dark home"><small>SEER PRESS</small><strong>SEER <span>AFTER DARK</span></strong></a>'


def footer(current, option):
    return f'''<footer class="footer"><div class="shell"><div>{brand(current, option)}<p>Standalone adult horror by B. Carter.<br>Every legend started somewhere.</p></div><nav class="footer-links" aria-label="Publisher and contact"><a href="https://i4seer.com/series/">All Seer Press series</a><a href="https://i4seer.com/">Seer Press</a><a href="mailto:press@i4seer.com">Press &amp; rights</a><a href="mailto:authors@i4seer.com">Write to the author</a></nav></div><div class="shell footer-base">© 2026 Institute for Seer LLC · Fiction inspired by legends. Historical essays follow the stories.</div></footer>'''


def book_card(current, option, book, archive=False):
    url = link(current, book_path(option, book))
    if archive:
        return f'''<article class="archive-row"><a class="book-cover-link" href="{url}">{img(current, book)}</a><div><p class="eyebrow">Book {book['number']:02} · {e(book['fear'])}</p><h3><a href="{url}">{e(book['title'])}</a></h3><p class="tagline">{e(book['tagline'])}</p><p class="setting">{e(book['setting'])}</p><a class="text-link" href="{url}">Inside the story</a></div></article>'''
    return f'''<article class="book-card" style="--book-accent:{book['accent']}"><a class="book-cover-link" href="{url}">{img(current, book)}</a><p class="eyebrow">Book {book['number']:02} · {e(book['fear'])}</p><h3><a href="{url}">{e(book['title'])}</a></h3><p class="tagline">{e(book['tagline'])}</p></article>'''


def legend(current, option):
    featured = BOOKS[2] if option['class'] != 'archive' else BOOKS[4]
    links = ''.join(
        f'<li><a href="{link(current, book_path(option, book))}#original-folklore">'
        f'<span class="number">{book["number"]:02}</span><span>{e(book["title"])}</span></a></li>'
        for book in BOOKS if book.get('folklore')
    )
    return f'''<section class="section legend-section" id="behind-the-legend">
<div class="shell feature-split">
<figure>{img(current, featured, 'scene')}<figcaption>From the cover artwork for <a href="{link(current, book_path(option, featured))}">{e(featured['title'])}</a>.</figcaption></figure>
<div class="prose"><p class="eyebrow">Behind the Legend</p><h2>The story ends.<br>The questions don’t.</h2>
<p class="lede">Each novel ends with an essay about the legend that inspired it. Choose a book for a short account of the folklore and a look at the sources.</p>
<nav class="folklore-index" aria-labelledby="folklore-index-heading">
<h3 class="eyebrow" id="folklore-index-heading">Original folklore by book</h3>
<ol>{links}</ol>
</nav></div></div></section>'''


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


def book_page(option, book):
    current = book_path(option, book)
    folklore = book.get('folklore')
    folklore_link = '<a href="#original-folklore">Original folklore</a>' if folklore else ''
    body = f'<section class="book-hero">{img(current, book, "scene", True)}<div class="shell"><p class="eyebrow">Seer After Dark · Book {book["number"]:02}</p><h1>{e(book["title"])}</h1></div></section>'
    description = ''.join('<p>' + e(p) + '</p>' for p in book['blurb'].split('\n\n'))
    published = book.get('status') == 'published'
    if published:
        editions = [(key, label) for key, label in [('kindle', 'Kindle'), ('paperback', 'Paperback')] if book.get(key)]
        availability = '<div class="actions">' + ''.join(f'<a class="button" href="{e(book[key])}" target="_blank" rel="noopener">{label} on Amazon</a>' for key, label in editions) + '</div>' if editions else '<p class="publication-status">Edition links to be confirmed.</p>'
    else:
        availability = '<p class="publication-status">Publication details to be announced.</p>'
    body += f'''<section class="section"><div class="shell book-layout"><aside>{img(current, book, cls='detail-cover')}<p class="caption">Seer After Dark · Book {book['number']:02}<br>A standalone adult horror novel.</p></aside><article class="book-description"><p class="eyebrow">{e(book['setting'])}</p><p class="tagline">{e(book['tagline'])}</p><div class="blurb">{description}</div><p class="closing">{e(book['closing'])}</p>{availability}<dl class="book-facts"><div><dt>Narrator</dt><dd>{e(book['narrator'])}</dd></div><div><dt>Horror</dt><dd>{e(book['fear'])}</dd></div><div><dt>Reading order</dt><dd>Read in any order</dd></div><div><dt>After the fiction</dt><dd>Behind the Legend essay</dd></div></dl><nav class="book-next" aria-label="Explore the collection"><a href="{link(current, catalog_path())}#books">All ten novels</a>{folklore_link}<a href="{link(current, book_path(option, BOOKS[book['number'] % len(BOOKS)]))}">Explore another story</a></nav></article></div></section>'''
    body += '<section class="section legend-section"><div class="shell feature-split"><figure>' + img(current, book, 'scene') + f'<figcaption>The cover scene for {e(book["title"])}.</figcaption></figure><div class="prose"><p class="eyebrow">Behind the Legend</p><h2>Fiction first.<br>The record after.</h2><p>The novel is followed by a separate essay exploring the legend, the historical record and the choices made for the fiction.</p><p>Read the story first, then discover the historical accounts and local traditions that helped shape it.</p><a class="text-link" href="{link(current, home_path(option))}#behind-the-legend">About Behind the Legend</a></div></div></section>'
    if folklore:
        body += folklore_section(folklore)
    page(current, option, book['title'], body, book)


if __name__ == '__main__':
    save('assets/favicon.svg', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="8" fill="#25352f"/><path d="M42 12a23 23 0 1 0 10 37A22 22 0 0 1 42 12Z" fill="#eee9db"/><path d="M19 47h25" stroke="#b97d56" stroke-width="2"/></svg>')
    home(DESIGN)
    catalog_page(DESIGN)
    for book in BOOKS:
        book_page(DESIGN, book)
        # Keep printed links and bookmarks pointing to the right folklore section.
        if book.get('legacy_slug'):
            legacy_redirect(f'books/{book["legacy_slug"]}/index.html', book_path(DESIGN, book))
    for old_option in ['the-night-road', 'collected-accounts', 'the-last-light']:
        legacy_redirect(f'options/{old_option}/index.html', 'index.html')
        for book in BOOKS:
            preview_slug = book.get('legacy_slug', book['slug'])
            legacy_redirect(f'options/{old_option}/books/{preview_slug}.html', book_path(DESIGN, book))
    base = SITE.get('base_url', '').rstrip('/')
    if base:
        paths = ['index.html', catalog_path()] + [book_path(DESIGN, book) for book in BOOKS]
        entries = ''.join('<url><loc>' + e(base + web_path(path)) + '</loc></url>' for path in paths)
        save('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + entries + '</urlset>')
        save('robots.txt', 'User-agent: *\nAllow: /\nDisallow: /options/\nSitemap: ' + base + '/sitemap.xml')
    print(f'Built Collected Accounts: homepage, catalog and {len(BOOKS)} book pages; old preview links redirect to the selected site.')

# Keep the shared publisher collage and directory redirect on every build.
if __name__ == "__main__":
    update_discovery(ROOT)
