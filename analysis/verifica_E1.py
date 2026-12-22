# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Check the E1 rows against the package replicates, one by one (200 replicates).

Purpose
-------
Confirm that the instrumented summaries of E1 equal those in the canonical package run.

Inputs
------
``analysis/resultados/E1.json`` and ``output/raw_replicas.jsonl``.

Outputs
-------
One line on stdout with the number of replicates checked and diverging.

Usage
-----
::

    python analysis/verifica_E1.py

Status
------
Part of the analysis package that the companion article (Codex Hash Research Report 2026-09) cites; outputs sealed in runs/.

Author: Carlos Ulisses Flores (Codex Hash Research Laboratory), ORCID https://orcid.org/0000-0002-6034-7765. Repository: https://github.com/ulissesflores/cellular-inference-mesh
"""

import json
from pathlib import Path

R = Path(__file__).resolve().parent
E1 = json.load(open(R / "resultados" / "E1.json"))
raw = [json.loads(line) for line in open(R.parent / "output" / "raw_replicas.jsonl")]
bad = n = 0
for arm in ("baseline", "proposed"):
    ref = [r for r in raw if r["key"] == f"{arm}__nominal"]
    for r in (x for x in E1 if x["arm"] == arm):
        q = ref[r["seed"] - 42]
        n += 1
        if not all(
            r[a] == q[b]
            for a, b in (
                ("p99_ms", "p99_ms"),
                ("p50_ms", "p50_ms"),
                ("p95_ms", "p95_ms"),
                ("fb_obs", "fallback_rate"),
                ("little_w_s", "little_w_s"),
                ("little_l", "little_l"),
                ("n_completed", "n_completed"),
            )
        ):
            bad += 1
print(f"replicas conferidas={n} divergentes={bad}")
