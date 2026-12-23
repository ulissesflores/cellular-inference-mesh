<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-es-dark.svg">
  <img src="assets/brand/banner-es-light.svg" width="100%" alt="Cellular Inference Mesh. El borde no estaba saturado: el p99 es el cuantil de una mezcla de dos ramas">
</picture>

<h3>Un simulador de eventos discretos de inferencia de LLM borde–nube y el reexamen de la conjetura que formularon sus versiones anteriores.</h3>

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

[English](README.md) · [Português (Brasil)](README.pt-BR.md) · **Español** · [Italiano](README.it.md) · [עברית](README.he.md)

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/findings-es-dark.svg">
  <img src="assets/brand/findings-es-light.svg" width="100%" alt="Cuatro hallazgos, en el simulador. Utilización del borde medida en 59 % (línea base) y 74 % (propuesta), no el 96 % que suponía la conjetura. La cola añade 25 ms a un p99 de 1.577 ms. El p99 de la línea base baja 127 ms cuando la tasa de contingencia pasa de 30 % a 4,1 %. La diferencia de 162,9 ms entre las celdas canónicas es −230,5 ms de la rama de nube especulativa más rápida, +22,2 ms de atestación, +1,8 ms de adaptador y +43,7 ms de la menor tasa de contingencia.">
</picture>

<picture>
  <img src="assets/demo/verify.gif" width="100%" alt="Grabación de terminal: run_all.py --verify-seal recalcula las sumas de verificación de la ejecución sellada e informa cero divergencias; después pytest ejecuta las pruebas que fijan las cifras principales y de las tablas del artículo">
</picture>
<p align="center"><sub>Reproducción de la verificación sellada, sin red. Guionizada con <a href="https://github.com/charmbracelet/vhs">vhs</a> en <a href="assets/demo/">assets/demo/</a>; grabada desde un checkout limpio después del sello final.</sub></p>

> [!IMPORTANT]
> **Hallazgo.** Las versiones 0.3.x decían que la latencia p99 de la malla es insensible a la tasa de contingencia hacia
> la nube porque el borde está saturado (utilización cercana a 0,96). En este simulador no lo está: la utilización medida
> del borde es 59 % (línea base) y 74 % (propuesta); la cola añade 0,2 ms y 25 ms al p99; el p99 de la línea base baja
> 127 ms (7,3 %) cuando la tasa de contingencia pasa de 30 % a 4,1 %. El p99 es el cuantil de una mezcla de dos ramas y
> queda entre los p99 de ambas. La razón de 1,10x entre los brazos se debe sobre todo a la rama de nube más rápida de la
> propuesta (decodificación especulativa, −230,5 ms), compensada en parte por la atestación (+22,2 ms) y por la
> reducción de la tasa de contingencia dentro de la propuesta (+43,7 ms). Bajo saturación real (2,6 comandos/s por
> vehículo), reducir la tasa de contingencia eleva el p99 de 1.571 ms a 3.813 ms, porque la nube simulada no tiene cola.
> Los resultados valen para el simulador, no para una flota real.

## El artículo

