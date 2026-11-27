# Reproduce a research cycle

Run the commands from the repository root. The full replay uses Linux x86-64, CPython 3.12.14, a C++17 compiler, Git, curl, tar and zstd. The Python lock contains hashes for this platform. Fetching Python wheels, the Lean release and Mathlib packages requires network access on the first installation. [Environment recorded for cycle 001](../reports/environment.json)

## Install the pinned dependencies

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: --require-hashes -r requirements.lock

bash formal/verification/install-lean.sh "$PWD/.run/toolchains"
export PATH="$PWD/.run/toolchains/lean-4.19.0-linux/bin:$PATH"

(cd formal/lean && lake exe cache get Mathlib.Data.Fintype.BigOperators Mathlib.Data.Fintype.Powerset Mathlib.Logic.Relation)
```

The installer verifies the SHA-256 of the Lean 4.19.0 distribution. The Lake manifest identifies Mathlib and its dependencies by commit. Keep the virtual environment active and the pinned toolchain in PATH when running the commands below. [Kernel and dependency checks](../formal/verification/README.md)

## Run the checks

| Command | Scope |
| --- | --- |
| `python3 validators/integrity.py` | Verify the exact file inventory of the checked-out revision against SHA-256. Standard library only. |
| `python3 experiments/MC_census.py --check` | Recompute the minimum NOR circuit sizes for all 16 functions of two bits. Standard library only. |
| `python formal/verification/check.py` | Build and replay Lean declarations, audit their axioms and run the negative controls. |
| `python orchestrator/run.py` | Standard profile, including both independent reviews. |
| `python orchestrator/run.py --full` | All 27 jobs, including both extended tree censuses. |

The runner writes a new JSON receipt in `.run/` and returns a nonzero exit code when a job fails. To choose the output location, pass `--receipt` with a new path. Job timeouts, dependencies and the optional jobs are listed in the run configuration. [Job definitions](../orchestrator/jobs.json)

Use a clean checkout for a release replay. The integrity check also detects untracked files outside excluded generated directories. Checkout-dependent files, build caches and receipts belong under the paths excluded by the project. The experimental datasets and mathematical outputs are versioned. Host-dependent timings and peak memory are observations. [Evidence for the first release](../reports/README.md)
