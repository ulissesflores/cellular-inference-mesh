# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Compute the final statistics of experiments E1 to E8 (the numbers cited in the article).

Purpose
-------
Read the replicate rows of every analysis experiment and derive the summary the article
cites: branch latencies and utilisation (E1), the p99 curve against the fallback rate and
the exact two-branch mixture (E2, E1b), the paired 2x2 factorial with Shapley values, the
decomposition of the arm effect (E5, E7), drafter cost (E6), faster edge (E8), correlations
between paired cells and the stress grid (E3). E4 gives the no-queue reference.
Intervals are 95% Student t half-widths.

Inputs
------
``E1.json`` to ``E8.json`` and ``E1b.json`` in ``resultados/`` (relative to the working
directory), or in the directory named by the ``CIM_RESULTS_DIR`` environment variable.

Outputs
-------
``sumario.json`` in the same directory, and the factorial means and half-widths on stdout.

Usage
-----
From the ``analysis/`` directory::

    python analisar.py

Status
------
Part of the analysis package that the companion article (Codex Hash Research Report 2026-09) cites; outputs sealed in runs/.

Author: Carlos Ulisses Flores (Codex Hash Research Laboratory), ORCID https://orcid.org/0000-0002-6034-7765. Repository: https://github.com/ulissesflores/cellular-inference-mesh
"""

import json
import math
import os
import statistics as st

import numpy as np
from mistura import quantil_mistura
from scipy import stats

D = (
    str(os.environ.get("CIM_RESULTS_DIR") or "resultados").rstrip("/") + "/"
)  # relative to the cwd (analysis/) by default
E1, E2, E3, E4 = (json.load(open(D + f"E{i}.json")) for i in (1, 2, 3, 4))
E1b = json.load(open(D + "E1b.json"))
E5 = json.load(open(D + "E5.json"))
E6 = json.load(open(D + "E6.json"))
E7 = json.load(open(D + "E7.json"))
E8 = json.load(open(D + "E8.json"))


def ms(x):
    """Summarise a sample by mean, standard deviation, size and 95% half-width.

    Parameters
    ----------
    x : list of float
        One value per replicate.

    Returns
    -------
    dict
        Keys ``mean``, ``sd``, ``n`` and ``ci95`` (Student t half-width).
    """
    return {
        "mean": st.mean(x),
        "sd": st.stdev(x) if len(x) > 1 else 0.0,
        "n": len(x),
        "ci95": stats.t.ppf(0.975, len(x) - 1)
        * (st.stdev(x) / math.sqrt(len(x)) if len(x) > 1 else 0),
    }  # Student t


S = {}
# E1: branches and utilisation at the canonical point
for arm in ("baseline", "proposed"):
    x = [r for r in E1 if r["arm"] == arm]
    S[f"E1_{arm}"] = {
        k: ms([r[k] for r in x])
        for k in [
            "p99_ms",
            "p99_edge",
            "p99_cloud",
            "p50_edge",
            "p50_cloud",
            "mean_edge",
            "mean_cloud",
            "fb_obs",
            "rho_core",
            "wait_ms_per_request",
            "wait_ms_p99_request",
            "little_w_s",
            "little_l",
        ]
    }
    S[f"E4_{arm}"] = {
        k: ms([r[k] for r in E4 if r["arm"] == arm]) for k in ["p99_ms", "p99_edge", "p99_cloud"]
    }
# convenience: convex combination (B.2) with the branch p99 observed in E1
for arm in ("baseline", "proposed"):
    e, c, p = (
        S[f"E1_{arm}"]["p99_edge"]["mean"],
        S[f"E1_{arm}"]["p99_cloud"]["mean"],
        S[f"E1_{arm}"]["fb_obs"]["mean"],
    )
    S[f"E1_{arm}"]["convexa_B2"] = p * c + (1 - p) * e
# E2: p99(p) curve per arm, paired by seed
ps = sorted({r["p_force"] for r in E2})
S["E2"] = {
    arm: {
        str(p): ms([r["p99_ms"] for r in E2 if r["arm"] == arm and r["p_force"] == p]) for p in ps
    }
    for arm in ("baseline", "proposed")
}
S["E2_rho"] = {
    arm: {
        str(p): st.mean(r["rho_core"] for r in E2 if r["arm"] == arm and r["p_force"] == p)
        for p in ps
    }
    for arm in ("baseline", "proposed")
}
for arm in ("baseline", "proposed"):
    e = S["E2"][arm]["0.0"]["mean"]
    c = S["E2"][arm]["1.0"]["mean"]
    S["E2"][arm]["convexa"] = {str(p): p * c + (1 - p) * e for p in ps}
# exact mixture (E1 distributions)
S["E2_exata_E1"] = {}
for arm in ("baseline", "proposed"):
    k = [r for r in E1b if r["arm"] == arm]
    e = np.concatenate([r["lat_edge"] for r in k])
    c = np.concatenate([r["lat_cloud"] for r in k])
    S["E2_exata_E1"][arm] = {str(p): quantil_mistura(e, c, p) for p in ps}


# paired 2x2 factorial (p=0.30 and p=0.041, same 20 seeds)
def cell(arm, p):
    """Return the p99 of one factorial cell, indexed by seed (from E2).

    Parameters
    ----------
    arm : str
        ``"baseline"`` or ``"proposed"``.
    p : float
        Forced fallback probability.

    Returns
    -------
    dict
        Seed to p99 in milliseconds.
    """
    return {r["seed"]: r["p99_ms"] for r in E2 if r["arm"] == arm and r["p_force"] == p}


cells = {
    ("baseline", 0.30): cell("baseline", 0.30),
    ("baseline", 0.041): cell("baseline", 0.041),
    ("proposed", 0.30): cell("proposed", 0.30),
    ("proposed", 0.041): cell("proposed", 0.041),
}
seeds = sorted(cells[("baseline", 0.30)])


def eff(f):
    """Summarise a paired per-seed contrast over the factorial seeds.

    Parameters
    ----------
    f : callable
        Maps a seed to the contrast value in milliseconds.

    Returns
    -------
    dict
        Same keys as ``ms``.
    """
    v = [f(s) for s in seeds]
    return ms(v)


S["fatorial"] = {
    "b30": ms([cells[("baseline", 0.30)][s] for s in seeds]),
    "b041": ms([cells[("baseline", 0.041)][s] for s in seeds]),
    "p30": ms([cells[("proposed", 0.30)][s] for s in seeds]),
    "p041": ms([cells[("proposed", 0.041)][s] for s in seeds]),
    "total": eff(lambda s: cells[("proposed", 0.041)][s] - cells[("baseline", 0.30)][s]),
    "rota_no_baseline": eff(lambda s: cells[("baseline", 0.041)][s] - cells[("baseline", 0.30)][s]),
    "rota_no_proposed": eff(lambda s: cells[("proposed", 0.041)][s] - cells[("proposed", 0.30)][s]),
    "braco_em_p30": eff(lambda s: cells[("proposed", 0.30)][s] - cells[("baseline", 0.30)][s]),
    "braco_em_p041": eff(lambda s: cells[("proposed", 0.041)][s] - cells[("baseline", 0.041)][s]),
    "shapley_braco": eff(
        lambda s: (
            0.5
            * (
                (cells[("proposed", 0.30)][s] - cells[("baseline", 0.30)][s])
                + (cells[("proposed", 0.041)][s] - cells[("baseline", 0.041)][s])
            )
        )
    ),
    "shapley_rota": eff(
        lambda s: (
            0.5
            * (
                (cells[("baseline", 0.041)][s] - cells[("baseline", 0.30)][s])
                + (cells[("proposed", 0.041)][s] - cells[("proposed", 0.30)][s])
            )
        )
    ),
}


# E5: decomposition of the arm effect (attestation and LoRA only in the proposal)
def c5(rows):
    """Index the p99 of a set of replicate rows by seed.

    Parameters
    ----------
    rows : list of dict
        Replicate rows with ``seed`` and ``p99_ms``.

    Returns
    -------
    dict
        Seed to p99 in milliseconds.
    """
    return {r["seed"]: r["p99_ms"] for r in rows}


S["E5"] = {}
for p in (0.30, 0.041):
    on = c5([r for r in E2 if r["arm"] == "proposed" and r["p_force"] == p])
    bb = c5([r for r in E2 if r["arm"] == "baseline" and r["p_force"] == p])
    a_ = c5([r for r in E5 if r["key"] == "sem_atestacao" and r["p_force"] == p])
    b_ = c5([r for r in E5 if r["key"] == "sem_atestacao_sem_lora" and r["p_force"] == p])
    sd = sorted(on)
    S["E5"][str(p)] = {
        "braco_total": ms([on[s] - bb[s] for s in sd]),
        "atestacao": ms([on[s] - a_[s] for s in sd]),
        "lora": ms([a_[s] - b_[s] for s in sd]),
        "nuvem_especulativa": ms([b_[s] - bb[s] for s in sd]),
    }
# E6: drafter cost (c = 0.10 -> 21 ms per verification call)
S["E6"] = {}
for p in (0.30, 0.041):
    on = c5([r for r in E2 if r["arm"] == "proposed" and r["p_force"] == p])
    k = c5([r for r in E6 if r["p_force"] == p])
    S["E6"][str(p)] = {
        "p99_com_custo": ms([k[s] for s in sorted(on)]),
        "delta": ms([k[s] - on[s] for s in sorted(on)]),
    }
# E7: proposal without speculative decoding (isolates the speculative share with its own experiment)
S["E7"] = {}
for p in (0.30, 0.041):
    on = c5([r for r in E2 if r["arm"] == "proposed" and r["p_force"] == p])
    bb = c5([r for r in E2 if r["arm"] == "baseline" and r["p_force"] == p])
    e7 = c5([r for r in E7 if r["p_force"] == p])
    sd = sorted(on)
    S["E7"][str(p)] = {
        "atestacao_e_adaptador": ms([e7[s] - bb[s] for s in sd]),
        "especulativa_com_atestacao": ms([on[s] - e7[s] for s in sd]),
    }
# E8: faster edge (12 ms/token) in the proposal
S["E8"] = {}
for p in (0.30, 0.041):
    on = c5([r for r in E2 if r["arm"] == "proposed" and r["p_force"] == p])
    k = c5([r for r in E8 if r["p_force"] == p])
    sd = sorted(on)
    S["E8"][str(p)] = {
        "p99_borda_rapida": ms([k[s] for s in sd]),
        "delta": ms([k[s] - on[s] for s in sd]),
    }
# correlations between cells paired by seed (E2, 20 seeds)
import itertools

cel = {
    (arm, p): c5([r for r in E2 if r["arm"] == arm and r["p_force"] == p])
    for arm in ("baseline", "proposed")
    for p in (0.30, 0.041)
}
sd = sorted(cel[("baseline", 0.30)])
keys = list(cel)
S["correlacoes"] = {
    f"{a[0]}@{a[1]} x {b[0]}@{b[1]}": float(
        np.corrcoef([cel[a][s] for s in sd], [cel[b][s] for s in sd])[0, 1]
    )
    for a, b in itertools.combinations(keys, 2)
}
# E3: stress
S["E3"] = {}
for lam in (2.4, 2.6, 2.8):
    for p in (0.0, 0.041, 0.10, 0.30, 0.50):
        x = [r for r in E3 if r["lam"] == lam and r["p_force"] == p]
        S["E3"][f"{lam}|{p}"] = {
            "p99": ms([r["p99_ms"] for r in x]),
            "rho": st.mean(r["rho_core"] for r in x),
            "wait": st.mean(r["wait_ms_per_request"] for r in x),
            "little_w": st.mean(r["little_w_s"] for r in x),
        }
json.dump(S, open(D + "sumario.json", "w"), indent=1)
f = S["fatorial"]
for k in (
    "b30",
    "b041",
    "p30",
    "p041",
    "total",
    "rota_no_baseline",
    "rota_no_proposed",
    "braco_em_p30",
    "braco_em_p041",
    "shapley_braco",
    "shapley_rota",
):
    print(k, round(f[k]["mean"], 1), "+-", round(f[k]["ci95"], 1))
