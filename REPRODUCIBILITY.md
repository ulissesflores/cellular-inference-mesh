# Reproducibility

Two seals, two tracks, and a list of what cannot be rerun.

## Two seals

| Seal | What it covers | How to check |
|---|---|---|
| **Derivation** (reproducible) | `src/` (SHA-256 in `docs/hash-chain.md` and `output/experiment_provenance.json`), `output/results.json` and `output/raw_replicas.jsonl` (canonical run: 300 replicates x 3 scenarios x 2 arms x 1,800 s, seed 42), and everything derived from them: `analysis/resultados/*.json`, `sumario.json`, the slope log | `python run_all.py --full`: regenerates the canonical run and experiments E1 to E8 (plus E1b) in a temporary directory and requires the canonical outputs to be byte-identical to the committed ones, the E1-E8 values to equal the committed ones (earlier revisions of `experimentos.py` did not record the `mods` field, so bytes can differ while values do not), and `sumario.json` to be byte-identical and the slope log to match as text (leading and trailing whitespace ignored) |
| **Frozen evidence** (not rerunnable as such) | `analysis/HIPOTESES-ANTES-DE-E2-E3.md` (a priori hypotheses, dated, SHA-256 printed in the article); the sealed run manifest `runs/<timestamp>/` (the environment of that execution) | `python run_all.py --verify-seal runs/<timestamp>` recomputes `checksums.sha256` and the `chain_head` |

## Two tracks

| Track | Command | Time | Stages |
|---|---|---|---|
| 1 (light) | `python run_all.py` | under 1 minute | source hashes, sealed-output hashes, instrumentation equivalence on the 200 sealed E1 replicates, the pytest suite: 4 of 9 stages |
| 2 (complete) | `python run_all.py --full --workers N` | about 35 minutes with 13 processes (canonical run 1,333 s; E1 to E8 about 12 minutes); 57 minutes with 8 processes on a loaded machine (canonical run 2,238 s, seal `20261222T230416Z`) | adds canonical rerun, E1 to E8 rerun, `sumario.json` recompute, slope log recompute, instrumentation equivalence rerun: 9 of 9 stages |

The seal of a release is a Track 2 run. Each invocation writes `runs/<timestamp>/manifest.json` (environment, verbatim package freeze, commands, seeds, stage fraction `exercised/existing`), `checksums.sha256`, `pip-freeze.txt` and `run.log`.

## Environment

The sealed run used Python 3.14.10 (the original publication used 3.14.4) with the pins of `requirements.txt`; `requirements.lock` is the freeze of the runtime and test packages of the sealed environment; the full `pip freeze` of that run (`runs/<timestamp>/pip-freeze.txt`) also lists `lxml`, `mistune`, `python-docx` and `typing_extensions`, which only the article-export tooling needs. Reruns on a different Python micro version reproduced the published outputs byte for byte (article, Section 6.1).

## Seeds

Replicate `i` of every experiment uses seed `42 + i` (`src/main.py`; `analysis/experimentos.py`). Replicates vary by seed only; there is no per-replicate parameter sampling.

## What cannot be rerun

- The unpublished 2026 report that motivated the study: it is cited, not shipped.
- Wall-clock figures (2,227 s for the canonical run with 8 processes) depend on the machine.
- `analysis/resultados/E1b.json` (28 MB) is not committed; `--full` regenerates it and checks its derived outputs.
- `src/__init__.py` still reports `0.3.2` and `docs/hash-chain.md` still lists the 0.3.2 source hashes: no file under `src/` changed in 0.4.0, and changing either would break the sealed hashes.

## Tests that lock the published numbers

`tests/test_paper_numbers.py` asserts the numbers the companion article prints in its abstract, tables and results sections against the frozen data, rounded as the article rounds it. `tests/test_integrity.py` asserts the source and output hashes, the shape of `raw_replicas.jsonl`, one replicate rerun against its sealed row, and the instrumented E1 against the package rows.
