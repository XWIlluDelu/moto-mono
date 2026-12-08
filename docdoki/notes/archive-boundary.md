---
purpose: The public archive retains only the inputs and evidence needed to understand and reproduce the supported terminal release, while recording why superseded experiments are intentionally excluded.
---

# Archive boundary

Release 1.0.0 subsumes the earlier curly-quote and punctuation builds. The
public archive therefore keeps only the current source TTCs, the single
`artifacts/terminal-symbols/` binary release, pinned Ghostty/Unicode inputs,
build and verifier code, policy table, visual evidence, and durable decision
rationale. These are the materials a maintainer needs to reproduce or safely
change the release.

Superseded quote-only binaries (`2.004+motomono.1`, whose higher upstream-derived
`head.fontRevision` caused Fontconfig to override current releases when both
existed), quote-only scripts/captures, browser-specific `halt` investigations,
intermediate font binaries, generated caches, local environments, and agent
state are not retained. They established no continuing contract beyond the
lessons already captured in [[whole-font-width-contract]]: terminal width is a
separate concern from browser CJK layout, shared outlines require unreachable
replacement slots, and shaping plus positioned ink must be checked beyond the
modified code points.
