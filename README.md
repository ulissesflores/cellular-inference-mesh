<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-en-dark.svg">
  <img src="assets/brand/banner-en-light.svg" width="100%" alt="Cellular Inference Mesh. The edge was not saturated: the p99 is the quantile of a mixture of two branches">
</picture>

<h3>A discrete-event simulator of edge–cloud LLM inference, and the re-examination of the conjecture its earlier versions made.</h3>

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.20108648.svg)](https://doi.org/10.5281/zenodo.20108648)
[![Code: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![Data and text: CC BY 4.0](https://img.shields.io/badge/data%20%26%20text-CC%20BY%204.0-lightgrey.svg)](LICENSES/CC-BY-4.0.txt)
[![Python 3.14](https://img.shields.io/badge/python-3.14_(sealed)-blue.svg)](requirements.lock)
[![tests](https://img.shields.io/badge/tests-75_passing-brightgreen.svg)](tests/)
[![CI](https://github.com/ulissesflores/cellular-inference-mesh/actions/workflows/ci.yml/badge.svg)](https://github.com/ulissesflores/cellular-inference-mesh/actions/workflows/ci.yml)
[![REUSE compliant](https://img.shields.io/badge/REUSE-compliant-green.svg)](REUSE.toml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/ulissesflores/cellular-inference-mesh/badge)](https://scorecard.dev/viewer/?uri=github.com/ulissesflores/cellular-inference-mesh)
[![reproducible](https://img.shields.io/badge/reproducible-SHA--256_seal-blueviolet.svg)](REPRODUCIBILITY.md)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ulissesflores/cellular-inference-mesh/blob/main/colab/replication.ipynb)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18552/badge)](https://www.bestpractices.dev/projects/18552)

**English** · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · [Italiano](README.it.md) · [עברית](README.he.md)

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/findings-en-dark.svg">
  <img src="assets/brand/findings-en-light.svg" width="100%" alt="Four findings, in the simulator. Edge utilization measured at 59% (baseline) and 74% (proposed), not the 96% the conjecture assumed. Queueing adds 25 ms to a p99 of 1,577 ms. The baseline p99 falls 127 ms when fallback goes from 30% to 4.1%. The 162.9 ms difference between the canonical cells is −230.5 ms from the faster speculative cloud branch, +22.2 ms attestation, +1.8 ms adapter and +43.7 ms from lower fallback.">
</picture>

<picture>
  <img src="assets/demo/verify.gif" width="100%" alt="Terminal recording: run_all.py --verify-seal recomputes the checksums of the sealed run and reports zero divergences, then pytest runs the tests that lock the headline and table numbers of the article">
</picture>
<p align="center"><sub>Replay of the sealed check, no network. Scripted with <a href="https://github.com/charmbracelet/vhs">vhs</a> in <a href="assets/demo/">assets/demo/</a>; recorded from a clean checkout after the final seal.</sub></p>

> [!IMPORTANT]
> **Finding.** Versions 0.3.x said the p99 latency of the mesh is insensitive to the cloud fallback rate because the
> edge is saturated (utilization near 0.96). In this simulator it is not: measured edge utilization is 59% (baseline)
> and 74% (proposed); queueing adds 0.2 ms and 25 ms to the p99; the baseline p99 falls 127 ms (7.3%) when fallback
> goes from 30% to 4.1%. The p99 is the quantile of a mixture of two branches and lies between their p99. The 1.10x
> ratio between the arms is mostly the faster cloud branch of the proposal (speculative decoding, −230.5 ms), partly
> offset by attestation (+22.2 ms) and by lowering fallback inside the proposal (+43.7 ms). Under real saturation
> (2.6 commands/s per vehicle) lowering fallback raises the p99 from 1,571 ms to 3,813 ms, because the simulated cloud
> has no queue. The results hold for the simulator, not for a real fleet.

## The article

*What the fallback rate moves in the p99 of a simulated edge–cloud inference mesh* (Codex Hash Research Report
2026-09), in English and in Portuguese (Brazil). The article is deposited in its own Zenodo records: English edition [PDF](docs/paper/paper-final-en.pdf), DOI [10.5281/zenodo.25514767](https://doi.org/10.5281/zenodo.25514767); Portuguese (Brazil) edition [PDF](docs/paper/paper-final.pdf), DOI [10.5281/zenodo.25514743](https://doi.org/10.5281/zenodo.25514743). The DOCX of each edition sits next to its PDF. Its headline
and table numbers are assertions in
[`tests/test_paper_numbers.py`](tests/test_paper_numbers.py). Spanish, Italian and Hebrew readers are served by the
English edition.

## Origin and what changed

This repository began in May 2026 as academic work: versions 0.1.0 to 0.3.2 accompanied a graduate course report, and
the report's PDF and DOCX were added to `docs/paper/` after the 0.3.2 release. Two things in those versions were wrong:
the Saturated Pipeline Conjecture explained the small p99 gain by an edge near 96% utilization that was never computed
(the measured utilization is 59% and 74%), and the 0.3.0 changelog says replicas sample their parameters while the
code varies only the seed; the continuous integration also failed at installation on every run. Version 0.4.0 removes
the report from the current tree, fixes the installation, instruments the unchanged simulator, re-examines the
conjecture in place ([ADR 0001](docs/adr/0001-re-examine-the-conjecture-in-place.md)) and adds the article above as the companion of this package. The earlier files stay in the
git history (commit [`7175369`](https://github.com/ulissesflores/cellular-inference-mesh/commit/7175369)), and version 0.3.2 stays archived under its own DOI ([10.5281/zenodo.20109260](https://doi.org/10.5281/zenodo.20109260)).

## What this contributes

1. **A re-examination in place.** The 0.3.x claim stays in [`docs/saturated-pipeline-conjecture.md`](docs/saturated-pipeline-conjecture.md)
   with a status note: examined, not supported in the simulator ([ADR 0001](docs/adr/0001-re-examine-the-conjecture-in-place.md)).
2. **An analysis package** ([`analysis/`](analysis/)): instrumentation of the simulator that reproduces
   `output/raw_replicas.jsonl` replicate by replicate, experiments E1 to E8, the exact quantile of a two-branch mixture,
   a 2x2 factorial with Shapley attribution, and the hypotheses written before E2 and E3 (SHA-256 printed in the article).
3. **A sealed, re-runnable record.** `python run_all.py --full` reruns the canonical Monte-Carlo (300 replicates x
   3 scenarios x 2 arms x 1,800 simulated seconds, seed 42) and E1 to E8, and requires the canonical outputs and
   `sumario.json` to be byte-identical to the committed ones, the slope log to match as text (leading and trailing
   whitespace ignored) and the values of E1 to E8 to equal them; `--verify-seal` recomputes the seal in seconds.

## At a glance

| | |
|---|---|
| Simulator | Salabim discrete-event model: 10 vehicles send voice commands to a 32-core edge; a fraction goes to the cloud |
| Arms | baseline (30% fallback, no speculative decoding) and proposed (4.1% fallback, speculative cloud branch, 2-of-3 attestation, adapter loading) |
| Canonical run | 300 replicates x 3 scenarios x 2 arms; `output/results.json`, `output/raw_replicas.jsonl` |
| Re-examination | E1 to E8 (10 to 100 replicates per point); `analysis/resultados/sumario.json` |
| Seal | `runs/<timestamp>/` with `manifest.json`, `checksums.sha256`, `pip-freeze.txt`, `run.log` |
| Environment | Python 3.14.10, `requirements.lock` (sealed); CI installs with `--require-hashes` |

## Quick start

```bash
git clone https://github.com/ulissesflores/cellular-inference-mesh.git
cd cellular-inference-mesh
python3.14 -m venv .venv && . .venv/bin/activate
pip install --require-hashes --no-deps -r .github/requirements/ci.txt
python run_all.py --verify-seal "$(ls -d runs/*/ | tail -1)"
python run_all.py                    # Track 1, minutes: hashes, equivalence, tests; seals a new runs/<timestamp>/
python run_all.py --full --workers 13 # Track 2, about 35 min with 13 processes: reruns everything: canonical outputs and `sumario.json` byte-identical, slope log equal as text, E1 to E8 equal in value
```

Expected end of the first check:

```text
seal 20261222T230416Z: 66 files, 0 mismatches, chain_head 156df4a7f4611a165d03bd403934ef4396080cdca19501405cbd32cc55002745
```

Zero local setup: [open the replication notebook in Colab](https://colab.research.google.com/github/ulissesflores/cellular-inference-mesh/blob/main/colab/replication.ipynb)
(**Runtime -> Run all**). Container: `docker build -t cellular-inference-mesh:0.4.1 . && docker run --rm cellular-inference-mesh:0.4.1`.

## Results

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/results-en-dark.svg">
  <img src="assets/brand/results-en-light.svg" width="100%" alt="p99 latency against the cloud fallback rate, 0 to 100%, for both arms: the baseline p99 rises from about 1,580 ms to 1,840 ms as fallback grows and the proposed p99 falls from about 1,590 ms to 1,390 ms; the chord between the two ends (Equation 4 of the article) is shown dashed">
</picture>

| Metric (n = 300 replicates, 95% interval) | Baseline | Proposed | Ratio |
|---|---:|---:|---:|
| p99 latency, nominal | 1,740.06 ± 0.55 ms | 1,576.04 ± 0.97 ms | 1.10x |
| Cloud fallback rate | 29.95% ± 0.03% | 4.10% ± 0.01% | 7.30x |
| Cloud cost per replicate (1,800 s) | US$ 0.08085 ± 0.00009 | US$ 0.00410 ± 0.00001 | 19.74x |
| p99 latency, partition | 1,798.93 ms | 1,588.21 ms | 1.13x |

| Question (analysis package) | Measured |
|---|---|
| Edge utilization at the canonical load | 59.5% (baseline), 73.9% (proposed); proposed arm with 4.1% fallback at 2.4, 2.6 and 2.8 commands/s per vehicle: 88.7%, 96.3% and 99.9% (E3, 10 replicates per point) |
| Share of the p99 that is queueing | 0.2 ms (baseline), 25 ms (proposed, 1.6%): unpaired differences of means; paired on the 20 seeds shared with the no-queue run they are −0.6 ± 2.9 ms (indistinguishable from zero) and +23.1 ± 4.5 ms (95% CI) |
| Baseline p99, fallback 30% -> 4.1% | −127 ms (± 6) |
| Proposed p99, fallback 30% -> 4.1% | +44 ms (± 5) |
| Net difference between the canonical cells | −162.9 ms = −230.5 (speculative cloud) + 22.2 (attestation) + 1.8 (adapter) + 43.7 (lower fallback); the rounded parts add to −162.8 |
| Real saturation, proposed, 4.1% / 10% / 30% fallback | p99 3,813 / 2,274 / 1,571 ms |

The cost is per replicate of 1,800 simulated seconds, not per command. The architecture documented in
[`docs/algorithm.md`](docs/algorithm.md) has nine techniques; three of them change the simulated latency (speculative
decoding, 2-of-3 attestation, adapter loading).

## What is and is not claimed

| Claimed | Not claimed | Frozen |
|---|---|---|
| The simulator reproduces `output/results.json` and `output/raw_replicas.jsonl` byte for byte. Recorded on macOS (arm64): outputs made with CPython 3.14.4 were reproduced with 3.14.10 (article, Section 6.1; sealed run); no run record exists for other operating systems or processors; CI runs the seal and the tests, not `--full` | That any number describes a real fleet: parameters come from the literature and the simulated cloud has no capacity limit or queue | `output/results.json`, `output/raw_replicas.jsonl`, `analysis/resultados/*.json` |
| In the simulator the p99 responds to the fallback rate, and the saturation explanation is not supported | That the Pareto theorem or the analytical bounds in `docs/` were re-validated | `src/` (SHA-256 in `output/experiment_provenance.json`; `src/__init__.py` still reads 0.3.2 so the recorded hashes hold) |
| The numbers of the article's abstract, tables and results equal the frozen data, rounded as printed | That the hypotheses file has a public timestamp: its date is declared by the author | `analysis/HIPOTESES-ANTES-DE-E2-E3.md` (SHA-256 printed in the article) |

The 0.3.x code, tests and figures, kept unchanged, name Addverb and its Zippy vehicles: the 0.3.x baseline was modelled on the company's public descriptions, which publish no latency metrics, and its 30% fallback rate is a fixed input of the code. Where those files say "empirical", the numbers are that input or measurements in this simulator; no company data was used.

## Integrity

`python run_all.py --verify-seal runs/<timestamp>` recomputes `checksums.sha256` (code, tests, analysis, sealed
outputs, the run's package freeze) and the `chain_head` of `manifest.json`, and names any file that changed. The
two seals (re-derivable results versus frozen evidence) and what cannot be re-run are in
[`REPRODUCIBILITY.md`](REPRODUCIBILITY.md). Files that cannot carry a header without breaking a recorded hash are
documented in [`docs/code-reference.md`](docs/code-reference.md); design decisions are in [`docs/adr/`](docs/adr/).

## Layout

```text
cellular-inference-mesh/
  run_all.py            single entry point: verify, test, (--full) rerun, seal
  REPRODUCIBILITY.md    two seals, two tracks, what cannot be re-run
  src/                  the simulator (hash-locked, version 0.3.2 code)
  analysis/             instrumentation, experiments E1-E8, figures, hypotheses, results
  output/               canonical results of the 0.3.x run
  runs/<timestamp>/     sealed run record
  tests/                pytest: math, simulation, integrity, headline and table numbers of the article
  scripts/              provenance, hash table, Pareto enumeration, conjecture plot
  docs/                 algorithm, theorem, proofs, conjecture (annotated), code reference, ADRs
  colab/                replication notebook
  assets/               README artwork (by code) and the terminal recording
  .github/              CI, CodeQL, Scorecard, Dependabot, hash-pinned requirements
```

## Author

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/lab-lockup-dark.png">
  <img src="assets/brand/lab-lockup-light.png" height="44" alt="Codex Hash Research Laboratory">
</picture>

**Carlos Ulisses Flores**, Codex Hash Research Laboratory ·
[![ORCID](https://img.shields.io/badge/ORCID-0000--0002--6034--7765-a6ce39?logo=orcid&logoColor=white)](https://orcid.org/0000-0002-6034-7765)
[![Lattes](https://img.shields.io/badge/Lattes-6905246706890561-blue)](https://lattes.cnpq.br/6905246706890561)
[![Website](https://img.shields.io/badge/web-ulissesflores.com-black)](https://ulissesflores.com) ·
[Page of this repository](https://ulissesflores.com/en/repositorios/cellular-inference-mesh)

Security reports: [private advisory form](https://github.com/ulissesflores/cellular-inference-mesh/security/advisories/new) ([`SECURITY.md`](SECURITY.md)).

## Citation

Cite the software by its **concept DOI**, which always resolves to the latest version; each release also has its own
version DOI. The article has its own record and is cited separately. [`CITATION.cff`](CITATION.cff) renders GitHub's
"Cite this repository" button.

The tree is at version 0.4.1. The archived releases and their version DOIs are listed on the [Zenodo record](https://doi.org/10.5281/zenodo.20108648).

```bibtex
@software{flores_cellular_inference_mesh,
  author    = {Flores, Carlos Ulisses},
  title     = {{Cellular Inference Mesh: discrete-event simulator of edge-cloud LLM
               inference and the re-examination of its saturation conjecture}},
  publisher = {Zenodo},
  version   = {0.4.1},
  doi       = {10.5281/zenodo.20108648},
  url       = {https://doi.org/10.5281/zenodo.20108648}
}
```

```bibtex
@techreport{flores_fallback_p99_2026_en,
  author      = {Flores, Carlos Ulisses},
  title       = {{What the fallback rate moves in the p99 of a simulated edge--cloud inference mesh}},
  institution = {Codex Hash Research Laboratory},
  type        = {Codex Hash Research Report},
  number      = {2026-09},
  year        = {2026},
  doi         = {10.5281/zenodo.25514767},
  url         = {https://doi.org/10.5281/zenodo.25514767}
}

@techreport{flores_fallback_p99_2026_pt,
  author      = {Flores, Carlos Ulisses},
  title       = {{O que a taxa de conting{\^e}ncia move no p99 de uma malha de infer{\^e}ncia borda-nuvem simulada}},
  institution = {Codex Hash Research Laboratory},
  type        = {Codex Hash Research Report},
  number      = {2026-09},
  year        = {2026},
  language    = {portuguese},
  doi         = {10.5281/zenodo.25514743},
  url         = {https://doi.org/10.5281/zenodo.25514743}
}
```

## License

Code under [Apache-2.0](LICENSE); data, figures and text under [CC BY 4.0](LICENSES/CC-BY-4.0.txt); the laboratory
mark is not licensed ([`NOTICE`](NOTICE), [`REUSE.toml`](REUSE.toml)).

## Anchor references

- Dean, J., & Barroso, L. A. (2013). The tail at scale. *Communications of the ACM, 56*(2), 74–80. https://doi.org/10.1145/2408776.2408794
- Leviathan, Y., Kalman, M., & Matias, Y. (2023). Fast inference from transformers via speculative decoding. *Proceedings of the 40th International Conference on Machine Learning* (PMLR Vol. 202, pp. 19274–19286). https://proceedings.mlr.press/v202/leviathan23a.html
- Patel, P., Choukse, E., Zhang, C., Shah, A., Goiri, Í., Maleki, S., & Bianchini, R. (2024). Splitwise: Efficient generative LLM inference using phase splitting. *2024 ACM/IEEE 51st Annual International Symposium on Computer Architecture (ISCA)* (pp. 118–132). IEEE. https://doi.org/10.1109/ISCA59077.2024.00019
- Rose, S., Borchert, O., Mitchell, S., & Connelly, S. (2020). *Zero trust architecture* (NIST SP 800-207). https://doi.org/10.6028/NIST.SP.800-207
- Shapley, L. S. (1953). A value for *n*-person games. In H. W. Kuhn & A. W. Tucker (Eds.), *Contributions to the theory of games* (Vol. 2, pp. 307–318). Princeton University Press. https://doi.org/10.1515/9781400881970-018
- van der Ham, R. (2018). salabim: Discrete event simulation and animation in Python. *Journal of Open Source Software, 3*(27), Article 767. https://doi.org/10.21105/joss.00767
