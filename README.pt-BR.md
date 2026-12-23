<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-pt-BR-dark.svg">
  <img src="assets/brand/banner-pt-BR-light.svg" width="100%" alt="Cellular Inference Mesh. A borda não estava saturada: o p99 é o quantil de uma mistura de dois ramos">
</picture>

<h3>Um simulador de eventos discretos de inferência de LLM borda–nuvem e o reexame da conjectura que suas versões anteriores formularam.</h3>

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

[English](README.md) · **Português (Brasil)** · [Español](README.es.md) · [Italiano](README.it.md) · [עברית](README.he.md)

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/findings-pt-BR-dark.svg">
  <img src="assets/brand/findings-pt-BR-light.svg" width="100%" alt="Quatro achados, no simulador. Utilização da borda medida em 59 % (linha de base) e 74 % (proposta), não os 96 % que a conjectura supunha. A fila acrescenta 25 ms a um p99 de 1.577 ms. O p99 da linha de base cai 127 ms quando a taxa de contingência vai de 30 % a 4,1 %. A diferença de 162,9 ms entre as células canônicas é −230,5 ms do ramo de nuvem especulativo mais rápido, +22,2 ms de atestação, +1,8 ms de adaptador e +43,7 ms da menor taxa de contingência.">
</picture>

<picture>
  <img src="assets/demo/verify.gif" width="100%" alt="Gravação de terminal: run_all.py --verify-seal recalcula as somas de verificação da execução selada e relata zero divergências; em seguida o pytest roda os testes que travam os números de manchete e das tabelas do artigo">
</picture>
<p align="center"><sub>Reprodução da verificação selada, sem rede. Roteirizada com <a href="https://github.com/charmbracelet/vhs">vhs</a> em <a href="assets/demo/">assets/demo/</a>; gravada de um checkout limpo depois do selo final.</sub></p>

> [!IMPORTANT]
> **Achado.** As versões 0.3.x diziam que a latência p99 da malha é insensível à taxa de contingência para a nuvem porque
> a borda está saturada (utilização próxima de 0,96). Neste simulador não está: a utilização medida da borda é 59 %
> (linha de base) e 74 % (proposta); a fila acrescenta 0,2 ms e 25 ms ao p99; o p99 da linha de base cai 127 ms (7,3 %)
> quando a taxa de contingência vai de 30 % a 4,1 %. O p99 é o quantil de uma mistura de dois ramos e fica entre os p99
> deles. A razão de 1,10x entre os braços vem sobretudo do ramo de nuvem mais rápido da proposta (decodificação
> especulativa, −230,5 ms), em parte compensado pela atestação (+22,2 ms) e pela redução da taxa de contingência dentro
> da proposta (+43,7 ms). Sob saturação real (2,6 comandos/s por veículo), reduzir a taxa de contingência eleva o p99 de
> 1.571 ms para 3.813 ms, porque a nuvem simulada não tem fila. Os resultados valem para o simulador, não para uma frota
> real.

## O artigo

