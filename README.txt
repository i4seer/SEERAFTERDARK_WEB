SEER AFTER DARK — COLLECTED ACCOUNTS
Selected by Brian on 15 December 2026.

Preview the website through a static web server at its root URL. The main page now opens the
paper-and-ink Collected Accounts design directly. There is no design
comparison screen or preview ribbon in the reader-facing website.

PAGES
/                              Homepage, collection, historical essays,
                               the Seer and author information
/books/                        Dedicated book catalog
/books/<book-slug>/             Ten individual book pages

The index.html files remain on disk as the directory entry documents.
Website links, canonical URLs and the sitemap use clean directory URLs.

The old options/* preview addresses redirect to the matching selected-site
pages so previously saved links continue to work. They no longer present
the alternative designs.

The site uses the ten actual front covers, their clean background scenes,
Charter and Alfa Slab One fonts, and the approved cover descriptions from
C:\SEERAFTERDARK. Original font licenses and artwork source records are
included. Each novel stands alone and can be read in any order. Each has a
separate Behind the Legend essay after the fiction. Full manuscripts,
opening-page samples, PDFs and ebooks are not included.

PUBLICATION
All ten source manuscripts are complete, but published editions, release
dates and retailer links have not been confirmed. The site continues to
say "Publication details to be announced." No Amazon links, ISBNs or
release dates have been invented.

MAINTENANCE
data/books.json       Book descriptions, artwork paths, publication status
                      and Kindle/paperback links
data/site.json        Selected design, publisher and confirmed base_url
assets/site.css       Shared styles for the selected website
assets/site.js        Mobile navigation
scripts/build_site.py Rebuild the homepage, catalog, book pages and redirects
scripts/sync_assets.py Refresh covers, scenes and approved cover copy

After editing website data, run:
    python scripts/build_site.py

To refresh artwork and cover descriptions from the source book project:
    python scripts/sync_assets.py
    python scripts/build_site.py

The asset refresh requires Pillow; the page builder uses standard Python.
Per-book copy_replacements apply author-approved wording corrections when
older source cover copy is refreshed. They change only the matching sentence
and allow other future source-copy updates through.

The asset refresh preserves manually maintained publication fields and
reads C:\SEERAFTERDARK unless --source supplies a different folder.
scripts/build_options.py is a compatibility entry point which also builds
the selected website. It cannot restore the comparison page by accident.

When a book is published, set its status to "published", add its confirmed
kindle and/or paperback links and rebuild. Retailer buttons open in a new
tab. The catalog publication note is calculated from the book statuses.

HOSTING
The confirmed website address is https://afterdark.i4seer.com/. All pages
use root-relative links and clean directory URLs, matching deployment.
The builder creates clean canonical URLs, social URLs and sitemap entries.
The .nojekyll file supports static GitHub Pages publishing.

For local preview, serve this folder as the web-server root, for example:
    python -m http.server 8874 --bind 127.0.0.1
Then open http://127.0.0.1:8874/ in a browser.

Old explicit /index.html addresses are normalized to their clean directory
URLs in the browser, retaining query strings and section anchors. Old
preview addresses also point to clean routes. If JavaScript is disabled,
the original index.html URLs still serve the same page, with a clean
canonical URL.

Check generated routes, links and metadata with:
    python scripts/verify_site.py

GitHub Pages and DNS remain separate owner-managed deployment steps.

REVIEW HISTORY
docs/REVIEW-AND-OPTIONS.txt preserves the original design review as a dated
record. Collected Accounts supersedes that document's initial recommendation.
docs/SELECTED-DESIGN.txt records this selection and the current page structure.
docs/LOCAL-CHECKS.txt records checks of the selected site.

The original 84-file options package is backed up outside this website at:
C:\SEERSERIES\_chatgpt_work\after-dark-collected-accounts-20261215\before-selection.zip

All changes are local. No Git operations, deployments, source-book changes
or changes to the other Seer websites were performed.
