<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-it-dark.svg">
  <img src="assets/brand/banner-it-light.svg" width="100%" alt="Cellular Inference Mesh. L'edge non era saturo: il p99 è il quantile di una miscela di due rami">
</picture>

<h3>Un simulatore a eventi discreti dell'inferenza di LLM edge–cloud e il riesame della congettura formulata dalle sue versioni precedenti.</h3>

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.20108648.svg)](https://doi.org/10.5281/zenodo.20108648)
[![Code: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![Data and text: CC BY 4.0](https://img.shields.io/badge/data%20%26%20text-CC%20BY%204.0-lightgrey.svg)](LICENSES/CC-BY-4.0.txt)
[![Python 3.14](https://img.shields.io/badge/python-3.14-blue.svg)](requirements.lock)
[![tests](https://img.shields.io/badge/tests-75_passing-brightgreen.svg)](tests/)
[![CI](https://github.com/ulissesflores/cellular-inference-mesh/actions/workflows/ci.yml/badge.svg)](https://github.com/ulissesflores/cellular-inference-mesh/actions/workflows/ci.yml)
[![REUSE compliant](https://img.shields.io/badge/REUSE-compliant-green.svg)](REUSE.toml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/ulissesflores/cellular-inference-mesh/badge)](https://scorecard.dev/viewer/?uri=github.com/ulissesflores/cellular-inference-mesh)
[![reproducible](https://img.shields.io/badge/reproducible-SHA--256_seal-blueviolet.svg)](REPRODUCIBILITY.md)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ulissesflores/cellular-inference-mesh/blob/main/colab/replication.ipynb)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18552/badge)](https://www.bestpractices.dev/projects/18552)

[English](README.md) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · **Italiano** · [עברית](README.he.md)

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/findings-it-dark.svg">
  <img src="assets/brand/findings-it-light.svg" width="100%" alt="Quattro risultati, nel simulatore. Utilizzo dell'edge misurato al 59% (linea di base) e al 74% (proposta), non il 96% che la congettura assumeva. L'accodamento aggiunge 25 ms a un p99 di 1.577 ms. Il p99 della linea di base scende di 127 ms quando il tasso di fallback passa dal 30% al 4,1%. La differenza di 162,9 ms tra le celle canoniche è −230,5 ms dal ramo cloud speculativo più veloce, +22,2 ms di attestazione, +1,8 ms di adattatore e +43,7 ms dal minor tasso di fallback.">
</picture>

<picture>
  <img src="assets/demo/verify.gif" width="100%" alt="Registrazione del terminale: run_all.py --verify-seal ricalcola le somme di controllo dell'esecuzione sigillata e riporta zero divergenze; poi pytest esegue i test">
</picture>
<p align="center"><sub>Riproduzione della verifica sigillata, senza rete. Scriptata con <a href="https://github.com/charmbracelet/vhs">vhs</a> in <a href="assets/demo/">assets/demo/</a>; registrata da un checkout pulito dopo il sigillo finale.</sub></p>

> [!IMPORTANT]
> **Risultato.** In questo simulatore l'edge non è saturo al carico canonico: l'utilizzo misurato è 59% (linea di base) e
> 74% (proposta). L'accodamento non ha un effetto rilevabile sul p99 della linea di base e aggiunge circa 25 ms nella
> proposta. Il p99 risponde al tasso di fallback verso il cloud: quello della linea di base scende di 127 ms (7,3%)
> quando il tasso passa dal 30% al 4,1%. È il quantile di una miscela di due rami e sta tra i loro p99. Il rapporto di
> 1,10x tra i bracci dipende soprattutto dal ramo cloud più veloce della proposta (decodifica speculativa, −230,5 ms), in
> parte compensato dall'attestazione (+22,2 ms) e dalla riduzione del tasso di fallback all'interno della proposta
> (+43,7 ms). A 2,6 comandi/s per veicolo, ridurre il tasso di fallback dal 30% al 4,1% porta l'utilizzo dell'edge dal
> 77% al 96% e il p99 da 1.571 ms a 3.813 ms; in questo modello la capacità del cloud è illimitata. I risultati valgono per il
> simulatore, non per una flotta reale.

## L'articolo

*Che cosa muove il tasso di ripiego (fallback) nel p99 di una rete di inferenza edge–cloud simulata* (Codex Hash Research Report
2026-09), in inglese e in portoghese (Brasile). L'articolo è depositato in record Zenodo propri: edizione inglese [PDF](docs/paper/paper-final-en.pdf), DOI [10.5281/zenodo.25514767](https://doi.org/10.5281/zenodo.25514767); edizione in portoghese (Brasile) [PDF](docs/paper/paper-final.pdf), DOI [10.5281/zenodo.25514743](https://doi.org/10.5281/zenodo.25514743). Il DOCX di ciascuna edizione è accanto al suo PDF. I test
in [`tests/test_paper_numbers.py`](tests/test_paper_numbers.py) confrontano numeri selezionati dell'articolo con i dati congelati. I lettori di spagnolo, italiano ed ebraico sono serviti
dall'edizione inglese.

## Che cosa apporta questo lavoro

1. **Un riesame sul posto.** L'affermazione della serie 0.3.x resta in [`docs/saturated-pipeline-conjecture.md`](docs/saturated-pipeline-conjecture.md)
   con una nota di stato: esaminata, non sostenuta nel simulatore ([ADR 0001](docs/adr/0001-re-examine-the-conjecture-in-place.md)).
2. **Un pacchetto di analisi** ([`analysis/`](analysis/)): strumentazione del simulatore che coincide in
   sette campi di riepilogo di `output/raw_replicas.jsonl` nelle 200 repliche di E1 (100 per braccio), esperimenti da E1 a E8, il quantile di una miscela
   di due rami, un fattoriale 2x2 con attribuzione di Shapley e le ipotesi che l'autore data a prima di E2 ed E3 (SHA-256 stampato
   nell'articolo).
3. **Un record sigillato e rieseguibile.** `python run_all.py --full` riesegue il Monte Carlo canonico (300 repliche x
   3 scenari x 2 bracci x 1.800 secondi simulati, seme 42) ed E1–E8, e richiede che gli output canonici e `sumario.json` siano identici byte per byte a quelli salvati, il log delle pendenze coincida come testo (spazi iniziali e finali ignorati) e i valori di E1–E8 coincidano;
   `--verify-seal` ricalcola il sigillo in pochi secondi.

## In sintesi

| | |
|---|---|
| Simulatore | Modello a eventi discreti in Salabim: 10 veicoli inviano comandi vocali a un edge da 32 core; una frazione va al cloud |
| Bracci | linea di base (30% di fallback, senza decodifica speculativa) e proposta (4,1% di fallback, ramo cloud speculativo, attestazione 2-su-3, caricamento dell'adattatore) |
| Esecuzione canonica | 300 repliche x 3 scenari x 2 bracci; `output/results.json`, `output/raw_replicas.jsonl` |
| Riesame | da E1 a E8 (da 10 a 100 repliche per punto); `analysis/resultados/sumario.json` |
| Sigillo | `runs/<timestamp>/` con `manifest.json`, `checksums.sha256`, `pip-freeze.txt`, `run.log` |
| Ambiente | Python 3.14.10, `requirements.lock` (versioni di esecuzione e di test); la CI installa con `--require-hashes` |

## Avvio rapido

```bash
git clone https://github.com/ulissesflores/cellular-inference-mesh.git
cd cellular-inference-mesh
python3.14 -m venv .venv && . .venv/bin/activate
pip install --require-hashes --no-deps -r .github/requirements/ci.txt
python run_all.py --verify-seal "$(ls -d runs/*/ | tail -1)"
python run_all.py                    # Percorso 1, minuti: hash, equivalenza, test; sigilla un nuovo runs/<timestamp>/
python run_all.py --full --workers 13 # Percorso 2, circa 35 min con 13 processi: riesegue la simulazione canonica e E1–E8: output canonici e `sumario.json` identici byte per byte, log delle pendenze uguale come testo, E1–E8 uguali nei valori
```

Fine attesa del primo controllo:

```text
seal 20261222T230416Z: 66 files, 0 mismatches, chain_head 156df4a7f4611a165d03bd403934ef4396080cdca19501405cbd32cc55002745
```

Senza alcuna configurazione locale: [apri il notebook di replicazione in Colab](https://colab.research.google.com/github/ulissesflores/cellular-inference-mesh/blob/main/colab/replication.ipynb)
(**Runtime -> Run all**). Container: `docker build -t cellular-inference-mesh:0.4.1 . && docker run --rm cellular-inference-mesh:0.4.1`.

## Risultati

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/results-it-dark.svg">
  <img src="assets/brand/results-it-light.svg" width="100%" alt="Latenza p99 contro il tasso di fallback verso il cloud, da 0 a 100%, per i due bracci: il p99 della linea di base sale da 1.575 ms a 1.839 ms al crescere del tasso di fallback e il p99 della proposta scende, nel complesso, da 1.590 ms a 1.386 ms; la corda tra i due estremi (Equazione 4 dell'articolo) è tratteggiata">
</picture>

| Metrica (n = 300 repliche, intervallo al 95%) | Linea di base | Proposta | Rapporto |
|---|---:|---:|---:|
| Latenza p99, nominale | 1.740,06 ± 0,55 ms | 1.576,04 ± 0,97 ms | 1,10x |
| Tasso di fallback verso il cloud | 29,95% ± 0,03% | 4,10% ± 0,01% | 7,30x |
| Costo cloud per replica (1.800 s) | US$ 0,08085 ± 0,00009 | US$ 0,00410 ± 0,00001 | 19,74x |
| Latenza p99, partizione | 1.798,93 ± 1,07 ms | 1.588,21 ± 1,10 ms | 1,13x |

| Domanda (pacchetto di analisi) | Misurato |
|---|---|
| Utilizzo dell'edge al carico canonico | 59,5% (linea di base), 73,9% (proposta); braccio proposto con 4,1% di fallback a 2,4, 2,6 e 2,8 comandi/s per veicolo: 88,7%, 96,3% e 99,9% (E3, 10 repliche per punto) |
| Quota del p99 dovuta all'accodamento | 0,2 ms (linea di base), 25 ms (proposta, 1,6%): differenze di medie non appaiate; appaiate sui 20 seed condivisi con l'esecuzione senza coda, sono −0,6 ± 2,9 ms (indistinguibile da zero) e +23,1 ± 4,5 ms (IC al 95%) |
| p99 della linea di base, fallback 30% -> 4,1% | −127 ms (± 6) |
| p99 della proposta, fallback 30% -> 4,1% | +44 ms (± 5) |
| Differenza netta tra le due celle ai tassi di fallback canonici (E2 ed E5, 20 repliche per cella; −164,0 ms nell'esecuzione canonica) | −162,9 ms = −230,5 (cloud speculativo) + 22,2 (attestazione) + 1,8 (adattatore) + 43,7 (minor tasso di fallback); le parti arrotondate sommano −162,8 |
| 2,6 comandi/s per veicolo, proposta, fallback al 4,1% / 10% / 30% | p99 3.813 / 2.274 / 1.571 ms |

Il costo è per replica di 1.800 secondi simulati, non per comando. L'architettura definita in
[`docs/theorem.md`](docs/theorem.md) ha nove tecniche; tre di esse cambiano la latenza simulata (decodifica
speculativa, attestazione 2-su-3, caricamento dell'adattatore).

## Che cosa è e che cosa non è affermato

| Affermato | Non affermato | Congelato |
|---|---|---|
| Il simulatore riproduce `output/results.json` e `output/raw_replicas.jsonl` byte per byte. Registrato su macOS (arm64): output prodotti con CPython 3.14.4 sono stati riprodotti con 3.14.10 (articolo, sezione 6.1; esecuzione sigillata); non esiste registro di esecuzione su altri sistemi operativi né processori; la CI esegue il sigillo e i test, non `--full` | Che un qualsiasi numero descriva una flotta reale: i parametri sono valori della letteratura e ipotesi di modellazione, e il cloud simulato non ha limiti di capacità né coda | `output/results.json`, `output/raw_replicas.jsonl`, `analysis/resultados/*.json` |
| Nel simulatore il p99 risponde al tasso di fallback, e la spiegazione per saturazione non regge | Che il teorema di Pareto o i limiti analitici in `docs/` siano stati rivalidati | `src/` (SHA-256 in `output/experiment_provenance.json`; `src/__init__.py` riporta ancora 0.3.2 perché gli hash registrati valgano) |
| I numeri dell'articolo elencati nei test sono uguali ai dati congelati | Che il file delle ipotesi abbia un timestamp pubblico: la sua data è dichiarata dall'autore | `analysis/HIPOTESES-ANTES-DE-E2-E3.md` (SHA-256 stampato nell'articolo) |

Il simulatore della 0.3.2, conservato senza modifiche, e le figure conservate nominano Addverb e i suoi veicoli Zippy: la linea di base della 0.3.x è stata modellata sulle descrizioni pubbliche dell'azienda, che non pubblicano metriche di latenza, e il tasso di fallback del 30% è un input fisso del codice. Dove quei file dicono "empirical", i numeri sono ipotesi, confronti fissati nel codice o output di questo simulatore; nessun dato dell'azienda è stato usato.

## Integrità

`python run_all.py --verify-seal runs/20261222T230416Z` ricalcola `checksums.sha256` (codice, test, analisi, output
sigillati, il congelamento dei pacchetti dell'esecuzione) e il `chain_head` di `manifest.json`, e nomina i file di quell'elenco che
mancano o sono cambiati. I due sigilli (risultati rideducibili contro evidenza congelata) e ciò che non può essere rieseguito sono in
[`REPRODUCIBILITY.md`](REPRODUCIBILITY.md). I file che non possono portare un'intestazione senza rompere un hash
registrato sono documentati in [`docs/code-reference.md`](docs/code-reference.md); le decisioni di progetto sono in
[`docs/adr/`](docs/adr/).

## Struttura

```text
cellular-inference-mesh/
  run_all.py            single entry point: verify, test, (--full) rerun, seal
  REPRODUCIBILITY.md    two seals, two tracks, what cannot be re-run
  src/                  the simulator (hash-locked, version 0.3.2 code)
  analysis/             instrumentation, experiments E1-E8, figures, hypotheses, results
  output/               canonical results of the 0.3.x run
  runs/<timestamp>/     sealed run record
  tests/                pytest: math, simulation, integrity, selected numbers of the article
  scripts/              provenance, hash table, Pareto enumeration, conjecture plot
  docs/                 algorithm, theorem, proofs, conjecture (annotated), code reference, ADRs
  colab/                replication notebook
  assets/               README artwork (by code) and the terminal recording
  .github/              CI, CodeQL, Scorecard, Dependabot, hash-pinned requirements
```

## Autore

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/lab-lockup-dark.png">
  <img src="assets/brand/lab-lockup-light.png" height="44" alt="Codex Hash Research Laboratory">
</picture>

**Carlos Ulisses Flores**, Codex Hash Research Laboratory ·
[![ORCID](https://img.shields.io/badge/ORCID-0000--0002--6034--7765-a6ce39?logo=orcid&logoColor=white)](https://orcid.org/0000-0002-6034-7765)
[![Lattes](https://img.shields.io/badge/Lattes-6905246706890561-blue)](https://lattes.cnpq.br/6905246706890561)
[![Website](https://img.shields.io/badge/web-ulissesflores.com-black)](https://ulissesflores.com) ·
[Pagina di questo repository](https://ulissesflores.com/it/repositorios/cellular-inference-mesh)

Segnalazioni di sicurezza: [modulo privato di avviso](https://github.com/ulissesflores/cellular-inference-mesh/security/advisories/new) ([`SECURITY.md`](SECURITY.md)).

## Citazione

Cita il software tramite il suo **DOI di concetto**, che risolve sempre all'ultima versione; ogni release ha anche il
proprio DOI di versione. L'articolo ha un record proprio e si cita separatamente. [`CITATION.cff`](CITATION.cff)
alimenta il pulsante "Cite this repository" di GitHub.

L'albero è alla versione 0.4.1. Le versioni archiviate e i loro DOI sono elencati nel [record Zenodo](https://doi.org/10.5281/zenodo.20108648).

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

## Licenza

Codice sotto [Apache-2.0](LICENSE); dati, figure e testo sotto [CC BY 4.0](LICENSES/CC-BY-4.0.txt); il marchio del
laboratorio non è concesso in licenza ([`NOTICE`](NOTICE), [`REUSE.toml`](REUSE.toml)).

## Riferimenti di ancoraggio

- Dean, J., & Barroso, L. A. (2013). The tail at scale. *Communications of the ACM, 56*(2), 74–80. https://doi.org/10.1145/2408776.2408794
- Leviathan, Y., Kalman, M., & Matias, Y. (2023). Fast inference from transformers via speculative decoding. *Proceedings of the 40th International Conference on Machine Learning* (PMLR Vol. 202, pp. 19274–19286). https://proceedings.mlr.press/v202/leviathan23a.html
- Patel, P., Choukse, E., Zhang, C., Shah, A., Goiri, Í., Maleki, S., & Bianchini, R. (2024). Splitwise: Efficient generative LLM inference using phase splitting. *2024 ACM/IEEE 51st Annual International Symposium on Computer Architecture (ISCA)* (pp. 118–132). IEEE. https://doi.org/10.1109/ISCA59077.2024.00019
- Rose, S., Borchert, O., Mitchell, S., & Connelly, S. (2020). *Zero trust architecture* (NIST SP 800-207). https://doi.org/10.6028/NIST.SP.800-207
- Shapley, L. S. (1953). A value for *n*-person games. In H. W. Kuhn & A. W. Tucker (Eds.), *Contributions to the theory of games* (Vol. 2, pp. 307–318). Princeton University Press. https://doi.org/10.1515/9781400881970-018
- van der Ham, R. (2018). salabim: Discrete event simulation and animation in Python. *Journal of Open Source Software, 3*(27), Article 767. https://doi.org/10.21105/joss.00767

## Correzione

Le versioni 0.3.x attribuivano il piccolo guadagno sul p99 a un edge vicino al 96% di utilizzo; l'utilizzo misurato è 59%
e 74%. Il loro changelog dice che le repliche estraggono i parametri; il codice varia solo il seme. La versione 0.3.2
resta archiviata con il proprio DOI ([10.5281/zenodo.20109260](https://doi.org/10.5281/zenodo.20109260)).
