#!/usr/bin/env python3
"""Independent acceptance checks for the MOTO MONO SC terminal family.

The builder owns implementation. This verifier re-establishes the saved font's
contract through FontTools structure checks, FreeType geometry, HarfBuzz shaping,
the pinned Ghostty v1.3.1 scalar-width model, and the untouched Noto source.
The supported product surface is horizontal terminal layout; vertical features
remain inherited and are not part of this contract.
"""
from __future__ import annotations

if not __debug__:
    raise RuntimeError("release verification must run without Python -O")

from collections import Counter
from functools import lru_cache
from pathlib import Path
import hashlib
import math
import sys

import freetype
from PIL import Image, ImageChops
import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTCollection, TTFont
from fontTools.ttLib.tables.otTraverse import dfs_base_table

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from symbol_policy import (  # noqa: E402
    BY_CODEPOINT, DEFERRED, PLACED_OVERHANG_LIMIT, POLICY, PROTECTED_WIDE,
)

ARTIFACTS = ROOT / "artifacts/terminal-symbols"
SOURCE_ROOT = ROOT / "sources"
SOURCES = SOURCE_ROOT / "noto-cjk-2.004"
SOURCE_MANIFEST = SOURCE_ROOT / "SHA256SUMS"
POLICY_ROOT = ROOT / "research/ghostty-v1.3.1-width-policy"
POLICY_MANIFEST = POLICY_ROOT / "SHA256SUMS"
SCALAR_WIDTHS = POLICY_ROOT / "scalar-widths-17.0.bin"
EMOJI_VARIATION_DATA = POLICY_ROOT / "emoji-variation-sequences-17.0.txt"
FACE_INDEX = 7
RELEASE_VERSION = "1.000"
LANGUAGES = ("und", "en", "zh", "zh-cn", "zh-tw", "zh-hk", "ja", "ko")
SCALAR_FLAGS = (
    hb.BufferFlags.PRESERVE_DEFAULT_IGNORABLES
    | hb.BufferFlags.DO_NOT_INSERT_DOTTED_CIRCLE
)
GENERIC_OVERHANG_LIMIT = 20
EXPECTED_DISABLED_HORIZONTAL_FEATURES = {
    "aalt", "dlig", "fwid", "halt", "hwid", "pwid", "qwid", "ruby",
    "twid", "vhal",
}

GRID_TEXT = (
    "他说：“令和”是年号·中文测试",
    "‘单引号’与“双引号”、句号。逗号，",
    "diff: a→b, x±3, 25℃, 100‰, ~5·10",
    "if x≤10 ∧ y≥2 … done ✓ [†] ※",
    "中——文 ‥ • ‐ ‧ ¶ § ‖ ‡ ℉ ⋯",
    "∀x∃y: x∈A∩B, A⊂C∪D, x≠y≈z≡w",
    "∑∫√∞∠∴∵∝ ≪≫ ⇐⇒⇔ ←→↔ ↑↓↕ ×÷ ¬",
    "¡¦ª«®°²³ £€©µ ¼½¾ Ωαβ Ж ⅠⅡⅢⅣ",
)

