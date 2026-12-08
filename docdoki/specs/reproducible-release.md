---
purpose: Release 1.0.0 is reproducible from retained Noto TTCs and hashed Ghostty/Unicode policy inputs, with a single published binary set, independent verification, visual evidence, licensing, and pinned Python dependencies.
covers:
  - sources/**
  - research/ghostty-v1.3.1-width-policy/**
  - research/maple-alignment.md
  - tools/**
  - artifacts/**
  - evidence/**
  - requirements.txt
  - LICENSE-OFL-1.1.txt
  - NOTICE.md
---

# Reproducible release

## Goal

Allow a future maintainer to rebuild, audit, and redistribute the supported
1.0.0 terminal-symbol release without relying on a system-installed font,
superseded duplicate font binaries, or an untracked research workspace.

## Checks

- `sources/SHA256SUMS` authenticates the two Noto Sans Mono CJK SC 2.004 TTC
  inputs; the root OFL license and notice state their derivative status.
- `research/ghostty-v1.3.1-width-policy/` retains the minimal Ghostty/uucode and
  Unicode 17 inputs needed by the width model, their licenses, provenance, and
  SHA-256 manifest.
- `research/audit_width_mismatches.py` audits the retained upstream Noto TTC
  directly without depending on superseded quote-only artifacts.
- `requirements.txt` pins only the runtime dependencies needed for builds,
  structural checks, shaping, FreeType checks, and rendered evidence.
- `artifacts/terminal-symbols/` is the sole binary distribution directory under
  `artifacts/`, with consistent `1.000` metadata (`head.fontRevision`,
  `CIDFontVersion`, `name` IDs 3 and 5) and `SHA256SUMS`.
- `evidence/symbol-grid/SHA256SUMS` authenticates visual witnesses.
- A clean rebuild with `tools/build_terminal_symbols.py` is byte-identical, and
  `tools/verify_terminal_symbols.py` is an independent acceptance witness.

## Non-goals

- Superseded quote-only (`2.004+motomono.1`), punctuation, and browser
  experiments are not supported releases and are absent from this archive to
  prevent duplicate distribution and Fontconfig version-precedence conflicts.
- Semantic version is not inflated merely to overtake Noto's upstream `2.004`;
  README documents removing any previously installed quote-only files instead.
- The project does not install artifacts or overwrite a package-managed font.
