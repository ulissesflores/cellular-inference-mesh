# Code reference for files that are not edited

Some files of this package cannot carry the licence header and the documentation block that
every other code file has: editing them would change a SHA-256 value that a record or the
companion article already prints, or move a line that the article cites. This page documents
them instead, file by file. Their licence is set in [`REUSE.toml`](../REUSE.toml); the policy is
in [`NOTICE`](../NOTICE).

Author of every file: Carlos Ulisses Flores (Codex Hash Research Laboratory),
ORCID [0000-0002-6034-7765](https://orcid.org/0000-0002-6034-7765).
Repository: https://github.com/ulissesflores/cellular-inference-mesh

## The simulator (`src/`, Apache-2.0)

The SHA-256 of each file is recorded in `output/experiment_provenance.json`
(`source_files_sha256`) and checked by `tests/test_integrity.py`. The files are those of version
0.3.2; their docstrings still describe the architecture in the words of that version, including
the conjecture that version 0.4.0 re-examines (see [ADR 0001](adr/0001-re-examine-the-conjecture-in-place.md)).

| File | Purpose | Inputs | Outputs | Run |
|---|---|---|---|---|
| `src/__init__.py` | Package marker; version string `0.3.2` of the simulator | none | none | imported |
| `src/config.py` | `ExperimentConfig`: every parameter of the simulation (arrival rate, cores, service laws, fallback gate, attestation, costs) and the closed-form helpers (`little_law_check`, `speculative_speedup`) | none | dataclass instances | imported |
| `src/simulation.py` | The discrete-event model in Salabim: command generators, the edge core pool, speech recognition, prefill, edge generation, cloud fallback, attestation, partitions; `run_replica` returns the summary of one replica | `ExperimentConfig`, seed | dict of metrics per replica | imported |
| `src/main.py` | Command line runner: scenarios x arms x replicas, parallel workers, aggregation with 95% intervals | `--replicates`, `--duration`, `--workers`, `--smoke` | `output/results.json`, `output/raw_replicas.jsonl` | `python -m src.main --replicates 300 --duration 1800 --workers 8` |
| `src/report.py` | The ten figures of version 0.3.x, drawn from `output/raw_replicas.jsonl` | `output/raw_replicas.jsonl` | `output/fig*.{png,pdf,svg}` | `python -m src.report` |

### Statements in the frozen source files that do not hold

The `src/` files cannot be edited without changing the hashes that the 0.3.2 record and the
article print, so these statements stay in the files and are corrected here.

| Where | The statement | What holds |
|---|---|---|
| `src/config.py`, `kv_cache_mb_baseline_mha` | "8K tokens BF16" | 134 MB is the footprint at 256 tokens (Proposition 1 of [`proofs.md`](proofs.md)); 8K tokens would need about 4 GiB |
| `src/config.py`, `kv_cache_mb_proposed_mla_only` | "MLA only ~10x reduction (DeepSeek-V3, 2024)" | the 10x is an assumed parameter; the DeepSeek-V3 report does not give it (its Table 4 is a multi-token-prediction ablation); DeepSeek-V2 reports a 93.3% KV reduction against DeepSeek 67B |
| `src/config.py`, `speculative_speedup` | returns `gamma + 1` for `alpha >= 1` | the limit of the formula is `(gamma + 1) / (gamma * c + 1)`; the simulator uses `alpha = 0.7`, so no result changes; `tests/test_math.py` encodes the same branch |
| `src/simulation.py`, `should_fallback` | fallback "~30% empirical Addverb rate" and a gate with expected share `(1 - alpha) * beta` | both rates are inputs: 0.30 is drawn directly, and the proposed rate is `P(Beta(2, 5) > 0.6) = 0.04096` exactly; the simulator reproduces them, it does not estimate them |
| `src/simulation.py`, `TelemetryCollector` and `summary` | "validates Little's Law" | `little_l` is computed as `lambda_eff * W` from the same events, so `L = lambda W` holds by construction; it is not an independent check (the article uses Little's law only to relate the arrival rate, the time in system and the mean number of commands, not as a validation) |
| `src/report.py`, figure 5 | p99 "by language" | the language index is `(n_agvs * 7919) % n_languages`, a single value for every replicate, so the violin has one group |

## Pre-registered hypotheses (`analysis/HIPOTESES-ANTES-DE-E2-E3.md`, CC-BY-4.0)

Written in Portuguese before experiments E2 and E3 were run; the article prints its SHA-256
(`ff83d80f6b427109441b6a261a0456996867c9b12a815ba606de819a8d56f078`) and
`tests/test_paper_numbers.py` checks it. In English: the candidate claim (the p99 is the quantile
of a mixture of two branches and is bounded by their p99), the ways it could fail (high measured
utilization, event-order changes in the queue-free counterfactual, the Bernoulli fallback of E2
differing from the entropy gate, the cloud branch having no queue) and the predictions for E2
and E3. Its heading says "before E1-E3"; its first paragraph records that the queue-free run (E4)
had already been measured, and the article states that E1 and E4 were known when the claim was
written. The date inside the file is declared by the author; there is no public timestamp.

## Documents whose line numbers the article cites (CC-BY-4.0)

| File | Cited line | What the line holds |
|---|---|---|
| `docs/saturated-pipeline-conjecture.md` | 43 | the edge utilization near 0.96 that the conjecture assumes (never computed by the code) |
| `docs/theorem.md` | 82 | the p99 row: analytical reduction 4.77x against the observed 1.10x |
| `output/experiment_provenance.json` | 248 | the fallback-rate reduction, 30.02% to 4.10% (about 7.3x) |

The article (Section 6.7 and Table 6) reads these lines as they are in version 0.3.2; the same
lines hold the same claims in 0.4.0, where a status note was appended after them.

New text in these files goes after the cited lines, never above them.

## Sealed outputs (CC-BY-4.0)

`output/results.json` and `output/raw_replicas.jsonl` (canonical run, 300 replicas x 3 scenarios
x 2 arms, seed 42), `output/experiment_provenance.json`, `analysis/resultados/*.json` and the two
logs there, and the run records under `runs/<timestamp>/` are generated files. They are not
edited; `python run_all.py --full` regenerates the canonical outputs and the files of `analysis/resultados/` in a temporary directory and requires byte identity for the canonical outputs and `sumario.json`, the same text for the slope log (leading and trailing whitespace ignored) and equal values for E1 to E8; each run writes a new record under `runs/`; and
`python run_all.py --verify-seal runs/<timestamp>` recomputes their checksums.
