SEER AFTER DARK — COLLECTED ACCOUNTS
Selected by Brian on 15 December 2026.

Open index.html to view the selected website. The main page now opens the
paper-and-ink Collected Accounts design directly. There is no design
comparison screen or preview ribbon in the reader-facing website.

PAGES
index.html                     Homepage, collection, historical essays,
                               the Seer and author information
books/index.html               Dedicated book catalog
books/<book-slug>/index.html    Ten individual book pages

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
data/site.json        Selected design, publisher and optional base_url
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
The asset refresh preserves manually maintained publication fields and
reads C:\SEERAFTERDARK unless --source supplies a different folder.
scripts/build_options.py is a compatibility entry point which also builds
the selected website. It cannot restore the comparison page by accident.

When a book is published, set its status to "published", add its confirmed
kindle and/or paperback links and rebuild. Retailer buttons open in a new
tab. The catalog publication note is calculated from the book statuses.

HOSTING
All pages are static and use relative links. Open them directly or serve
the folder with a local static server. The .nojekyll file supports plain
static GitHub Pages publishing.

No domain has been assigned. Once the intended domain is confirmed, set
base_url in data/site.json and rebuild. The builder then includes canonical
URLs, absolute social-image URLs, sitemap.xml and robots.txt. Configure
GitHub Pages and DNS separately; this work performs no deployment or
hosting changes. No CNAME has been added using an assumed domain.

REVIEW HISTORY
docs/REVIEW-AND-OPTIONS.txt preserves the original design review as a dated
record. Collected Accounts supersedes that document's initial recommendation.
docs/SELECTED-DESIGN.txt records this selection and the current page structure.
docs/LOCAL-CHECKS.txt records checks of the selected site.

The original 84-file options package is backed up outside this website at:
C:\SEERSERIES\_chatgpt_work\after-dark-collected-accounts-20261215\before-selection.zip

All changes are local. No Git operations, deployments, source-book changes
or changes to the other Seer websites were performed.
