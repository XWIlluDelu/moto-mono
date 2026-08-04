# Spec abstract

## Design map

| Area | Spec | Design | Attention |
|---|---|---|---|
| Horizontal terminal family | [Width contract](specs/width-contract.md) | A pinned Ghostty policy assigns every encoded mapping zero, one, or two terminal cells. | New symbol work requires an explicit policy and geometry decision. |
| Reproducible release | [Reproducible release](specs/reproducible-release.md) | Retained Noto inputs, policy inputs, builders, verifier, hashes, and evidence make 0.800 auditable. | The published binaries are the release surface. |

## Cross-spec direction

The 0.800 terminal-symbol artifacts are the only supported release. They carry
forward the verified curly-quote geometry while applying the whole-font
contract; prior experiments are not part of the public archive. The source
policy, builder, and verifier are separate authorities so that verification does
not simply repeat the implementation.
