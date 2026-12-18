"""Prepare reviewed owner photos for the 2017 Charger R/T; originals stay local.

Run with --source PATH to use another source folder. Requires Pillow.
Only resize/crop real photos; never upscale, retouch, stretch, or add padding.
"""

import argparse
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
STEM = '2017-dodge-charger-rt'
OUTPUT = ROOT / 'public' / 'optimized' / 'v1' / 'vehicles' / STEM
RAW = Path.home() / 'Downloads' / 'nuevo auto' / 'WhatsApp Unknown 2026-12-18 at 12.48.18 AM'
PREFIX = 'WhatsApp Image 2026-12-18 at '

# Reviewed all 24 sources. Omit redundant front/cockpit/rear views, glare-heavy
# turn-signal shots, the windshield paperwork, and the duplicate trunk close-up.
# Side photographs show partial body views, not complete side profiles.
# Low-resolution unique details retain their native width in the gallery.
PHOTOS = [
    ('black-front', '12.47.53 AM (2).jpeg', None),
    ('crystal-effect-hood', '12.47.47 AM (1).jpeg', None),
    ('black-driver-side-front-wheel', '12.47.47 AM (3).jpeg', None),
    ('black-passenger-side-front-wheel', '12.47.48 AM (1).jpeg', None),
    ('black-driver-side-rear-body', '12.47.48 AM.jpeg', None),
    ('black-passenger-side-rear-body', '12.47.49 AM.jpeg', None),
    ('black-rear-rt-badge', '12.47.53 AM.jpeg', None),
    ('black-driver-interior', '12.47.50 AM (2).jpeg', (0, 0, 3024, 3650)),
    ('black-front-passenger-interior', '12.47.49 AM (2).jpeg', (0, 0, 3024, 3650)),
    ('black-leather-rear-seats', '12.47.50 AM.jpeg', None),
    ('carplay-radio-and-center-console', '12.47.49 AM (1).jpeg', None),
    ('dashboard-and-odometer', '12.47.51 AM (2).jpeg', None),
    ('backup-camera-display', '12.47.51 AM.jpeg', (0, 500, 3024, 3500)),
    ('5-7l-v8-engine', '12.47.52 AM (2).jpeg', None),
    ('open-trunk', '12.47.54 AM (2).jpeg', None),
    ('sunroof-interior', '12.47.53 AM (1).jpeg', None),
]


def save(image, name, width, quality=84):
    width = min(width, image.width)
    height = round(image.height * width / image.width)
    image.resize((width, height), Image.Resampling.LANCZOS).save(
        OUTPUT / f'{STEM}-{name}.webp', 'WEBP', quality=quality, method=6)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=RAW)
    source = parser.parse_args().source
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, suffix, box in PHOTOS:
        with Image.open(source / f'{PREFIX}{suffix}') as original:
            image = ImageOps.exif_transpose(original).convert('RGB')
            if box:
                if not (0 <= box[0] < box[2] <= image.width and 0 <= box[1] < box[3] <= image.height):
                    raise ValueError(f'Invalid crop: {suffix}')
                image = image.crop(box)
            for width in sorted({min(960, image.width), min(1600, image.width)}):
                save(image, f'{name}-{width}', width)
            thumb = ImageOps.fit(image, (320, 240), Image.Resampling.LANCZOS)
            save(thumb, f'{name}-thumb', 320, 80)
            if name == 'black-front':
                # Preserve the entire front, roof and splitter on mobile cards.
                for width in (480, 800):
                    save(image, f'{name}-card-tall-{width}', width, 83)
    assets = list(OUTPUT.glob('*.webp'))
    print(f'{len(PHOTOS)} photos; {len(assets)} WebP assets; '
          f'{sum(f.stat().st_size for f in assets):,} bytes')


if __name__ == '__main__':
    main()
