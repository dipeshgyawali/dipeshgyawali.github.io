# dipeshgyawali.github.io

Personal and academic site for Dipesh Gyawali. Jekyll 4, no theme gem — the
layouts, includes and styles in this repo *are* the theme.

## Run locally

```bash
bundle install
bundle exec jekyll serve --livereload   # http://localhost:4000
```

## Updating content

Almost everything is data, not markup. Edit a YAML file and the site follows.

| What | Where |
|---|---|
| Publications, preprints, manuscripts under review | `_data/publications.yml` |
| Conference talks and abstracts | `_data/talks.yml` |
| Awards, honors, grants | `_data/awards.yml` |
| Peer review, memberships, teaching | `_data/service.yml` |
| Research interests and project cards | `_data/research.yml` |
| Header navigation | `_data/navigation.yml` |
| Name, bio, social handles, affiliation | `_config.yml` |

**`_data/publications.yml` must stay in reverse-chronological order.** Pages
render it in file order and never re-sort, so the order in the file is exactly
the order on the site.

### Blog posts

Drop a file in `_posts/` named `YYYY-MM-DD-title.md` with front matter:

```yaml
---
title: "Post title"
date: 2026-07-26
tags: [computer-vision, notes]
description: One-line summary shown on the writing index.
---
```

Posts appear at `/writing/<title>/`, on the `/writing/` index, on the home page,
and in `/feed.xml`.

### Publication thumbnails

The figure column on `/publications/` turns itself on as soon as **any** entry
in `_data/publications.yml` has a `thumbnail:`. Entries without one show a quiet
typographic placeholder so rows stay aligned; with no thumbnails anywhere the
page stays a clean text list. The home page never shows figures, by design.

To add one:

```bash
# 1. Put the paper PDF in _originals/papers/  (gitignored, never published)
# 2. Build contact sheets of every candidate figure
python3 tools/extract-figures.py

# 3. Open _originals/figures/<paper>-sheet.jpg and pick a numbered tile
#    F-tiles = embedded raster figures, P-tiles = full page renders
# 4. Crop and publish it, referring to the tile by name
python3 tools/make-thumbnail.py alr-15-1293:F1 mucus-morphology

# 5. Paste the printed `thumbnail:` / `thumbnail_alt:` keys into the entry
```

Both tile references (`<paper-folder>:F4`) and plain image paths work.
`--crop L,T,R,B` pulls one panel out of a multi-panel figure — most paper
figures are two or three panels side by side and will not fit 4:3 whole.
Thumbnails land in `assets/img/pubs/` at 640×480, metadata stripped.

Papers whose figures are vector drawings yield no F-tiles; use a P-tile and
`--crop` to lift the figure off the rendered page.

### Images and EXIF

Camera originals carry GPS coordinates in EXIF. Keep unprocessed images in the
gitignored `_originals/` folder and publish only stripped, resized copies in
`assets/img/`. Both `tools/make-thumbnail.py` and the portrait pipeline write
images with no metadata at all.

### Things still to fill in

- **X handle** — empty key under `social:` in `_config.yml`. Fill it in and the
  link appears automatically; leave it empty and nothing renders. Email, Google
  Scholar, ORCID, GitHub and LinkedIn are already wired.

## The CV is deliberately not on this site

`CV.pdf` is gitignored and never published. It exists locally only as the source
the `_data/*.yml` files were transcribed from. There is no `/cv/` page and no
PDF download link. If you change your mind, that is a deliberate decision to
make — not something to reintroduce by accident with `git add .`.

## Deployment

Pushing to `main` triggers `.github/workflows/pages.yml`, which builds with
Jekyll 4 and deploys to GitHub Pages.

**One-time setup:** repository *Settings → Pages → Source* must be set to
**GitHub Actions**. The built-in Pages builder pins Jekyll 3.x via the
`github-pages` gem and would break this site.

## Design notes

- System serif stack (Charter/Cambria/Georgia) for text, system sans for UI.
  No webfonts, no CDN, no external requests.
- Light and dark palettes are CSS custom properties in `_sass/_variables.scss`.
  Dark mode follows the OS by default and is overridable by the header toggle,
  persisted in `localStorage` and applied before first paint.
- Colour pairs meet WCAG AA contrast in both themes.
- ~22 KB CSS, ~2 KB JS, no framework.