*O que a taxa de contingência move no p99 de uma malha de inferência borda-nuvem simulada* (Codex Hash Research Report
2026-09), em português (Brasil) e em inglês; a edição em português vem primeiro, ao lado da inglesa. O artigo está depositado em registros próprios do Zenodo: edição em português [PDF](docs/paper/paper-final.pdf), DOI [10.5281/zenodo.25514743](https://doi.org/10.5281/zenodo.25514743); edição em inglês [PDF](docs/paper/paper-final-en.pdf), DOI [10.5281/zenodo.25514767](https://doi.org/10.5281/zenodo.25514767). O DOCX de cada edição fica ao lado do PDF. Os números de manchete e das tabelas são asserções
em [`tests/test_paper_numbers.py`](tests/test_paper_numbers.py). Os leitores de espanhol, italiano e hebraico são
atendidos pela edição em inglês.

## Origem e o que mudou

Este repositório nasceu em maio de 2026 como trabalho acadêmico: as versões 0.1.0 a 0.3.2 acompanharam um relatório de
curso de pós-graduação, e o PDF e o DOCX desse relatório entraram em `docs/paper/` depois da versão 0.3.2. Duas coisas
nessas versões estavam erradas: a conjectura do pipeline saturado explicava o pequeno ganho no p99 por uma borda perto
de 96 % de utilização que nunca foi calculada (a utilização medida é 59 % e 74 %), e o changelog da 0.3.0 diz que as
réplicas sorteiam parâmetros, enquanto o código só varia a semente; a integração contínua também falhava na instalação
em toda execução. A versão 0.4.0 tira o relatório da árvore atual, corrige a instalação, instrumenta o simulador sem
alterá-lo, reexamina a conjectura no lugar ([ADR 0001](docs/adr/0001-re-examine-the-conjecture-in-place.md)) e acrescenta o artigo acima como companheiro do pacote. Os arquivos
antigos ficam no histórico do git (commit [`7175369`](https://github.com/ulissesflores/cellular-inference-mesh/commit/7175369)), e a versão 0.3.2 continua arquivada com DOI próprio ([10.5281/zenodo.20109260](https://doi.org/10.5281/zenodo.20109260)).

## O que este trabalho contribui

1. **Um reexame no lugar.** A afirmação da série 0.3.x permanece em [`docs/saturated-pipeline-conjecture.md`](docs/saturated-pipeline-conjecture.md)
   com uma nota de status: examinada, não sustentada no simulador ([ADR 0001](docs/adr/0001-re-examine-the-conjecture-in-place.md)).
2. **Um pacote de análise** ([`analysis/`](analysis/)): instrumentação do simulador que reproduz
   `output/raw_replicas.jsonl` réplica a réplica, experimentos E1 a E8, o quantil exato de uma mistura de dois ramos,
   um fatorial 2x2 com atribuição de Shapley e as hipóteses escritas antes de E2 e E3 (SHA-256 impresso no artigo).
3. **Um registro selado e reexecutável.** `python run_all.py --full` reexecuta o Monte Carlo canônico (300 réplicas x
   3 cenários x 2 braços x 1.800 segundos simulados, semente 42) e E1 a E8, e exige que as saídas canônicas e o `sumario.json` sejam idênticos byte a byte aos guardados, o log das inclinações coincida como texto (espaços no início e no fim ignorados) e os valores de E1 a E8 sejam iguais;
   `--verify-seal` recalcula o selo em segundos.

## Em resumo

| | |
|---|---|
| Simulador | Modelo de eventos discretos em Salabim: 10 veículos enviam comandos de voz a uma borda de 32 núcleos; uma fração vai para a nuvem |
| Braços | linha de base (30 % de contingência, sem decodificação especulativa) e proposta (4,1 % de contingência, ramo de nuvem especulativo, atestação 2-de-3, carga de adaptador) |
| Execução canônica | 300 réplicas x 3 cenários x 2 braços; `output/results.json`, `output/raw_replicas.jsonl` |
| Reexame | E1 a E8 (10 a 100 réplicas por ponto); `analysis/resultados/sumario.json` |
| Selo | `runs/<timestamp>/` com `manifest.json`, `checksums.sha256`, `pip-freeze.txt`, `run.log` |
| Ambiente | Python 3.14.10, `requirements.lock` (selado); a CI instala com `--require-hashes` |

## Início rápido

```bash
git clone https://github.com/ulissesflores/cellular-inference-mesh.git
cd cellular-inference-mesh
python3.14 -m venv .venv && . .venv/bin/activate
pip install --require-hashes --no-deps -r .github/requirements/ci.txt
python run_all.py --verify-seal "$(ls -d runs/*/ | tail -1)"
python run_all.py                    # Trilha 1, minutos: hashes, equivalência, testes; sela um novo runs/<timestamp>/
python run_all.py --full --workers 13 # Trilha 2, cerca de 35 min com 13 processos: reexecuta tudo: saídas canônicas e `sumario.json` idênticos byte a byte, log das inclinações igual como texto, E1 a E8 iguais em valor
```

Fim esperado da primeira verificação:

```text
seal 20261222T230416Z: 66 files, 0 mismatches, chain_head 156df4a7f4611a165d03bd403934ef4396080cdca19501405cbd32cc55002745
```

Sem nenhuma configuração local: [abra o notebook de replicação no Colab](https://colab.research.google.com/github/ulissesflores/cellular-inference-mesh/blob/main/colab/replication.ipynb)
(**Runtime -> Run all**). Contêiner: `docker build -t cellular-inference-mesh:0.4.1 . && docker run --rm cellular-inference-mesh:0.4.1`.

## Resultados

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/results-pt-BR-dark.svg">
  <img src="assets/brand/results-pt-BR-light.svg" width="100%" alt="Latência p99 contra a taxa de contingência para a nuvem, de 0 a 100 %, para os dois braços: o p99 da linha de base sobe de cerca de 1.580 ms para 1.840 ms conforme a taxa de contingência cresce e o p99 da proposta cai de cerca de 1.590 ms para 1.390 ms; a corda entre as duas extremidades (Equação 4 do artigo) aparece tracejada">
</picture>

| Métrica (n = 300 réplicas, intervalo de 95 %) | Linha de base | Proposta | Razão |
|---|---:|---:|---:|
| Latência p99, nominal | 1.740,06 ± 0,55 ms | 1.576,04 ± 0,97 ms | 1,10x |
| Taxa de contingência para a nuvem | 29,95 % ± 0,03 % | 4,10 % ± 0,01 % | 7,30x |
| Custo de nuvem por réplica (1.800 s) | US$ 0,08085 ± 0,00009 | US$ 0,00410 ± 0,00001 | 19,74x |
| Latência p99, partição | 1.798,93 ms | 1.588,21 ms | 1,13x |

| Pergunta (pacote de análise) | Medido |
|---|---|
| Utilização da borda na carga canônica | 59,5 % (linha de base), 73,9 % (proposta); braço proposto com 4,1 % de contingência a 2,4, 2,6 e 2,8 comandos/s por veículo: 88,7 %, 96,3 % e 99,9 % (E3, 10 réplicas por ponto) |
| Parcela do p99 que é fila | 0,2 ms (linha de base), 25 ms (proposta, 1,6 %): diferenças de médias não pareadas; pareadas nas 20 sementes que a execução sem fila compartilha, são −0,6 ± 2,9 ms (indistinguível de zero) e +23,1 ± 4,5 ms (IC de 95 %) |
| p99 da linha de base, contingência 30 % -> 4,1 % | −127 ms (± 6) |
| p99 da proposta, contingência 30 % -> 4,1 % | +44 ms (± 5) |
| Diferença líquida entre as células canônicas | −162,9 ms = −230,5 (nuvem especulativa) + 22,2 (atestação) + 1,8 (adaptador) + 43,7 (menor taxa de contingência); as parcelas arredondadas somam −162,8 |
| Saturação real, proposta, contingência de 4,1 % / 10 % / 30 % | p99 3.813 / 2.274 / 1.571 ms |

O custo é por réplica de 1.800 segundos simulados, não por comando. A arquitetura documentada em
[`docs/algorithm.md`](docs/algorithm.md) tem nove técnicas; três delas mudam a latência simulada (decodificação
especulativa, atestação 2-de-3, carga de adaptador).

## O que é e o que não é afirmado

| Afirmado | Não afirmado | Congelado |
|---|---|---|
| O simulador reproduz `output/results.json` e `output/raw_replicas.jsonl` byte a byte. Registrado em macOS (arm64): saídas feitas com CPython 3.14.4 foram reproduzidas com 3.14.10 (artigo, seção 6.1; execução selada); não há registro de execução em outros sistemas operacionais nem processadores; o CI roda o selo e os testes, não `--full` | Que algum número descreva uma frota real: os parâmetros vêm da literatura e a nuvem simulada não tem limite de capacidade nem fila | `output/results.json`, `output/raw_replicas.jsonl`, `analysis/resultados/*.json` |
| No simulador o p99 responde à taxa de contingência, e a explicação por saturação não se sustenta | Que o teorema de Pareto ou os limites analíticos em `docs/` tenham sido revalidados | `src/` (SHA-256 em `output/experiment_provenance.json`; `src/__init__.py` ainda lê 0.3.2 para que os hashes registrados valham) |
| Os números do resumo, das tabelas e dos resultados do artigo são iguais aos dados congelados, arredondados como impressos | Que o arquivo de hipóteses tenha carimbo de tempo público: sua data é declarada pelo autor | `analysis/HIPOTESES-ANTES-DE-E2-E3.md` (SHA-256 impresso no artigo) |

O código, os testes e as figuras da 0.3.x, mantidos sem alteração, citam a Addverb e os veículos Zippy: a linha de base da 0.3.x foi modelada a partir das descrições públicas da empresa, que não publicam métricas de latência, e a taxa de contingência de 30 % é uma entrada fixa do código. Onde esses arquivos dizem "empirical", os números são essa entrada ou medidas deste simulador; nenhum dado da empresa foi usado.

## Integridade

`python run_all.py --verify-seal runs/<timestamp>` recalcula `checksums.sha256` (código, testes, análise, saídas
seladas, o congelamento de pacotes da execução) e o `chain_head` de `manifest.json`, e nomeia qualquer arquivo que
mudou. Os dois selos (resultados rederiváveis versus evidência congelada) e o que não pode ser reexecutado estão em
[`REPRODUCIBILITY.md`](REPRODUCIBILITY.md). Os arquivos que não podem levar cabeçalho sem quebrar um hash registrado
estão documentados em [`docs/code-reference.md`](docs/code-reference.md); as decisões de projeto estão em [`docs/adr/`](docs/adr/).

## Estrutura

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
[Página deste repositório](https://ulissesflores.com/repositorios/cellular-inference-mesh)

Relatos de segurança: [formulário privado de aviso](https://github.com/ulissesflores/cellular-inference-mesh/security/advisories/new) ([`SECURITY.md`](SECURITY.md)).

## Citação

Cite o software pelo seu **DOI de conceito**, que sempre resolve para a versão mais recente; cada release também tem seu
próprio DOI de versão. O artigo tem registro próprio e é citado separadamente. O [`CITATION.cff`](CITATION.cff) alimenta
o botão "Cite this repository" do GitHub.

A árvore está na versão 0.4.1. As versões arquivadas e seus DOIs estão no [registro do Zenodo](https://doi.org/10.5281/zenodo.20108648).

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

## Licença

Código sob [Apache-2.0](LICENSE); dados, figuras e texto sob [CC BY 4.0](LICENSES/CC-BY-4.0.txt); a marca do
laboratório não é licenciada ([`NOTICE`](NOTICE), [`REUSE.toml`](REUSE.toml)).

## Referências âncora

- Dean, J., & Barroso, L. A. (2013). The tail at scale. *Communications of the ACM, 56*(2), 74–80. https://doi.org/10.1145/2408776.2408794
- Leviathan, Y., Kalman, M., & Matias, Y. (2023). Fast inference from transformers via speculative decoding. *Proceedings of the 40th International Conference on Machine Learning* (PMLR Vol. 202, pp. 19274–19286). https://proceedings.mlr.press/v202/leviathan23a.html
- Patel, P., Choukse, E., Zhang, C., Shah, A., Goiri, Í., Maleki, S., & Bianchini, R. (2024). Splitwise: Efficient generative LLM inference using phase splitting. *2024 ACM/IEEE 51st Annual International Symposium on Computer Architecture (ISCA)* (pp. 118–132). IEEE. https://doi.org/10.1109/ISCA59077.2024.00019
- Rose, S., Borchert, O., Mitchell, S., & Connelly, S. (2020). *Zero trust architecture* (NIST SP 800-207). https://doi.org/10.6028/NIST.SP.800-207
- Shapley, L. S. (1953). A value for *n*-person games. In H. W. Kuhn & A. W. Tucker (Eds.), *Contributions to the theory of games* (Vol. 2, pp. 307–318). Princeton University Press. https://doi.org/10.1515/9781400881970-018
- van der Ham, R. (2018). salabim: Discrete event simulation and animation in Python. *Journal of Open Source Software, 3*(27), Article 767. https://doi.org/10.21105/joss.00767
