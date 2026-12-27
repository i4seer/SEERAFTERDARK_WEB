SEER AFTER DARK

The public site features The Dogman. The Van Meter Visitor and The Mothman
have text summaries labeled In development on the homepage and catalog.
The catalog is at /books/. The Dogman, its jacket and its folklore sources
are at /books/dogman/. Previous book and preview URLs redirect readers to
the corresponding book, development summary or catalog.

Artwork comes from C:\SeerPress\SEERAFTERDARK. To rebuild the static site:

    python scripts/sync_assets.py
    python scripts/build_site.py
    python scripts/verify_site.py

The artwork step requires Pillow. It reads the Book 01 KDP cover JPEG,
images-print/background.png, cover-copy.txt and metadata.yaml. The site
offers the original front JPEG and responsive WebP artwork. Web-ready
files and their source paths are recorded in docs/asset-sources.json.

Update the public catalog, edition links and summaries in data/books.json.
Publication status and retailer URLs are maintained separately from artwork.
The builder and verifier use standard Python. For a local preview, serve the
repository root with python -m http.server 8874 --bind 127.0.0.1 and visit
http://127.0.0.1:8874/. The configured website is https://afterdark.i4seer.com/.
