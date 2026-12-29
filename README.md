# SEERAFTERDARK_WEB
SEERAFTERDARK_WEB


## Current cover refresh — December 29, 2026

Books now live under `C:/SeerPress`; this website is in `C:/SeerPress_Web/SEERAFTERDARK_WEB`. Run `python scripts/refresh_covers.py` (Pillow required) to import the current KDP front JPEGs and `images-print/background.png` paintings. This artwork-only command keeps reader copy, publication status, Amazon links, navigation and the existing theme. It records exact source paths, hashes and retained editions in `data/cover-refresh.json`; books without new exports retain their earlier artwork. The new command supersedes the older source-refresh paths below. A normal page build still uses saved local artwork. No Git or deployment actions.
