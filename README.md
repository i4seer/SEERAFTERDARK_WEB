# SEERAFTERDARK_WEB
SEERAFTERDARK_WEB


## Current cover refresh — December 29, 2026

Books now live under `C:/SeerPress`; this website is in `C:/SeerPress_Web/SEERAFTERDARK_WEB`. Run `python scripts/refresh_covers.py` (Pillow required) to import the current KDP front JPEGs and `images-print/background.png` paintings. This artwork-only command keeps reader copy, publication status, Amazon links, navigation and the existing theme. It records exact source paths, hashes and retained editions in `data/cover-refresh.json`; books without new exports retain their earlier artwork. The new command supersedes the older source-refresh paths below. A normal page build still uses saved local artwork. No Git or deployment actions.

## Shared author section

The About author section matches https://i4seer.com/about/#author, including its scarecrow image, caption, four-paragraph note, typography and responsive layout. Local artwork, font and stylesheet copies are in `assets/author-note/`; the content snapshot is `data/author-note.json`. `scripts/author_section.py` refreshes only this section. The available page builders call the renderer and refresh helper automatically.
