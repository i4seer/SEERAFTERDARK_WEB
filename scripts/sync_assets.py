"""Refresh local web artwork and approved cover copy. Requires Pillow.

Reads the book project; never writes to it. Keeps web publication fields.
"""
from pathlib import Path
from datetime import date
import argparse
import hashlib
import json
import re
import shutil

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--source', type=Path, default=Path('C:/SEERAFTERDARK'))
args = parser.parse_args()
source = args.source.resolve()
books = json.loads((ROOT / 'data/books.json').read_text(encoding='utf-8'))
manifest = []


def export(input_path, output, size, quality):
    target = ROOT / output
    target.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(input_path) as original:
        picture = ImageOps.exif_transpose(original).convert('RGB')
        picture.thumbnail(size, Image.Resampling.LANCZOS)
        picture.save(target, 'WEBP', quality=quality, method=6)
        dimensions = list(picture.size)
    manifest.append({'source': str(input_path), 'output': output,
                     'source_sha256': hashlib.sha256(input_path.read_bytes()).hexdigest(),
                     'output_sha256': hashlib.sha256(target.read_bytes()).hexdigest(),
                     'dimensions': dimensions})


for book in books:
    images = source / f'book{book["number"]:02}' / 'images-print'
    export(images / 'cover-front.png', book['cover'], (900, 1440), 89)
    export(images / 'background-master.png', book['scene'], (1800, 1800), 87)
    export(images / 'background-master.png', book['thumb'], (640, 640), 84)
    copy_path = images / 'cover-copy.txt'
    text = copy_path.read_text(encoding='utf-8-sig').replace('\r\n', '\n')
    sections = {name.strip(): content.strip() for name, content in
                re.findall(r'^## ([^\n]+)\n(.*?)(?=\n## |\Z)', text, re.M | re.S)}
    for field, section in [('tagline', 'FRONT TAGLINE'), ('blurb', 'BACK BLURB'),
                           ('closing', 'BACK CLOSING'), ('hook', 'BACK HOOK')]:
        if sections.get(section):
            value = sections[section]
            # Keep author-approved wording corrections when source cover copy lags.
            for previous, replacement in book.get('copy_replacements', {}).get(field, {}).items():
                value = value.replace(previous, replacement)
            book[field] = value
    book['source_copy'] = str(copy_path)

font_names = ['AlfaSlabOne-Regular.ttf', 'AlfaSlabOne-OFL.txt',
              'Charter-Regular.ttf', 'Charter-Bold.ttf', 'Charter-Italic.ttf',
              'Charter-LICENSE.txt']
for name in font_names:
    font = source / 'fonts' / name
    if not font.is_file():
        raise FileNotFoundError(f'Expected supplied font/license: {font}')
    shutil.copy2(font, ROOT / 'assets/fonts' / name)

(ROOT / 'data/books.json').write_text(json.dumps(books, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
(ROOT / 'docs/asset-sources.json').write_text(json.dumps({
    'refreshed': date.today().isoformat(), 'source_project': str(source),
    'assets': manifest}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'Refreshed {len(books)} covers, scenes and approved descriptions. Publication fields preserved.')
