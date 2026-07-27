#!/usr/bin/env python3
"""Turn a chosen candidate figure into a published 4:3 publication thumbnail.

    python3 tools/make-thumbnail.py <source> <slug> [--crop L,T,R,B]

<source> is either a path to an image, or a tile reference read straight off a
contact sheet, in the form <paper-folder>:<tile>, e.g.

    python3 tools/make-thumbnail.py alr-15-1293:F1 mucus-morphology

Writes assets/img/pubs/<slug>.jpg at 640x480, metadata stripped. Then add to
the matching entry in _data/publications.yml:

    thumbnail: /assets/img/pubs/<slug>.jpg
    thumbnail_alt: "What the figure shows."

Without --crop the image is centre-cropped to 4:3. Pass explicit pixel bounds
to pull one panel out of a multi-panel figure or a page render.
"""

import argparse
import importlib.util
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "assets" / "img" / "pubs"
SIZE = (640, 480)


def resolve_source(ref: str) -> Path:
    """Accept a plain path, or a '<paper-folder>:<tile>' reference like alr-15-1293:F1."""
    if ":" in ref and not Path(ref).exists():
        folder, _, tile = ref.partition(":")
        workdir = ROOT / "_originals" / "figures" / folder
        if not workdir.is_dir():
            sys.exit(f"No extracted figures at {workdir}. Run tools/extract-figures.py first.")

        # Hyphen in the filename means it can't be a normal import.
        spec = importlib.util.spec_from_file_location(
            "extract_figures", Path(__file__).resolve().parent / "extract-figures.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        tiles = mod.tile_paths(workdir)
        if tile.upper() not in tiles:
            sys.exit(f"No tile {tile} in {folder}. Available: {', '.join(sorted(tiles))}")
        return tiles[tile.upper()]

    p = Path(ref)
    if not p.exists():
        sys.exit(f"No such file: {p}")
    return p


def centre_crop_4x3(im):
    target = SIZE[0] / SIZE[1]
    w, h = im.size
    if w / h > target:                       # too wide: trim the sides
        new_w = int(h * target)
        left = (w - new_w) // 2
        return im.crop((left, 0, left + new_w, h))
    new_h = int(w / target)                  # too tall: trim top and bottom
    top = (h - new_h) // 2
    return im.crop((0, top, w, top + new_h))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("slug")
    ap.add_argument("--crop", help="L,T,R,B pixel bounds in the source image")
    ap.add_argument(
        "--fit", action="store_true",
        help="fit the whole figure inside 4:3 and pad, instead of cropping to fill. "
             "Use for architecture and flow diagrams, which are usually portrait "
             "and lose their top and bottom rows to a centre crop.")
    ap.add_argument(
        "--pad", default="#ffffff",
        help="padding colour for --fit (default white, matching most figures)")
    args = ap.parse_args()

    src = resolve_source(args.source)

    im = Image.open(src).convert("RGB")

    if args.crop:
        try:
            box = tuple(int(v) for v in args.crop.split(","))
            assert len(box) == 4
        except (ValueError, AssertionError):
            sys.exit("--crop needs four integers: L,T,R,B")
        im = im.crop(box)

    if args.fit:
        fitted = im.copy()
        fitted.thumbnail(SIZE, Image.LANCZOS)
        canvas = Image.new("RGB", SIZE, args.pad)
        canvas.paste(fitted, ((SIZE[0] - fitted.width) // 2,
                             (SIZE[1] - fitted.height) // 2))
        im = canvas
    else:
        im = centre_crop_4x3(im).resize(SIZE, Image.LANCZOS)

    clean = Image.new(im.mode, im.size)      # a fresh image carries no metadata
    clean.putdata(list(im.getdata()))

    DEST.mkdir(parents=True, exist_ok=True)
    out = DEST / f"{args.slug}.jpg"
    clean.save(out, "JPEG", quality=86, optimize=True, progressive=True, exif=b"")

    print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")
    print(f"\nAdd to the matching _data/publications.yml entry:\n"
          f"  thumbnail: /assets/img/pubs/{args.slug}.jpg\n"
          f"  thumbnail_alt: \"...\"")


if __name__ == "__main__":
    main()
