#!/usr/bin/env python3
"""Render text into a simulated terminal cell grid for visual acceptance review.

Each code point is placed at the origin of the cell run Ghostty would allocate
for it, using the font's own advance and bearings. Ink that leaves its allocated
run is the exact defect this project repairs, so it is drawn in red and counted.

The Ghostty cell allocation comes from the retained policy inputs through the
shared `tools/width_contract.py` API; this tool never consults the host Unicode
database.
"""
from __future__ import annotations

import argparse
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
import sys

import freetype
from PIL import Image, ImageDraw
import uharfbuzz as hb

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from width_contract import codepoint_cells  # noqa: E402

INK = (24, 24, 27)
OVERFLOW_INK = (200, 30, 30)
GRID = (206, 212, 218)
CELL_RUN = (150, 196, 240)
LABEL = (90, 96, 104)
BACKGROUND = (255, 255, 255)


@dataclass(frozen=True)
class Placement:
    char: str
    column: int
    cells: int
    overflow_left: int
    overflow_right: int


def load_face(path: Path, em_pixels: int) -> freetype.Face:
    name, _, index = str(path).partition("#")
    face = freetype.Face(name, index=int(index) if index else 0)
    face.set_char_size(em_pixels * 64)
    return face


def ascii_cell(face: freetype.Face) -> int:
    face.load_char(" ", freetype.FT_LOAD_NO_BITMAP)
    return face.glyph.advance.x // 64


def render_row(
    image: Image.Image,
    face: freetype.Face,
    text: str,
    origin: tuple[int, int],
    cell: int,
    cells_for: Callable[[int], int],
) -> list[Placement]:
    """Draw one grid row; return per-character overflow relative to its cells."""
    left, baseline = origin
    placements: list[Placement] = []
    column = 0
    for char in text:
        cells = cells_for(ord(char))
        face.load_char(char, freetype.FT_LOAD_RENDER)
        slot = face.glyph
        bitmap = slot.bitmap
        pen_x = left + column * cell
        run_left, run_right = column * cell, (column + cells) * cell
        ink_left = column * cell + slot.bitmap_left
        ink_right = ink_left + bitmap.width
        overflow_left = max(0, run_left - ink_left)
        overflow_right = max(0, ink_right - run_right)
        colour = OVERFLOW_INK if (overflow_left or overflow_right) else INK
        if bitmap.width and bitmap.rows:
            glyph = Image.new("L", (bitmap.width, bitmap.rows))
            glyph.putdata(bytes(bitmap.buffer))
            patch = Image.new("RGB", glyph.size, colour)
            image.paste(patch, (pen_x + slot.bitmap_left, baseline - slot.bitmap_top), glyph)
        placements.append(Placement(char, column, cells, overflow_left, overflow_right))
        column += cells
    return placements


def render_shaped_row(
    image: Image.Image,
    face: freetype.Face,
    hb_font: hb.Font,
    text: str,
    origin: tuple[int, int],
) -> None:
    """Draw one HarfBuzz-shaped row using the font's own advances and offsets."""
    left, baseline = origin
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(hb_font, buffer)
    pen_x = 0.0
    for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions):
        face.load_glyph(info.codepoint, freetype.FT_LOAD_RENDER)
        slot = face.glyph
        bitmap = slot.bitmap
        if bitmap.width and bitmap.rows:
            glyph = Image.new("L", (bitmap.width, bitmap.rows))
            glyph.putdata(bytes(bitmap.buffer))
            patch = Image.new("RGB", glyph.size, INK)
            x_draw = left + round((pen_x + pos.x_offset) / 64.0) + slot.bitmap_left
            y_draw = baseline - round(pos.y_offset / 64.0) - slot.bitmap_top
            image.paste(patch, (x_draw, y_draw), glyph)
        pen_x += pos.x_advance


