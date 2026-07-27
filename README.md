# MOTO MONO SC documentation archive

This branch preserves a compact, descriptive record of the MOTO MONO SC font
project. It is an archival companion to the [release branch](https://github.com/XWIlluDelu/moto-mono/tree/main), not a second release, source archive, or build environment.

## What this branch keeps

- the project's goal and non-negotiable terminal/CJK-width constraints;
- the verified one-cell curly-quote solution;
- the reviewed 67-code-point terminal-symbol policy and its safety invariants;
- the Ghostty/Noto/Maple comparison method; and
- the important failure mode that led to the extension-aware private-glyph-slot verification.

## What it deliberately omits

The branch excludes raw Noto inputs, generated fonts, screenshots, temporary
experiments, local configuration, agent state, and detailed activity logs.
Those materials are unnecessary for understanding the design and would make a
documentation backup noisy and needlessly large.

For the installable MOTO MONO SC `.7` release, its checksums, license, and
notices, use [`main`](https://github.com/XWIlluDelu/moto-mono/tree/main).

## Reading order

1. [Northstar](docdoki/northstar.md)
2. [Spec abstract](docdoki/spec_abstract.md)
3. [Terminal symbol patch](docdoki/specs/terminal-symbol-patch.md)
4. [Problems, method, and verified quote repair](docdoki/notes/problems-and-lessons.md)
5. [Maple comparison method](docdoki/notes/maple-comparison.md)

The retained documents can refer to implementation, research, or evidence paths
that are intentionally absent from this branch. Those references describe the
original engineering record; this branch preserves only the durable explanation.
