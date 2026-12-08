#!/usr/bin/env python3
"""Audit MOTO MONO SC advances against Ghostty v1.3.1's pinned width model.

The model reproduces Ghostty's generated scalar width after uucode's standalone
and zero-in-grapheme policies are combined. The report remains a screening list:
zero-width mappings and category M/C/Z code points are excluded from visual
patch candidates even though the contract code can classify them.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import hashlib
from pathlib import Path
from typing import Callable
from fontTools.ttLib import TTCollection

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "sources/noto-cjk-2.004/NotoSansCJK-Regular.ttc"
FACE_INDEX = 7  # Noto Sans Mono CJK SC in the NotoSansCJK TTC.
REPORT_MD = ROOT / "research/width-mismatches.md"
REPORT_TSV = ROOT / "research/width-mismatches.tsv"
POLICY = ROOT / "research/ghostty-v1.3.1-width-policy"
EAW_DATA = POLICY / "DerivedEastAsianWidth-17.0.0.txt"
GC_DATA = POLICY / "DerivedGeneralCategory-17.0.0.txt"
CORE_DATA = POLICY / "DerivedCoreProperties-17.0.0.txt"
GRAPHEME_DATA = POLICY / "GraphemeBreakProperty-17.0.0.txt"
EMOJI_VARIATION_DATA = POLICY / "emoji-variation-sequences-17.0.txt"
POLICY_MANIFEST = POLICY / "SHA256SUMS"

# Ghostty v1.3.1's build.zig.zon pins uucode 0.2.0. Its wcwidth extension
# makes W/F code points two cells, controls/default-ignorables zero cells,
# U+2E3A/U+2E3B two/three cells (Ghostty clamps to two), regional indicators
# two cells, and everything else one cell. This report only considers ordinary
# printable standalone code points, so M/C/Z are excluded before policy width.
UNICODE_VERSION = "17.0.0"
UUCODE_VERSION = "0.2.0"
GHOSTTY_TAG = "v1.3.1"
GHOSTTY_COMMIT = "332b2aefc6e72d363aa93ab6ecfc86eeeeb5ed28"
GHOSTTY_UUCODE_HASH = "uucode-0.2.0-ZZjBPqZVVABQepOqZHR7vV_NcaN-wats0IB6o-Exj6m9"

# These lock the upstream Noto Sans Mono CJK SC 2.004 source face against the
# retained policy inputs. Updating any one requires an intentional policy
# review, not a silently different host Unicode table.
GOLDEN_COUNTS = {
    "rows": 1192,
    "exact_two": 799,
    "ambiguous_two": 624,
    "punctuation": 21,
}
CURLY_QUOTES = {0x2018, 0x2019, 0x201C, 0x201D}
PROTECTED_WIDE = {0x4E00, 0x3002, 0xFF0C, 0xFF1A, 0x300C, 0x300D}
FREQUENT_PUNCTUATION = {0x00B7, 0x2010, 0x2022, 0x2025, 0x2026, 0x2027}


@dataclass(frozen=True)
class Row:
    cp: int
    char: str
    name: str
    category: str
    eaw: str
    ghostty_cells: int
    font_advance: int
    font_cells: str


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_codepoints(text: str) -> range:
    start, _, end = text.strip().partition("..")
    first = int(start, 16)
    return range(first, int(end, 16) + 1 if end else first + 1)


def normalize_eaw(value: str) -> str:
    return {
        "Ambiguous": "A",
        "Fullwidth": "F",
        "Halfwidth": "H",
        "Narrow": "Na",
        "Neutral": "N",
        "Wide": "W",
    }.get(value, value)


def parse_property_ranges(
    path: Path,
    normalize: Callable[[str], str] = lambda value: value,
) -> tuple[list[tuple[range, str]], list[tuple[range, str]]]:
    ranges: list[tuple[range, str]] = []
    defaults: list[tuple[range, str]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        stripped = raw.strip()
        if stripped.startswith("# @missing:"):
            directive = stripped.removeprefix("# @missing:").strip()
            codepoints, value = (item.strip() for item in directive.split(";", 1))
            defaults.append((parse_codepoints(codepoints), normalize(value)))
            continue
        line = raw.split("#", 1)[0].strip()
        if not line or ";" not in line:
            continue
        codepoints, value = (item.strip() for item in line.split(";", 1))
        ranges.append((parse_codepoints(codepoints), normalize(value)))
    assert ranges or defaults, path
    # Explicit values take precedence; @missing fills otherwise-unspecified
    # regions such as the Unicode 17 EAW defaults for Ambiguous code points.
    return ranges, defaults


def property_lookup(
    explicit: list[tuple[range, str]],
    defaults: list[tuple[range, str]],
    default: str,
) -> Callable[[int], str]:
    """Compile UCD ranges into an O(1) scalar lookup table.

    Narrower ranges win; for equal-sized overlaps the earlier source record
    wins, matching the previous search-based implementation. Explicit records
    are applied after all ``@missing`` defaults.
    """
    values = [default] * 0x110000

    def apply(items: list[tuple[range, str]]) -> None:
        ordered = sorted(
            enumerate(items),
            key=lambda item: (len(item[1][0]), item[0]),
            reverse=True,
        )
        for _, (codepoints, value) in ordered:
            values[codepoints.start:codepoints.stop] = [value] * len(codepoints)

    apply(defaults)
    apply(explicit)

    def get(cp: int) -> str:
        return values[cp] if 0 <= cp < len(values) else default

    return get


def property_contains(ranges: list[tuple[range, str]], cp: int, value: str) -> bool:
    return any(cp in codepoints and candidate == value for codepoints, candidate in ranges)


def verify_policy_inputs() -> dict[str, str]:
    expected = {
        line.split()[1]: line.split()[0]
        for line in POLICY_MANIFEST.read_text(encoding="utf-8").splitlines()
        if line.strip()
    }
    required = {
        EAW_DATA.name, GC_DATA.name, CORE_DATA.name, GRAPHEME_DATA.name,
        EMOJI_VARIATION_DATA.name, "scalar-widths-17.0.bin",
        "UnicodeData-17.0.0.txt", "uucode_config.zig", "wcwidth.zig",
        "build.zig.zon",
    }
    assert required <= expected.keys(), (required - expected.keys(), expected)
    actual: dict[str, str] = {}
    for name in sorted(required):
        digest = sha256(POLICY / name)
        assert digest == expected[name], (name, digest, expected[name])
        actual[name] = digest
    return actual


def glyph_label(cp: int) -> str:
    if cp == 0x20:
        return "SPACE"
    if cp == 0x0A:
        return "LF"
    return chr(cp)


@dataclass(frozen=True)
class WidthPolicy:
    """Ghostty's retained final scalar width model and screening boundary."""

    digests: dict[str, str]
    category: Callable[[int], str]
    eaw: Callable[[int], str]
    grapheme_break: Callable[[int], str]
    standalone_cells: Callable[[int], int]
    zero_in_grapheme: Callable[[int], bool]
    cells: Callable[[int], int]
    screened: Callable[[int], bool]