def shaped_columns(path: Path, line: str, em_pixels: int) -> int:
    name, _, index = str(path).partition("#")
    hb_face = hb.Face(Path(name).read_bytes(), int(index) if index else 0)
    hb_font = hb.Font(hb_face)
    hb_font.scale = (em_pixels * 64, em_pixels * 64)
    buffer = hb.Buffer()
    buffer.add_str(line)
    buffer.guess_segment_properties()
    hb.shape(hb_font, buffer)
    cell_px = ascii_cell(load_face(path, em_pixels))
    total = sum(pos.x_advance for pos in buffer.glyph_positions) / 64.0
    return max(1, round(total / cell_px))


def render(
    fonts: list[tuple[str, Path]],
    lines: list[str],
    em_pixels: int,
    output: Path,
    shaped: bool = False,
) -> dict[str, int]:
    cells_for = codepoint_cells
    label_width = max(120, 9 * max(len(name) for name, _ in fonts))
    if shaped:
        columns = max(
            shaped_columns(path, line, em_pixels)
            for _, path in fonts
            for line in lines
        )
    else:
        columns = max(
            sum(cells_for(ord(char)) for char in line) for line in lines
        )
    font_cells = [ascii_cell(load_face(path, em_pixels)) for _, path in fonts]
    max_cell = max(font_cells)
    row_height = int(em_pixels * (1.85 if shaped else 1.6))
    margin = 24
    width = label_width + columns * max_cell + 2 * margin
    height = margin + len(fonts) * len(lines) * row_height + margin
    image = Image.new("RGB", (width, height), BACKGROUND)
    draw = ImageDraw.Draw(image)

    overflow_counts: dict[str, int] = {}
    y = margin
    for name, path in fonts:
        face = load_face(path, em_pixels)
        font_cell = ascii_cell(face)
        hb_font = None
        if shaped:
            file_name, _, index = str(path).partition("#")
            hb_face = hb.Face(Path(file_name).read_bytes(), int(index) if index else 0)
            hb_font = hb.Font(hb_face)
            hb_font.scale = (em_pixels * 64, em_pixels * 64)
        overflowing = 0
        for line in lines:
            grid_left = label_width + margin
            top, bottom = y, y + row_height - 1
            for column in range(columns + 1):
                x = grid_left + column * font_cell
                draw.line([(x, top), (x, bottom)], fill=GRID)
            draw.line([(grid_left, bottom), (grid_left + columns * font_cell, bottom)], fill=GRID)
            baseline = y + int(row_height * 0.72)
            if shaped:
                assert hb_font is not None
                render_shaped_row(image, face, hb_font, line, (grid_left, baseline))
            else:
                placements = render_row(
                    image, face, line, (grid_left, baseline), font_cell, cells_for
                )
                for placement in placements:
                    if placement.cells > 1:
                        x = grid_left + placement.column * font_cell
                        draw.line(
                            [(x, top + 2), (x + placement.cells * font_cell, top + 2)],
                            fill=CELL_RUN, width=2,
                        )
                    if placement.overflow_left or placement.overflow_right:
                        overflowing += 1
            draw.text((margin, y + row_height // 2 - 6), name, fill=LABEL)
            y += row_height
        overflow_counts[name] = overflowing
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output)
    return overflow_counts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", action="append", required=True, metavar="LABEL=PATH",
                        help="font to render, repeatable")
    parser.add_argument("--line", action="append", required=True, help="text line, repeatable")
    parser.add_argument("--size", type=int, default=48, help="em size in pixels")
    parser.add_argument("--shaped", action="store_true",
                        help="render with HarfBuzz shaping for combining marks and UVS sequences")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    fonts = []
    for item in args.font:
        label, _, path = item.partition("=")
        fonts.append((label, Path(path).expanduser()))
    counts = render(fonts, args.line, args.size, args.out, shaped=args.shaped)
    if not args.shaped:
        for label, overflowing in counts.items():
            print(f"{label}: {overflowing} overflowing characters")
    print(args.out)


if __name__ == "__main__":
    main()
