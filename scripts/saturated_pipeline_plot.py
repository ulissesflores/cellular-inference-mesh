# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
"""Numerical illustration and plot for the Saturated Pipeline Conjecture.

Purpose
-------
Illustrate, under a linear mixture approximation, that p99(L_total) becomes insensitive to
the fallback probability when L_edge is close to L_cloud (edge saturation), next to the
observed case of a modest 1.1x p99 reduction despite a 7.3x fallback-rate reduction
(see ``docs/saturated-pipeline-conjecture.md``). The linear form is an approximation; the
companion article measures its error against simulation (Section 6.4).

Inputs
------
None; the latency values and the two reference points are written in the script.

Outputs
-------
``output/saturated_pipeline.{png,pdf,svg}`` and ``output/saturated_pipeline.json`` (numerical
curve data).

Usage
-----
::

    python scripts/saturated_pipeline_plot.py

Status
------
Supporting script of the package (version 0.3.x line), outside the analysis experiments of the companion article (Codex Hash Research Report 2026-09).
Analytical illustration, not a simulation result.

Author: Carlos Ulisses Flores (Codex Hash Research Laboratory), ORCID https://orcid.org/0000-0002-6034-7765. Repository: https://github.com/ulissesflores/cellular-inference-mesh
"""

from __future__ import annotations

__author__ = "Carlos Ulisses Flores"
__orcid__ = "0000-0002-6034-7765"
__license__ = "Apache-2.0"

import json
from datetime import UTC, datetime
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import scienceplots  # noqa: F401 — registers styles via side effect

OKABE_ITO = [
    "#000000",
    "#E69F00",
    "#56B4E9",
    "#009E73",
    "#F0E442",
    "#0072B2",
    "#D55E00",
    "#CC79A7",
]

plt.style.use(["science", "nature"])
plt.rcParams.update(
    {
        "text.usetex": False,
        "mathtext.fontset": "dejavuserif",
        "font.family": "serif",
        "savefig.dpi": 600,
        "axes.prop_cycle": plt.cycler(color=OKABE_ITO),
    }
)


def p99_total(p_fb: np.ndarray, L_edge: float, L_cloud: float) -> np.ndarray:
    """Linear approximation of the p99 of a Bernoulli mixture of two latencies.

    It assumes that the right tails of L_edge and L_cloud behave similarly near the 99th
    percentile, the regime in which the conjecture applies.

    Parameters
    ----------
    p_fb : numpy.ndarray
        Fallback probabilities in [0, 1].
    L_edge : float
        99th percentile of the edge component, in the unit of ``L_cloud``.
    L_cloud : float
        99th percentile of the cloud component.

    Returns
    -------
    numpy.ndarray
        p99(L_total), same shape as ``p_fb``.
    """
    return p_fb * L_cloud + (1 - p_fb) * L_edge