def load_width_policy() -> WidthPolicy:
    digests = verify_policy_inputs()
    eaw_explicit, eaw_defaults = parse_property_ranges(EAW_DATA, normalize_eaw)
    eaw = property_lookup(eaw_explicit, eaw_defaults, "N")
    category_explicit, category_defaults = parse_property_ranges(GC_DATA)
    category = property_lookup(category_explicit, category_defaults, "Cn")
    # Ghostty's generated table uses zero width for default-ignorable fillers;
    # they are detected through the retained DerivedCoreProperties input.
    ignorable_explicit, _ = parse_property_ranges(CORE_DATA)
    default_ignorable = property_lookup(
        [
            (codepoints, "yes")
            for codepoints, value in ignorable_explicit
            if value == "Default_Ignorable_Code_Point"
        ],
        [],
        "no",
    )
    grapheme_explicit, grapheme_defaults = parse_property_ranges(GRAPHEME_DATA)
    grapheme_break = property_lookup(grapheme_explicit, grapheme_defaults, "Other")

    def standalone_cells(cp: int) -> int:
        gc = category(cp)
        if gc in {"Cc", "Cs", "Zl", "Zp"}:
            return 0
        if cp == 0x00AD:
            return 1
        if default_ignorable(cp) == "yes":
            return 0
        if cp == 0x20E3:
            return 2
        if cp == 0x2E3A:
            return 2
        if cp == 0x2E3B:
            return 3
        if eaw(cp) in {"W", "F"} or grapheme_break(cp) == "Regional_Indicator":
            return 2
        return 1

    def is_emoji_modifier(cp: int) -> bool:
        # Unicode Emoji_Modifier is exactly this Fitzpatrick range in the
        # pinned Unicode 17 data consumed by Ghostty v1.3.1.
        return 0x1F3FB <= cp <= 0x1F3FF

    def zero_in_grapheme(cp: int) -> bool:
        width = standalone_cells(cp)
        return (
            width == 0
            or is_emoji_modifier(cp)
            or category(cp) in {"Mn", "Me"}
            or grapheme_break(cp) in {"V", "T", "Prepend"}
        )

    def cells(cp: int) -> int:
        # Ghostty's build adapter currently stores one scalar width. It uses
        # zero-in-grapheme except for emoji modifiers and Prepend code points,
        # then clamps the standalone result to two cells.
        if (
            zero_in_grapheme(cp)
            and not is_emoji_modifier(cp)
            and grapheme_break(cp) != "Prepend"
        ):
            return 0
        return min(2, standalone_cells(cp))

    def screened(cp: int) -> bool:
        # Keep the historical screening boundary: category M/C/Z code points are
        # excluded, and zero-width code points are never font-patch candidates.
        return category(cp)[0] not in {"M", "C", "Z"} and cells(cp) != 0

    return WidthPolicy(
        digests,
        category,
        eaw,
        grapheme_break,
        standalone_cells,
        zero_in_grapheme,
        cells,
        screened,
    )


