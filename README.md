# MOTO MONO SC

**MOTO MONO SC 1.0.0** adapts **Noto Sans Mono CJK SC 2.004** for mixed
Simplified Chinese and code in terminals following Ghostty 1.3.1's Unicode 17
width policy. It keeps Noto's 44,810-code-point coverage while fixing two-cell
symbol collisions, covered `U+FE0E`/`U+FE0F` variation widths, and misplaced
Latin combining accents on both lowercase and tall letters. It ships as
Regular (400) and Bold (700) OpenType fonts.

## Download and install

Download the `v1.0.0` release payload (`MOTOMonoSC-Regular.otf`,
`MOTOMonoSC-Bold.otf`, `SHA256SUMS`, `LICENSE-OFL-1.1.txt`, `NOTICE.md`) from
the [GitHub Release (`v1.0.0`)](https://github.com/XWIlluDelu/moto-mono/releases/tag/v1.0.0),
or use the version-pinned direct release links:

- [MOTOMonoSC-Regular.otf](https://github.com/XWIlluDelu/moto-mono/releases/download/v1.0.0/MOTOMonoSC-Regular.otf)
- [MOTOMonoSC-Bold.otf](https://github.com/XWIlluDelu/moto-mono/releases/download/v1.0.0/MOTOMonoSC-Bold.otf)
- [SHA256SUMS](https://github.com/XWIlluDelu/moto-mono/releases/download/v1.0.0/SHA256SUMS) (verify with `sha256sum -c SHA256SUMS`)

On Linux (Fontconfig), run from the directory containing the downloaded `.otf`
files:

```sh
mkdir -p ~/.local/share/fonts/MOTO-MONO-SC
cp ./MOTOMonoSC-*.otf ~/.local/share/fonts/MOTO-MONO-SC/
fc-cache -f ~/.local/share/fonts/MOTO-MONO-SC
```

If installing from a local repository checkout, run `cd artifacts/terminal-symbols` first.

Select the family in Ghostty and start a new Ghostty process:

```ini
font-family = "MOTO MONO SC"
```

> **Upgrading from an older quote-only build (`2.004+motomono.1`):** if old
> `MOTOMonoSC-*.otf` files exist in another font directory, delete them and
> re-run `fc-cache -f`. Both builds share the same family and PostScript names,
> and Fontconfig prefers the older build's higher `head.fontRevision` (`2.004`
> vs. `1.000`) when both are present.

## Supported widths and scope

Every horizontal OpenType `hmtx` advance is `0`, `500`, or `1000` units
(CFF1 charstring widths can differ in PostScript contexts):

| Width | Advance (`hmtx`) | Examples |
|---|---:|---|
| 0 cells | `0` | Latin combining marks over short and tall bases (`m̀ x́ M̀ H́ h̀`) |
| 1 cell | `500` | ASCII, curly quotes (`‘’ “”`), punctuation/math/arrows (`— … → ≤ ✓`), 10 default-wide + `U+FE0E` (`⚽︎ 〰︎ ㊗︎`) |
| 2 cells | `1000` | CJK ideographs & full-width punctuation (`中 。 ，`), bare & `U+FE0F` emoji forms (`⚽ ⚽️ 〰️`) |

Horizontal terminal layout only: inherited vertical `vert`/`vrt2` is untouched,
uncovered emoji stays fallback-owned, and general multi-scalar grapheme
ligatures (such as uncomposed double Hangul Choseong `ᄀᄀ`) are out of scope.

- **Observations:** [`tools/verify_terminal_symbols.py`](tools/verify_terminal_symbols.py)
  independently checks `hmtx` advances, cmap/UVS, FreeType geometry/rasterization
  (250 ppem non-overlap and non-clipping), HarfBuzz shaping across 8 languages,
  and all 257 attached Bopomofo pairs. Live Linux Ghostty 1.4.0 cursor probing
  confirmed 1 cell for curly quotes and the 10 covered default-wide `U+FE0E`
  sequences and 2 cells for `中` and `。`; Ghostty 1.3.1 widths were checked
  against the pinned tables in [`research/ghostty-v1.3.1-width-policy/`](research/ghostty-v1.3.1-width-policy/)
  (no Ghostty 1.3.1 binary or Windows/macOS font-selection test was run).
- **Details:** [`docdoki/`](docdoki/) (design contracts & rationale),
  [`tools/symbol_policy.py`](tools/symbol_policy.py) (68 reviewed symbols),
  [`research/`](research/) (width audit & Maple comparison),
  [`evidence/symbol-grid/`](evidence/symbol-grid/) (rendered witnesses).

## Verify or rebuild

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
(cd sources && sha256sum -c SHA256SUMS)
(cd research/ghostty-v1.3.1-width-policy && sha256sum -c SHA256SUMS)
(cd artifacts/terminal-symbols && sha256sum -c SHA256SUMS)
.venv/bin/python tools/verify_terminal_symbols.py   # rebuild: tools/build_terminal_symbols.py
```

## License and notices

Font Software under **SIL Open Font License 1.1** ([`LICENSE-OFL-1.1.txt`](LICENSE-OFL-1.1.txt)).
Modified version of Noto Sans Mono CJK SC 2.004 retaining Adobe copyright and
designer credits; not affiliated with or endorsed by Adobe or Google. See
[`NOTICE.md`](NOTICE.md) for full attribution and research-input notices.
