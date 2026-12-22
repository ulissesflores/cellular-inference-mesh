# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Non-invasive instrumentation of the Salabim simulator of the Cellular Inference Mesh.

Purpose
-------
Reproduce ``run_replica`` (``src/simulation.py``, v0.3.2) without changing the package,
exposing the environment to read (i) latency per branch (edge and cloud) and (ii) core
utilisation and waiting from the native Salabim monitors. No extra call is made to the
random generator; equivalence is checked replicate by replicate against
``output/raw_replicas.jsonl``.

Inputs
------
The ``src`` package (imported read-only) and an ``ExperimentConfig``.

Outputs
-------
No files; ``run_instr`` returns a dict of metrics.

Usage
-----
Imported by the other analysis scripts::

    from instrumentacao import ExperimentConfig, run_instr

Status
------
Part of the analysis package that the companion article (Codex Hash Research Report 2026-09) cites; the code is covered by the seal in runs/.

Author: Carlos Ulisses Flores (Codex Hash Research Laboratory), ORCID https://orcid.org/0000-0002-6034-7765. Repository: https://github.com/ulissesflores/cellular-inference-mesh
"""

from __future__ import annotations

import math
import sys
from collections import deque
from pathlib import Path

STAGE = Path(__file__).resolve().parent.parent  # package root (parent of src/)
sys.path.insert(0, str(STAGE))
import salabim as sb

from src import simulation as S
from src.config import ExperimentConfig


def _pct(sorted_vals, p):
    """Return a nearest-rank percentile of sorted values.

    Parameters
    ----------
    sorted_vals : list of float
        Values in ascending order.
    p : float
        Quantile level in [0, 1].

    Returns
    -------
    float
        The percentile, or NaN if the list is empty.
    """
    if not sorted_vals:
        return float("nan")
    k = max(0, math.ceil(p * len(sorted_vals)) - 1)
    return sorted_vals[min(k, len(sorted_vals) - 1)]


class ForcedFallback(S.SpeculativeOrchestrator):
    """Orchestrator that falls back with a fixed probability ``p_force`` (controlled sweep)."""

    p_force = 0.0

    def should_fallback(self, ev):
        """Draw the fallback decision with probability ``p_force``.

        Parameters
        ----------
        ev : object
            Command event; not used.

        Returns
        -------
        bool
            True if the command goes to the cloud.
        """
        return self.env.random.random() < self.p_force


def run_instr(cfg: ExperimentConfig, proposed: bool, seed: int, p_force=None, keep=False):
    """Run one instrumented replicate.

    Parameters
    ----------
    cfg : ExperimentConfig
        Configuration of the replicate.
    proposed : bool
        True for the proposed arm, False for the baseline.
    seed : int
        Seed of the Salabim environment.
    p_force : float, optional
        Fixed fallback probability; by default the package orchestrator decides.
    keep : bool, optional
        If True, include the per-branch latency lists.

    Returns
    -------
    dict
        Package summary, per-branch counts and percentiles, core utilisation and waiting.
    """
    env = sb.Environment(trace=False, random_seed=seed, yieldless=False)
    cores = sb.Resource(name="edge_cpu", capacity=cfg.edge_cpu_cores, env=env)
    partition = S.PartitionMarkov(cfg=cfg, env=env)
    attestation = S.AttestationConsensus(cfg, env)
    telemetry = S.TelemetryCollector(cfg)
    if p_force is None:
        spec = S.SpeculativeOrchestrator(cfg, env, proposed=proposed)
    else:
        spec = ForcedFallback(cfg, env, proposed=proposed)
        spec.p_force = p_force
    lora_cache = deque(maxlen=cfg.n_lora_adapters)
    for agv_id in range(cfg.n_agvs):
        S.AGVCommandGenerator(
            agv_id=agv_id,
            cfg=cfg,
            cores=cores,
            spec=spec,
            attestation=attestation,
            partition=partition,
            telemetry=telemetry,
            lora_cache=lora_cache,
            proposed=proposed,
            env=env,
        )
    env.run(till=cfg.sim_duration_s)
    label = f"{'proposed' if proposed else 'baseline'}_{cfg.scenario}"
    summ = telemetry.summary(label)

    ok = [e for e in telemetry.events if not e.rejected_partition and e.t_complete > 0]
    lat_e = sorted((e.t_complete - e.t_arrival) * 1000 for e in ok if not e.used_cloud)
    lat_c = sorted((e.t_complete - e.t_arrival) * 1000 for e in ok if e.used_cloud)
    lat_t = sorted(lat_e + lat_c)
    out = {
        "summary": summ,
        "n_edge": len(lat_e),
        "n_cloud": len(lat_c),
        "p50_edge": _pct(lat_e, 0.5),
        "p95_edge": _pct(lat_e, 0.95),
        "p99_edge": _pct(lat_e, 0.99),
        "p50_cloud": _pct(lat_c, 0.5),
        "p95_cloud": _pct(lat_c, 0.95),
        "p99_cloud": _pct(lat_c, 0.99),
        "mean_edge": sum(lat_e) / len(lat_e) if lat_e else float("nan"),
        "mean_cloud": sum(lat_c) / len(lat_c) if lat_c else float("nan"),
        "p99_total": _pct(lat_t, 0.99),
        "rho_core": cores.occupancy.mean(),
        "wait_ms_per_request": cores.requesters().length_of_stay.mean() * 1000.0,
        "wait_ms_p99_request": cores.requesters().length_of_stay.percentile(99) * 1000.0
        if cores.requesters().length_of_stay.number_of_entries()
        else float("nan"),
    }
    if keep:
        out["lat_edge"] = lat_e
        out["lat_cloud"] = lat_c
    return out
