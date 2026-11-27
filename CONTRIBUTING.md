# Contributing

A contribution can settle an open obligation, falsify a conjecture, correct a formalization or improve a reproducible experiment. Start from the relevant claim ID in the registry and its current status. A finite counterexample only needs one witness in the declared domain. [Roadmap](ROADMAP.md) · [Claim registry](protocols/claims.json)

## Mathematical changes

Give the exact statement, quantifiers, computational model, input encoding and hypotheses. For an algorithm, include correctness, termination and worst-case bit and space costs. For a counterexample, supply the input, the expected result, the command that checks it and the range over which minimality is claimed. Relate a restricted result to its original scope before proposing a generalization. [Research charter](RESEARCH_CHARTER.md) · [Protocol](protocols/README.md)

Preserve the original review record when a claim changes. Update the claim version and its evidence, record what changed, and obtain a new independent review when the mathematical subject changes. Machine-checked results must name their Lean declarations and pass the project's axiom audit. [Review chronology](reviews/README.md) · [Formal verification](formal/verification/README.md)

## Reproduction and release checks

Run the checks for the changed component. When the change is ready to seal, review the diff, refresh `reports/SHA256SUMS.json` with `python3 validators/integrity.py --write`, then run the full verification profile. Updating this inventory does not update the independent review attestations. Include the commands, outputs and remaining obligations in the pull request. [Reproduction guide](docs/reproduction.md)
