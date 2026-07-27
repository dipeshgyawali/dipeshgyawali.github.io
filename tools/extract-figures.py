#!/usr/bin/env python3
"""Build contact sheets of candidate teaser figures from paper PDFs.

Workflow:

    1. Drop paper PDFs into _originals/papers/   (gitignored, never published)
    2. python3 tools/extract-figures.py
    3. Look at the contact sheets in _originals/figures/*-sheet.jpg
    4. Pick a tile per paper, then crop it with tools/make-thumbnail.py

Two kinds of candidate are collected, because papers differ:

  F-tiles  embedded raster images, pulled with pdfimages. Present when figures
           are screenshots, photos or exported bitmaps.
  P-tiles  full page renders, via pdftoppm. Needed when figures are vector
           drawings, which pdfimages cannot extract at all.

Requires poppler-utils (pdfimages, pdftoppm) and Pillow.
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
PAPERS = ROOT / "_originals" / "papers"
OUT = ROOT / "_originals" / "figures"

# Ignore logos, rules, ORCID icons and other chrome.
MIN_W, MIN_H = 300, 200

TILE = (420, 320)
COLS = 4


def slug(name: str) -> str:
    """Publisher filenames carry spaces and non-ASCII dashes; keep paths sane."""
    s = re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-").lower()
    return s[:60] or "paper"


def require_tools():
    missing = [t for t in ("pdfimages", "pdftoppm") if not shutil.which(t)]
    if missing:
        sys.exit(
            f"Missing {', '.join(missing)}. Install poppler-utils:\n"
            "  sudo apt install poppler-utils"
        )


def drop_masks(paths):
    """Discard soft-mask siblings.

    pdfimages emits a grayscale mask alongside each transparent RGB image. A
    mask always has the same dimensions as its image, so a grayscale file that
    matches an RGB file's size is a mask, not a figure worth showing.
    """
    infos = []
    for p in paths:
        try:
            with Image.open(p) as im:
                infos.append((p, im.size, im.mode))
        except Exception:
            continue

    rgb_sizes = {size for _, size, mode in infos if mode not in ("L", "1")}
    return [
        p for p, size, mode in infos
        if not (mode in ("L", "1") and size in rgb_sizes)
    ]


def tile_paths(workdir: Path):
    """Rebuild the F*/P* tile order for an already-extracted paper.

    make-thumbnail.py imports this so a pick read off a contact sheet ("F4")
    maps back to the same file the sheet showed.
    """
    figures = drop_masks(sorted(workdir.glob("img-*.png")))
    figures = [
        p for p in figures
        if Image.open(p).size[0] >= MIN_W and Image.open(p).size[1] >= MIN_H
    ]
    figures.sort(key=lambda p: -(Image.open(p).size[0] * Image.open(p).size[1]))

    tiles = {}
    for i, p in enumerate(figures[:12], 1):
        tiles[f"F{i}"] = p
    for i, p in enumerate(sorted(workdir.glob("page-*.png"))[:8], 1):
        tiles[f"P{i}"] = p
    return tiles


def candidates_for(pdf: Path, workdir: Path):
    workdir.mkdir(parents=True, exist_ok=True)

    subprocess.run(
        ["pdfimages", "-png", str(pdf), str(workdir / "img")],
        check=False, capture_output=True,
    )
    subprocess.run(
        ["pdftoppm", "-r", "80", "-png", str(pdf), str(workdir / "page")],
        check=False, capture_output=True,
    )

    figures = drop_masks(sorted(workdir.glob("img-*.png")))
    figures = [
        p for p in figures
        if Image.open(p).size[0] >= MIN_W and Image.open(p).size[1] >= MIN_H
    ]
    # Biggest first: the teaser is rarely the smallest thing on the page.
    figures.sort(key=lambda p: -(Image.open(p).size[0] * Image.open(p).size[1]))

    pages = sorted(workdir.glob("page-*.png"))
    return [("F", p) for p in figures[:12]] + [("P", p) for p in pages[:8]]


def contact_sheet(tiles, out_path: Path, title: str):
    if not tiles:
        return False

    rows = (len(tiles) + COLS - 1) // COLS
    pad, label_h = 12, 26
    sheet = Image.new(
        "RGB",
        (COLS * (TILE[0] + pad) + pad, rows * (TILE[1] + label_h + pad) + pad + 30),
        "white",
    )
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 10), title, fill="black")

    for i, (kind, path) in enumerate(tiles):
        with Image.open(path) as im:
            im = im.convert("RGB")
            im.thumbnail(TILE)
            box = Image.new("RGB", TILE, "#eeeeee")
            box.paste(im, ((TILE[0] - im.width) // 2, (TILE[1] - im.height) // 2))

        col, row = i % COLS, i // COLS
        x = pad + col * (TILE[0] + pad)
        y = 30 + pad + row * (TILE[1] + label_h + pad)
        sheet.paste(box, (x, y))
        n = sum(1 for k, _ in tiles[: i + 1] if k == kind)
        draw.text((x + 4, y + TILE[1] + 6), f"{kind}{n}   {Image.open(path).size}",
                  fill="#333333")

    sheet.save(out_path, quality=88)
    return True


def main():
    require_tools()

    if not PAPERS.exists() or not any(PAPERS.glob("*.pdf")):
        sys.exit(f"No PDFs found. Put paper PDFs in {PAPERS}/ and re-run.")

    OUT.mkdir(parents=True, exist_ok=True)

    for pdf in sorted(PAPERS.glob("*.pdf")):
        stem = slug(pdf.stem)
        work = OUT / stem
        tiles = candidates_for(pdf, work)
        sheet = OUT / f"{stem}-sheet.jpg"
        if contact_sheet(tiles, sheet, pdf.name):
            f = sum(1 for k, _ in tiles if k == "F")
            p = sum(1 for k, _ in tiles if k == "P")
            print(f"{pdf.name}: {f} embedded figures, {p} page renders -> {sheet}")
        else:
            print(f"{pdf.name}: no usable candidates")


if __name__ == "__main__":
    main()
