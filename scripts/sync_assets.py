"""Import local KDP jackets, print paintings and approved jacket text. Requires Pillow."""
import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def sync(source):
    source = source.resolve()
    registry = ROOT / 'data/books.json'
    books = json.loads(registry.read_text(encoding='utf-8'))
    assets = []
    for book in books:
        if book['status'] == 'in_development':
            continue
        directory = source / f'book{book["number"]:02}'
        images = directory / 'images-print'
        cover = directory / 'kdp-export' / (book['legacy_slug'] + '-cover-front.jpg')
        painting = images / 'background.png'
        jacket = images / 'cover-copy.txt'
        text = jacket.read_text(encoding='utf-8-sig')
        parts = re.split(r'^## ([^\n]+)\n', text, flags=re.M)
        fields = dict(zip(parts[1::2], (p.strip() for p in parts[2::2])))
        for name, section in [('tagline', 'FRONT TAGLINE'), ('hook', 'BACK HOOK'), ('kicker', 'BACK KICKER'),
                              ('blurb', 'BACK BLURB'), ('closing', 'BACK CLOSING')]:
            book[name] = fields[section]
        metadata = (directory / 'metadata.yaml').read_text(encoding='utf-8-sig')
        isbn = re.search(r'^isbn_paperback:\s*"([0-9X-]+)"\s*$', metadata, re.M)
        if isbn:
            book['isbn_paperback'] = isbn[1]
        book['source_copy'] = jacket.relative_to(source).as_posix()
        for key, original, size in [('cover', cover, (1100, 1800)), ('full_cover', cover, None),
                                    ('scene', painting, (2000, 1800)), ('thumb', painting, (850, 800))]:
            target = ROOT / book[key]
            target.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(original) as im:
                if size:
                    photo = ImageOps.exif_transpose(im).convert('RGB')
                    photo.thumbnail(size, Image.Resampling.LANCZOS)
                    photo.save(target, 'WEBP', quality=89, method=6)
                    dimensions = photo.size
                else:
                    shutil.copyfile(original, target)
                    dimensions = im.size
            book[key + '_size'] = list(dimensions)
            assets.append({'source': original.relative_to(source).as_posix(), 'output': book[key],
                           'source_sha256': digest(original), 'output_sha256': digest(target),
                           'dimensions': list(dimensions)})
    save_json(registry, books)
    save_json(ROOT / 'docs/asset-sources.json', {'source_project': str(source), 'assets': assets})
    print(f'Synced {len(assets)} jacket and painting assets.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=Path('C:/SeerPress/SEERAFTERDARK'))
    sync(parser.parse_args().source)
