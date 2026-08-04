#!/usr/bin/env python3
"""Build the MOTO MONO SC horizontal terminal family from Noto CJK 2.004.

The release keeps Noto's coverage while replacing its proportional horizontal
metrics with a pinned Ghostty v1.3.1 contract:

* every Unicode cmap and explicit variation mapping owns zero, one, or two
  500-unit cells;
* every glyph advance is exactly 0, 500, or 1000, including layout-only glyphs;
* shared glyphs with conflicting meanings receive independent private slots;
* the 68 common symbols in `symbol_policy.py` retain reviewed geometry, while
  other one-cell overflow is centred and horizontally fitted;
* text/emoji variation sequences receive one-/two-cell forms where this font
  covers the Unicode 17 base;
* optional horizontal features that change terminal width are disabled, and
  three default ligatures whose runs cannot fit the contract are removed;
* SFNT and CFF identities and fixed-pitch metadata describe the resulting font.

The CFF already contains 65,535 glyphs, so every private form repurposes a slot
that the current cmap and layout tables cannot otherwise reach. The build aborts
on slot exhaustion, unresolved shared-width conflicts, or an off-grid advance.
Vertical layout remains inherited and is outside this horizontal terminal
contract.
"""
from __future__ import annotations

if not __debug__:
    raise RuntimeError("release builds must run without Python -O")

from collections import Counter
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTCollection, TTFont
from fontTools.ttLib.tables.otTraverse import dfs_base_table

from symbol_policy import (
    PLACED_OVERHANG_LIMIT, POLICY, PROTECTED_WIDE, QUOTES, Narrow,
)
from width_contract import (
    apply_monospace_metadata, codepoint_cells, emoji_variation_bases,
    quantized_cells, unicode_width_requirements,
)

ROOT = Path(__file__).resolve().parent.parent
SOURCE_ROOT = ROOT / "sources"
SOURCES = SOURCE_ROOT / "noto-cjk-2.004"
SOURCE_MANIFEST = SOURCE_ROOT / "SHA256SUMS"
OUTPUT = ROOT / "artifacts/terminal-symbols"
FAMILY = "MOTO MONO SC"
RELEASE_VERSION = "0.800"
SOURCE_VERSION = "2.004"
PROJECT_URL = "https://github.com/XWIlluDelu/moto-mono"
FACE_INDEX = 7  # Noto Sans Mono CJK SC in the NotoSansCJK TTC.

# Generic normalization is deliberately less strict than the hand-reviewed
# symbol policy. A small optical overhang preserves bold and slanted shapes;
# anything larger is horizontally fitted to its terminal run.
GENERIC_OVERHANG_LIMIT = 10
DISABLED_HORIZONTAL_FEATURES = {
    "aalt", "dlig", "fwid", "halt", "hwid", "pwid", "qwid", "ruby",
    "twid", "vhal",
}


def verify_source(source: Path) -> None:
    expected = {
        (SOURCE_ROOT / line.split(maxsplit=1)[1]).resolve(): line.split(maxsplit=1)[0]
        for line in SOURCE_MANIFEST.read_text(encoding="utf-8").splitlines()
        if line.strip()
    }
    resolved = source.resolve()
    assert resolved in expected, resolved
    digest = hashlib.sha256(resolved.read_bytes()).hexdigest()
    assert digest == expected[resolved], (resolved, digest, expected[resolved])


def name_value(font: TTFont, name_id: int) -> str:
    for record in font["name"].names:
        if record.nameID == name_id:
            return record.toUnicode()
    raise AssertionError(f"missing name record {name_id}")


def rename(record, text: str) -> None:
    record.string = text.encode(record.getEncoding())


def encoded_glyphs(font: TTFont) -> set[str]:
    """Every glyph a cmap subtable can select, variation sequences included."""
    encoded: set[str] = set()
    for table in font["cmap"].tables:
        encoded.update(table.cmap.values())
        for entries in (getattr(table, "uvsDict", None) or {}).values():
            encoded.update(glyph for _, glyph in entries if glyph)
    return encoded


def _strings_in(value, found: set[str]) -> None:
    if isinstance(value, str):
        found.add(value)
    elif isinstance(value, dict):
        for key, item in value.items():
            _strings_in(key, found)
            _strings_in(item, found)
    elif isinstance(value, (list, tuple, set)):
        for item in value:
            _strings_in(item, found)
    elif type(value).__module__.startswith("fontTools.ttLib.tables."):
        for item in vars(value).values():
            _strings_in(item, found)


