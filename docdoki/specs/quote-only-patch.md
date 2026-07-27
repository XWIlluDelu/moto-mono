---
purpose: Quote-only MOTO MONO SC release derived from Noto Sans Mono CJK SC 2.004, with one-cell curly quotes and protected two-cell Chinese punctuation.
covers:
  - tools/build_quote_only.py
  - sources/noto-cjk-2.004/**
  - artifacts/quote-only/**
---

# Quote-only patch

## Goal

Provide the approved terminal fix for U+2018, U+2019, U+201C, and U+201D
without changing other Unicode punctuation policies.

## Checks

- The build maps only the four curly-quote code points to Noto's existing
  `pwid` alternates and gives each alternate exactly one ASCII terminal-cell
  advance.
- The U+2018 outline is shifted by 197 font units to the right-side placement
  of Noto's narrow opening double quote; U+2019, U+201C, and U+201D retain
  their existing narrow alternate outlines.
- U+3002, U+FF0C, U+FF1A, U+300C, U+300D, and U+4E2D retain two ASCII-cell
  advances.
- The output family is `MOTO MONO SC`, not a package-managed or reserved
  Noto family name.

## Non-goals

- This release does not alter ellipses, bullets, hyphens, mathematical symbols,
  arrows, specialist symbols, or Ghostty's Unicode-width policy.
