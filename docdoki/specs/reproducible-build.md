---
purpose: Retained Noto CJK 2.004 inputs, OFL licensing, builders, hashes, rendered evidence, and archived experiments support independently reproducible font artifacts.
covers:
  - sources/**
  - tools/**
  - research/**
  - artifacts/**
  - evidence/**
  - history/**
  - requirements.txt
  - LICENSE-OFL-1.1.txt
---

# Reproducible build

## Goal

Ensure that a future maintainer can rebuild and verify both released fonts
without relying on the system-installed derivative or conversation history.

## Checks

- `sources/noto-cjk-2.004/` contains the original Regular and Bold TTC inputs,
  while `sources/SHA256SUMS` records their relative paths; verify from
  `sources/` with `sha256sum -c SHA256SUMS`.
- The OFL license is retained at `LICENSE-OFL-1.1.txt`, and `requirements.txt`
  pins every Python dependency the builders, verifiers, and renderer use.
- `tools/build_quote_only.py` produces the quote-only artifacts and
  `tools/build_terminal_symbols.py` produces the terminal fork. Both preserve
  the source timestamp, so a rebuild from retained inputs is byte-identical.
- `artifacts/quote-only/SHA256SUMS` and
  `artifacts/terminal-symbols/SHA256SUMS` identify the released artifacts;
  `evidence/*/SHA256SUMS` identify the retained review renders.
- `research/ghostty-v1.3.1-width-policy/` retains hashed Ghostty v1.3.1,
  uucode 0.2.0, and Unicode 17 policy inputs. `research/audit_width_mismatches.py`
  owns that model and exposes it through `ghostty_width_model()`, so the audit
  and `tools/render_cell_grid.py` cannot disagree about what a terminal
  allocates.
- Experimental broader patches are retained under `history/`, have historical
  artifact manifests, and do not define an active release. v3 has a
  self-contained reconstruction-and-shaping verifier; v2 can reconstruct its
  manifest bytes from retained inputs but has no retained visual-review evidence.
- `tools/verify_quote_only.py` witnesses quote-only structural and shaping
  invariants; `tools/verify_terminal_symbols.py` does the same for the fork
  through FreeType, HarfBuzz, and the unpatched source face;
  `tools/verify_experimental_v3.py` reconstitutes the retained v3 experiment and
  verifies its historical shaping cases; the paired
  `verify_browser_halt_diagnostic.py` and `capture_browser_halt_diagnostic.py`
  tools reproduce the separate Source Han browser diagnostic structurally and
  through an isolated Edge A/B layout run.

## Non-goals

- The project does not distribute or overwrite Debian's package-managed Noto
  files, and it does not install its own artifacts into a font directory.
