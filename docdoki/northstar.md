# Northstar

## Mission

Maintain a reproducible terminal-oriented derivative of Noto Sans Mono CJK SC
that preserves CJK coverage while making horizontal glyph metrics agree with
Ghostty's pinned terminal-width policy.

## Success criteria

- Release artifacts can be rebuilt and independently verified from the retained
  source fonts, policy inputs, and pinned Python dependencies.
- Every horizontal glyph has a 0-, 1-, or 2-cell advance consistent with the
  pinned policy, without damaging unrelated mappings or shaping behavior.
- Deliberately redrawn one-cell symbols have an explicit source and geometry
  decision plus structural and visual acceptance evidence.

## Hard constraints

- Preserve two-cell ideographs and explicit full-width CJK punctuation unless
  a separately documented policy decision changes them.
- Treat the Ghostty policy as the terminal-width authority and Maple only as
  comparison evidence; neither a host Unicode database nor a comparison font
  may silently change the policy.
- Do not overwrite package-managed fonts or modify Ghostty to compensate for a
  font-metric change.
- Preserve the independent family name and licensing/attribution obligations of
  the Noto derivative.
