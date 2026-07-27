# MOTO MONO SC

MOTO MONO SC is a terminal-oriented modified version of **Noto Sans Mono CJK
SC 2.004**. It aligns selected Unicode symbols with Ghostty's one-cell terminal
grid while preserving CJK ideographs and explicit full-width CJK punctuation.

This public repository intentionally publishes the verified **`.7` binary font
release** only. Development inputs, historical experiments, browser diagnostics,
and local research material remain outside this release.

## Included fonts

| File | SHA-256 |
|---|---|
| `artifacts/terminal-symbols/MOTOMonoSC-Regular.otf` | `986b3614a6d24994ef603217f9ad923541add3ed4835ea4bbc903e9e99533cd1` |
| `artifacts/terminal-symbols/MOTOMonoSC-Bold.otf` | `bf651182837339b3df9604461f5984375f0d25657f3935b95aef694e1b602629` |

Verify the downloaded files with:

```sh
cd artifacts/terminal-symbols
sha256sum -c SHA256SUMS
```

## Install

Install the Regular and Bold files into your user font directory, refresh the
font cache, and configure Ghostty to select the independent family name:

```sh
mkdir -p ~/.local/share/fonts/MOTO-MONO-SC
cp artifacts/terminal-symbols/MOTOMonoSC-*.otf ~/.local/share/fonts/MOTO-MONO-SC/
fc-cache -f ~/.local/share/fonts/MOTO-MONO-SC
```

```ini
font-family = "MOTO MONO SC"
font-feature = "-dlig"
```

`-dlig` is optional but prevents Noto's discretionary `令和 → ㋿` era-name
ligature. It is unrelated to the terminal-width changes.

A new Ghostty process is needed after replacing an already-loaded font file.

## Scope

The `.7` release gives a one-cell form to 67 reviewed code points across curly
quotes, frequent punctuation, signs and units, text marks, arrows, mathematics,
and geometric shapes. U+203B `※` deliberately remains two cells. The font does
not change Ghostty's Unicode width policy, Chinese ideographs, or explicit
full-width CJK punctuation.

## License and notices

The fonts are Font Software under the **SIL Open Font License 1.1**; see
[`LICENSE-OFL-1.1.txt`](LICENSE-OFL-1.1.txt). They are a modified version of
Noto Sans Mono CJK SC 2.004 and retain the upstream Adobe copyright notice.
MOTO MONO SC is an independent font name; this project is not affiliated
with or endorsed by Adobe or Google. See [`NOTICE.md`](NOTICE.md) for the
attribution and public-release boundary.
