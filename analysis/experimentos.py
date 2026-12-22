# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Run the analysis experiments E1 to E8 (and E1b) on the instrumented simulator.

Purpose
-------
Each experiment is a list of replicates run in a process pool:
E1 canonical point (100 replicates per arm); E1b the first 20 replicates of E1 keeping the
per-branch latencies (exact mixture); E2 sweep of the forced fallback probability;
E3 stress grid over load and fallback probability (proposed arm); E4 no queue (100,000
cores); E5 arm effect without attestation and without the LoRA overhead; E6 drafter cost
in the speculative cloud; E7 proposal without speculative decoding; E8 faster edge.
The seed of replicate ``i`` is ``42 + i`` (same convention as ``src/main.py``). Nothing
under ``output/`` is written.

Inputs
------
Command-line argument: experiment name. Environment variables ``CIM_RESULTS_DIR``
(output directory, default ``analysis/resultados``) and ``WORKERS`` (default 5).

Outputs
-------
``<experiment>.json`` with one row per replicate, and a one-line count and timing on stdout.

Usage
-----
::

    python analysis/experimentos.py E2

Status
------
Part of the analysis package that the companion article (Codex Hash Research Report 2026-09) cites; outputs sealed in runs/.

Author: Carlos Ulisses Flores (Codex Hash Research Laboratory), ORCID https://orcid.org/0000-0002-6034-7765. Repository: https://github.com/ulissesflores/cellular-inference-mesh
"""

import json
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path

from instrumentacao import ExperimentConfig, run_instr

OUT = Path(
    os.environ.get("CIM_RESULTS_DIR") or Path(__file__).resolve().parent / "resultados"
)  # CIM_RESULTS_DIR: run_all.py --full regenerates outside the tree
WORKERS = int(os.environ.get("WORKERS", "5"))


def job(a):
    """Run one replicate and flatten its result into a row.

    Parameters
    ----------
    a : tuple
        ``(exp, key, arm_prop, seed, p, lam, cores, keep)``, optionally followed by a dict of
        ``ExperimentConfig`` field overrides.

    Returns
    -------
    dict
        Instrumented metrics plus the identification fields and the package summary metrics.
    """
    exp, key, arm_prop, seed, p, lam, cores, keep = a[:8]
    mods = a[8] if len(a) > 8 else {}
    cfg = ExperimentConfig(scenario="nominal", sim_duration_s=1800.0, seed=seed)
    if lam is not None:
        cfg.lambda_voice_eps = lam
    if cores is not None:
        cfg.edge_cpu_cores = cores
    for k, v in mods.items():
        setattr(cfg, k, v)
    r = run_instr(cfg, arm_prop, seed, p_force=p, keep=keep)
    s = r.pop("summary")
    r.update(
        key=key,
        mods=mods,
        arm="proposed" if arm_prop else "baseline",
        seed=seed,
        p_force=p,
        lam=cfg.lambda_voice_eps,
        cores=cfg.edge_cpu_cores,
        fb_obs=s["fallback_rate"],
        p99_ms=s["p99_ms"],
        p50_ms=s["p50_ms"],
        p95_ms=s["p95_ms"],
        little_w_s=s["little_w_s"],
        little_l=s["little_l"],
        n_completed=s["n_completed"],
    )
    return r


def tasks(exp):
    """Build the list of replicate tasks of one experiment.

    Parameters
    ----------
    exp : str
        ``E1``, ``E1b`` or ``E2`` to ``E8``.

    Returns
    -------
    list of tuple
        Argument tuples for ``job``; empty for an unknown name.
    """
    T = []
    if exp == "E1":
        for prop in (False, True):
            for i in range(100):
                T.append((exp, "canon", prop, 42 + i, None, None, None, i < 2))
    elif exp == "E2":
        for prop in (False, True):
            for p in (0.0, 0.005, 0.01, 0.02, 0.041, 0.10, 0.20, 0.30, 0.50, 1.0):
                for i in range(20):
                    T.append((exp, "psweep", prop, 42 + i, p, None, None, False))
    elif exp == "E3":
        for lam in (2.4, 2.6, 2.8):
            for p in (0.0, 0.041, 0.10, 0.30, 0.50):
                for i in range(10):
                    T.append((exp, "sat", True, 42 + i, p, lam, None, False))
    elif exp == "E4":
        for prop in (False, True):
            for i in range(20):
                T.append((exp, "noqueue", prop, 42 + i, None, None, 100000, False))
    elif exp == "E1b":  # first 20 replicates of E1, keeping per-branch latencies (exact mixture)
        for prop in (False, True):
            for i in range(20):
                T.append((exp, "canon", prop, 42 + i, None, None, None, True))
    elif (
        exp == "E5"
    ):  # arm-effect decomposition: the 2-of-3 attestation and the LoRA overhead tied to the proposal
        for name, mods in (
            ("sem_atestacao", {"pacelc_mode": "PA/EL"}),
            ("sem_atestacao_sem_lora", {"pacelc_mode": "PA/EL", "lora_load_overhead_ms": 0.0}),
        ):
            for p in (0.30, 0.041):
                for i in range(20):
                    T.append((exp, name, True, 42 + i, p, None, None, False, mods))
    elif (
        exp == "E6"
    ):  # drafter cost in the speculative cloud: each call costs (1 + gamma*c) steps, c=0.10, gamma=4 -> 21 ms
        for p in (0.30, 0.041):
            for i in range(20):
                T.append(
                    (
                        exp,
                        "com_custo_rascunho",
                        True,
                        42 + i,
                        p,
                        None,
                        None,
                        False,
                        {"cloud_tbt_mean_ms": 21.0},
                    )
                )
    elif (
        exp == "E7"
    ):  # proposal WITH attestation and adapter, WITHOUT speculative decoding (isolates the speculative share with its own experiment)
        for p in (0.30, 0.041):
            for i in range(20):
                T.append(
                    (
                        exp,
                        "sem_especulativa",
                        True,
                        42 + i,
                        p,
                        None,
                        None,
                        False,
                        {"speculative_enabled": False},
                    )
                )
    elif (
        exp == "E8"
    ):  # speeds up the edge (generation 18 -> 12 ms/token) in the proposal: tests the prescriptive part
        for p in (0.30, 0.041):
            for i in range(20):
                T.append(
                    (
                        exp,
                        "borda_rapida",
                        True,
                        42 + i,
                        p,
                        None,
                        None,
                        False,
                        {"llm_edge_decode_mean_ms_per_token": 12.0},
                    )
                )
    return T


if __name__ == "__main__":
    exp = sys.argv[1]
    T = tasks(exp)
    t0 = time.time()
    with mp.Pool(WORKERS) as pool:
        R = pool.map(job, T, chunksize=1)
    (OUT / f"{exp}.json").write_text(json.dumps(R))
    print(exp, len(R), "replicas", f"{time.time() - t0:.0f}s")
