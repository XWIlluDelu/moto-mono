# MOTO MONO SC terminal-width audit

Generated from the retained upstream Noto Sans Mono CJK SC 2.004 source face
`sources/noto-cjk-2.004/NotoSansCJK-Regular.ttc` (face index 7) by
`audit_width_mismatches.py`.

## Method

- Font ASCII cell: **500 units**.
- Expected terminal widths reproduce Ghostty **v1.3.1** commit
  `332b2aefc6e72d363aa93ab6ecfc86eeeeb5ed28` and its pinned uucode **0.2.0** dependency
  `uucode-0.2.0-ZZjBPqZVVABQepOqZHR7vV_NcaN-wats0IB6o-Exj6m9`. The policy inputs are retained under
  `research/ghostty-v1.3.1-width-policy/` and verified against its manifest.
- UCD General_Category and East_Asian_Width come from Unicode
  **17.0.0**, not the host Python interpreter. Input digests:
  `DerivedEastAsianWidth-17.0.0.txt` `0b5523a2217cb318d20b329a05d31eec5af5686ba09d263b85bb75a28989a3a8` and
  `DerivedGeneralCategory-17.0.0.txt` `d62e5bab70ca74f099343f71224fa051cb1fdd61a1ab45c0488c44cfc0b6102e`, and the retained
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

- **1192** ordinary standalone code points have a potentially overflowing
  advance.
- **799** are the simple, high-confidence form: Ghostty allocates
  1 cell while the font advance is exactly 2 ASCII cells.
- **624** of those are East Asian Width Ambiguous.
- **21** of those are punctuation.

Category totals: `So`=530, `Ll`=158, `Lu`=151, `No`=136, `Sm`=96, `Lo`=52, `Nl`=24, `Po`=19, `Pd`=7, `Sk`=6, `Sc`=5, `Lm`=4, `Pi`=2, `Pf`=2.

EAW totals: `A`=785, `N`=352, `H`=51, `Na`=4.

## Frequent terminal/prose punctuation (10)

These are the strongest candidates for a future *optional* terminal-oriented
patch because they commonly occur in prose, logs, Markdown, and comments. Each
has the exact 1-cell Ghostty / 2-cell font mismatch. They still need visual
review: a good patch needs a narrow drawing, not merely a 500-unit advance.

| Code point | Character | Name | GC | EAW | Ghostty | Font |
|---|:---:|---|:---:|:---:|---:|---:|
| U+00B7 | · | MIDDLE DOT | Po | A | 1 | 2 cells (1000) |
| U+2010 | ‐ | HYPHEN | Pd | A | 1 | 2 cells (1000) |
| U+2018 | ‘ | LEFT SINGLE QUOTATION MARK | Pi | A | 1 | 2 cells (1000) |
| U+2019 | ’ | RIGHT SINGLE QUOTATION MARK | Pf | A | 1 | 2 cells (1000) |
| U+201C | “ | LEFT DOUBLE QUOTATION MARK | Pi | A | 1 | 2 cells (1000) |
| U+201D | ” | RIGHT DOUBLE QUOTATION MARK | Pf | A | 1 | 2 cells (1000) |
| U+2022 | • | BULLET | Po | A | 1 | 2 cells (1000) |
| U+2025 | ‥ | TWO DOT LEADER | Po | A | 1 | 2 cells (1000) |
| U+2026 | … | HORIZONTAL ELLIPSIS | Po | A | 1 | 2 cells (1000) |
| U+2027 | ‧ | HYPHENATION POINT | Po | A | 1 | 2 cells (1000) |

## Context-dependent typography (7)

These also have an exact mismatch. They may be worth narrowing for strict
terminal-grid consistency, but they have more plausible full-width CJK
editorial use. Do not include them without an explicit policy choice.