*Qué mueve la tasa de contingencia en el p99 de una malla de inferencia borde–nube simulada* (Codex Hash Research
Report 2026-09), en inglés y en portugués (Brasil). El artículo está depositado en registros propios de Zenodo: edición en inglés [PDF](docs/paper/paper-final-en.pdf), DOI [10.5281/zenodo.25514767](https://doi.org/10.5281/zenodo.25514767); edición en portugués (Brasil) [PDF](docs/paper/paper-final.pdf), DOI [10.5281/zenodo.25514743](https://doi.org/10.5281/zenodo.25514743). El DOCX de cada edición está junto a su PDF.
Las cifras principales y de las tablas son aserciones en
[`tests/test_paper_numbers.py`](tests/test_paper_numbers.py). Los lectores de español, italiano y hebreo son atendidos
por la edición en inglés.

## Origen y qué cambió

Este repositorio nació en mayo de 2026 como trabajo académico: las versiones 0.1.0 a 0.3.2 acompañaron un informe de
un curso de posgrado, y el PDF y el DOCX de ese informe entraron en `docs/paper/` después de la versión 0.3.2. Dos
cosas en esas versiones estaban mal: la conjetura del pipeline saturado explicaba la pequeña mejora del p99 por un
borde cerca del 96 % de utilización que nunca se calculó (la utilización medida es 59 % y 74 %), y el changelog de la
0.3.0 dice que las réplicas sortean parámetros, mientras que el código solo varía la semilla; la integración continua
también fallaba en la instalación en cada ejecución. La versión 0.4.0 quita el informe del árbol actual, corrige la
instalación, instrumenta el simulador sin modificarlo, reexamina la conjetura en su lugar ([ADR 0001](docs/adr/0001-re-examine-the-conjecture-in-place.md)) y añade el artículo
de arriba como compañero del paquete. Los archivos anteriores siguen en el historial de git (commit [`7175369`](https://github.com/ulissesflores/cellular-inference-mesh/commit/7175369)), y la versión
0.3.2 sigue archivada con su propio DOI ([10.5281/zenodo.20109260](https://doi.org/10.5281/zenodo.20109260)).

## Qué aporta este trabajo

1. **Un reexamen en el lugar.** La afirmación de la serie 0.3.x permanece en [`docs/saturated-pipeline-conjecture.md`](docs/saturated-pipeline-conjecture.md)
   con una nota de estado: examinada, no sustentada en el simulador ([ADR 0001](docs/adr/0001-re-examine-the-conjecture-in-place.md)).
2. **Un paquete de análisis** ([`analysis/`](analysis/)): instrumentación del simulador que reproduce
   `output/raw_replicas.jsonl` réplica a réplica, experimentos E1 a E8, el cuantil exacto de una mezcla de dos ramas,
   un factorial 2x2 con atribución de Shapley y las hipótesis escritas antes de E2 y E3 (SHA-256 impreso en el artículo).
3. **Un registro sellado y reejecutable.** `python run_all.py --full` reejecuta el Monte Carlo canónico (300 réplicas x
   3 escenarios x 2 brazos x 1.800 segundos simulados, semilla 42) y E1 a E8, y exige que las salidas canónicas y el `sumario.json` sean idénticos byte a byte a los guardados, el registro de las pendientes coincida como texto (espacios al inicio y al final ignorados) y los valores de E1 a E8 sean iguales;
   `--verify-seal` recalcula el sello en segundos.

## De un vistazo

| | |
|---|---|
| Simulador | Modelo de eventos discretos en Salabim: 10 vehículos envían comandos de voz a un borde de 32 núcleos; una fracción va a la nube |
| Brazos | línea base (30 % de contingencia, sin decodificación especulativa) y propuesta (4,1 % de contingencia, rama de nube especulativa, atestación 2-de-3, carga de adaptador) |
| Ejecución canónica | 300 réplicas x 3 escenarios x 2 brazos; `output/results.json`, `output/raw_replicas.jsonl` |
| Reexamen | E1 a E8 (10 a 100 réplicas por punto); `analysis/resultados/sumario.json` |
| Sello | `runs/<timestamp>/` con `manifest.json`, `checksums.sha256`, `pip-freeze.txt`, `run.log` |
| Entorno | Python 3.14.10, `requirements.lock` (sellado); la CI instala con `--require-hashes` |

## Inicio rápido

```bash
git clone https://github.com/ulissesflores/cellular-inference-mesh.git
cd cellular-inference-mesh
python3.14 -m venv .venv && . .venv/bin/activate
pip install --require-hashes --no-deps -r .github/requirements/ci.txt
python run_all.py --verify-seal "$(ls -d runs/*/ | tail -1)"
python run_all.py                    # Vía 1, minutos: hashes, equivalencia, pruebas; sella un nuevo runs/<timestamp>/
python run_all.py --full --workers 13 # Vía 2, unos 35 min con 13 procesos: reejecuta todo: salidas canónicas y `sumario.json` idénticos byte a byte, registro de pendientes igual como texto, E1 a E8 iguales en valor
```

Final esperado de la primera verificación:

```text
seal 20261222T230416Z: 66 files, 0 mismatches, chain_head 156df4a7f4611a165d03bd403934ef4396080cdca19501405cbd32cc55002745
```

Sin configuración local: [abre el cuaderno de replicación en Colab](https://colab.research.google.com/github/ulissesflores/cellular-inference-mesh/blob/main/colab/replication.ipynb)
(**Runtime -> Run all**). Contenedor: `docker build -t cellular-inference-mesh:0.4.1 . && docker run --rm cellular-inference-mesh:0.4.1`.

## Resultados

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/results-es-dark.svg">
  <img src="assets/brand/results-es-light.svg" width="100%" alt="Latencia p99 frente a la tasa de contingencia hacia la nube, de 0 a 100 %, para los dos brazos: el p99 de la línea base sube de unos 1.580 ms a 1.840 ms al crecer la tasa de contingencia y el p99 de la propuesta baja de unos 1.590 ms a 1.390 ms; la cuerda entre los dos extremos (Ecuación 4 del artículo) aparece discontinua">
</picture>

| Métrica (n = 300 réplicas, intervalo del 95 %) | Línea base | Propuesta | Razón |
|---|---:|---:|---:|
| Latencia p99, nominal | 1.740,06 ± 0,55 ms | 1.576,04 ± 0,97 ms | 1,10x |
| Tasa de contingencia hacia la nube | 29,95 % ± 0,03 % | 4,10 % ± 0,01 % | 7,30x |
| Costo de nube por réplica (1.800 s) | US$ 0,08085 ± 0,00009 | US$ 0,00410 ± 0,00001 | 19,74x |
| Latencia p99, partición | 1.798,93 ms | 1.588,21 ms | 1,13x |

| Pregunta (paquete de análisis) | Medido |
|---|---|
| Utilización del borde a la carga canónica | 59,5 % (línea base), 73,9 % (propuesta); brazo propuesto con 4,1 % de contingencia a 2,4, 2,6 y 2,8 comandos/s por vehículo: 88,7 %, 96,3 % y 99,9 % (E3, 10 réplicas por punto) |
| Parte del p99 que es cola | 0,2 ms (línea base), 25 ms (propuesta, 1,6 %): diferencias de medias no pareadas; pareadas en las 20 semillas que comparte con la ejecución sin cola, son −0,6 ± 2,9 ms (indistinguible de cero) y +23,1 ± 4,5 ms (IC del 95 %) |
| p99 de la línea base, contingencia 30 % -> 4,1 % | −127 ms (± 6) |
| p99 de la propuesta, contingencia 30 % -> 4,1 % | +44 ms (± 5) |
| Diferencia neta entre las celdas canónicas | −162,9 ms = −230,5 (nube especulativa) + 22,2 (atestación) + 1,8 (adaptador) + 43,7 (menor tasa de contingencia); las partes redondeadas suman −162,8 |
| Saturación real, propuesta, contingencia de 4,1 % / 10 % / 30 % | p99 3.813 / 2.274 / 1.571 ms |

El costo es por réplica de 1.800 segundos simulados, no por comando. La arquitectura documentada en
[`docs/algorithm.md`](docs/algorithm.md) tiene nueve técnicas; tres de ellas cambian la latencia simulada (decodificación
especulativa, atestación 2-de-3, carga de adaptador).

## Qué se afirma y qué no

| Se afirma | No se afirma | Congelado |
|---|---|---|
| El simulador reproduce `output/results.json` y `output/raw_replicas.jsonl` byte a byte. Registrado en macOS (arm64): salidas hechas con CPython 3.14.4 se reprodujeron con 3.14.10 (artículo, sección 6.1; ejecución sellada); no hay registro de ejecución en otros sistemas operativos ni procesadores; el CI ejecuta el sello y las pruebas, no `--full` | Que algún número describa una flota real: los parámetros vienen de la literatura y la nube simulada no tiene límite de capacidad ni cola | `output/results.json`, `output/raw_replicas.jsonl`, `analysis/resultados/*.json` |
| En el simulador el p99 responde a la tasa de contingencia, y la explicación por saturación no se sostiene | Que el teorema de Pareto o las cotas analíticas en `docs/` hayan sido revalidados | `src/` (SHA-256 en `output/experiment_provenance.json`; `src/__init__.py` aún dice 0.3.2 para que los hashes registrados valgan) |
| Los números del resumen, las tablas y los resultados del artículo son iguales a los datos congelados, redondeados como se imprimen | Que el archivo de hipótesis tenga sello de tiempo público: su fecha la declara el autor | `analysis/HIPOTESES-ANTES-DE-E2-E3.md` (SHA-256 impreso en el artículo) |

El código, las pruebas y las figuras de la 0.3.x, conservados sin cambios, nombran a Addverb y sus vehículos Zippy: la línea base de la 0.3.x se modeló a partir de las descripciones públicas de la empresa, que no publican métricas de latencia, y la tasa de contingencia del 30 % es una entrada fija del código. Donde esos archivos dicen "empirical", los números son esa entrada o mediciones de este simulador; no se usó ningún dato de la empresa.

## Integridad

`python run_all.py --verify-seal runs/<timestamp>` recalcula `checksums.sha256` (código, pruebas, análisis, salidas
selladas, el congelado de paquetes de la ejecución) y el `chain_head` de `manifest.json`, y nombra cualquier archivo que
haya cambiado. Los dos sellos (resultados rederivables frente a evidencia congelada) y lo que no se puede reejecutar
están en [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md). Los archivos que no pueden llevar cabecera sin romper un hash
registrado están documentados en [`docs/code-reference.md`](docs/code-reference.md); las decisiones de diseño están en
[`docs/adr/`](docs/adr/).

## Estructura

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

## Autor

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/lab-lockup-dark.png">
  <img src="assets/brand/lab-lockup-light.png" height="44" alt="Codex Hash Research Laboratory">
</picture>

**Carlos Ulisses Flores**, Codex Hash Research Laboratory ·
[![ORCID](https://img.shields.io/badge/ORCID-0000--0002--6034--7765-a6ce39?logo=orcid&logoColor=white)](https://orcid.org/0000-0002-6034-7765)
[![Lattes](https://img.shields.io/badge/Lattes-6905246706890561-blue)](https://lattes.cnpq.br/6905246706890561)
[![Website](https://img.shields.io/badge/web-ulissesflores.com-black)](https://ulissesflores.com) ·
[Página de este repositorio](https://ulissesflores.com/es/repositorios/cellular-inference-mesh)

Reportes de seguridad: [formulario privado de aviso](https://github.com/ulissesflores/cellular-inference-mesh/security/advisories/new) ([`SECURITY.md`](SECURITY.md)).

## Cita

Cita el software por su **DOI de concepto**, que siempre resuelve a la versión más reciente; cada release tiene además
su propio DOI de versión. El artículo tiene registro propio y se cita por separado. [`CITATION.cff`](CITATION.cff)
alimenta el botón "Cite this repository" de GitHub.

El árbol está en la versión 0.4.1. Las versiones archivadas y sus DOI figuran en el [registro de Zenodo](https://doi.org/10.5281/zenodo.20108648).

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

## Licencia

Código bajo [Apache-2.0](LICENSE); datos, figuras y texto bajo [CC BY 4.0](LICENSES/CC-BY-4.0.txt); la marca del
laboratorio no está licenciada ([`NOTICE`](NOTICE), [`REUSE.toml`](REUSE.toml)).

## Referencias ancla

- Dean, J., & Barroso, L. A. (2013). The tail at scale. *Communications of the ACM, 56*(2), 74–80. https://doi.org/10.1145/2408776.2408794
- Leviathan, Y., Kalman, M., & Matias, Y. (2023). Fast inference from transformers via speculative decoding. *Proceedings of the 40th International Conference on Machine Learning* (PMLR Vol. 202, pp. 19274–19286). https://proceedings.mlr.press/v202/leviathan23a.html
- Patel, P., Choukse, E., Zhang, C., Shah, A., Goiri, Í., Maleki, S., & Bianchini, R. (2024). Splitwise: Efficient generative LLM inference using phase splitting. *2024 ACM/IEEE 51st Annual International Symposium on Computer Architecture (ISCA)* (pp. 118–132). IEEE. https://doi.org/10.1109/ISCA59077.2024.00019
- Rose, S., Borchert, O., Mitchell, S., & Connelly, S. (2020). *Zero trust architecture* (NIST SP 800-207). https://doi.org/10.6028/NIST.SP.800-207
- Shapley, L. S. (1953). A value for *n*-person games. In H. W. Kuhn & A. W. Tucker (Eds.), *Contributions to the theory of games* (Vol. 2, pp. 307–318). Princeton University Press. https://doi.org/10.1515/9781400881970-018
- van der Ham, R. (2018). salabim: Discrete event simulation and animation in Python. *Journal of Open Source Software, 3*(27), Article 767. https://doi.org/10.21105/joss.00767
