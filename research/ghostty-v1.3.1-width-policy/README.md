# Ghostty v1.3.1 width-policy inputs

This directory retains the minimal source and Unicode data used to model
the standalone-width screening policy in `research/audit_width_mismatches.py`.
It is evidence for the terminal-font research policy, not a Ghostty fork.

## Provenance

| Input | Pinned source |
|---|---|
| Ghostty policy | `ghostty-org/ghostty` tag `v1.3.1`, commit `332b2aefc6e72d363aa93ab6ecfc86eeeeb5ed28` |
| Ghostty width adapter | `src/build/uucode_config.zig` |
| uucode dependency | version `0.2.0`, Zig package hash `uucode-0.2.0-ZZjBPqZVVABQepOqZHR7vV_NcaN-wats0IB6o-Exj6m9` |
| uucode width policy | `src/x/config_x/wcwidth.zig` |
| Unicode data | Unicode 17.0.0 `DerivedEastAsianWidth`, `DerivedGeneralCategory`, `DerivedCoreProperties`, `GraphemeBreakProperty`, `UnicodeData`, and `emoji-variation-sequences` |

`SHA256SUMS` covers the nine upstream policy inputs plus the derived
`scalar-widths-17.0.bin` golden oracle consumed by the independent release
verifier.
The audit also locks the upstream Noto Sans Mono CJK SC 2.004 source inventory's
aggregate counts and selected quote/CJK/punctuation invariants, so a policy-data
change fails rather than silently rewriting the report. The copied Ghostty and
uucode source is MIT-licensed; the Unicode data is covered by the retained
Unicode data license.

## Model boundary

The audit concerns ordinary printable standalone code points. It excludes
mark, control/format, separator, and zero-width/default-ignorable code points
before width screening. The complete Ghostty grapheme engine has broader
behavior; do not use this compact model as a claim about arbitrary grapheme
clusters.
