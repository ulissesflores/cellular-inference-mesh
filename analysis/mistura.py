# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Exact quantile of a two-branch mixture from the empirical branch distributions.

Purpose
-------
Provide the mixture quantile used to compare the simulated p99 with the value implied by
the edge and cloud latency distributions.

Inputs
------
Arrays of per-branch latencies.

Outputs
-------
No files; the functions return floats.

Usage
-----
Imported by the other analysis scripts::

    from mistura import quantil_mistura

Status
------
Part of the analysis package that the companion article (Codex Hash Research Report 2026-09) cites; the code is covered by the seal in runs/.

Author: Carlos Ulisses Flores (Codex Hash Research Laboratory), ORCID https://orcid.org/0000-0002-6034-7765. Repository: https://github.com/ulissesflores/cellular-inference-mesh
"""

import numpy as np


def quantil_mistura(lat_e, lat_c, p, q=0.99):
    """Return the smallest x with ``(1 - p) F_e(x) + p F_c(x) >= q``.

    This is the RFC 2330 definition, without interpolation.

    Parameters
    ----------
    lat_e : array_like
        Edge-branch latencies.
    lat_c : array_like
        Cloud-branch latencies.
    p : float
        Weight of the cloud branch.
    q : float, optional
        Quantile level.

    Returns
    -------
    float
        The mixture quantile.
    """
    e = np.sort(np.asarray(lat_e))
    c = np.sort(np.asarray(lat_c))
    cand = np.union1d(e, c)
    Fe = np.searchsorted(e, cand, side="right") / len(e)
    Fc = np.searchsorted(c, cand, side="right") / len(c) if len(c) else np.zeros_like(Fe)
    F = (1 - p) * Fe + p * Fc
    i = int(np.searchsorted(F, q - 1e-12, side="left"))
    return float(cand[min(i, len(cand) - 1)])


def quantil(x, q=0.99):
    """Return the nearest-rank quantile of a sample.

    Parameters
    ----------
    x : array_like
        Sample values.
    q : float, optional
        Quantile level.

    Returns
    -------
    float
        The quantile.
    """
    x = np.sort(np.asarray(x))
    k = max(0, int(np.ceil(q * len(x))) - 1)
    return float(x[min(k, len(x) - 1)])
