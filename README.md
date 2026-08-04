# MOTO MONO SC

MOTO MONO SC is a terminal-oriented derivative of **Noto Sans Mono CJK SC
2.004**. Release **0.800 (`.8`)** preserves Noto's CJK coverage while replacing
proportional horizontal metrics with a whole-font terminal contract for
Ghostty's Unicode 17 width policy.

The current release is self-contained: it includes the input fonts, pinned
width-policy evidence, builder, independent verifier, visual witnesses, and
published binaries. Historical experiments that do not constrain this release
are deliberately not retained.

## Install

Install Regular and Bold into the user font directory, refresh the cache, and
select the independent family name in Ghostty:

```sh
mkdir -p ~/.local/share/fonts/MOTO-MONO-SC
cp artifacts/terminal-symbols/MOTOMonoSC-*.otf ~/.local/share/fonts/MOTO-MONO-SC/
fc-cache -f ~/.local/share/fonts/MOTO-MONO-SC
```

```ini
font-family = "MOTO MONO SC"
```

Start a new Ghostty process after replacing an already-loaded font file.

## Width contract

The ASCII cell is 500 font units. Every horizontal glyph advance is exactly
one of three tiers:

- **0 units** for Ghostty zero-width mappings and layout-only glyphs;
- **500 units** for one terminal cell;
- **1000 units** for two terminal cells, including CJK ideographs and explicit
  full-width punctuation.

The release keeps all source cmap mappings and variation sequences, splits
shared source glyphs when their mapped code points require incompatible widths,
and makes horizontal width-changing OpenType features no-ops. It is a
**horizontal terminal** font: inherited vertical layout is outside this
contract, and uncovered emoji remains fallback-owned.

## Verify or rebuild

Create an isolated environment, verify all retained inputs, and run the
independent acceptance check:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
(cd sources && sha256sum -c SHA256SUMS)
(cd research/ghostty-v1.3.1-width-policy && sha256sum -c SHA256SUMS)
(cd artifacts/terminal-symbols && sha256sum -c SHA256SUMS)
.venv/bin/python tools/verify_terminal_symbols.py
```

Rebuilding uses only the retained source fonts and policy inputs. It rewrites
the release artifacts, so run it only in a clean checkout or inspect the diff
before keeping a rebuilt result:

```sh
.venv/bin/python tools/build_terminal_symbols.py
.venv/bin/python tools/verify_terminal_symbols.py
```

`docdoki/` contains the maintained contract and design rationale. The
`research/` directory records the pinned Ghostty/Unicode policy inputs and the
explicit Maple comparison; `evidence/` contains checksumed visual witnesses.

## Included fonts

| File | SHA-256 |
|---|---|
| `artifacts/terminal-symbols/MOTOMonoSC-Regular.otf` | `fb801c999825e19d23ca2a27ee278f76c3c6266e013aefae063251938342b00b` |
| `artifacts/terminal-symbols/MOTOMonoSC-Bold.otf` | `64b3563c84184e3e625bdf1015d97b777c61d9a88b714a2c34b6d205993f84fc` |

## License and notices

The fonts are Font Software under the **SIL Open Font License 1.1**; see
[`LICENSE-OFL-1.1.txt`](LICENSE-OFL-1.1.txt). They are a modified version of
Noto Sans Mono CJK SC 2.004 and retain the upstream Adobe copyright and
designer credits. MOTO MONO SC is an independent font name; this project is not
affiliated with or endorsed by Adobe or Google. See [`NOTICE.md`](NOTICE.md)
for attribution and third-party research-input notices.