| Code point | Character | Name | GC | EAW | Ghostty | Font |
|---|:---:|---|:---:|:---:|---:|---:|
| U+2015 | ― | HORIZONTAL BAR | Pd | A | 1 | 2 cells (1000) |
| U+2016 | ‖ | DOUBLE VERTICAL LINE | Po | A | 1 | 2 cells (1000) |
| U+2020 | † | DAGGER | Po | A | 1 | 2 cells (1000) |
| U+2021 | ‡ | DOUBLE DAGGER | Po | A | 1 | 2 cells (1000) |
| U+2030 | ‰ | PER MILLE SIGN | Po | A | 1 | 2 cells (1000) |
| U+2035 | ‵ | REVERSED PRIME | Po | A | 1 | 2 cells (1000) |
| U+203B | ※ | REFERENCE MARK | Po | A | 1 | 2 cells (1000) |

## Specialist symbols (4)

These have the same metric conflict but are not ordinary prose punctuation.
`§`/`¶` are text symbols; `※` and the asterism forms have established
East-Asian full-width use. Treat them as individual opt-ins, not omissions.

| Code point | Character | Name | GC | EAW | Ghostty | Font |
|---|:---:|---|:---:|:---:|---:|---:|
| U+00A7 | § | SECTION SIGN | Po | A | 1 | 2 cells (1000) |
| U+00B6 | ¶ | PILCROW SIGN | Po | A | 1 | 2 cells (1000) |
| U+2042 | ⁂ | ASTERISM | Po | N | 1 | 2 cells (1000) |
| U+2051 | ⁑ | TWO ASTERISKS ALIGNED VERTICALLY | Po | N | 1 | 2 cells (1000) |

## Common BMP candidates (first 80)

This section makes the scope visible without claiming all characters should be
changed. It includes currency, mathematics, Greek/Latin extensions, technical
symbols, and assorted punctuation, many of which need their own terminal-font
design decision.

