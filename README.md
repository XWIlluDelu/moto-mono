# MOTO MONO SC

MOTO MONO SC is a terminal-oriented modified version of **Noto Sans Mono CJK
SC 2.004**. Release **0.800 (`.8`)** keeps Noto's CJK coverage while replacing
its proportional horizontal metrics with a whole-font terminal contract.

The default horizontal face now has exactly three advance tiers:

- **0 units** for Ghostty zero-width mappings and combining components;
- **500 units** for one terminal cell;
- **1000 units** for two terminal cells, including CJK ideographs and explicit
  full-width punctuation.

Fontconfig recognizes the result as a dual-width monospace font. The public
repository intentionally publishes the verified binary release, license, and
installation documentation; development inputs and research remain outside the
release commit.

## Included fonts

| File | SHA-256 |
|---|---|
| `artifacts/terminal-symbols/MOTOMonoSC-Regular.otf` | `fb801c999825e19d23ca2a27ee278f76c3c6266e013aefae063251938342b00b` |
| `artifacts/terminal-symbols/MOTOMonoSC-Bold.otf` | `64b3563c84184e3e625bdf1015d97b777c61d9a88b714a2c34b6d205993f84fc` |

Verify the downloaded files with:

```sh
cd artifacts/terminal-symbols
sha256sum -c SHA256SUMS
```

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

The `.8` release is built against Ghostty 1.3.1's pinned Unicode 17 width
policy. Both faces preserve all 44,810 source cmap mappings and the source
variation sequences while enforcing the following properties:

- all 65,535 horizontal glyph advances are exactly `0`, `500`, or `1000`;
- every default cmap mapping and retained language substitution resolves to its
  assigned cell tier;
- 54 shared source glyphs with conflicting half/full-width meanings are split
  into independent slots;
- 68 common terminal symbols have reviewed one-cell drawings; remaining
  proportional glyphs are centred and horizontally fitted only when necessary;
- 65 covered Unicode emoji-variation bases receive text/emoji presentation
  mappings, with 55 one-cell text forms gaining a two-cell emoji form;
- width-changing horizontal features such as `dlig`, `fwid`, `hwid`, `pwid`,
  `halt`, and `vhal` are no-ops in this terminal family;
- SFNT, CFF, PANOSE, fixed-pitch, average-width, and maximum-advance metadata
  describe the same dual-width contract.

## Boundaries

This is a **horizontal terminal** font. Vertical `vert`/`vrt2` behavior remains
inherited from Noto and is not part of the normalized contract. Emoji bases not
covered by this font continue through the system emoji fallback. Regular and
Bold are supplied; applications may synthesize italic styling.

The common terminal repertoire was visually reviewed at small sizes. The wider
Unicode coverage uses conservative automatic centring and horizontal fitting,
so rare symbols may be less optically refined than the 68 reviewed forms even
though their grid behavior is correct.

## License and notices

The fonts are Font Software under the **SIL Open Font License 1.1**; see
[`LICENSE-OFL-1.1.txt`](LICENSE-OFL-1.1.txt). They are a modified version of
Noto Sans Mono CJK SC 2.004 and retain the upstream Adobe copyright and designer
credits. MOTO MONO SC is an independent font name; this project is not affiliated
with or endorsed by Adobe or Google. See [`NOTICE.md`](NOTICE.md) for attribution
and the public-release boundary.
