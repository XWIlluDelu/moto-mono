#!/usr/bin/env python3
"""Compare the one-cell symbol policy against Maple Mono NF CN's own drawings.

This is a policy-research aid. It does not modify a font. Its candidate list is
`tools/symbol_policy.py`, so the comparison and the build always describe the
same set of decisions.

A Maple glyph with a one-cell advance is evidence that a one-cell terminal form
is a reasonable design direction, never an instruction. Widths are reported as
ink, normalized to the Noto cell, because an advance says nothing about whether
a drawing survives being narrowed.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
from pathlib import Path
import unicodedata as ud

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTCollection, TTFont

from symbol_policy import DEFERRED, GROUPS, POLICY

ROOT = Path(__file__).resolve().parent.parent
# Maple is an external comparison input. Supply it explicitly so this project
# does not imply that a particular user's font-directory path is authoritative.
DEFAULT_MAPLE = Path.home() / ".local/share/fonts/MapleMono-NF-CN-unhinted/MapleMono-NF-CN-Regular.ttf"
NOTO_SOURCE = ROOT / "sources/noto-cjk-2.004/NotoSansCJK-Regular.ttc"
FORK = ROOT / "artifacts/terminal-symbols/MOTOMonoSC-Regular.otf"
FACE_INDEX = 7
REPORT = ROOT / "research/maple-alignment.md"


@dataclass(frozen=True)
class Row:
    group: str
    cp: int
    char: str
    name: str
    strategy: str
    noto: str
    fork: str
    maple: str


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def name_values(font: TTFont, name_id: int) -> list[str]:
    values: list[str] = []
    for record in font["name"].names:
        if record.nameID != name_id:
            continue
        try:
            value = record.toUnicode()
        except UnicodeError:
            continue
        if value not in values:
            values.append(value)
    return values


def cell_of(font: TTFont) -> int:
    return font["hmtx"][font.getBestCmap()[0x20]][0]


def ink_width(font: TTFont, codepoint: int) -> float | None:
    """Ink width in font units, or None when the face has no such glyph."""
    glyph = font.getBestCmap().get(codepoint)
    if glyph is None:
        return None
    pen = BoundsPen(font.getGlyphSet())
    font.getGlyphSet()[glyph].draw(pen)
    return None if pen.bounds is None else pen.bounds[2] - pen.bounds[0]


def report_width(font: TTFont, codepoint: int, scale: float, absent: str) -> str:
    width = ink_width(font, codepoint)
    if width is None:
        return absent
    return f"{width * scale:.0f}"


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--maple-font", type=Path, default=DEFAULT_MAPLE,
                        help="Maple Mono NF CN Regular TTF to inspect")
    args = parser.parse_args()
    maple_path = args.maple_font.expanduser().resolve()
    maple = TTFont(maple_path, lazy=False)
    noto = TTCollection(NOTO_SOURCE, lazy=False).fonts[FACE_INDEX]
    fork = TTFont(FORK, lazy=False)

    cell = cell_of(noto)
    maple_cell = cell_of(maple)
    assert cell_of(fork) == cell, (cell_of(fork), cell)
    # Maple is drawn on a wider cell, so its ink only becomes comparable after
    # being expressed in the same fraction of a cell that Noto's ink is.
    normalize = cell / maple_cell

    provenance = {
        "sha256": sha256(maple_path),
        "family": name_values(maple, 1),
        "subfamily": name_values(maple, 2),
        "version": name_values(maple, 5),
        "postscript": name_values(maple, 6),
        "units_per_em": maple["head"].unitsPerEm,
        "glyph_count": maple["maxp"].numGlyphs,
    }

    rows = [
        Row(
            entry.group, entry.codepoint, chr(entry.codepoint),
            ud.name(chr(entry.codepoint)), entry.strategy,
            report_width(noto, entry.codepoint, 1.0, "—"),
            report_width(fork, entry.codepoint, 1.0, "—"),
            report_width(maple, entry.codepoint, normalize, "not covered"),
        )
        for entry in POLICY
    ]
    by_group = {group: [row for row in rows if row.group == group] for group in GROUPS}
    uncovered = [row for row in rows if row.maple == "not covered"]

    def table(items: list[Row]) -> str:
        lines = [
            "| Code point | Char | Name | Strategy | Noto ink | Fork ink | Maple ink |",
            "|---|:---:|---|---|---:|---:|---:|",
        ]
        for row in items:
            lines.append(
                f"| U+{row.cp:04X} | {row.char} | {row.name} | `{row.strategy}` | "
                f"{row.noto} | {row.fork} | {row.maple} |"
            )
        return "\n".join(lines)

    deferred_table = "\n".join(
        [
            "| Code point | Char | Name | Maple ink | Reason |",
            "|---|:---:|---|---:|---|",
        ] + [
            f"| U+{cp:04X} | {chr(cp)} | {ud.name(chr(cp))} | "
            f"{report_width(maple, cp, normalize, 'not covered')} | {reason} |"
            for cp, reason in DEFERRED
        ]
    )

    REPORT.write_text(f"""# Maple alignment evidence

Maple Mono NF CN Regular was inspected as an external comparison input. Its
local path is intentionally not recorded; reproduce this evidence by supplying
a font with the following identity to `--maple-font`.

| Field | Recorded value |
|---|---|
| SHA-256 | `{provenance["sha256"]}` |
| Family | {", ".join(f"`{value}`" for value in provenance["family"])} |
| Subfamily | {", ".join(f"`{value}`" for value in provenance["subfamily"])} |
| Version | {", ".join(f"`{value}`" for value in provenance["version"])} |
| PostScript name | {", ".join(f"`{value}`" for value in provenance["postscript"])} |
| Units per em | {provenance["units_per_em"]} |
| Glyph count | {provenance["glyph_count"]} |

## Method

The candidate list is `tools/symbol_policy.py`; this report never introduces a
code point of its own. Widths are **ink**, not advance, in Noto font units
where the terminal cell is **{cell}**. Maple's cell is **{maple_cell}** units,
so its ink is scaled by {cell}/{maple_cell} to be read against the same cell.
`Noto ink` is the unpatched two-cell source drawing, `Fork ink` is what
`tools/build_terminal_symbols.py` produced, and the two should be read as the
before and after of the same decision.

## Rule for future patches

- A covered Maple character with one-cell ink is evidence that a one-cell
  terminal form is a reasonable design direction.
- A Maple two-cell form or missing glyph is **not** evidence for automatic
  narrowing. Decide the target policy first, then inspect Noto's existing
  alternate/source geometry and choose any scale or translation explicitly.
- {len(uncovered)} of the {len(rows)} patched code points are not covered by
  Maple. Each carries an explicit rationale in `tools/symbol_policy.py`; Maple
  is comparison evidence, never the policy authority.
- No code point enters the builder without a rendered-grid acceptance check;
  see `evidence/symbol-grid/`.

""" + "\n\n".join(
        f"## {group} ({len(items)})\n\n{table(items)}" for group, items in by_group.items()
    ) + f"""

## Deliberately not patched ({len(DEFERRED)})

These overflow one cell in Noto and stay that way on purpose, so a later review
inherits the reason rather than the omission.

{deferred_table}
""", encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
