# Research reports and verification records

| File | What it records |
| --- | --- |
| [Cycle 001 report](P_vs_NP_rapporto.pdf) | Three-page Italian summary of the principal theorem, evidence and open obligations. |
| [Mathematical note](nota-di-ricerca.md) | Definition of the Boolean relation, proof of its extremal bound and limits of its interpretation for SAT. |
| [Research run](cycle-run.json) | The 27-job replay made before the cycle 001 release record was sealed. |
| [Cycle 001 release verification](cycle-001-release.json) | The separate clean-checkout replay for Git commit `91c1904c28473291bf2665979286769f3dbd75aa`, including the original manifest and formal-result hashes. |
| [Environment](environment.json) | Toolchain and dependency versions used for cycle 001. |
| [Current file inventory](SHA256SUMS.json) | SHA-256 hashes of the versioned release contents, excluding the inventory itself. |

The two JSON run records preserve the measurements of their original executions. Reproduce the current revision with the full verification profile. A GitHub Actions run also stores its own replay receipt. [Reproduction guide](../docs/reproduction.md)