def layout_glyphs(font: TTFont) -> set[str]:
    """Every glyph any GSUB, GPOS or GDEF structure names.

    Walked generically rather than lookup type by lookup type. Noto wraps its
    `locl` substitutions in extension lookups, whose real subtable hangs off
    `ExtSubTable`; a walk that enumerates the structures it expects silently
    misses whatever it does not enumerate, and a missed reference here is a
    glyph that shaping can still reach.
    """
    order = set(font.getGlyphOrder())
    found: set[str] = set()
    for tag in ("GSUB", "GPOS", "GDEF"):
        for path in dfs_base_table(font[tag].table):
            for value in vars(path[-1].value).values():
                _strings_in(value, found)
    return found & order


def private_slots(font: TTFont, count: int, reserved: set[str]) -> list[str]:
    """Reserve glyph slots that nothing in the source face can reach.

    `reserved` holds the outlines the policy reads from. They must stay out of
    the pool: Noto leaves its proportional bullet unencoded and unsubstituted,
    so it is both a legitimate design source and an otherwise free slot.
    """
    reachable = encoded_glyphs(font) | layout_glyphs(font) | reserved | {".notdef"}
    free = [glyph for glyph in font.getGlyphOrder() if glyph not in reachable]
    assert len(free) >= count, (len(free), count)
    return free[:count]


def quote_pwid_alternates(font: TTFont) -> dict[str, str]:
    """Noto's narrow proportional alternate for each default curly quote."""
    cmap = font.getBestCmap()
    defaults = {cmap[cp] for cp in QUOTES}
    alternatives: dict[str, str] = {}
    for feature in font["GSUB"].table.FeatureList.FeatureRecord:
        if feature.FeatureTag != "pwid":
            continue
        for lookup_id in feature.Feature.LookupListIndex:
            lookup = font["GSUB"].table.LookupList.Lookup[lookup_id]
            assert lookup.LookupType == 1, lookup.LookupType
            for subtable in lookup.SubTable:
                for source, destination in subtable.mapping.items():
                    if source in defaults:
                        alternatives[source] = destination
    assert set(alternatives) == defaults, (defaults, alternatives)
    return alternatives


def optional_ink_bounds(
    font: TTFont, glyph: str
) -> tuple[float, float, float, float] | None:
    pen = BoundsPen(font.getGlyphSet())
    font.getGlyphSet()[glyph].draw(pen)
    return pen.bounds


def ink_bounds(font: TTFont, glyph: str) -> tuple[float, float, float, float]:
    bounds = optional_ink_bounds(font, glyph)
    assert bounds is not None, glyph
    return bounds


def resolve_source(font: TTFont, entry: Narrow, quotes: dict[str, str]) -> str:
    if entry.strategy == "place":
        return quotes[font.getBestCmap()[entry.codepoint]]
    if entry.source is None:
        return font.getBestCmap()[entry.codepoint]
    if entry.source.startswith("U+"):
        return font.getBestCmap()[int(entry.source[2:], 16)]
    return entry.source


def transform_for(
    font: TTFont, entry: Narrow, source: str, cell: int
) -> tuple[float, float, float, float, float, float]:
    """Affine transform taking the source outline into one terminal cell."""
    x_min, y_min, x_max, y_max = ink_bounds(font, source)
    if entry.strategy == "place":
        return (1, 0, 0, 1, entry.offset, 0)

    usable = cell - 2 * entry.margin
    width = x_max - x_min
    scale_x = min(1.0, usable / width) if width else 1.0
    if entry.strategy == "compress":
        scale_y = 1.0
    elif entry.strategy == "fit":
        scale_y = scale_x
    else:
        raise AssertionError(entry.strategy)

    # `fit` shrinks the drawing, so it needs an anchor. Optically centred
    # operators keep the height of their ink centre; everything else keeps its
    # relationship to the baseline. `compress` never moves ink vertically.
    pivot = (y_min + y_max) / 2 if entry.centred else 0.0
    offset_y = pivot - pivot * scale_y
    offset_x = (cell - width * scale_x) / 2 - x_min * scale_x
    return (scale_x, 0, 0, scale_y, offset_x, offset_y)


