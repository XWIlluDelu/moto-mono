---
purpose: Release 0.800 is reproducible from retained Noto TTCs and hashed Ghostty/Unicode policy inputs, with independently checked binaries, visual evidence, licensing, and pinned Python dependencies.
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
0.800 terminal-symbol release without relying on a system-installed font or
untracked research workspace.

## Checks

- `sources/SHA256SUMS` authenticates the two Noto Sans Mono CJK SC 2.004 TTC
  inputs; the root OFL license and notice state their derivative status.
- `research/ghostty-v1.3.1-width-policy/` retains the minimal Ghostty/uucode and
  Unicode 17 inputs needed by the width model, their licenses, provenance, and
  SHA-256 manifest.
- `requirements.txt` pins the runtime dependencies for builds, structural
  checks, shaping, FreeType checks, and rendered evidence.
- `artifacts/terminal-symbols/SHA256SUMS` identifies the supported binaries;
  `evidence/*/SHA256SUMS` authenticates visual witnesses.
- A clean rebuild with `tools/build_terminal_symbols.py` is byte-identical, and
  `tools/verify_terminal_symbols.py` is an independent acceptance witness.

## Non-goals

- Superseded quote-only, punctuation, and browser experiments are not supported
  releases and are intentionally absent from this archive.
- The project does not install artifacts or overwrite a package-managed font.
