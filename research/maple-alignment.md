# Maple alignment evidence

Maple Mono NF CN Regular was inspected as an external comparison input. Its
local path is intentionally not recorded; reproduce this evidence by supplying
a font with the following identity to `--maple-font`.

| Field | Recorded value |
|---|---|
| SHA-256 | `8b4f149beaead3eac78ffb84adf31513ebf06fe6dbc6e181ccd9debad3c70f1a` |
| Family | `Maple Mono NF CN` |
| Subfamily | `Regular` |
| Version | `Version 7.900` |
| PostScript name | `MapleMono-NF-CN-Regular` |
| Units per em | 1000 |
| Glyph count | 33637 |

## Method

The candidate list is `tools/symbol_policy.py`; this report never introduces a
code point of its own. Widths are **ink**, not advance, in Noto font units
where the terminal cell is **500**. Maple's cell is **600** units,
so its ink is scaled by 500/600 to be read against the same cell.
`Noto ink` is the unpatched two-cell source drawing, `Fork ink` is what
`tools/build_terminal_symbols.py` produced, and the two should be read as the
before and after of the same decision.

## Rule for future patches

- A covered Maple character with one-cell ink is evidence that a one-cell
  terminal form is a reasonable design direction.
- A Maple two-cell form or missing glyph is **not** evidence for automatic
  narrowing. Decide the target policy first, then inspect Noto's existing
  alternate/source geometry and choose any scale or translation explicitly.
- 9 of the 68 patched code points are not covered by
  Maple. Each carries an explicit rationale in `tools/symbol_policy.py`; Maple
  is comparison evidence, never the policy authority.
- No code point enters the builder without a rendered-grid acceptance check;
  see `evidence/symbol-grid/`.

## Curly quotes (4)

| Code point | Char | Name | Strategy | Noto ink | Fork ink | Maple ink |
|---|:---:|---|---|---:|---:|---:|
| U+2018 | ‘ | LEFT SINGLE QUOTATION MARK | `place` | 147 | 145 | 137 |
| U+2019 | ’ | RIGHT SINGLE QUOTATION MARK | `place` | 147 | 145 | 137 |
| U+201C | “ | LEFT DOUBLE QUOTATION MARK | `place` | 339 | 342 | 318 |
| U+201D | ” | RIGHT DOUBLE QUOTATION MARK | `place` | 339 | 341 | 320 |

## Frequent punctuation (7)

| Code point | Char | Name | Strategy | Noto ink | Fork ink | Maple ink |
|---|:---:|---|---|---:|---:|---:|
| U+00B7 | · | MIDDLE DOT | `fit` | 212 | 132 | 142 |
| U+2027 | ‧ | HYPHENATION POINT | `fit` | 212 | 132 | 142 |
| U+2022 | • | BULLET | `fit` | 212 | 250 | 200 |
| U+2010 | ‐ | HYPHEN | `fit` | 250 | 286 | 375 |
| U+2025 | ‥ | TWO DOT LEADER | `dots` | 632 | 400 | not covered |
| U+2026 | … | HORIZONTAL ELLIPSIS | `dots` | 798 | 402 | 400 |
| U+2014 | — | EM DASH | `compress` | 801 | 500 | 517 |

## Signs and units (5)

| Code point | Char | Name | Strategy | Noto ink | Fork ink | Maple ink |
|---|:---:|---|---|---:|---:|---:|
| U+00B1 | ± | PLUS-MINUS SIGN | `fit` | 730 | 460 | 392 |
| U+00D7 | × | MULTIPLICATION SIGN | `fit` | 644 | 460 | 328 |
| U+00F7 | ÷ | DIVISION SIGN | `fit` | 726 | 460 | 383 |
| U+2103 | ℃ | DEGREE CELSIUS | `compress` | 911 | 460 | 482 |
| U+2109 | ℉ | DEGREE FAHRENHEIT | `compress` | 849 | 460 | 471 |

## Text marks (8)

| Code point | Char | Name | Strategy | Noto ink | Fork ink | Maple ink |
|---|:---:|---|---|---:|---:|---:|
| U+00A7 | § | SECTION SIGN | `fit` | 465 | 460 | 365 |
| U+00B6 | ¶ | PILCROW SIGN | `fit` | 448 | 448 | 367 |
| U+2016 | ‖ | DOUBLE VERTICAL LINE | `fit` | 192 | 192 | 292 |
| U+2020 | † | DAGGER | `fit` | 478 | 460 | 367 |
| U+2021 | ‡ | DOUBLE DAGGER | `fit` | 478 | 460 | 367 |
| U+2030 | ‰ | PER MILLE SIGN | `compress` | 932 | 460 | 517 |
| U+203B | ※ | REFERENCE MARK | `fit` | 720 | 460 | not covered |
| U+2713 | ✓ | CHECK MARK | `fit` | 688 | 460 | 439 |

## Arrows (9)

