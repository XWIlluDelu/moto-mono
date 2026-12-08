# Spec abstract

## Design map

| Area | Spec | Design | Attention |
|---|---|---|---|
| Horizontal terminal family | [Width contract](specs/width-contract.md) | A pinned Ghostty policy assigns every encoded mapping and covered `FE0E`/`FE0F` sequence 0, 1, or 2 cells and centers Latin combining marks over the preceding cell. | New symbol work requires an explicit policy and geometry decision. |
| Reproducible release | [Reproducible release](specs/reproducible-release.md) | Retained Noto inputs, policy inputs, builder, verifier, hashes, and evidence make 1.0.0 auditable. | `artifacts/terminal-symbols/` is the sole published binary surface. |

## Cross-spec direction

The 1.0.0 terminal-symbol artifacts are the only supported and distributed
release. They carry forward the verified curly-quote geometry while applying the
whole-font width, variation-sequence, and combining-mark contracts; superseded
quote-only binaries and experiments are absent from the public archive. The
source policy, builder, and verifier are separate authorities so that
verification does not simply repeat the implementation.