CLUSTER_CASES = (
    ("a\u0301", 1),
    ("A\u20DD", 1),
    ("ㄓ˪", 3),
    ("ㄓ˫", 3),
    ("か\u3099", 2),
    ("\u1100\u1161", 2),
    ("\u1100\u1161\u11A8", 2),
    ("\u1100\u1103", 2),
    ("\u1105\u1100\u1100", 2),
    ("가", 2),
    ("각", 2),
    ("〳〵", 4),
    ("〴〵", 4),
    ("――", 2),
    ("―――", 3),
    ("——", 2),
    ("———", 3),
    ("————", 4),
    ("⸺", 2),
    ("⸻", 2),
    ("令和", 4),
    ("fi", 2),
    ("ffi", 3),
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def manifest_entries(path: Path) -> dict[str, str]:
    return {
        line.split(maxsplit=1)[1]: line.split(maxsplit=1)[0]
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    }


def verify_manifest(path: Path, root: Path) -> dict[str, str]:
    expected = manifest_entries(path)
    for relative, digest in expected.items():
        actual = sha256(root / relative)
        assert actual == digest, (relative, actual, digest)
    return expected


@lru_cache(maxsize=1)
def verify_source_inputs() -> dict[str, str]:
    expected = verify_manifest(SOURCE_MANIFEST, SOURCE_ROOT)
    required = {
        "noto-cjk-2.004/NotoSansCJK-Regular.ttc",
        "noto-cjk-2.004/NotoSansCJK-Bold.ttc",
    }
    assert expected.keys() == required, expected.keys()
    return expected


@lru_cache(maxsize=1)
def verify_policy_inputs() -> dict[str, str]:
    expected = verify_manifest(POLICY_MANIFEST, POLICY_ROOT)
    assert SCALAR_WIDTHS.name in expected, expected.keys()
    assert EMOJI_VARIATION_DATA.name in expected, expected.keys()
    return expected


@lru_cache(maxsize=1)
def scalar_widths() -> bytes:
    verify_policy_inputs()
    widths = SCALAR_WIDTHS.read_bytes()
    assert len(widths) == 0x110000, len(widths)
    assert set(widths) == {0, 1, 2}, set(widths)
    return widths


def oracle_cells(codepoint: int) -> int:
    return scalar_widths()[codepoint]


@lru_cache(maxsize=1)
def oracle_emoji_bases() -> frozenset[int]:
    verify_policy_inputs()
    bases: set[int] = set()
    for raw in EMOJI_VARIATION_DATA.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        sequence, _ = (item.strip() for item in line.split(";", 1))
        codepoint, selector = (int(item, 16) for item in sequence.split())
        assert selector in {0xFE0E, 0xFE0F}, (codepoint, selector)
        bases.add(codepoint)
    return frozenset(bases)


def oracle_variation_cells(codepoint: int, selector: int) -> int:
    if codepoint in oracle_emoji_bases():
        if selector == 0xFE0E:
            return 1
        if selector == 0xFE0F:
            return 2
    return oracle_cells(codepoint)


def oracle_width_requirements(font: TTFont) -> dict[str, dict[int, set[int]]]:
    requirements: dict[str, dict[int, set[int]]] = {}
    for table in font["cmap"].tables:
        if not table.isUnicode():
            continue
        for codepoint, glyph in table.cmap.items():
            by_cells = requirements.setdefault(glyph, {})
            by_cells.setdefault(oracle_cells(codepoint), set()).add(codepoint)
        for selector, entries in (getattr(table, "uvsDict", None) or {}).items():
            for codepoint, glyph in entries:
                if glyph is None:
                    continue
                by_cells = requirements.setdefault(glyph, {})
                by_cells.setdefault(
                    oracle_variation_cells(codepoint, selector), set()
                ).add(codepoint)
    return requirements


def _collect_layout_strings(value, found: set[str]) -> None:
    if isinstance(value, str):
        found.add(value)
    elif isinstance(value, dict):
        for key, item in value.items():
            _collect_layout_strings(key, found)
            _collect_layout_strings(item, found)
    elif isinstance(value, (list, tuple, set)):
        for item in value:
            _collect_layout_strings(item, found)
    elif type(value).__module__.startswith("fontTools.ttLib.tables."):
        for item in vars(value).values():
            _collect_layout_strings(item, found)


def verifier_layout_glyphs(font: TTFont) -> set[str]:
    order = set(font.getGlyphOrder())
    found: set[str] = set()
    for tag in ("GSUB", "GPOS", "GDEF"):
        for path in dfs_base_table(font[tag].table):
            for value in vars(path[-1].value).values():
                _collect_layout_strings(value, found)
    return found & order


def assert_metadata(font: TTFont, cell: int) -> None:
    assert font["post"].isFixedPitch == 1, font["post"].isFixedPitch
    assert font["OS/2"].xAvgCharWidth == cell, font["OS/2"].xAvgCharWidth
    if font["OS/2"].panose.bFamilyType == 2:
        assert font["OS/2"].panose.bProportion == 9, (
            font["OS/2"].panose.bProportion
        )
    assert font["hhea"].advanceWidthMax == 2 * cell
    assert font["CFF "].cff.topDictIndex[0].isFixedPitch == 1


def face_path(style: str) -> Path:
    return ARTIFACTS / f"MOTOMonoSC-{style}.otf"


@lru_cache(maxsize=None)
def source_face(style: str) -> TTFont:
    verify_source_inputs()
    return TTCollection(
        SOURCES / f"NotoSansCJK-{style}.ttc", lazy=False
    ).fonts[FACE_INDEX]


@lru_cache(maxsize=None)
def _shaper(path: Path, index: int = 0) -> hb.Font:
    face = hb.Face(path.read_bytes(), index)
    font = hb.Font(face)
    font.scale = (face.upem, face.upem)
    return font


def shape(
    path: Path,
    text: str,
    lang: str,
    features: dict[str, int] | None = None,
    flags: hb.BufferFlags = hb.BufferFlags.DEFAULT,
    face_index: int = 0,
) -> list[tuple[int, int, int, int]]:
    font = _shaper(path, face_index)
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    buffer.language = lang
    buffer.flags = flags
    hb.shape(font, buffer, features)
    return [
        (info.codepoint, position.x_advance, position.x_offset, position.y_offset)
        for info, position in zip(buffer.glyph_infos, buffer.glyph_positions)
    ]


def freetype_metrics(path: Path, codepoint: int) -> tuple[int, int, int]:
    face = freetype.Face(str(path))
    face.load_char(
        codepoint, freetype.FT_LOAD_NO_SCALE | freetype.FT_LOAD_NO_BITMAP
    )
    metrics = face.glyph.metrics
    return (
        metrics.horiAdvance,
        metrics.horiBearingX,
        metrics.horiBearingX + metrics.width,
    )


def variation_table(font: TTFont):
    tables = [table for table in font["cmap"].tables if table.format == 14]
    assert len(tables) == 1, len(tables)
    return tables[0]


def table_key(table) -> tuple[int, int, int, int]:
    return table.platformID, table.platEncID, table.format, table.language


def check_identity(font: TTFont, style: str, cell: int) -> None:
    postscript_name = f"MOTOMonoSC-{style}"
    expected_version = float(RELEASE_VERSION)
    assert font["name"].getDebugName(1) == "MOTO MONO SC"
    assert font["name"].getDebugName(2) == style
    assert font["name"].getDebugName(3) == f"MOTOMonoSC:{RELEASE_VERSION};{postscript_name}"
    assert font["name"].getDebugName(4) == f"MOTO MONO SC {style}"
    assert font["name"].getDebugName(6) == postscript_name
    assert font["name"].getDebugName(5).startswith(
        f"Version {RELEASE_VERSION};"
    )
    assert math.isclose(font["head"].fontRevision, expected_version, abs_tol=1e-4)
    assert font["OS/2"].achVendID == "    "
    assert font["maxp"].numGlyphs == 65535

    cff = font["CFF "].cff
    top = cff.topDictIndex[0]
    assert cff.fontNames == [postscript_name], cff.fontNames
    assert top.FamilyName == "MOTO MONO SC", top.FamilyName
    assert top.FullName == f"MOTO MONO SC {style}", top.FullName
    assert math.isclose(top.CIDFontVersion, expected_version, abs_tol=1e-6)
    assert_metadata(font, cell)


def check_cmap_coverage(font: TTFont, style: str) -> None:
    source = source_face(style)
    source_tables = {table_key(table): table for table in source["cmap"].tables}
    fork_tables = {table_key(table): table for table in font["cmap"].tables}
    assert source_tables.keys() == fork_tables.keys(), style

    for key, source_table in source_tables.items():
        fork_table = fork_tables[key]
        assert source_table.cmap.keys() == fork_table.cmap.keys(), key
        if source_table.format != 14:
            continue
        source_uvs = source_table.uvsDict
        fork_uvs = fork_table.uvsDict
        for selector, entries in source_uvs.items():
            assert dict(entries) == dict(fork_uvs[selector]), (
                hex(selector), entries
            )

    source_cmap = source.getBestCmap()
    fork_cmap = font.getBestCmap()
    assert source_cmap.keys() == fork_cmap.keys(), style

    uvs = variation_table(font).uvsDict
    covered_bases = sorted(
        codepoint for codepoint in oracle_emoji_bases()
        if codepoint in fork_cmap
    )
    cell = font["hmtx"][fork_cmap[0x20]][0]
    assert {codepoint for codepoint, _ in uvs[0xFE0E]} == set(covered_bases)
    assert {codepoint for codepoint, _ in uvs[0xFE0F]} == set(covered_bases)

    wide_fe0e = 0
    for codepoint, glyph in uvs[0xFE0E]:
        if oracle_cells(codepoint) == 2:
            assert glyph is not None, hex(codepoint)
            assert font["hmtx"][glyph][0] == cell, (style, hex(codepoint), glyph)
            wide_fe0e += 1
        else:
            assert oracle_cells(codepoint) == 1, hex(codepoint)
            assert glyph is None, hex(codepoint)
    assert wide_fe0e == 10, (style, wide_fe0e)

    narrow_fe0f = 0
    for codepoint, glyph in uvs[0xFE0F]:
        if oracle_cells(codepoint) == 1:
            assert glyph is not None, hex(codepoint)
            assert font["hmtx"][glyph][0] == 2 * cell, (style, hex(codepoint), glyph)
            narrow_fe0f += 1
        else:
            assert oracle_cells(codepoint) == 2, hex(codepoint)
            assert glyph is None, hex(codepoint)
    assert narrow_fe0f == 55, (style, narrow_fe0f)


def check_width_contract(font: TTFont, style: str, cell: int) -> None:
    allowed = {0, cell, 2 * cell}
    advances = Counter(advance for advance, _ in font["hmtx"].metrics.values())
    assert set(advances) <= allowed, (style, advances)
    assert font["hhea"].advanceWidthMax == max(allowed & set(advances))

    requirements = oracle_width_requirements(font)
    conflicts = {
        glyph: by_cells for glyph, by_cells in requirements.items()
        if len(by_cells) > 1
    }
    assert not conflicts, (style, list(conflicts.items())[:8])

    for codepoint, glyph in font.getBestCmap().items():
        expected = oracle_cells(codepoint) * cell
        assert font["hmtx"][glyph][0] == expected, (
            style, hex(codepoint), glyph, font["hmtx"][glyph][0], expected
        )
    for selector, entries in variation_table(font).uvsDict.items():
        for codepoint, glyph in entries:
            if glyph is None:
                continue
            expected = oracle_variation_cells(codepoint, selector) * cell
            assert font["hmtx"][glyph][0] == expected, (
                style, hex(codepoint), hex(selector), glyph,
                font["hmtx"][glyph][0], expected,
            )


def check_geometry(font: TTFont, path: Path, style: str, cell: int) -> None:
    for entry in POLICY:
        advance, ink_left, ink_right = freetype_metrics(path, entry.codepoint)
        assert advance == cell, (style, hex(entry.codepoint), advance)
        allowed = PLACED_OVERHANG_LIMIT if entry.strategy == "place" else 0
        overhang = max(0, -ink_left) + max(0, ink_right - cell)
        assert overhang <= allowed, (
            style, hex(entry.codepoint), ink_left, ink_right, overhang
        )
    assert not DEFERRED, DEFERRED
    for codepoint in PROTECTED_WIDE:
        advance, _, _ = freetype_metrics(path, codepoint)
        assert advance == 2 * cell, (style, hex(codepoint), advance)

    glyph_set = font.getGlyphSet()
    requirements = oracle_width_requirements(font)
    for glyph, by_cells in requirements.items():
        cells = next(iter(by_cells))
        if cells == 0:
            continue
        pen = BoundsPen(glyph_set)
        glyph_set[glyph].draw(pen)
        if pen.bounds is None:
            continue
        x_min, _, x_max, _ = pen.bounds
        target = cells * cell
        overhang = max(0, -x_min) + max(0, x_max - target)
        assert overhang <= GENERIC_OVERHANG_LIMIT, (
            style, glyph, cells, x_min, x_max, overhang
        )


def check_private_remaps(font: TTFont, style: str) -> None:
    source = source_face(style)
    assert source.getGlyphOrder() == font.getGlyphOrder(), style
    source_cmap = source.getBestCmap()
    fork_cmap = font.getBestCmap()
    destinations = {
        fork_cmap[codepoint]
        for codepoint in source_cmap
        if source_cmap[codepoint] != fork_cmap[codepoint]
    }
    source_layout = verifier_layout_glyphs(source)
    fork_layout = verifier_layout_glyphs(font)
    latin_mark_slots = {fork_cmap[cp] for cp in (0x0300, 0x0301, 0x030C)}
    assert destinations.isdisjoint(source_layout), (
        style, sorted(destinations & source_layout)[:8]
    )
    assert (destinations - latin_mark_slots).isdisjoint(fork_layout), (
        style, sorted((destinations - latin_mark_slots) & fork_layout)[:8]
    )

    source_uvs = variation_table(source).uvsDict
    fork_uvs = variation_table(font).uvsDict
    added_slots = {
        glyph
        for selector in fork_uvs.keys() - source_uvs.keys()
        for _, glyph in fork_uvs[selector]
        if glyph is not None
    }
    assert added_slots.isdisjoint(source_layout), (
        style, sorted(added_slots & source_layout)[:8]
    )
    assert added_slots.isdisjoint(fork_layout), (
        style, sorted(added_slots & fork_layout)[:8]
    )
    assert added_slots.isdisjoint(set(fork_cmap.values())), (
        style, sorted(added_slots & set(fork_cmap.values()))[:8]
    )


def check_disabled_features(font: TTFont, style: str) -> None:
    seen = set()
    for table_tag in ("GSUB", "GPOS"):
        for record in font[table_tag].table.FeatureList.FeatureRecord:
            if record.FeatureTag not in EXPECTED_DISABLED_HORIZONTAL_FEATURES:
                continue
            seen.add(record.FeatureTag)
            assert not record.Feature.LookupListIndex, (
                style, table_tag, record.FeatureTag,
                record.Feature.LookupListIndex,
            )
    source_present = {
        record.FeatureTag
        for table_tag in ("GSUB", "GPOS")
        for record in source_face(style)[table_tag].table.FeatureList.FeatureRecord
        if record.FeatureTag in EXPECTED_DISABLED_HORIZONTAL_FEATURES
    }
    assert seen == source_present, (style, seen, source_present)


def lookup_closure(layout, record_attribute: str) -> set[int]:
    active = {
        lookup_id
        for record in layout.FeatureList.FeatureRecord
        if record.FeatureTag not in {"vert", "vrt2"}
        for lookup_id in record.Feature.LookupListIndex
    }
    pending = list(active)
    while pending:
        lookup_id = pending.pop()
        lookup = layout.LookupList.Lookup[lookup_id]
        for subtable in lookup.SubTable:
            for path in dfs_base_table(subtable):
                records = getattr(path[-1].value, record_attribute, None) or []
                for record in records:
                    referenced = record.LookupListIndex
                    if referenced not in active:
                        active.add(referenced)
                        pending.append(referenced)
    return active


def unwrapped_subtables(lookup, extension_type: int):
    for subtable in lookup.SubTable:
        if lookup.LookupType == extension_type:
            yield subtable.ExtensionLookupType, subtable.ExtSubTable
        else:
            yield lookup.LookupType, subtable


def _collect_x_advances(value, found: list[int]) -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            _collect_x_advances(key, found)
            _collect_x_advances(item, found)
    elif isinstance(value, (list, tuple, set)):
        for item in value:
            _collect_x_advances(item, found)
    elif type(value).__module__.startswith("fontTools.ttLib.tables."):
        advance = getattr(value, "XAdvance", 0) or 0
        if advance:
            found.append(advance)
        for item in vars(value).values():
            _collect_x_advances(item, found)


def check_no_active_horizontal_gpos_advance(font: TTFont, style: str) -> None:
    gpos = font["GPOS"].table
    for lookup_id in lookup_closure(gpos, "PosLookupRecord"):
        lookup = gpos.LookupList.Lookup[lookup_id]
        for _, subtable in unwrapped_subtables(lookup, 9):
            advances: list[int] = []
            _collect_x_advances(subtable, advances)
            assert not advances, (style, lookup_id, advances[:8])


def check_scalar_shaping(path: Path, font: TTFont, style: str, cell: int) -> None:
    for language in LANGUAGES:
        for codepoint in sorted(font.getBestCmap()):
            actual = sum(
                advance
                for _, advance, _, _ in shape(
                    path,
                    chr(codepoint),
                    language,
                    {"dlig": 0},
                    SCALAR_FLAGS,
                )
            )
            expected = oracle_cells(codepoint) * cell
            assert actual == expected, (
                style, language, hex(codepoint), actual, expected
            )


def check_variation_shaping(path: Path, font: TTFont, style: str, cell: int) -> None:
    uvs = variation_table(font).uvsDict
    for selector, entries in uvs.items():
        for codepoint, _ in entries:
            expected = oracle_variation_cells(codepoint, selector) * cell
            for language in LANGUAGES:
                actual = sum(
                    advance
                    for _, advance, _, _ in shape(
                        path,
                        chr(codepoint) + chr(selector),
                        language,
                        {"dlig": 0},
                        hb.BufferFlags.PRESERVE_DEFAULT_IGNORABLES,
                    )
                )
                assert actual == expected, (
                    style, language, hex(codepoint), hex(selector),
                    actual, expected,
                )

    # Explicitly verify all 10 covered default-wide bases preserve 2-cell
    # default and FE0F widths while narrowing FE0E to 1 cell without overhang.
    glyph_set = font.getGlyphSet()
    wide_fe0e = [
        (codepoint, glyph)
        for codepoint, glyph in uvs[0xFE0E]
        if oracle_cells(codepoint) == 2
    ]
    assert len(wide_fe0e) == 10, (style, wide_fe0e)
    for codepoint, glyph in wide_fe0e:
        assert glyph is not None, hex(codepoint)
        pen = BoundsPen(glyph_set)
        glyph_set[glyph].draw(pen)
        assert pen.bounds is not None, (style, hex(codepoint), glyph)
        x_min, _, x_max, _ = pen.bounds
        assert x_min >= 0 and x_max <= cell, (
            style, hex(codepoint), glyph, x_min, x_max
        )
        for language in LANGUAGES:
            bare = sum(
                adv for _, adv, _, _ in shape(
                    path, chr(codepoint), language, {"dlig": 0}, SCALAR_FLAGS
                )
            )
            fe0e = sum(
                adv for _, adv, _, _ in shape(
                    path, chr(codepoint) + "\uFE0E", language, {"dlig": 0},
                    hb.BufferFlags.PRESERVE_DEFAULT_IGNORABLES,
                )
            )
            fe0f = sum(
                adv for _, adv, _, _ in shape(
                    path, chr(codepoint) + "\uFE0F", language, {"dlig": 0},
                    hb.BufferFlags.PRESERVE_DEFAULT_IGNORABLES,
                )
            )
            assert (bare, fe0e, fe0f) == (2 * cell, cell, 2 * cell), (
                style, language, hex(codepoint), (bare, fe0e, fe0f)
            )


def _positioned_ink(
    path: Path,
    font: TTFont,
    text: str,
    face_index: int = 0,
    language: str = "en",
) -> list[tuple[str, int, tuple[float, float, float, float] | None]]:
    glyph_order = font.getGlyphOrder()
    glyph_set = font.getGlyphSet()
    pen_x = 0
    positioned: list[tuple[str, int, tuple[float, float, float, float] | None]] = []
    for gid, x_adv, x_off, y_off in shape(path, text, language, face_index=face_index):
        glyph = glyph_order[gid]
        pen = BoundsPen(glyph_set)
        glyph_set[glyph].draw(pen)
        if pen.bounds is None:
            bounds = None
        else:
            bx0, by0, bx1, by1 = pen.bounds
            bounds = (
                pen_x + x_off + bx0,
                y_off + by0,
                pen_x + x_off + bx1,
                y_off + by1,
            )
        positioned.append((glyph, x_adv, bounds))
        pen_x += x_adv
    return positioned


def _raster_overlap_250(
    path: Path,
    text: str,
    ascent: int,
    upem: int,
    language: str = "en",
) -> tuple[int, int, int]:
    """Per-glyph FreeType alpha>=128 check at 250 ppem after HarfBuzz shaping."""
    ppem = 250
    scale = ppem * 64 / upem
    shaped = shape(path, text, language)
    assert len(shaped) == 2, (text, shaped)
    ft_face = freetype.Face(str(path))
    ft_face.set_char_size(ppem * 64)
    width, height, origin_x, baseline = 360, 440, 60, 350

    def render_mask(gid: int, pen_x: float, x_off: float, y_off: float) -> tuple[Image.Image, int]:
        ft_face.load_glyph(gid, freetype.FT_LOAD_RENDER)
        slot = ft_face.glyph
        bm = slot.bitmap
        canvas = Image.new("L", (width, height), 0)
        top_above_baseline = 0
        if bm.width and bm.rows:
            glyph_img = Image.frombytes("L", (bm.width, bm.rows), bytes(bm.buffer))
            glyph_img = glyph_img.point(lambda p: 255 if p >= 128 else 0)
            x = origin_x + round((pen_x + x_off) * scale / 64.0) + slot.bitmap_left
            y_top = round(y_off * scale / 64.0) + slot.bitmap_top
            top_above_baseline = y_top
            canvas.paste(glyph_img, (x, baseline - y_top))
        return canvas, top_above_baseline

    (gid0, adv0, xoff0, yoff0), (gid1, _, xoff1, yoff1) = shaped
    base_img, _ = render_mask(gid0, 0.0, xoff0, yoff0)
    mark_img, mark_top_px = render_mask(gid1, adv0, xoff1, yoff1)
    overlap_px = ImageChops.darker(base_img, mark_img).histogram()[255]
    mark_px = mark_img.histogram()[255]
    ascent_px = math.ceil(ascent * ppem / upem)
    assert mark_top_px <= ascent_px, (text, mark_top_px, ascent_px)
    return overlap_px, mark_px, mark_top_px


def check_combining_marks(font: TTFont, path: Path, style: str, cell: int) -> None:
    """Verify Latin combining mark ink (short & tall bases) and all 257 Bopomofo pairs."""
    cmap = font.getBestCmap()
    ascent = font["hhea"].ascent
    upem = font["head"].unitsPerEm
    marks = (0x0300, 0x0301, 0x0304, 0x0307, 0x030C)
    for codepoint in marks:
        glyph = cmap[codepoint]
        assert font["hmtx"][glyph][0] == 0, (style, hex(codepoint), font["hmtx"][glyph])

    # Verify short, uppercase, and ascender Latin bases followed by a second letter.
    triplet_cases = (
        "m\u0300n", "x\u0301b", "m\u0304n", "m\u0307n", "m\u030Cn",
        "M\u0300N", "H\u0301B", "M\u0304N", "H\u0307B", "M\u030CN",
        "h\u0300n", "f\u0301b", "b\u0304n", "d\u0307n", "k\u030Cn",
        "l\u0300n", "t\u0301n",
    )
    for text in triplet_cases:
        positioned = _positioned_ink(path, font, text)
        assert len(positioned) == 3, (style, text, positioned)
        (_, adv0, b0), (_, adv1, b1), (_, adv2, b2) = positioned
        assert (adv0, adv1, adv2) == (cell, 0, cell), (style, text, (adv0, adv1, adv2))
        assert b0 is not None and b1 is not None and b2 is not None, (style, text)
        mx0, my0, mx1, my1 = b1
        mark_center = (mx0 + mx1) / 2
        assert abs(mark_center - cell / 2) <= 5, (style, text, mark_center, b1)
        assert 0 <= mx0 and mx1 <= cell, (style, text, b1)
        assert mx1 < b2[0], (style, text, mx1, b2[0])
        assert my0 > b0[3], (style, text, my0, b0[3])
        assert my1 <= ascent, (style, text, my1, ascent)

    # Sweep all unprecomposed ASCII letters (A-Z, a-z) x all 5 above marks.
    swept = 0
    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz":
        for cp in marks:
            text = ch + chr(cp)
            positioned = _positioned_ink(path, font, text)
            if len(positioned) != 2:
                continue  # NFC-precomposed glyph
            swept += 1
            (_, adv0, b0), (_, adv1, b1) = positioned
            assert (adv0, adv1) == (cell, 0), (style, text, (adv0, adv1))
            assert b0 is not None and b1 is not None, (style, text)
            mx0, my0, mx1, my1 = b1
            assert 0 <= mx0 and mx1 <= cell, (style, text, b1)
            assert my0 > b0[3], (style, text, my0, b0[3])
            assert my1 <= ascent, (style, text, my1, ascent)
    assert swept == 208, (style, swept)

    # Confirm 0 pixel overlap and non-clipping at 250 ppem (FreeType alpha>=128).
    for text in (
        "M\u0300", "H\u0301", "h\u0300", "m\u0300", "x\u0301",
        "f\u0301", "M\u0304", "H\u0307", "M\u030C", "h\u030C",
    ):
        overlap_px, mark_px, _ = _raster_overlap_250(path, text, ascent, upem)
        assert mark_px > 0 and overlap_px == 0, (style, text, overlap_px, mark_px)

    # Confirm all 257 previously attached encoded Bopomofo pairs retain exact
    # positioned mark ink identical to untouched Noto source.
    source_path = SOURCES / f"NotoSansCJK-{style}.ttc"
    source = source_face(style)
    rev_source: dict[str, list[int]] = {}
    for cp, glyph in source.getBestCmap().items():
        rev_source.setdefault(glyph, []).append(cp)

    pair_count = 0
    for lookup_index in (0, 1):
        subtable = source["GPOS"].table.LookupList.Lookup[lookup_index].SubTable[0]
        for base_glyph in subtable.BaseCoverage.glyphs:
            for base_cp in rev_source.get(base_glyph, ()):
                for mark_glyph in subtable.MarkCoverage.glyphs:
                    for mark_cp in rev_source.get(mark_glyph, ()):
                        pair_count += 1
                        text = chr(base_cp) + chr(mark_cp)
                        src_pos = _positioned_ink(
                            source_path, source, text, face_index=FACE_INDEX, language="zh-tw"
                        )
                        fork_pos = _positioned_ink(
                            path, font, text, face_index=0, language="zh-tw"
                        )
                        assert len(src_pos) == 2 and len(fork_pos) == 2, (
                            style, text, src_pos, fork_pos
                        )
                        assert fork_pos[1][2] == src_pos[1][2], (
                            style, hex(base_cp), hex(mark_cp),
                            fork_pos[1][2], src_pos[1][2],
                        )
    assert pair_count == 257, (style, pair_count)


def check_cluster_shaping(path: Path, style: str, cell: int) -> None:
    for text, expected_cells in CLUSTER_CASES:
        for language in LANGUAGES:
            actual = sum(
                advance
                for _, advance, _, _ in shape(
                    path,
                    text,
                    language,
                    {"dlig": 1, "liga": 1, "calt": 1},
                    hb.BufferFlags.PRESERVE_DEFAULT_IGNORABLES,
                )
            )
            assert actual == expected_cells * cell, (
                style, language, text, actual, expected_cells * cell
            )


def shaped_matches_grid(path: Path, style: str, cell: int) -> None:
    for text in GRID_TEXT:
        expected = sum(oracle_cells(ord(char)) for char in text) * cell
        for language in LANGUAGES:
            actual = sum(
                advance
                for _, advance, _, _ in shape(
                    path,
                    text,
                    language,
                    {"dlig": 1, "liga": 1, "calt": 1},
                    hb.BufferFlags.PRESERVE_DEFAULT_IGNORABLES,
                )
            )
            assert actual == expected, (
                style, language, text, actual, expected
            )


def main() -> None:
    for style in ("Regular", "Bold"):
        path = face_path(style)
        font = TTFont(path, checkChecksums=2, lazy=False)
        cell = font["hmtx"][font.getBestCmap()[0x20]][0]
        check_identity(font, style, cell)
        check_cmap_coverage(font, style)
        check_width_contract(font, style, cell)
        check_geometry(font, path, style, cell)
        check_private_remaps(font, style)
        check_disabled_features(font, style)
        check_no_active_horizontal_gpos_advance(font, style)
        check_scalar_shaping(path, font, style, cell)
        check_variation_shaping(path, font, style, cell)
        check_combining_marks(font, path, style, cell)
        check_cluster_shaping(path, style, cell)
        shaped_matches_grid(path, style, cell)
        print(
            f"{style}: {len(POLICY)} reviewed; "
            f"0/1/2-cell cmap, UVS, combining marks, geometry, metadata and shaping PASS"
        )
    print("whole-font horizontal terminal contract: PASS")


if __name__ == "__main__":
    main()