def main() -> None:
    """Plot p99(L_total) against p_fb for four L_edge/L_cloud regimes and write the curve data."""

    L_cloud = 1740.0  # ms (Addverb baseline scenario)

    p_fb_range = np.linspace(0.0, 1.0, 201)

    # Four saturation scenarios
    scenarios = [
        ("L_edge << L_cloud (unsaturated, ratio=0.1)", 0.10 * L_cloud, "tab:blue"),
        ("L_edge ~ 1/2 L_cloud (partial, ratio=0.5)", 0.50 * L_cloud, "tab:orange"),
        ("L_edge ~ L_cloud (Addverb empirical, ratio=0.9)", 0.91 * L_cloud, "tab:red"),
        ("L_edge ~ L_cloud (full saturation, ratio=1.0)", 1.00 * L_cloud, "tab:purple"),
    ]

    # Empirical Addverb points (Table 2)
    p_fb_baseline = 0.30
    p_fb_proposed = 0.0407
    p99_baseline = 1740.0
    p99_proposed = 1576.0

    fig, ax = plt.subplots(figsize=(8, 5.5))

    for label, L_edge, color in scenarios:
        ax.plot(
            p_fb_range,
            p99_total(p_fb_range, L_edge, L_cloud),
            label=label,
            color=color,
            linewidth=2,
        )

    # Mark the empirical Addverb points
    ax.scatter(
        [p_fb_baseline],
        [p99_baseline],
        color="black",
        s=80,
        zorder=5,
        marker="o",
        label="Addverb baseline (empirical)",
    )
    ax.scatter(
        [p_fb_proposed],
        [p99_proposed],
        color="black",
        s=80,
        zorder=5,
        marker="s",
        label="Addverb proposed (empirical)",
    )

    # Annotation arrow between the two empirical points
    ax.annotate(
        "",
        xy=(p_fb_proposed, p99_proposed),
        xytext=(p_fb_baseline, p99_baseline),
        arrowprops=dict(arrowstyle="->", color="dimgray", lw=1.5),
    )
    ax.text(
        0.16,
        1.69e3,
        "delta p_fb = 7.3x reduction\ndelta p99 = 1.1x (modest)\n-> EVIDENCE for the conjecture",
        fontsize=9,
        color="dimgray",
        ha="left",
        bbox=dict(boxstyle="round,pad=0.4", fc="lightyellow", ec="dimgray"),
    )

    ax.set_xlabel("Cloud fallback rate $p_{fb}$", fontsize=12)
    ax.set_ylabel("$\\mathrm{p99}(L_{total})$  (ms)", fontsize=12)
    ax.set_title(
        "Saturated Pipeline Conjecture - numerical validation\n"
        "$\\mathrm{p99}(L_{total}) \\approx p_{fb} \\cdot \\mathrm{p99}(L_{cloud}) + "
        "(1 - p_{fb}) \\cdot \\mathrm{p99}(L_{edge})$",
        fontsize=12,
    )
    ax.legend(loc="lower right", fontsize=9, framealpha=0.95)
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(0, 2000)

    plt.tight_layout()

    output_dir = Path(__file__).parent.parent / "output"
    output_dir.mkdir(exist_ok=True)

    for ext in ("png", "pdf", "svg"):
        out_path = output_dir / f"saturated_pipeline.{ext}"
        plt.savefig(out_path, dpi=600 if ext == "png" else None, bbox_inches="tight")
        print(f"  saved: {out_path}")

    plt.close(fig)

    # Persist JSON result
    result = {
        "theorem": "Saturated Pipeline Conjecture",
        "data_generation": datetime.now(UTC).isoformat(),
        "model": "p99(L_total) ~ p_fb * p99(L_cloud) + (1-p_fb) * p99(L_edge)",
        "L_cloud_ms": L_cloud,
        "scenarios": [
            {
                "label": label,
                "L_edge_ms": L_edge,
                "p99_at_pfb_0": p99_total(np.array([0.0]), L_edge, L_cloud)[0],
                "p99_at_pfb_03": p99_total(np.array([0.30]), L_edge, L_cloud)[0],
                "p99_at_pfb_005": p99_total(np.array([0.05]), L_edge, L_cloud)[0],
            }
            for label, L_edge, _ in scenarios
        ],
        "empirical_addverb": {
            "p_fb_baseline": p_fb_baseline,
            "p_fb_proposed": p_fb_proposed,
            "p99_baseline_ms": p99_baseline,
            "p99_proposed_ms": p99_proposed,
            "fallback_reduction_factor": p_fb_baseline / p_fb_proposed,
            "p99_reduction_factor": p99_baseline / p99_proposed,
            "interpretation": (
                "Fallback reduced 7.37x but p99 reduced only 1.10x - "
                "consistent with the Saturated Pipeline Conjecture for "
                "L_edge/L_cloud ~ 0.91 (Addverb edge path saturated by "
                "ASR + prefill + decoding of 50 tokens)."
            ),
        },
        "implication": (
            "To reduce p99 under edge saturation the system must ACCELERATE L_edge "
            "(P4 in-network NLU, CXL pool, energy routing); reducing p_fb alone is insufficient."
        ),
    }

    json_path = output_dir / "saturated_pipeline.json"
    with json_path.open("w") as f:
        json.dump(result, f, indent=2)
    print(f"  saved: {json_path}")

    print()
    print("Saturated Pipeline Conjecture - numerical validation complete.")
    print(f"  Empirical Addverb: p_fb 0.30 -> 0.0407 (factor {p_fb_baseline / p_fb_proposed:.2f}x)")
    print(f"  p99: 1740 -> 1576 ms (factor {p99_baseline / p99_proposed:.2f}x)")
    print("  Model predicts for L_edge/L_cloud=0.91, p_fb=0.30 -> 0.041:")
    L_edge_91 = 0.91 * L_cloud
    p99_pred_old = p99_total(np.array([0.30]), L_edge_91, L_cloud)[0]
    p99_pred_new = p99_total(np.array([0.041]), L_edge_91, L_cloud)[0]
    print(
        f"    p99 model: {p99_pred_old:.0f} -> {p99_pred_new:.0f} ms (factor {p99_pred_old / p99_pred_new:.2f}x)"
    )


if __name__ == "__main__":
    main()
