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
RELEASE_VERSION = "0.800"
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
    if selector == 0xFE0F and codepoint in oracle_emoji_bases():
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
) -> list[tuple[int, int, int, int]]:
    font = _shaper(path)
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
    assert font["name"].getDebugName(1) == "MOTO MONO SC"
    assert font["name"].getDebugName(2) == style
    assert font["name"].getDebugName(4) == f"MOTO MONO SC {style}"
    assert font["name"].getDebugName(6) == postscript_name
    assert font["name"].getDebugName(5).startswith(
        f"Version {RELEASE_VERSION};"
    )
    assert math.isclose(font["head"].fontRevision, 0.8, abs_tol=1e-4)
    assert font["OS/2"].achVendID == "    "
    assert font["maxp"].numGlyphs == 65535

    cff = font["CFF "].cff
    top = cff.topDictIndex[0]
    assert cff.fontNames == [postscript_name], cff.fontNames
    assert top.FamilyName == "MOTO MONO SC", top.FamilyName
    assert top.FullName == f"MOTO MONO SC {style}", top.FullName
    assert math.isclose(top.CIDFontVersion, 0.8, abs_tol=1e-6)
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
    assert {codepoint for codepoint, _ in uvs[0xFE0E]} == set(covered_bases)
    assert {codepoint for codepoint, _ in uvs[0xFE0F]} == set(covered_bases)
    assert all(glyph is None for _, glyph in uvs[0xFE0E])
    for codepoint, glyph in uvs[0xFE0F]:
        if oracle_cells(codepoint) == 1:
            assert glyph is not None, hex(codepoint)
            assert font["hmtx"][glyph][0] == 2 * font["hmtx"][fork_cmap[0x20]][0]
        else:
            assert oracle_cells(codepoint) == 2, hex(codepoint)
            assert glyph is None, hex(codepoint)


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
    assert destinations.isdisjoint(source_layout), (
        style, sorted(destinations & source_layout)[:8]
    )
    assert destinations.isdisjoint(fork_layout), (
        style, sorted(destinations & fork_layout)[:8]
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
    for selector, entries in variation_table(font).uvsDict.items():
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
        check_cluster_shaping(path, style, cell)
        shaped_matches_grid(path, style, cell)
        print(
            f"{style}: {len(POLICY)} reviewed; "
            f"0/1/2-cell cmap, UVS, geometry, metadata and shaping PASS"
        )
    print("whole-font horizontal terminal contract: PASS")


if __name__ == "__main__":
    main()
