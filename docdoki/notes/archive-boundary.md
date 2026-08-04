---
purpose: The public archive retains only the inputs and evidence needed to understand and reproduce the supported terminal release, while recording why superseded experiments are intentionally excluded.
---

# Archive boundary

Release 0.800 subsumes the earlier curly-quote and punctuation experiments. The
public archive therefore keeps the current source TTCs, final artifacts, pinned
Ghostty/Unicode inputs, build and verifier code, policy table, visual evidence,
and durable decision rationale. These are the materials a maintainer needs to
reproduce or safely change the release.

Browser-specific `halt` investigations, intermediate font binaries, old
prototype builders, generated caches, local environments, and agent state are
not retained. They established no continuing contract beyond the lessons already
captured in [[whole-font-width-contract]]: terminal width is a separate concern
from browser CJK layout, shared outlines require unreachable replacement slots,
and shaping must be checked beyond the modified code points.