def ghostty_width_model() -> Callable[[int], int]:
    """Return the cell count Ghostty allocates to a standalone code point."""
    return load_width_policy().cells


def unicode_metadata(path: Path) -> dict[int, tuple[str, str]]:
    metadata: dict[int, tuple[str, str]] = {}
    first: tuple[int, str, str] | None = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw:
            continue
        fields = raw.split(";")
        cp = int(fields[0], 16)
        name = fields[1]
        gc = fields[2]
        if name.endswith(", First>"):
            first = (cp, gc, name[1:-8])
        elif name.endswith(", Last>"):
            assert first is not None and first[1] == gc, (first, raw)
            for point in range(first[0], cp + 1):
                metadata[point] = (first[2], gc)
            first = None
        else:
            metadata[cp] = (name, gc)
    assert first is None
    return metadata


def main() -> None:
    policy = load_width_policy()
    policy_digests = policy.digests
    eaw, category = policy.eaw, policy.category
    metadata = unicode_metadata(POLICY / "UnicodeData-17.0.0.txt")

    font = TTCollection(FONT, lazy=False).fonts[FACE_INDEX]
    cmap = font.getBestCmap()
    hmtx = font["hmtx"]
    cell = hmtx[cmap[0x20]][0]
    rows: list[Row] = []
    for cp, glyph in sorted(cmap.items()):
        if not (0x20 <= cp <= 0x10FFFF) or not policy.screened(cp):
            continue
        advance = hmtx[glyph][0]
        width = policy.cells(cp)
        if advance > width * cell:
            rows.append(Row(
                cp, glyph_label(cp), metadata.get(cp, ("UNNAMED", category(cp)))[0],
                category(cp), eaw(cp), width, advance, f"{advance / cell:g}",
            ))

    REPORT_TSV.write_text(
        "codepoint\tcharacter\tname\tcategory\teaw\tghostty_cells\t"
        "font_advance\tfont_cells\n" + "\n".join(
            f"U+{r.cp:04X}\t{r.char}\t{r.name}\t{r.category}\t{r.eaw}\t"
            f"{r.ghostty_cells}\t{r.font_advance}\t{r.font_cells}"
            for r in rows
        ) + "\n",
        encoding="utf-8",
    )

    exact_two = [r for r in rows if r.ghostty_cells == 1 and r.font_advance == 2 * cell]
    ambiguous_two = [r for r in exact_two if r.eaw == "A"]
    punctuation = [r for r in exact_two if r.category.startswith("P")]
    measured_counts = {
        "rows": len(rows),
        "exact_two": len(exact_two),
        "ambiguous_two": len(ambiguous_two),
        "punctuation": len(punctuation),
    }
    assert measured_counts == GOLDEN_COUNTS, (measured_counts, GOLDEN_COUNTS)
    reported = {r.cp for r in rows}
    assert CURLY_QUOTES <= {r.cp for r in exact_two}, CURLY_QUOTES
    assert PROTECTED_WIDE.isdisjoint(reported), reported & PROTECTED_WIDE
    assert FREQUENT_PUNCTUATION <= {r.cp for r in exact_two}, FREQUENT_PUNCTUATION
    terminal_punctuation = [
        r for r in punctuation
        if r.cp in CURLY_QUOTES | FREQUENT_PUNCTUATION
    ]
    context_punctuation = [
        r for r in punctuation
        if r.cp in {0x2015, 0x2016, 0x2020, 0x2021, 0x2030, 0x2035, 0x203B}
    ]
    separate_punctuation = [
        r for r in punctuation
        if r not in terminal_punctuation and r not in context_punctuation
    ]
    common_candidates = [r for r in exact_two if r.cp <= 0x2FFF]
    by_category = Counter(r.category for r in rows)
    by_eaw = Counter(r.eaw for r in rows)

    def table(items: list[Row], limit: int | None = None) -> str:
        result = ["| Code point | Character | Name | GC | EAW | Ghostty | Font |", "|---|:---:|---|:---:|:---:|---:|---:|"]
        for r in items[:limit]:
            result.append(
                f"| U+{r.cp:04X} | {r.char} | {r.name} | {r.category} | {r.eaw} | "
                f"{r.ghostty_cells} | {r.font_cells} cells ({r.font_advance}) |"
            )
        return "\n".join(result)

    REPORT_MD.write_text(f"""# MOTO MONO SC terminal-width audit

Generated from the retained upstream Noto Sans Mono CJK SC 2.004 source face
`sources/noto-cjk-2.004/NotoSansCJK-Regular.ttc` (face index {FACE_INDEX}) by
`audit_width_mismatches.py`.

## Method

- Font ASCII cell: **{cell} units**.
- Expected terminal widths reproduce Ghostty **{GHOSTTY_TAG}** commit
  `{GHOSTTY_COMMIT}` and its pinned uucode **{UUCODE_VERSION}** dependency
  `{GHOSTTY_UUCODE_HASH}`. The policy inputs are retained under
  `research/ghostty-v1.3.1-width-policy/` and verified against its manifest.
- UCD General_Category and East_Asian_Width come from Unicode
  **{UNICODE_VERSION}**, not the host Python interpreter. Input digests:
  `{EAW_DATA.name}` `{policy_digests[EAW_DATA.name]}` and
  `{GC_DATA.name}` `{policy_digests[GC_DATA.name]}`, and the retained
  Default_Ignorable/Grapheme_Break inputs are verified through the same manifest.
- The report deliberately excludes mark, control/format, separator, and
  zero-width/default-ignorable code points. Their advance depends on grapheme
  clustering or terminal control behavior and is not suitable for a simple
  standalone-font patch.
- A row is reported when the font advance exceeds Ghostty's allocated cells.
  This is a **screening list**, not an automatic patch list. The retained
  golden counts and selected quote/CJK/punctuation invariants make an unreviewed
  policy-data drift fail the generator.

## Result

- **{len(rows)}** ordinary standalone code points have a potentially overflowing
  advance.
- **{len(exact_two)}** are the simple, high-confidence form: Ghostty allocates
  1 cell while the font advance is exactly 2 ASCII cells.
- **{len(ambiguous_two)}** of those are East Asian Width Ambiguous.
- **{len(punctuation)}** of those are punctuation.

Category totals: {", ".join(f"`{key}`={value}" for key, value in by_category.most_common())}.

EAW totals: {", ".join(f"`{key}`={value}" for key, value in by_eaw.most_common())}.

## Frequent terminal/prose punctuation ({len(terminal_punctuation)})

These are the strongest candidates for a future *optional* terminal-oriented
patch because they commonly occur in prose, logs, Markdown, and comments. Each
has the exact 1-cell Ghostty / 2-cell font mismatch. They still need visual
review: a good patch needs a narrow drawing, not merely a 500-unit advance.

{table(terminal_punctuation)}

## Context-dependent typography ({len(context_punctuation)})

These also have an exact mismatch. They may be worth narrowing for strict
terminal-grid consistency, but they have more plausible full-width CJK
editorial use. Do not include them without an explicit policy choice.

{table(context_punctuation)}

## Specialist symbols ({len(separate_punctuation)})

These have the same metric conflict but are not ordinary prose punctuation.
`§`/`¶` are text symbols; `※` and the asterism forms have established
East-Asian full-width use. Treat them as individual opt-ins, not omissions.

{table(separate_punctuation)}

## Common BMP candidates (first {min(80, len(common_candidates))})

This section makes the scope visible without claiming all characters should be
changed. It includes currency, mathematics, Greek/Latin extensions, technical
symbols, and assorted punctuation, many of which need their own terminal-font
design decision.

{table(common_candidates, 80)}

## Full machine-readable inventory

See [`width-mismatches.tsv`](width-mismatches.tsv) for all {len(rows)} rows.
""", encoding="utf-8")
    print(f"wrote {REPORT_MD}")
    print(f"wrote {REPORT_TSV}")
    print(f"reported={len(rows)} exact_two={len(exact_two)} ambiguous_two={len(ambiguous_two)} punctuation={len(punctuation)}")


if __name__ == "__main__":
    main()
