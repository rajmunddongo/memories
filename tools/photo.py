"""Prepares an original photo for the "See the photo" button.

    python3 photo.py IMG_1234.heic paris
    python3 photo.py IMG_1234.heic paris --crop 0.5 0.3      keep another part of the picture

Writes photos/paris.jpg: cropped to the shape of a postcard, 1200 pixels on the
long side, and without the place, time and camera data a phone hides in a photo.
"""
import argparse
from pathlib import Path

from PIL import Image, ImageOps

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent.parent


def prepare(path, crop=(.5, .5), box=None, long_side=1200):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if box:
        im = im.crop(box)
    ratio = 3 / 4 if im.height > im.width else 4 / 3
    w = min(im.width, im.height * ratio)
    h = w / ratio
    x, y = (im.width - w) * crop[0], (im.height - h) * crop[1]
    size = (long_side, round(long_side / ratio)) if ratio > 1 else (round(long_side * ratio), long_side)
    small = im.crop((round(x), round(y), round(x + w), round(y + h))).resize(size, Image.LANCZOS)
    clean = Image.new("RGB", small.size)          # a new picture: nothing hidden travels along
    clean.paste(small)
    return clean


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("photo")
    a.add_argument("name")
    a.add_argument("--crop", nargs=2, type=float, default=(.5, .5), metavar=("X", "Y"), help="which part to keep, 0 to 1")
    a.add_argument("--box", nargs=4, type=int, help="cut this area out first: left top right bottom")
    o = a.parse_args()
    (ROOT / "photos").mkdir(exist_ok=True)
    prepare(o.photo, o.crop, o.box).save(ROOT / "photos" / f"{o.name}.jpg", quality=82, optimize=True, progressive=True)
    print("photos/" + o.name + ".jpg")
