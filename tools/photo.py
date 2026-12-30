"""Prepares an original photo for the "See the photo" button.

    python3 photo.py IMG_1234.heic paris
    python3 photo.py IMG_1234.heic paris --crop 0.5 0.3      keep another part of the picture
    python3 photo.py IMG_1234.heic paris --corners X Y X Y X Y X Y   straighten an old print you photographed

Writes photos/paris.jpg: cropped to the shape of a postcard, 1200 pixels on the
long side, and without the place, time and camera data a phone hides in a photo.
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent.parent


def straighten(im, corners, ratio):
    """the print between four corners (top left, top right, bottom right, bottom left), seen from straight above"""
    src = np.array(corners, float).reshape(4, 2)
    w = (np.hypot(*(src[1] - src[0])) + np.hypot(*(src[2] - src[3]))) / 2
    h = w / ratio
    dst = [(0, 0), (w, 0), (w, h), (0, h)]
    rows = []
    for (x, y), (u, v) in zip(dst, src):
        rows += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
    k = np.linalg.solve(np.array(rows), src.reshape(8))
    return im.transform((round(w), round(h)), Image.PERSPECTIVE, tuple(k), Image.BICUBIC)


def prepare(path, crop=(.5, .5), box=None, long_side=1200, corners=None, ratio=1.5):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if corners:
        im = straighten(im, corners, ratio)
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
    a.add_argument("--corners", nargs=8, type=float, help="corners of a photographed print: top left, top right, bottom right, bottom left")
    a.add_argument("--ratio", type=float, default=1.5, help="width divided by height of that print")
    a.add_argument("--box", nargs=4, type=int, help="cut this area out first: left top right bottom")
    o = a.parse_args()
    (ROOT / "photos").mkdir(exist_ok=True)
    prepare(o.photo, o.crop, o.box, corners=o.corners, ratio=o.ratio).save(ROOT / "photos" / f"{o.name}.jpg", quality=82, optimize=True, progressive=True)
    print("photos/" + o.name + ".jpg")
