# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Check the slopes of Equation (3) and the percentile estimator against E1b.

Purpose
-------
(i) Compare the slope given by Equation (3) with a finite difference of the exact mixture
of the E1b per-branch latencies, and print the chord slope; (ii) measure the difference
between the RFC 2330 percentile estimator and the R6 and R7 methods.

Inputs
------
``E1b.json`` (28 MB; generate it with ``python analysis/experimentos.py E1b``) in
``analysis/resultados`` or in the directory named by ``CIM_RESULTS_DIR``.

Outputs
-------
Text on stdout; the committed copy is ``analysis/resultados/inclinacoes_e_estimador.log``.

Usage
-----
::

    python analysis/inclinacoes_e_estimador.py

Status
------
Part of the analysis package that the companion article (Codex Hash Research Report 2026-09) cites; outputs sealed in runs/.

Author: Carlos Ulisses Flores (Codex Hash Research Laboratory), ORCID https://orcid.org/0000-0002-6034-7765. Repository: https://github.com/ulissesflores/cellular-inference-mesh
"""

import json
import os
from pathlib import Path

import numpy as np
from mistura import quantil_mistura

D = Path(os.environ.get("CIM_RESULTS_DIR") or Path(__file__).resolve().parent / "resultados")
E1b = json.load(open(D / "E1b.json"))
print("inclinacoes em ms por ponto percentual de contingencia")
for arm in ("baseline", "proposed"):
    k = [r for r in E1b if r["arm"] == arm]
    e = np.concatenate([r["lat_edge"] for r in k])
    c = np.concatenate([r["lat_cloud"] for r in k])
    for pi in (0.041, 0.30):
        Q = quantil_mistura(e, c, pi)
        Fb = (e <= Q).mean()
        Fn = (c <= Q).mean()
        w = 20.0
        f = (
            (1 - pi) * ((e > Q - w) & (e < Q + w)).mean() + pi * ((c > Q - w) & (c < Q + w)).mean()
        ) / (2 * w)
        eq3 = (Fb - Fn) / f / 100
        fd = (quantil_mistura(e, c, pi + 0.005) - quantil_mistura(e, c, pi - 0.005)) / 0.01 / 100
        print(f"{arm:9s} pi={pi:5.3f}  Eq.(3)={eq3:7.2f}  dif.finita={fd:7.2f}")
    qc = np.quantile(c, 0.99, method="inverted_cdf")
    qe = np.quantile(e, 0.99, method="inverted_cdf")
    print(f"{arm:9s} corda (E1b) = {(qc - qe) / 100:.2f}")
d = []
for r in E1b:
    v = np.sort(np.array(r["lat_edge"] + r["lat_cloud"]))
    rfc = v[int(np.ceil(0.99 * len(v))) - 1]
    d.append(
        (
            abs(rfc - np.percentile(v, 99, method="weibull")),
            abs(rfc - np.percentile(v, 99, method="linear")),
        )
    )
d = np.array(d)
print(
    f"estimador: R6 media {d[:, 0].mean():.2f} max {d[:, 0].max():.2f} ms; R7 media {d[:, 1].mean():.2f} max {d[:, 1].max():.2f} ms (n={len(d)})"
)
