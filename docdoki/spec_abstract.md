# Spec abstract

## Design map

| Area | Spec | Design | Attention |
|---|---|---|---|
| Terminal fork | [Terminal symbol patch](specs/terminal-symbol-patch.md) | Apply a reviewed per-code-point one-cell decision table through private glyph slots, so no shared outline is edited and no shaping can undo the patch. | The decision table is the only patch list; entering the width audit is not enough to be patched. |
| Quote-only reference | [Quote-only patch](specs/quote-only-patch.md) | Use Noto `pwid` quote alternates with exact one-cell metrics and an optically right-shifted opening single quote. | Keep unchanged as the verified reference the fork inherits its quote geometry from. |
| Width-policy research | [Terminal width policy](specs/terminal-width-policy.md) | Treat Ghostty's cell allocation, Noto glyph metrics, and Maple's coverage as separate evidence. | Decide one-cell/two-cell policy before geometry parameters. |
| Build provenance | [Reproducible build](specs/reproducible-build.md) | Retain source TTCs, OFL license, builders, hashes, and artifacts. | Keep experiments outside the active releases. |

## Cross-spec direction

Two artifacts are live and neither supersedes the other.
`artifacts/quote-only/` remains the minimal, verified curly-quote reference;
`artifacts/terminal-symbols/` is the fork that carries that quote geometry
forward and adds the reviewed symbol policy. The causal investigation is
recorded in [[problems-and-lessons]] and the comparison method in
[[maple-comparison]].

The decisive structural fact behind the fork is that the SC Mono face has 859
glyph slots that are neither encoded nor referenced by any layout structure.
Writing narrow outlines into those slots turns three properties from tested into
structural: shared outlines are never edited, no feature or language can
substitute the patch away, and the glyph count stays at the format maximum. That
last point retires the recorded dead end that a private glyph would have to be
an added glyph.

That argument is only as true as the reachability computation behind it, and it
is the one place where a wrong answer is silent. The `.6` artifact chose 64 of
its 67 slots from glyphs that Noto's `locl` can still substitute into, because
the walk did not descend into extension lookups, and it narrowed 39 unrelated
code points under `ja` and `ko`. So the fork now walks the layout tables
generically and the verifier compares shaped output for the whole cmap against
the unpatched source -- a check about the code points the patch does *not* name.

Maple alignment is evidence, not authority. Its role is to show that a one-cell
drawing of a symbol is a workable design, and `research/maple-alignment.md`
reports Noto's source ink, the fork's resulting ink, and Maple's ink normalized
to the same cell so the three can be read together. Maple's absence for a code
point is not a reason to leave it two-cell; six patched code points have no
Maple counterpart and are patched to keep a family from splitting.

## Review targets

The one-cell/two-cell policy is now decided for 67 code points and deferred for
`※` alone. The open question is whether the fork should reach beyond the symbol
ranges reviewed so far, which is a question about which text a terminal font
should own, not about which code points appear in the width audit.