def write_outline(font: TTFont, slot: str, draw, advance: int) -> None:
    """Replace a slot's charstring and assign the requested advance."""
    charstrings = font["CFF "].cff.topDictIndex[0].CharStrings
    pen = T2CharStringPen(width=None, glyphSet=font.getGlyphSet())
    draw(pen)
    original = charstrings[slot]
    charstrings[slot] = pen.getCharString(
        private=original.private, globalSubrs=original.globalSubrs
    )
    bounds = optional_ink_bounds(font, slot)
    font["hmtx"].metrics[slot] = (
        advance,
        round(bounds[0]) if bounds is not None else 0,
    )


def dot_leader(font: TTFont, count: int, cell: int):
    """Draw `count` ASCII periods evenly spread inside one cell."""
    glyph_set = font.getGlyphSet()
    period = font.getBestCmap()[0x002E]
    x_min, _, x_max, _ = ink_bounds(font, period)
    width = x_max - x_min
    margin = min(cell // 10, max(0, (cell - count * width) // 2))
    if count == 1:
        lefts = [(cell - width) / 2]
    else:
        gap = (cell - 2 * margin - count * width) / (count - 1)
        lefts = [margin + index * (width + gap) for index in range(count)]
    offsets = [round(left - x_min) for left in lefts]
    assert min(x_min + offset for offset in offsets) >= 0, offsets
    assert max(x_max + offset for offset in offsets) <= cell, offsets

    def draw(pen) -> None:
        for offset in offsets:
            glyph_set[period].draw(TransformPen(pen, (1, 0, 0, 1, offset, 0)))

    return draw


def remap(font: TTFont, codepoint: int, slot: str) -> None:
    changed = 0
    for table in font["cmap"].tables:
        if codepoint in table.cmap:
            table.cmap[codepoint] = slot
            changed += 1
    assert changed, hex(codepoint)


def add_emoji_variation_mappings(
    font: TTFont,
    cell: int,
    source_cmap: dict[int, str],
) -> tuple[int, int]:
    """Add text/emoji presentation mappings for covered Unicode 17 bases."""
    cmap = font.getBestCmap()
    bases = sorted(codepoint for codepoint in emoji_variation_bases() if codepoint in cmap)
    narrow = [codepoint for codepoint in bases if codepoint_cells(codepoint) == 1]
    slots = iter(private_slots(font, len(narrow), {source_cmap[cp] for cp in bases}))
    emoji_glyphs: dict[int, str | None] = {}
    for codepoint in bases:
        if codepoint_cells(codepoint) == 2:
            emoji_glyphs[codepoint] = None
            continue
        assert codepoint_cells(codepoint) == 1, hex(codepoint)
        source = source_cmap[codepoint]
        slot = next(slots)
        copy_outline(font, source, slot, font["hmtx"][source][0])
        transform = normalize_outline_to_advance(
            font, slot, 2 * cell, GENERIC_OVERHANG_LIMIT
        )
        if transform is None:
            old_lsb = font["hmtx"][slot][1]
            font["hmtx"].metrics[slot] = (2 * cell, old_lsb)
        emoji_glyphs[codepoint] = slot

    variation_tables = [table for table in font["cmap"].tables if table.format == 14]
    assert len(variation_tables) == 1, len(variation_tables)
    uvs = variation_tables[0].uvsDict

    def merge(selector: int, additions: dict[int, str | None]) -> None:
        entries = dict(uvs.get(selector, []))
        for codepoint, glyph in additions.items():
            assert codepoint not in entries or entries[codepoint] == glyph, (
                hex(selector), hex(codepoint), entries[codepoint], glyph
            )
            entries[codepoint] = glyph
        uvs[selector] = sorted(entries.items())

    merge(0xFE0E, {codepoint: None for codepoint in bases})
    merge(0xFE0F, emoji_glyphs)
    return len(bases), len(narrow)


def disable_horizontal_width_features(font: TTFont) -> int:
    """Make optional width-changing features no-ops in the terminal family."""
    changed = 0
    for table_tag in ("GSUB", "GPOS"):
        for record in font[table_tag].table.FeatureList.FeatureRecord:
            if record.FeatureTag not in DISABLED_HORIZONTAL_FEATURES:
                continue
            if record.Feature.LookupListIndex:
                record.Feature.LookupListIndex = []
                record.Feature.LookupCount = 0
                changed += 1
    return changed


def remove_nonconserving_ccmp_ligatures(font: TTFont) -> int:
    """Remove default ligatures whose horizontal terminal runs cannot close."""
    cmap = font.getBestCmap()
    sequences = {
        (cmap[0x3033], cmap[0x3035]),
        (cmap[0x3034], cmap[0x3035]),
        (cmap[0x2015], cmap[0x2015], cmap[0x2015]),
    }
    removed = 0
    gsub = font["GSUB"].table
    ccmp_lookups = {
        lookup_id
        for record in gsub.FeatureList.FeatureRecord
        if record.FeatureTag == "ccmp"
        for lookup_id in record.Feature.LookupListIndex
    }
    for lookup_id in ccmp_lookups:
        lookup = gsub.LookupList.Lookup[lookup_id]
        for subtable in lookup.SubTable:
            lookup_type = lookup.LookupType
            if lookup_type == 7:
                lookup_type = subtable.ExtensionLookupType
                subtable = subtable.ExtSubTable
            if lookup_type != 4:
                continue
            for first, ligatures in list(subtable.ligatures.items()):
                kept = []
                for ligature in ligatures:
                    sequence = (first, *ligature.Component)
                    if sequence in sequences:
                        removed += 1
                    else:
                        kept.append(ligature)
                if kept:
                    subtable.ligatures[first] = kept
                else:
                    del subtable.ligatures[first]
    assert removed == len(sequences), (removed, sequences)
    return removed


def copy_outline(font: TTFont, source: str, slot: str, advance: int) -> None:
    outline = font.getGlyphSet()[source]

    def draw(pen) -> None:
        outline.draw(pen)

    write_outline(font, slot, draw, advance)


def split_width_conflicts(font: TTFont, cell: int) -> int:
    """Give code points with incompatible cell classes independent slots."""
    requirements = unicode_width_requirements(font)
    conflicts = {
        glyph: by_cells
        for glyph, by_cells in requirements.items()
        if len(by_cells) > 1
    }
    needed = sum(len(by_cells) - 1 for by_cells in conflicts.values())
    if not needed:
        return 0

    slots = iter(private_slots(font, needed, set(conflicts)))
    hmtx = font["hmtx"]
    for glyph, by_cells in conflicts.items():
        current_advance = hmtx[glyph][0]
        canonical = min(
            by_cells,
            key=lambda cells: (
                abs(current_advance - cells * cell),
                -len(by_cells[cells]),
                cells,
            ),
        )
        for cells, codepoints in sorted(by_cells.items()):
            if cells == canonical:
                continue
            slot = next(slots)
            copy_outline(font, glyph, slot, current_advance)
            for codepoint in codepoints:
                remap(font, codepoint, slot)

    remaining = {
        glyph: by_cells
        for glyph, by_cells in unicode_width_requirements(font).items()
        if len(by_cells) > 1
    }
    assert not remaining, sorted(remaining)[:8]
    return needed


def normalize_outline_to_advance(
    font: TTFont,
    glyph: str,
    target: int,
    overhang_limit: int,
) -> tuple[float, float] | None:
    """Centre ink in ``target`` and fit only when optical overhang is large."""
    bounds = optional_ink_bounds(font, glyph)
    if bounds is None:
        return None
    x_min, _, x_max, _ = bounds
    width = x_max - x_min
    overhang = max(0, -x_min) + max(0, x_max - target)
    scale_x = 1.0
    if width > target + 2 * overhang_limit or overhang > 2 * overhang_limit:
        scale_x = min(1.0, target / width) if width else 1.0
    offset_x = (target - width * scale_x) / 2 - x_min * scale_x
    if abs(scale_x - 1.0) < 1e-9 and abs(offset_x) < 0.5:
        return None

    outline = font.getGlyphSet()[glyph]

    def draw(pen) -> None:
        outline.draw(TransformPen(pen, (scale_x, 0, 0, 1, offset_x, 0)))

    write_outline(font, glyph, draw, target)
    return scale_x, offset_x


def transform_mark_anchors(
    font: TTFont,
    transforms: dict[str, tuple[float, float]],
) -> int:
    """Move horizontal mark/base anchors with transformed outlines."""
    changed = 0

    def move(glyph: str, anchor) -> None:
        nonlocal changed
        if anchor is None or glyph not in transforms:
            return
        scale_x, offset_x = transforms[glyph]
        anchor.XCoordinate = round(anchor.XCoordinate * scale_x + offset_x)
        changed += 1

    for lookup in font["GPOS"].table.LookupList.Lookup:
        for subtable in lookup.SubTable:
            lookup_type = lookup.LookupType
            if lookup_type == 9:
                lookup_type = subtable.ExtensionLookupType
                subtable = subtable.ExtSubTable
            if lookup_type != 4:
                continue
            for glyph, record in zip(
                subtable.MarkCoverage.glyphs,
                subtable.MarkArray.MarkRecord,
            ):
                move(glyph, record.MarkAnchor)
            for glyph, record in zip(
                subtable.BaseCoverage.glyphs,
                subtable.BaseArray.BaseRecord,
            ):
                for anchor in record.BaseAnchor:
                    move(glyph, anchor)
    return changed


def normalize_width_contract(
    font: TTFont,
    cell: int,
    reviewed_slots: set[str],
) -> Counter[str]:
    """Apply the 0/1/2-cell contract to every horizontal glyph metric."""
    requirements = unicode_width_requirements(font)
    encoded_targets = {}
    for glyph, by_cells in requirements.items():
        assert len(by_cells) == 1, (glyph, by_cells)
        encoded_targets[glyph] = next(iter(by_cells))

    reachable = encoded_glyphs(font) | layout_glyphs(font) | {".notdef"}
    hmtx = font["hmtx"]
    stats: Counter[str] = Counter()
    transforms: dict[str, tuple[float, float]] = {}
    for glyph in font.getGlyphOrder():
        old_advance, old_lsb = hmtx[glyph]
        cells = encoded_targets.get(glyph, quantized_cells(old_advance, cell))
        if glyph == ".notdef":
            cells = 1
        target = cells * cell

        transform = None
        if target and glyph in reachable and glyph not in reviewed_slots:
            bounds = optional_ink_bounds(font, glyph)
            geometric_overhang = 0
            if bounds is not None:
                geometric_overhang = max(0, -bounds[0]) + max(
                    0, bounds[2] - target
                )
            should_transform = (
                cells == 1 and old_advance != target
            ) or old_advance > target or geometric_overhang > 2 * GENERIC_OVERHANG_LIMIT
            if should_transform:
                transform = normalize_outline_to_advance(
                    font, glyph, target, GENERIC_OVERHANG_LIMIT
                )

        if transform is None:
            hmtx.metrics[glyph] = (target, old_lsb)
        else:
            transforms[glyph] = transform
        stats[f"{cells}-cell"] += 1
        if transform is not None:
            stats["outlines-transformed"] += 1

    stats["anchors-transformed"] = transform_mark_anchors(font, transforms)
    allowed = {0, cell, 2 * cell}
    unexpected = {
        glyph: advance
        for glyph, (advance, _) in hmtx.metrics.items()
        if advance not in allowed
    }
    assert not unexpected, list(unexpected.items())[:8]
    apply_monospace_metadata(font, cell)
    return stats


def patch(source: Path, output: Path) -> None:
    verify_source(source)
    collection = TTCollection(source, lazy=False)
    assert len(collection.fonts) == 10, len(collection.fonts)
    font = collection.fonts[FACE_INDEX]
    assert name_value(font, 1) == "Noto Sans Mono CJK SC"
    style = name_value(font, 2)
    assert style in {"Regular", "Bold"}

    cmap = font.getBestCmap()
    source_cmap = dict(cmap)
    hmtx = font["hmtx"]
    cell = hmtx[cmap[0x20]][0]
    quotes = quote_pwid_alternates(font)
    sources = {
        resolve_source(font, entry, quotes)
        for entry in POLICY if entry.strategy != "dots"
    } | {cmap[0x002E]}
    slots = private_slots(font, len(POLICY), sources)
    original_wide = {cp: hmtx[cmap[cp]][0] for cp in PROTECTED_WIDE}

    glyph_set = font.getGlyphSet()
    for entry, slot in zip(POLICY, slots):
        if entry.strategy == "dots":
            draw = dot_leader(font, entry.count, cell)
        else:
            source_glyph = resolve_source(font, entry, quotes)
            assert source_glyph not in slots, (hex(entry.codepoint), source_glyph)
            transform = transform_for(font, entry, source_glyph, cell)
            outline = glyph_set[source_glyph]

            def draw(pen, outline=outline, transform=transform) -> None:
                outline.draw(TransformPen(pen, transform))

        write_outline(font, slot, draw, cell)
        remap(font, entry.codepoint, slot)

    reviewed_slots = {font.getBestCmap()[entry.codepoint] for entry in POLICY}
    emoji_bases, emoji_clones = add_emoji_variation_mappings(
        font, cell, source_cmap
    )
    disabled_features = disable_horizontal_width_features(font)
    split_count = split_width_conflicts(font, cell)
    width_stats = normalize_width_contract(font, cell, reviewed_slots)
    removed_ligatures = remove_nonconserving_ccmp_ligatures(font)

    # Witness the whole contract on the patched face before it is written.
    cmap = font.getBestCmap()
    for entry, slot in zip(POLICY, slots):
        assert cmap[entry.codepoint] == slot, (hex(entry.codepoint), slot)
        assert hmtx[slot][0] == cell, (hex(entry.codepoint), hmtx[slot][0])
        x_min, _, x_max, _ = ink_bounds(font, slot)
        allowed = PLACED_OVERHANG_LIMIT if entry.strategy == "place" else 0
        overhang = max(0, -x_min) + max(0, x_max - cell)
        assert overhang <= allowed, (hex(entry.codepoint), x_min, x_max, allowed)
    for cp, advance in original_wide.items():
        assert advance == 2 * cell, (hex(cp), advance)
        assert hmtx[cmap[cp]][0] == advance, (hex(cp), hmtx[cmap[cp]][0])

    # Noto is a trademark; publish the derivative under an independent family and
    # PostScript name while retaining the OFL license and attribution.
    postscript_name = f"MOTOMonoSC-{style}"
    for record in font["name"].names:
        if record.nameID in (1, 16):
            rename(record, FAMILY)
        elif record.nameID == 4:
            rename(record, f"{FAMILY} {style}")
        elif record.nameID == 6:
            rename(record, postscript_name)
        elif record.nameID == 3:
            rename(record, f"MOTOMonoSC:{RELEASE_VERSION};{postscript_name}")
        elif record.nameID == 5:
            rename(
                record,
                f"Version {RELEASE_VERSION}; Noto Sans Mono CJK SC "
                f"{SOURCE_VERSION} derivative",
            )
        elif record.nameID == 8:
            rename(record, "MOTO MONO SC project")
        elif record.nameID == 11:
            rename(record, PROJECT_URL)

    cff = font["CFF "].cff
    top_dict = cff.topDictIndex[0]
    cff.fontNames = [postscript_name]
    top_dict.FamilyName = FAMILY
    top_dict.FullName = f"{FAMILY} {style}"
    top_dict.CIDFontVersion = float(RELEASE_VERSION)
    font["head"].fontRevision = float(RELEASE_VERSION)
    font["OS/2"].achVendID = "    "

    # Preserve the source timestamp so retained inputs produce identical output.
    font.recalcTimestamp = False
    font.save(output)
    print(
        f"{style}: split {split_count} shared mappings; "
        f"removed {removed_ligatures} nonconserving ligatures; "
        f"added {emoji_bases} emoji variation bases ({emoji_clones} clones); "
        f"disabled {disabled_features} width features; "
        f"widths {dict(sorted(width_stats.items()))}"
    )


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(
        dir=OUTPUT.parent, prefix=".terminal-symbols-build-"
    ) as directory:
        staging = Path(directory)
        built: list[Path] = []
        for style in ("Regular", "Bold"):
            target = staging / f"MOTOMonoSC-{style}.otf"
            patch(SOURCES / f"NotoSansCJK-{style}.ttc", target)
            TTFont(target, checkChecksums=2, lazy=False).close()
            built.append(target)

        manifest = "".join(
            f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n"
            for path in built
        )
        staged_manifest = staging / "SHA256SUMS"
        staged_manifest.write_text(manifest, encoding="ascii")

        OUTPUT.mkdir(parents=True, exist_ok=True)
        for path in built:
            destination = OUTPUT / path.name
            path.replace(destination)
            print(destination)
        staged_manifest.replace(OUTPUT / staged_manifest.name)


if __name__ == "__main__":
    main()
