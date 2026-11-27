# P vs NP research

A reproducible research program in computational complexity. **P versus NP is open.** This repository contains Lean 4 proofs for restricted models, exact finite experiments, and counterexamples to candidate arguments. The first cycle studies the information retained at a fixed cut in a Boolean relation. [Italian overview](README.it.md) · [Official problem statement](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf)

## What we proved

Let a weakly connected loopless digraph on *n* vertices constrain two bit vectors. Selecting a vertex in the first vector requires that vertex and each of its outgoing neighbors in the second. The vectors must have equal parity. Read the entire first vector, then count the **distinct nonempty sets of possible second vectors**. For *n* ≥ 3, their maximum over all such graphs is **2ⁿ − n**. For *n* ≥ 4, precisely the inward stars attain it, up to vertex labels. Both vectors can always be zero. The theorem therefore measures exact representation at that cut. [Proof in Lean](formal/lean/PvsNP/HybridStar.lean) · [Mathematical argument](reports/nota-di-ricerca.md) · [Independent review](reviews/07-final.md)

The next extremal question is open. Among oriented trees other than an inward star, a star with one subdivided arm achieves `3·2^(n−2) − n + 2` for all *n* ≥ 4. Enumeration confirms this is the maximum through ten vertices. A proof for arbitrary size or a counterexample would settle the conjecture. [Conjecture and construction](conjectures/SAT_second_extremum.md)

## Reproduce the results

From the repository root, these checks use only the Python standard library.

```bash
python3 validators/integrity.py
python3 experiments/MC_census.py --check
```

For the 27-job replay, install the pinned Python and Lean dependencies using the reproduction guide, then run `python orchestrator/run.py --full`. The same command runs in GitHub Actions. Its output includes a JSON record with exit codes, timings and output hashes. [Setup and commands](docs/reproduction.md) · [Verification workflow](.github/workflows/verify.yml)

## Explore the evidence

| Question | Location |
| --- | --- |
| Which results are proved, conjectural or falsified? | [Research status](RESEARCH_STATUS.md), [claim registry](protocols/claims.json), [dependency graph](knowledge-graph/graph.json) |
| What did the kernel actually check? | [Formal model](formal/lean/README.md), [43 theorem roots and their axioms](formal/verification/results.json), [kernel replay](formal/verification/README.md) |
| Which experiments can I repeat? | [SAT residuals and trees](experiments/EA_replay.md), [signed graph algorithms](algorithms/PC-parity/README.md), [minimum NOR circuits](proofs/MC-census.md) |
| Where are the counterexamples and reviews? | [Failed attempts](literature/failure-ledger.md), [counterexample corpus](counterexamples/), [review chronology](reviews/README.md) |
| What are the open obligations and relevant prior results? | [Roadmap](ROADMAP.md), [bibliography](REFERENCES.md), [barrier analysis](literature/barriers.md) |
| How was the first research cycle conducted? | [Charter](RESEARCH_CHARTER.md), [agent roles](agents/roles.md), [archived verification records](reports/README.md) |

The project records when reviewers reconstructed an argument independently and when the Lean kernel checked it. Research and review used separate sessions of the same model family. Bibliographic priority for the extremal theorem remains open. [Contribution guide](CONTRIBUTING.md)
