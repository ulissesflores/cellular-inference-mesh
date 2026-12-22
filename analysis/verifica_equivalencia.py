# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Check replicate by replicate that ``run_instr`` equals the package (nominal scenario).

Purpose
-------
Rerun the first ``n`` replicates of each arm with the instrumented simulator and compare
the whole summary with the canonical row.

Inputs
------
Command-line argument ``n`` (replicates per arm) and ``output/raw_replicas.jsonl``.

Outputs
-------
One line per diverging replicate and a final count on stdout.

Usage
-----
::

    python analysis/verifica_equivalencia.py 2

Status
------
Part of the analysis package that the companion article (Codex Hash Research Report 2026-09) cites; outputs sealed in runs/.

Author: Carlos Ulisses Flores (Codex Hash Research Laboratory), ORCID https://orcid.org/0000-0002-6034-7765. Repository: https://github.com/ulissesflores/cellular-inference-mesh
"""

import json
import sys
from pathlib import Path

from instrumentacao import ExperimentConfig, run_instr

REPO = Path(__file__).resolve().parent.parent / "output" / "raw_replicas.jsonl"
rows = [json.loads(line) for line in REPO.open()]
bad = 0
n = 0
for key, proposed in (("baseline__nominal", False), ("proposed__nominal", True)):
    rr = [r for r in rows if r["key"] == key]
    for i in range(int(sys.argv[1])):
        cfg = ExperimentConfig(scenario="nominal", sim_duration_s=1800.0, seed=42 + i)
        s = run_instr(cfg, proposed, 42 + i)["summary"]
        ref = {k: v for k, v in rr[i].items() if k != "key"}
        n += 1
        if s != ref:
            bad += 1
            print("DIFF", key, i, {k: (s[k], ref[k]) for k in s if s[k] != ref[k]})
print(f"replicas conferidas={n} divergentes={bad}")
