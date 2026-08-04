# Quote grid review evidence

These screenshots are manually reviewed Ghostty diagnostic captures from the
quote-only investigation. `SHA256SUMS` identifies the exact captured files.

- `quote-only-grid.png` shows the quote-only Noto terminal test grid with
  `“甲”|乙`, `‘甲’|乙`, Chinese punctuation, and full-width controls.
- `refined-single-quote-grid.png` shows the later optical placement check for
  the right-shifted U+2018 opening single quote.

They are visual evidence, not a substitute for the repeatable structural and
HarfBuzz checks in `tools/verify_quote_only.py`.