| Code point | Character | Name | GC | EAW | Ghostty | Font |
|---|:---:|---|:---:|:---:|---:|---:|
| U+00A7 | § | SECTION SIGN | Po | A | 1 | 2 cells (1000) |
| U+00B1 | ± | PLUS-MINUS SIGN | Sm | A | 1 | 2 cells (1000) |
| U+00B6 | ¶ | PILCROW SIGN | Po | A | 1 | 2 cells (1000) |
| U+00B7 | · | MIDDLE DOT | Po | A | 1 | 2 cells (1000) |
| U+00D7 | × | MULTIPLICATION SIGN | Sm | A | 1 | 2 cells (1000) |
| U+00F7 | ÷ | DIVISION SIGN | Sm | A | 1 | 2 cells (1000) |
| U+02C9 | ˉ | MODIFIER LETTER MACRON | Lm | A | 1 | 2 cells (1000) |
| U+2010 | ‐ | HYPHEN | Pd | A | 1 | 2 cells (1000) |
| U+2015 | ― | HORIZONTAL BAR | Pd | A | 1 | 2 cells (1000) |
| U+2016 | ‖ | DOUBLE VERTICAL LINE | Po | A | 1 | 2 cells (1000) |
| U+2018 | ‘ | LEFT SINGLE QUOTATION MARK | Pi | A | 1 | 2 cells (1000) |
| U+2019 | ’ | RIGHT SINGLE QUOTATION MARK | Pf | A | 1 | 2 cells (1000) |
| U+201C | “ | LEFT DOUBLE QUOTATION MARK | Pi | A | 1 | 2 cells (1000) |
| U+201D | ” | RIGHT DOUBLE QUOTATION MARK | Pf | A | 1 | 2 cells (1000) |
| U+2020 | † | DAGGER | Po | A | 1 | 2 cells (1000) |
| U+2021 | ‡ | DOUBLE DAGGER | Po | A | 1 | 2 cells (1000) |
| U+2022 | • | BULLET | Po | A | 1 | 2 cells (1000) |
| U+2025 | ‥ | TWO DOT LEADER | Po | A | 1 | 2 cells (1000) |
| U+2026 | … | HORIZONTAL ELLIPSIS | Po | A | 1 | 2 cells (1000) |
| U+2027 | ‧ | HYPHENATION POINT | Po | A | 1 | 2 cells (1000) |
| U+2030 | ‰ | PER MILLE SIGN | Po | A | 1 | 2 cells (1000) |
| U+2035 | ‵ | REVERSED PRIME | Po | A | 1 | 2 cells (1000) |
| U+203B | ※ | REFERENCE MARK | Po | A | 1 | 2 cells (1000) |
| U+2042 | ⁂ | ASTERISM | Po | N | 1 | 2 cells (1000) |
| U+2051 | ⁑ | TWO ASTERISKS ALIGNED VERTICALLY | Po | N | 1 | 2 cells (1000) |
| U+2100 | ℀ | ACCOUNT OF | So | N | 1 | 2 cells (1000) |
| U+2103 | ℃ | DEGREE CELSIUS | So | A | 1 | 2 cells (1000) |
| U+2105 | ℅ | CARE OF | So | A | 1 | 2 cells (1000) |
| U+2109 | ℉ | DEGREE FAHRENHEIT | So | A | 1 | 2 cells (1000) |
| U+210A | ℊ | SCRIPT SMALL G | Ll | N | 1 | 2 cells (1000) |
| U+210F | ℏ | PLANCK CONSTANT OVER TWO PI | Ll | N | 1 | 2 cells (1000) |
| U+2121 | ℡ | TELEPHONE SIGN | So | A | 1 | 2 cells (1000) |
| U+2126 | Ω | OHM SIGN | Lu | A | 1 | 2 cells (1000) |
| U+2127 | ℧ | INVERTED OHM SIGN | So | N | 1 | 2 cells (1000) |
| U+212B | Å | ANGSTROM SIGN | Lu | A | 1 | 2 cells (1000) |
| U+2135 | ℵ | ALEF SYMBOL | Lo | N | 1 | 2 cells (1000) |
| U+213B | ℻ | FACSIMILE SIGN | So | N | 1 | 2 cells (1000) |
| U+2160 | Ⅰ | ROMAN NUMERAL ONE | Nl | A | 1 | 2 cells (1000) |
| U+2161 | Ⅱ | ROMAN NUMERAL TWO | Nl | A | 1 | 2 cells (1000) |
| U+2162 | Ⅲ | ROMAN NUMERAL THREE | Nl | A | 1 | 2 cells (1000) |
| U+2163 | Ⅳ | ROMAN NUMERAL FOUR | Nl | A | 1 | 2 cells (1000) |
| U+2164 | Ⅴ | ROMAN NUMERAL FIVE | Nl | A | 1 | 2 cells (1000) |
| U+2165 | Ⅵ | ROMAN NUMERAL SIX | Nl | A | 1 | 2 cells (1000) |
| U+2166 | Ⅶ | ROMAN NUMERAL SEVEN | Nl | A | 1 | 2 cells (1000) |
| U+2167 | Ⅷ | ROMAN NUMERAL EIGHT | Nl | A | 1 | 2 cells (1000) |
| U+2168 | Ⅸ | ROMAN NUMERAL NINE | Nl | A | 1 | 2 cells (1000) |
| U+2169 | Ⅹ | ROMAN NUMERAL TEN | Nl | A | 1 | 2 cells (1000) |
| U+216A | Ⅺ | ROMAN NUMERAL ELEVEN | Nl | A | 1 | 2 cells (1000) |
| U+216B | Ⅻ | ROMAN NUMERAL TWELVE | Nl | A | 1 | 2 cells (1000) |
| U+2170 | ⅰ | SMALL ROMAN NUMERAL ONE | Nl | A | 1 | 2 cells (1000) |
| U+2171 | ⅱ | SMALL ROMAN NUMERAL TWO | Nl | A | 1 | 2 cells (1000) |
| U+2172 | ⅲ | SMALL ROMAN NUMERAL THREE | Nl | A | 1 | 2 cells (1000) |
| U+2173 | ⅳ | SMALL ROMAN NUMERAL FOUR | Nl | A | 1 | 2 cells (1000) |
| U+2174 | ⅴ | SMALL ROMAN NUMERAL FIVE | Nl | A | 1 | 2 cells (1000) |
| U+2175 | ⅵ | SMALL ROMAN NUMERAL SIX | Nl | A | 1 | 2 cells (1000) |
| U+2176 | ⅶ | SMALL ROMAN NUMERAL SEVEN | Nl | A | 1 | 2 cells (1000) |
| U+2177 | ⅷ | SMALL ROMAN NUMERAL EIGHT | Nl | A | 1 | 2 cells (1000) |
| U+2178 | ⅸ | SMALL ROMAN NUMERAL NINE | Nl | A | 1 | 2 cells (1000) |
| U+2179 | ⅹ | SMALL ROMAN NUMERAL TEN | Nl | A | 1 | 2 cells (1000) |
| U+217A | ⅺ | SMALL ROMAN NUMERAL ELEVEN | Nl | N | 1 | 2 cells (1000) |
| U+217B | ⅻ | SMALL ROMAN NUMERAL TWELVE | Nl | N | 1 | 2 cells (1000) |
| U+2190 | ← | LEFTWARDS ARROW | Sm | A | 1 | 2 cells (1000) |
| U+2191 | ↑ | UPWARDS ARROW | Sm | A | 1 | 2 cells (1000) |
| U+2192 | → | RIGHTWARDS ARROW | Sm | A | 1 | 2 cells (1000) |
| U+2193 | ↓ | DOWNWARDS ARROW | Sm | A | 1 | 2 cells (1000) |
| U+2194 | ↔ | LEFT RIGHT ARROW | Sm | A | 1 | 2 cells (1000) |
| U+2195 | ↕ | UP DOWN ARROW | So | A | 1 | 2 cells (1000) |
| U+2196 | ↖ | NORTH WEST ARROW | So | A | 1 | 2 cells (1000) |
| U+2197 | ↗ | NORTH EAST ARROW | So | A | 1 | 2 cells (1000) |
| U+2198 | ↘ | SOUTH EAST ARROW | So | A | 1 | 2 cells (1000) |
| U+2199 | ↙ | SOUTH WEST ARROW | So | A | 1 | 2 cells (1000) |
| U+21B8 | ↸ | NORTH WEST ARROW TO LONG BAR | So | A | 1 | 2 cells (1000) |
| U+21B9 | ↹ | LEFTWARDS ARROW TO BAR OVER RIGHTWARDS ARROW TO BAR | So | A | 1 | 2 cells (1000) |
| U+21C4 | ⇄ | RIGHTWARDS ARROW OVER LEFTWARDS ARROW | So | N | 1 | 2 cells (1000) |
| U+21C5 | ⇅ | UPWARDS ARROW LEFTWARDS OF DOWNWARDS ARROW | So | N | 1 | 2 cells (1000) |
| U+21C6 | ⇆ | LEFTWARDS ARROW OVER RIGHTWARDS ARROW | So | N | 1 | 2 cells (1000) |
| U+21CB | ⇋ | LEFTWARDS HARPOON OVER RIGHTWARDS HARPOON | So | N | 1 | 2 cells (1000) |
| U+21CC | ⇌ | RIGHTWARDS HARPOON OVER LEFTWARDS HARPOON | So | N | 1 | 2 cells (1000) |
| U+21D0 | ⇐ | LEFTWARDS DOUBLE ARROW | So | N | 1 | 2 cells (1000) |
| U+21D2 | ⇒ | RIGHTWARDS DOUBLE ARROW | Sm | A | 1 | 2 cells (1000) |

## Full machine-readable inventory

See [`width-mismatches.tsv`](width-mismatches.tsv) for all 1192 rows.