| Code point | Char | Name | Strategy | Noto ink | Fork ink | Maple ink |
|---|:---:|---|---|---:|---:|---:|
| U+2190 | ← | LEFTWARDS ARROW | `compress` | 925 | 460 | 475 |
| U+2192 | → | RIGHTWARDS ARROW | `compress` | 925 | 460 | 475 |
| U+2194 | ↔ | LEFT RIGHT ARROW | `compress` | 930 | 460 | 633 |
| U+21D0 | ⇐ | LEFTWARDS DOUBLE ARROW | `compress` | 936 | 460 | 500 |
| U+21D2 | ⇒ | RIGHTWARDS DOUBLE ARROW | `compress` | 936 | 460 | 500 |
| U+21D4 | ⇔ | LEFT RIGHT DOUBLE ARROW | `compress` | 952 | 460 | 633 |
| U+2191 | ↑ | UPWARDS ARROW | `fit` | 466 | 460 | 433 |
| U+2193 | ↓ | DOWNWARDS ARROW | `fit` | 466 | 460 | 433 |
| U+2195 | ↕ | UP DOWN ARROW | `fit` | 466 | 460 | 433 |

## Mathematics (25)

| Code point | Char | Name | Strategy | Noto ink | Fork ink | Maple ink |
|---|:---:|---|---|---:|---:|---:|
| U+2248 | ≈ | ALMOST EQUAL TO | `compress` | 745 | 460 | 383 |
| U+2260 | ≠ | NOT EQUAL TO | `compress` | 726 | 460 | 375 |
| U+2261 | ≡ | IDENTICAL TO | `compress` | 726 | 460 | not covered |
| U+2264 | ≤ | LESS-THAN OR EQUAL TO | `fit` | 773 | 460 | 375 |
| U+2265 | ≥ | GREATER-THAN OR EQUAL TO | `fit` | 773 | 460 | 375 |
| U+226A | ≪ | MUCH LESS-THAN | `fit` | 891 | 460 | not covered |
| U+226B | ≫ | MUCH GREATER-THAN | `fit` | 891 | 460 | not covered |
| U+2208 | ∈ | ELEMENT OF | `compress` | 748 | 460 | 448 |
| U+2282 | ⊂ | SUBSET OF | `compress` | 748 | 460 | 446 |
| U+2283 | ⊃ | SUPERSET OF | `compress` | 748 | 460 | 446 |
| U+2229 | ∩ | INTERSECTION | `compress` | 644 | 460 | 400 |
| U+222A | ∪ | UNION | `compress` | 644 | 460 | 400 |
| U+2200 | ∀ | FOR ALL | `compress` | 774 | 460 | 414 |
| U+2203 | ∃ | THERE EXISTS | `compress` | 604 | 460 | 350 |
| U+2220 | ∠ | ANGLE | `compress` | 777 | 460 | not covered |
| U+2211 | ∑ | N-ARY SUMMATION | `compress` | 598 | 460 | 404 |
| U+222B | ∫ | INTEGRAL | `compress` | 368 | 368 | 446 |
| U+221A | √ | SQUARE ROOT | `compress` | 966 | 460 | 418 |
| U+221E | ∞ | INFINITY | `compress` | 931 | 460 | 445 |
| U+2227 | ∧ | LOGICAL AND | `fit` | 774 | 460 | 418 |
| U+2228 | ∨ | LOGICAL OR | `fit` | 774 | 460 | 418 |
| U+00AC | ¬ | NOT SIGN | `compress` | 480 | 460 | 333 |
| U+2234 | ∴ | THEREFORE | `fit` | 674 | 460 | 475 |
| U+2235 | ∵ | BECAUSE | `fit` | 674 | 460 | 475 |
| U+221D | ∝ | PROPORTIONAL TO | `compress` | 818 | 460 | not covered |

## Geometric shapes (10)

| Code point | Char | Name | Strategy | Noto ink | Fork ink | Maple ink |
|---|:---:|---|---|---:|---:|---:|
| U+25CF | ● | BLACK CIRCLE | `fit` | 900 | 460 | 517 |
| U+25CB | ○ | WHITE CIRCLE | `fit` | 900 | 460 | 517 |
| U+25A0 | ■ | BLACK SQUARE | `fit` | 800 | 460 | 500 |
| U+25A1 | □ | WHITE SQUARE | `fit` | 800 | 460 | 500 |
| U+25B2 | ▲ | BLACK UP-POINTING TRIANGLE | `fit` | 940 | 460 | 517 |
| U+25B3 | △ | WHITE UP-POINTING TRIANGLE | `fit` | 940 | 460 | 517 |
| U+25C6 | ◆ | BLACK DIAMOND | `fit` | 976 | 460 | 517 |
| U+25C7 | ◇ | WHITE DIAMOND | `fit` | 976 | 460 | 517 |
| U+2605 | ★ | BLACK STAR | `fit` | 924 | 460 | not covered |
| U+2606 | ☆ | WHITE STAR | `fit` | 926 | 460 | not covered |

## Deliberately not patched (0)

These overflow one cell in Noto and stay that way on purpose, so a later review
inherits the reason rather than the omission.

| Code point | Char | Name | Maple ink | Reason |
|---|:---:|---|---:|---|
