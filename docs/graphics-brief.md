# Graphics redraw brief

Goal: replace Japanese lettering in the game's MBM bitmaps with English that looks like an official GBA localization:
same pixel-art style, same colours, crisp 1-px pixel fonts, outlines/shadows matching the original lettering.

## Files
- Originals: `orig-data/MBM/<ID>.png` (indexed, read-only). Output: `new-data/MBM/<ID>.png` (same size, same palette).
- Write one JSON spec per group in `gfx/specs/<group>.json`; render with
  `python3 tools/gfxtext.py gfx/specs/<group>.json --preview work/gfx/<group>.png`
  (spec format: docstring at top of `tools/gfxtext.py`; example `gfx/specs/example_bubble.json`).
  For hand-made pixel art beyond what the ops give, you may write a small Python script in `gfx/scripts/<group>_*.py`
  that edits the PNG (keep the palette and mode P), but prefer spec ops.
- Inspect: `python3 -W ignore tools/palinfo.py <ID> [--zoom work/gfx/z.png --rect x0 y0 x1 y1 --scale 12] [--new]`
  prints header (bpp, palette size, tilemapped, tile count) and palette usage; the zoom shows index numbers per pixel.
- Validate: `python3 -W ignore tools/gfxcheck.py <ID>...` must print 0 errors.
- Fonts (game's own, via `font` in text ops): `k12` (12px), `k10` (10px), `k8` (8px), `h6x12`, `h5x10`, `h4x8` (narrow).
  Proportional spacing is automatic. `bold: 1` thickens strokes; `scalex/scaley: 2` for big chunky lettering.
  Sample sheet of fonts: `work/fonts/sample.png` (regenerate if missing: see tools/gfont.py).

## Rules
1. Never change the palette, image size or mode. Index 0 is transparent. Use only indices the original uses for
   lettering/outline/background in that area (palinfo shows them).
2. 4bpp images with >16 palette entries: each 8x8 tile must use a single 16-colour bank (gfxcheck enforces).
3. Tilemapped images must not need more unique tiles than the original (gfxcheck enforces) — keep erased areas flat.
4. Erase all Japanese completely (`inpaint` keeping the background indices, `rowfill`/`colfill`, `fill`, or `copy`
   from a clean area of the same or another image). No leftover strokes, no smears.
5. English must be legible at 1x on a GBA screen: at least 8 px tall caps for labels, 1-px outline where the original
   had one, centred the way the original was. No text clipped by the image edge or by a bubble rim.
6. Use glossary.md spellings exactly. Title-case short labels ("Album", "New Game"). Keep "!"/"?" where the original has them.
7. Small decorative English already in the art (e.g. "album" micro-text, "START", "SAVE") may stay.
8. Look at every result: Read your preview PNG (zoomed) and fix anything that looks off. Compare with the original side by side.
9. Do not touch files outside your group. Do not run `make` or commit; just leave the PNGs and spec in place and report.
10. Read long files in parts (offset/limit); the Read tool stubs whole files above ~4 KB.

## Report (keep it short)
List each ID with the English used, and anything you could not do well (with reason).
